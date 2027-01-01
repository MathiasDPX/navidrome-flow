import argparse
import importlib.util
import logging
import os
import sys
from datetime import datetime
from glob import glob

import libopensonic
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from .conditions import NoCondition
from .logs import AnsiColorFormatter
from .models import *
from .utils import run_with_timeout, safe_print

logger = logging.getLogger("flow")
handler = logging.StreamHandler()
#handler.setLevel(logging.INFO)
formatter = AnsiColorFormatter('{asctime} | {levelname:<8s} | {name:<15s} | {message}', style='{')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

logging.getLogger('apscheduler').setLevel(logging.WARNING)

load_dotenv()
    
PLAYLISTS_DIR = "playlists"
YIELD_TIMEOUT = int(os.getenv("YIELD_TIMEOUT", 2))
INCLUDE_TIMESTAMP = os.getenv("INCLUDE_TIMESTAMP", "false").lower() == "true"

args: argparse.Namespace
conn: libopensonic.Connection
user_playlists: dict[str, object]

def get_playlist_files():
    return sorted(glob("*.py", root_dir=PLAYLISTS_DIR))

def make_playlist(playlist:Playlist, context:Context):
    global user_playlists
    user_playlist = user_playlists.get(playlist.name)
    
    context.logger.debug("Creating playlist")
    
    if user_playlist is None and not args.dry_run:
        context.logger.debug(f"Created playlist {playlist.name}")
        conn.create_playlist(name=playlist.name)
        
        user_playlists = {pl.name: pl for pl in conn.get_playlists()}
        user_playlist = user_playlists.get(playlist.name)
        
        if user_playlist is None:
            context.logger.error("Failed to create playlist")
            return
    elif user_playlist is None:
        context.logger.debug(f"Playlist {playlist.name} does not exist yet, it would be created")
    try:
        generator = run_with_timeout(playlist.generate, context, timeout=YIELD_TIMEOUT)
    except TimeoutError:
        context.logger.error(f"Generator took more than {YIELD_TIMEOUT} seconds to yield any song")
        return
    
    tracks = []
    
    while not playlist.condition.is_met_by(tracks):
        try:
            song = run_with_timeout(next, generator, timeout=YIELD_TIMEOUT)
            tracks.append(song)
        except StopIteration:
            if not isinstance(playlist.condition, NoCondition):
                context.logger.warning("Generator exhausted before meeting the requirement")
            break
        except TimeoutError:
            context.logger.warning(f"Generator took more than {YIELD_TIMEOUT} seconds to yield a song")
            # can't kill the thread in Python
            # just hope it stop after some times and don't use too much cpu
            break
    
    description = playlist.description.strip()
    
    if INCLUDE_TIMESTAMP:
        now = datetime.now()
        if len(description) != 0:
            description += "\n\n"
            
        description += now.strftime("Generated the %D at %R")
    
    if not args.dry_run:
        user_playlist = conn.get_playlist(user_playlist.id)
        user_playlists[playlist.name] = user_playlist
        
        conn.update_playlist(
            lid=user_playlist.id,
            song_ids_to_add=[track.id for track in tracks],
            song_indices_to_remove=range(len(user_playlist.entry or [])),
            comment=description
        )
    else:
        safe_print(f"{playlist.name}:")
        for track in tracks:
            safe_print(f"- {track.title} by {track.artist}")
        safe_print("")
    
    context.logger.info(f"Playlist generated with {len(tracks)} tracks")


def mainloop():    
    # list all files in playlists/
    logger.debug("Fetching context")
    context = Context(conn)
    logger.info("Creating playlists")
    
    for playlist in get_playlist_files():
        if playlist.startswith("_"):
            logger.debug(f"Skipping {playlist}")
            continue
        
        path = os.path.join(PLAYLISTS_DIR, playlist)
        name = os.path.splitext(playlist)[0]

        # import the playlist as a module
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        
        if hasattr(module, "playlists") is False:
            logger.warning(f"File `{playlist}` don't declare any playlist")
            continue
        
        # create/update the playlists
        for playlist in module.playlists:
            context.logger = logging.getLogger(f"flow.{playlist.uuid}")
            
            if args.verbose:
                context.logger.setLevel(logging.DEBUG)
            
            try:
                make_playlist(playlist, context)
            except Exception as e:
                context.logger.error("Failed to generate playlist")
                context.logger.exception(e)



def main():
    global args, conn, user_playlists

    parser = argparse.ArgumentParser()
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="show debug logs"
    )
    
    parser.add_argument(
        "--once",
        action="store_true",
        help="run once and exit instead of starting the cron job"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="generate playlists without pushing them to Navidrome, disable the cronjob"
    )
    
    args = parser.parse_args(sys.argv[1:])
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
        logger.debug("Running in verbose mode")
    
    if not get_playlist_files():
        logger.error(
            f"No playlist found in ./{PLAYLISTS_DIR}"
        )
        sys.exit(1)

    conn = libopensonic.Connection(
        base_url=os.getenv("NAVIDROME_URL"),
        port=int(os.getenv("NAVIDROME_PORT", "443")),
        api_key=os.getenv("NAVIDROME_API_KEY")
    )

    user_playlists = {pl.name: pl for pl in conn.get_playlists()}
        
    
    if args.once or args.dry_run:
        logger.info("Running mainloop once")
        try:
            mainloop()
        finally:
            conn.cleanup()
        exit(0)

    scheduler = BlockingScheduler(timezone=os.getenv("TIMEZONE"))
    
    trigger = CronTrigger.from_crontab(
        os.getenv("SCHEDULE", "0 5 * * *"),
        timezone=os.getenv("TIMEZONE")
    )
    
    scheduler.add_job(
        mainloop,
        trigger=trigger,
        id="mainloop",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=60
    )
    
    logger.info("Starting the cron job")
    try:
        scheduler.start()
    finally:
        conn.cleanup()
        
        
def dev():
    sys.argv[1:1] = ["--once", "-v"]
    main()


if __name__ == "__main__":
    main()

