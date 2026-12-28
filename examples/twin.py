"""
Each track is followed by another one from the same artist
Until the playlist length reach 24 hours
"""


from random import choice, sample

from navidrome_flow.conditions import TimeCondition
from navidrome_flow.models import Context, Playlist


class Twin(Playlist):
    def __init__(self):
        super().__init__(
            name="Twin",
            description="Why stop at one when you can get two?",
            condition=TimeCondition(hours=24)
        )

    def generate(self, ctx:Context):
        last_artist_id = None
        while True:
            artist = choice(ctx.artists)
            
            if artist.id == last_artist_id:
                # was already picked last time
                continue
            
            songs = ctx.get_songs_by(artist.id)

            if len(songs) < 2:
                # not enough songs by this artist
                continue

            last_artist_id = artist.id
            
            yield from sample(songs, 2)
            
playlists = [Twin()]
