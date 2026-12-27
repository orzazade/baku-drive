"""From the axes of a model to the map and back, for `ground.json` (ROUND2.md): turn 0 has x to the east and y to the north, more turns with the clock seen from above.
A building's ground.py gives outlines in the axes of its model and calls write(). python3 <folder>/ground.py"""
import json, os
from math import radians, sin, cos, hypot

LAT, LON, NORTH, EAST = 40.37, 49.8425, 111041., 84930.          # zero of the game's map and metres for one degree, from the places in the READMEs


def frame(at, turn):
    """at: the place in the game (x, y); turn in degrees. Returns two functions: (lat, lon) -> (x, y) of the model, and back."""
    c, s = cos(radians(turn)), sin(radians(turn))
    def here(lat, lon): e, n = (lon - LON)*EAST - at[0], (lat - LAT)*NORTH - at[1]; return e*c - n*s, e*s + n*c
    def there(x, y): return round(LAT + (at[1] - x*s + y*c)/NORTH, 7), round(LON + (at[0] + x*c + y*s)/EAST, 7)
    return here, there


def write(folder, at, turn, areas, trees):
    """areas: (kind, name, outline, more) with more = dict(paving=..., rgb=...); trees: (kind, x, y)."""
    _, there = frame(at, turn); far = max(hypot(x, y) for _, _, q, _ in areas for x, y in q); assert far < 80, f'an outline reaches {far:.0f} m out, 80 is the most'
    out = {'areas': [dict(kind=k, name=n, **more, outline=[there(*p) for p in q]) for k, n, q, more in areas], 'trees': [dict(kind=k, lat=there(x, y)[0], lon=there(x, y)[1]) for k, x, y in trees]}
    rows = lambda L: ',\n  '.join(json.dumps(v) for v in L); open(os.path.join(folder, 'ground.json'), 'w').write('{"areas": [\n  ' + rows(out['areas']) + '],\n "trees": [\n  ' + rows(out['trees']) + ']}\n')
