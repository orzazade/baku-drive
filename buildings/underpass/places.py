"""python3 underpass/places.py [out=<file.json>]: every net as one plain list for the map program. No Blender, half a minute.
A net: id, name, kind, the place of its first point, `pieces` [name, x, y, z, turn, sx, sy] (x east, y north in metres from there, z = 0 the lowest stair of the net),
`asked` [x, y]: where the city has its stairs, also those that found no place, `mouths`: for each opening in the street the four corners of the ground that goes, the middle of its street edge, `z` the height of that edge and the way one walks down (degrees against the clock from east)."""
import json, os, sys
from math import sin, cos, radians
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import all as nets_, terrain


def main():
    o = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); shapes = {p['name']: p for p in json.load(open(f'{HERE}/pieces.json'))}; result = []
    rows = nets_.nets()
    for (kind, name, net), (plan, n) in zip(rows, nets_.laid(rows)):
        if not plan: continue          # nothing under the ground
        at0 = terrain.site(net, name).at; asked = [[round(v, 2) for v in at0[p['id']]] for p in net['points'] if p['depth'] == 0]
        # No mouth found room, nobody could get in: it stays in the list with the places it asks for, so the map program can say what is free there.
        if not any(p[0] == 'Mouth' for p in plan): plan = []
        st = nets_.style(kind, name); pieces = nets_.dressed(plan, st, kind, name); first = net['points'][0]
        lost = sorted({p[0] for p in pieces} - set(shapes)); assert not lost, (name, lost)
        mouths = []
        for p in pieces:
            if not p[0].endswith('Mouth'): continue
            # The openings of a mouth and of all that goes down from it lie in one row along its x.
            t = radians(p[4]); u, v = (cos(t), sin(t)), (-sin(t), cos(t)); lo, hi, a, b = 9e9, -9e9, 9e9, -9e9
            for q in pieces:
                h = shapes[q[0]].get('hole')
                if not h or abs((q[4] - p[4] + 180) % 360 - 180) > .5: continue
                d = (q[1] - p[1], q[2] - p[2]); x, y = d[0]*u[0] + d[1]*u[1], d[0]*v[0] + d[1]*v[1]
                if abs(y) > .1 or abs(q[3] - p[3]) > .001 or not -1 < x < 16: continue
                lo, hi, a, b = min(lo, x + h[0]*q[5]), max(hi, x + h[1]*q[5]), min(a, y + h[2]*q[6]), max(b, y + h[3]*q[6])
            assert hi > lo, (name, p)
            at = lambda x, y: [round(p[1] + u[0]*x + v[0]*y, 3), round(p[2] + u[1]*x + v[1]*y, 3)]
            mouths.append({'at': at(lo, 0), 'z': round(p[3], 3), 'turn': round(p[4] % 360, 2), 'hole': [at(lo, a), at(hi, a), at(hi, b), at(lo, b)]})
        result.append({'id': net.get('id') or name, 'name': name if kind == 'station' else None, 'kind': kind, 'lat': first['lat'], 'lon': first['lon'], 'asked': asked, 'mouths': mouths, 'pieces': [[p[0], *(round(v, 3) for v in p[1:])] for p in pieces]})
    json.dump(result, open(o.get('out', f'{HERE}/places.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    long = [max(abs(m['hole'][0][k] - m['hole'][1][k]) for k in (0, 1)) for r in result for m in r['mouths']]
    print(len(result), 'nets,', sum(len(r['pieces']) for r in result), 'pieces,', len(long), 'mouths')


if __name__ == '__main__': main()
