"""Adds the nine entries of the wall to ../first-outlines.json. ground.json stays empty: the wall stands in the pavement of the street. python3 ground.py list"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here]
from places import P
if 'list' in sys.argv:
    f = os.path.join(up, 'first-outlines.json'); old = open(f).read(); d = json.loads(old); lines = json.load(open(os.path.join(here, 'lines.json'))); seps = (', ', ': ') if '": ' in old[:200] else (',', ':'); end = '\n' if old.endswith('\n') else ''
    assert json.dumps({k: v for k, v in d.items() if k not in P}, separators=seps) + end == old or any(k in d for k in P), 'the list is written in another way'
    for k, p in P.items():
        x0, x1, y0, y1 = lines[k]['all heights']; d[k] = dict(at=list(p['at']), turn=p['turn'], height=5.0, levels=None, ways=[], note='A wall, no first model and NO map house replaced: the houses behind it stay. It runs up a street of 4.3 %, the slope is in the model. The height in `at` (middle of the piece) is estimated from the land, see relief-wall/README.md', lines={'0': [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]}, box=[[x0, y0, -3.4], [x1, y1, 5.7]])
    open(f, 'w').write(json.dumps(d, separators=seps) + end); print(len(d), 'entries')
