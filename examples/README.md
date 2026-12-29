# Playlist examples

| Filename        | Description                                                                     |
|-----------------|---------------------------------------------------------------------------------|
| `randomness.py` | 101 random tracks, without duplicates                                           |
| `twin.py`       | Tracks come in pairs from the same artist until the playlist reaches 24  hours. |
| `ebk.py`        | All tracks rated 4+ by the user |


## Good practices

These are not rules that you must respect, just good things to do so navidrome-flow works

- Keep a set of yielded tracks if you don't want them to repeat
- If you use `NoCondition` with a loop, add another condition like `TrackCountCondition` or `TimeCondition` so it's not stuck infinitly
  - You can combine conditions with [bitwise operators](https://realpython.com/python-bitwise-operators/#bitwise-logical-operators) (AND, OR and NOT)