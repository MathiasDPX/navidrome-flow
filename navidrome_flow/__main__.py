from dotenv import load_dotenv
import libopensonic

from itertools import islice
from glob import glob
import importlib.util
import os
import sys

from .models import *

load_dotenv()

conn = libopensonic.Connection(
    base_url=os.getenv("NAVIDROME_URL"),
    port=int(os.getenv("NAVIDROME_PORT", "443")),
    api_key=os.getenv("NAVIDROME_API_KEY")
)

user_playlists = {pl.name: pl for pl in conn.get_playlists()}

context = Context(conn)
for playlist in sorted(glob("*.py", root_dir="playlists")):
    path = os.path.join("playlists", playlist)
    name = os.path.splitext(playlist)[0]
    
    # TODO  log this
    #print(f"Loading {path}")

    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    
    user_playlist = user_playlists.get(module.NAME)
    
    # TODO  check if playlist exists
    if user_playlist is None:
        print(f"Created playlist {module.NAME}")
        conn.create_playlist(name=module.NAME)
        
        user_playlists = {pl.name: pl for pl in conn.get_playlists()}
        user_playlist = user_playlists.get(module.NAME)
        
        if user_playlist is None:
            print("Failed to create playlist")
            continue
    else:
        # Clear the playlist of all the previous songs
        conn.update_playlist(lid=user_playlist.id, song_indices_to_remove=range(user_playlist.song_count))
    
    max_tracks = getattr(module, "MAX_TRACKS") or 100
    print(max_tracks)
    tracks = list(islice(module.generate(conn), max_tracks))
    
    conn.update_playlist(lid=user_playlist.id, song_ids_to_add=[track.id for track in tracks])
        
conn.cleanup()