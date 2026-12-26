NAME = "Daily Mix"
DESCRIPTION = ""
SCHEDULE = "0 5 * * *"

MAX_TRACKS = 30

def generate(ctx):
    #ctx.log("")
    
    while True:
        yield ctx.get_random_songs(size=1)[0]
