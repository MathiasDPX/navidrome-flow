from random import choice, sample

from navidrome_flow.conditions import TimeCondition
from navidrome_flow.models import Context

NAME = "Twin"
DESCRIPTION = "Why stop at one when you can get two?"
CONDITION = TimeCondition(hours=24)

CONSECUTIVE_TRACKS = 2

def generate(ctx:Context):
    last_artist_id = None
    while True:
        artist = choice(ctx.artists)
        
        if artist.id == last_artist_id:
            # was already picked last time
            continue
        
        songs = ctx.get_songs_by(artist.id)

        if len(songs) < CONSECUTIVE_TRACKS:
            # not enough songs by this artist
            continue

        last_artist_id = artist.id
        
        yield from sample(songs, CONSECUTIVE_TRACKS)