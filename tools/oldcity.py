"""The Old City for the map maker, from the lists of the repo baku-buildings (old-city/place.json, and old-city/plan.json for the houses of the lanes).

    python3 tools/oldcity.py <baku-buildings> <art/oldcity/places.json> <mapdata/heroes/old-city-things.json>

There `turn` 0 looks south and here 0 looks north; houses of the map are "w123" or "r123" there and 123 here; what has to go is a circle there and an outline here."""
import json, os, sys
from math import cos, pi, sin

src, places, things = sys.argv[1:]
d = json.load(open(src + '/old-city/place.json'))
number = lambda w: int(w.lstrip('wr'))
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
    if 'outline' in what: gone += c.get('replaces') and [number(w) for w in c['replaces']] or [number(w) for w in c['why'].split() if w[0] in 'wr' and w[1:].isdigit()]
    if 'guessed house' in what: houses.append({'name': c['why'], 'outline': ring(c)})
    if what & {'tree', 'hedge'}: trees.append({'name': c['why'], 'outline': ring(c)})
    if 'outline' in what and not gone: sys.exit('place.json: an outline has to go, but which?')
# The houses of the lanes: one model stands in many places. What stood there goes, by number where the map knows it, and everything that was only guessed.
lanes, plan = [], src + '/old-city/plan.json'
if os.path.exists(plan):
    p, family = json.load(open(plan)), json.load(open(src + '/lane-houses/family.json'))
    for h in p['houses']:
        wide, deep = family[h['house']][:2]
        lanes.append({'part': h['house'], 'lat': h['lat'], 'lon': h['lon'], 'turn': round((h['turn'] + 180) % 360, 2), 'stretch': h['stretch'], 'tone': h['tone'], 'wide': round(wide * h['stretch'][0], 2), 'deep': round(deep * h['stretch'][1], 2)})
        # One walks through under the room over the lane.
        if h['house'] == 'LaneArch': lanes[-1]['open'] = True
    kept = {n for x in out for n in x['replaces']}
    gone += sorted({number(w) for w in [h['plot'] for h in p['houses'] if h['plot']] + p['empty']} - kept - set(gone))
    houses.append({'name': 'the lanes', 'outline': p['inside']})
names = [x['name'] for x in out]
if len(set(names)) < len(names): sys.exit('place.json: a name comes twice')
rows = lambda v: '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in v) + ']'
open(places, 'w').write(rows(out) + '\n')
open(things, 'w').write('{\n' + ',\n'.join(f'"{k}": {rows(v)}' for k, v in (('holes', holes), ('gone', gone), ('clear', houses), ('no_trees', trees), ('row_houses', lanes))) + '}\n')
print(f'Old City: {len(out)} models, {len(gone)} houses of the map go, {len(lanes)} houses along the lanes')
