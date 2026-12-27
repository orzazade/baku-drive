"""Writes ground.json (the paved ground round the ten towers) and, with `list`, their ten entries of ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
from math import hypot
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'kit')]
import onmap
from places import P

rows = []
for name, p in P.items():
    q = [(-21, -21), (21, -21), (21, 21), (-21, 21)] if not p['hall'] else [(-64, -23.5), (21, -23.5), (21, 20.6), (-64, 20.6)]
    assert max(hypot(*v) for v in q) < 80
    there = onmap.frame(p['at'], p['turn'])[1]; rows.append(dict(kind='plaza', name=name + ', paving round the tower', paving='slab', outline=[there(*v) for v in q]))
open(os.path.join(here, 'ground.json'), 'w').write('{"areas": [\n  ' + ',\n  '.join(json.dumps(r) for r in rows) + '],\n "trees": []}\n'); print(len(rows), 'areas')
if 'list' in sys.argv:
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old); lines = json.load(open(os.path.join(here, 'lines.json')))
    seps = (', ', ': ') if '": ' in old[:200] else (',', ':'); end = '\n' if old.endswith('\n') else ''; assert json.dumps({k: v for k, v in d.items() if k not in P}, separators=seps) + end == old or any(k in d for k in P), 'the list is written in another way'
    for k, p in P.items():
        x0, x1, y0, y1 = lines[k]['all heights']; h = 15.75
        d[k] = dict(at=list(p['at']), turn=p['turn'], height=round(lines[k]['top'], 1), levels='27', ways=[p['way']], note='No first model: the square of the walls, from the floor plans and OpenStreetMap, in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see grand-hayat/README.md', lines={'0': [[[-h, -h], [h, -h], [h, h], [-h, h]]]}, box=[[x0, y0, -3.5], [x1, y1, lines[k]['top']]])
    open(f, 'w').write(json.dumps(d, separators=seps) + end); print(len(d), 'entries')
