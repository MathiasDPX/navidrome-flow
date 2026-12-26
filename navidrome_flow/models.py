import logging
from types import ModuleType

from libopensonic import Connection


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
    
    
    def __init__(self, conn:Connection, module:ModuleType):
        self._conn = conn
        self.albums = _get_all(conn.get_album_list2, ltype="alphabeticalByName")
        self.artists = [idx.artist[0] for idx in conn.get_artists().index]
        self.uuid = module.__name__
        self.logger = logging.getLogger(f"flow.{self.uuid}")
        
    def get_random_songs(self, **kwargs):
        return self._conn.get_random_songs(**kwargs)
    
    def get_album(self, id):
        return self._conn.get_album(album_id=id)