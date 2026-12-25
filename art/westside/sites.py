"""Where the places of the west stand. Run it (plain python3) to write places.json.
Frame: metres, x east = (lon - 49.8425) * KX, y north = (lat - 40.37) * KY. A model's front looks along its own -Y; zero is the middle of the
box round its outline, in the model's own directions, and z = 0 is the ground the city gives a landmark (the highest point near its front door)."""
from math import cos, sin, degrees, atan2
from pathlib import Path
import gzip, json

root = Path(__file__).resolve().parent
source = root.parents[1]/'mapdata/source'
KX, KY = 84931.25, 111041.76

# name: (the outline: a way, or a relation as 'r...'), the ways and relations it takes the place of, the two corners its front runs between,
# from left to right seen from the street
sites = {
    'ScienceAcademy': (170047092, [170047092], (6, 7)),       # looks east, over the park with the fountain
    'ScienceLibrary': (299437655, [299437655], (6, 11)),      # the side to the Academy, the one on the photo
    'BakuStateUniversity': (219972007, [219972007, 149637600, 149637604], (7, 6)),   # with its two side wings
    'BakuStateUniversity2': (149637602, [149637602, 149637583], (3, 2)),
    'BakuStateUniversity3': (149637605, [149637605, 373060087], (2, 1)),    # with the round hall
    'BusTerminal': (1514065916, [1514065916, 283564693, 283564687], (0, 10)),    # with the hall and the one drum the map draws
    'QafqazHotel': (219114202, [219114202], (2, 3)),
    'ChocolateTower': (977133720, [977133720], (1, 2)),
}

def load():
    nodes, ways, outer = {}, {}, {}
    for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz', 'osm-more-southwest-2026-12-24.json.gz'):
        for e in json.load(gzip.open(source/f))['elements']:
            if e['type'] == 'node': nodes.setdefault(e['id'], ((e['lon'] - 49.8425)*KX, (e['lat'] - 40.37)*KY))
            if e['type'] == 'way': ways.setdefault(e['id'], e['nodes'])    # the older copy of a way wins
            if e['type'] == 'relation': outer['r%d' % e['id']] = [x['ref'] for x in e['members'] if x['role'] == 'outer']
    for r, w in outer.items():
        if len(w) == 1 and w[0] in ways: ways[r] = ways[w[0]]
    return nodes, ways

def survey():
    """name -> (row of places.json, outline in the model's own metres)"""
    nodes, ways = load(); out = {}
    for name, (way, ids, (i, j)) in sites.items():
        ring = [nodes[n] for n in ways[way][:-1]]; a, b = ring[i], ring[j]
        angle = atan2(b[1] - a[1], b[0] - a[0]); c, s = cos(angle), sin(angle)
        own = [(x*c + y*s, y*c - x*s) for x, y in ring]
        u, v = [(min(q) + max(q))/2 for q in zip(*own)]; x, y = u*c - v*s, u*s + v*c
        own = [(p - u, q - v) for p, q in own]
        if sum(p[0]*q[1] - p[1]*q[0] for p, q in zip(own, own[1:] + own[:1])) < 0: own.reverse()
        out[name] = (dict(name=name, lat=round(40.37 + y/KY, 8), lon=round(49.8425 + x/KX, 8), turn=round((180 - degrees(angle)) % 360, 3),
                          replaces=ids, clear_m=0), own)
    return out

if __name__ == '__main__':
    import sys
    if '--corners' in sys.argv:                      # help while building: the outline, and the ground under it against z = 0
        import struct
        from array import array
        f = array('f'); f.frombytes((root.parents[1]/'target/city-try/ground.bin').read_bytes()); x0, y0, step, n = f[0], f[1], f[2], int(f[3])
        def ground(x, y): i, j = (x - x0)/step, (y - y0)/step; a, b = int(i), int(j); u, v = i - a, j - b; g = lambda i, j: f[4 + j*n + i]; return (g(a, b)*(1 - u) + g(a + 1, b)*u)*(1 - v) + (g(a, b + 1)*(1 - u) + g(a + 1, b + 1)*u)*v
        for name, (r, own) in survey().items():
            if len(sys.argv) > 2 and name not in sys.argv: continue
            t = (180 - r['turn'])*0.017453292519943295; X, Y = (r['lon'] - 49.8425)*KX, (r['lat'] - 40.37)*KY
            at = lambda u, v: max(-29., ground(X + u*cos(t) - v*sin(t), Y + u*sin(t) + v*cos(t)))
            if '--where' in sys.argv: print(name, round(X), round(Y))
            w = min(24, 2*max(u for u, v in own)); z = max(at(w*i/10, min(v for u, v in own) - .5) for i in range(-4, 5))
            print(name, 'turn', r['turn'], 'zero at', round(z, 1)); print('  ', ' '.join(f'({u:.1f},{v:.1f} g{at(u, v) - z:+.1f})' for u, v in own))
        sys.exit()
    rows = [r for r, _ in survey().values() if (root/(r['name'] + '.glb')).exists()]
    (root/'places.json').write_text(json.dumps(rows, indent=1) + '\n'); print(len(rows), 'places')
