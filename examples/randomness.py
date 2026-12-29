"""
Make a playlist of a 101 differents songs
"""

from navidrome_flow.conditions import TrackCountCondition
from navidrome_flow.models import Context, Playlist


class Random(Playlist):
    def __init__(self):
        super().__init__(
            name="Random",
            description="One Hundred and One Random Songs",
            condition=TrackCountCondition(100)
        )

    def generate(self, ctx:Context):
        # return 101 songs in one go so we don't make
        # 101 API calls
        
        yield from ctx.get_random_songs(size=101)
            
playlists = [Random()]
