from random import choice, sample

NAME = "Twin"
DESCRIPTION = "Why stop at one when you can get two?"
MAX_TRACKS = 150

def generate(ctx):
    while True:
        artist = choice(ctx.artists)
        
        albums = [album for album in ctx.albums if album.artist_id == artist.id]
        
        if len(albums) < 2:
            continue
        
        selected_albums = sample(albums, 2)
        
        for album in selected_albums:
            info = ctx.get_album(album.id)
            yield choice(info.song)