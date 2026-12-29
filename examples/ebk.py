"""
Every 4+ stars tracks
"""

from navidrome_flow.conditions import NoCondition
from navidrome_flow.models import Context, Playlist


class EBK(Playlist):
    def __init__(self):
        super().__init__(
            name="EBK",
            description="Elite ball knowledge",
            condition=NoCondition()
        )

    def generate(self, ctx:Context):
        songs = [
            song
            for song in ctx.get_songs()
            if (song.user_rating or 0) >= 4
        ]
        
        yield from songs
        
            
playlists = [EBK()]
