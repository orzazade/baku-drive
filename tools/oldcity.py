"""The Old City for the map maker, from the list of the repo baku-buildings (old-city/place.json).

    python3 tools/oldcity.py <baku-buildings> <art/oldcity/places.json> <mapdata/heroes/old-city-things.json>

There `turn` 0 looks south and here 0 looks north; houses of the map are "w123" there and 123 here; what has to go is a circle there and an outline here."""
import json, sys
from math import cos, pi, sin

src, places, things = sys.argv[1:]
d = json.load(open(src + '/old-city/place.json'))
number = lambda w: int(w.removeprefix('w'))
ring = lambda c: [[round(c['lat'] + c['radius'] * cos(k * pi / 16) / 111041.76, 7), round(c['lon'] + c['radius'] * sin(k * pi / 16) / 84931.25, 7)] for k in range(32)]
out, holes, gone, houses, trees = [], [], [], [], []
for m in d['models']:
    x = {'name': m['name'], 'lat': m['lat'], 'lon': m['lon'], 'turn': round((m['turn'] + 180) % 360, 2), 'replaces': [number(w) for w in m['replaces']]}
    if 'z' in m: x['z'] = m['z']
    out.append(x)
    holes += [{'name': m['name'], 'outline': h} for h in m.get('holes', [])]
for c in d['clear']:
    what = set(c['what'])
    if what - {'outline', 'guessed house', 'shop', 'tree', 'hedge'}: sys.exit(f"place.json: nobody here knows how to clear {c['what']}")
    if 'outline' in what: gone += c.get('replaces') and [number(w) for w in c['replaces']] or [number(w) for w in c['why'].split() if w[0] == 'w' and w[1:].isdigit()]
    if 'guessed house' in what: houses.append({'name': c['why'], 'outline': ring(c)})
    if what & {'tree', 'hedge'}: trees.append({'name': c['why'], 'outline': ring(c)})
    if 'outline' in what and not gone: sys.exit('place.json: an outline has to go, but which?')
names = [x['name'] for x in out]
if len(set(names)) < len(names): sys.exit('place.json: a name comes twice')
rows = lambda v: '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in v) + ']'
open(places, 'w').write(rows(out) + '\n')
open(things, 'w').write('{\n' + ',\n'.join(f'"{k}": {rows(v)}' for k, v in (('holes', holes), ('gone', gone), ('clear', houses), ('no_trees', trees))) + '}\n')
print(f'Old City: {len(out)} models, {len(gone)} houses of the map go')
