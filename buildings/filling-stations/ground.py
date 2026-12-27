"""Writes ground.json (the open yards of all ten stations; a car may use them) and, with `list`, the ten entries of ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import hypot
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'kit')]
import onmap
from places import P

rows = []
for name, p in P.items():
    assert max(hypot(*q) for q in p['yard']) < 80
    there = onmap.frame(p['at'], p['turn'])[1]; rows.append(dict(kind='asphalt', name=name + ', yard', outline=[there(*q) for q in p['yard']]))
open(os.path.join(here, 'ground.json'), 'w').write('{"areas": [\n  ' + ',\n  '.join(json.dumps(r) for r in rows) + '],\n "trees": []}\n'); print(len(rows), 'areas')
if 'list' in sys.argv:
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old); lines = json.load(open(os.path.join(here, 'lines.json')))
    seps = (', ', ': ') if '": ' in old[:200] else (',', ':'); end = '\n' if old.endswith('\n') else ''; assert json.dumps({k: v for k, v in d.items() if k not in P}, separators=seps) + end == old or any(k in d for k in P), 'the list is written in another way'
    for k, p in P.items():
        x0, x1, y0, y1 = lines[k]['all heights']; hut = [(x, y) for x, y in p['yard']]
        d[k] = dict(at=list(p['at']), turn=p['turn'], height=None, levels='1', ways=[p['way']], note='No first model: the yard from OpenStreetMap in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see filling-stations/README.md', lines={'0': [[list(q) for q in hut]]}, box=[[x0, y0, -3.2], [x1, y1, lines[k]['top']]])
    open(f, 'w').write(json.dumps(d, separators=seps) + end); print(len(d), 'entries')
