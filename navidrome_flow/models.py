from abc import ABC, abstractmethod
from typing import Iterator

from libopensonic import Connection
from libopensonic.media import Child

from .conditions import Condition


def _get_all(function, batch_size=500, **kwargs):
    """
    Return a complete list of items from a function
    that accept a `size` and `offset` argument
    """
    
    data = []
    offset = 0
    while True:
        page = function(size=batch_size, offset=offset, **kwargs)
        data.extend(page)
        
        if len(page) < batch_size:
            break
        
        offset += batch_size
        
    return data
    

class Context:
    """Context given to each new playlist generator"""
    
    
    def __init__(self, conn:Connection):
        self._conn = conn
        
        self.albums = _get_all(conn.get_album_list2, ltype="alphabeticalByName")
        self.artists = [
            artist
            for index in conn.get_artists().index
            for artist in index.artist
        ]
        self._songs = {}
        
        for album in self.albums:
            album_info = conn.get_album(album_id=album.id)
            for song in album_info.song:
                self._songs[song.id] = song
        
    def get_random_songs(self, **kwargs):
        return self._conn.get_random_songs(**kwargs)
    
    def get_album(self, id):
        return self._conn.get_album(album_id=id)
    
    def get_songs(self):
        return list(self._songs.values())
    
    def get_songs_by(self, artist_id):
        return [song for song in self._songs.values() if song.artist_id == artist_id]
    
    
class Playlist(ABC):
    def __init__(self, name:str, condition:Condition, description:str=""):
        self.name = name
        self.description = description
        self.condition = condition
        
        self.uuid = self.name.lower().replace(" ", "-")
        
    @abstractmethod
    def generate(self, ctx:Context) -> Iterator[Child]:
        pass