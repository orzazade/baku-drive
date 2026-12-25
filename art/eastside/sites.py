"""Where the places of the east stand. Run it (plain python3) to write places.json.
Frame: metres, x east = (lon - 49.8425) * KX, y north = (lat - 40.37) * KY. A model's front looks along its own -Y; zero is the middle of the
box round its outline, in the model's own directions, and z = 0 is the ground the city gives a landmark (the highest point near its front door)."""
from math import cos, sin, degrees, radians, atan2
from pathlib import Path
import gzip, json, struct, zlib

root = Path(__file__).resolve().parent
repo = root.parents[1]
source = repo/'mapdata/source'
KX, KY = 84931.25, 111041.76

# name: (the outline: a way, or points in metres of the frame for a thing the map has no house for), the ways it takes the place of,
# its front: two corners from left to right seen from the street, or the degrees from north it looks to)
sites = {
    'OlympicStadium': (357033239, [9000000801], 164.),         # the map has the stadium, but not as a house; the pitch runs along the model's own y
    'GymnasticsArena': (337131956, [337131956], 340.5),
    'TaxTower': (669647799, [669647799], (0, 1)),
    'KorogluMetro': (356885127, [356885127], (1, 6)),
    'PropertyTower': (669647897, [669647897, 1063366801], (1, 2)),
    'RaffleTower': (669909287, [669909287, 1066553783], (0, 1)),       # with its shops
    'HunerTowers': (1213280721, [1213280721, 1240739217, 1240739218], (4, 1)),    # the shops and the two houses on them
    'AzersuTower': (357399630, [357399630], (1, 2)),
}
# The village beside the stadium has three kinds of houses; houses of one kind share a model.
for model, front, ways_ in (('VillageCorner', (10, 11), (356876931, 356876926, 356876929, 356876934)), ('VillageCourt', (7, 0), (356876949, 356876951, 356876954, 356876956, 356876959)),
                            ('VillageTower', (1, 0), (356876940, 356876942, 356876944, 356876947))):
    sites.update({f'{model}{i + 1}': (way, [way], front, model) for i, way in enumerate(ways_)})

def load():
    nodes, ways = {}, {}
    files = [source/f for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz', 'osm-more-southwest-2026-12-24.json.gz', 'osm-more-east-2026-12-24.json.gz')]
    files += [repo/'target/eastmap/osm-more-east-2026-12-24.json.gz']       # until the map maker has put it into mapdata
    for f in files:
        if not f.exists(): continue
        for e in json.load(gzip.open(f))['elements']:
            if e['type'] == 'node': nodes.setdefault(e['id'], ((e['lon'] - 49.8425)*KX, (e['lat'] - 40.37)*KY))
            if e['type'] == 'way': ways.setdefault(e['id'], e['nodes'])    # the older copy of a way wins
    return nodes, ways

def survey():
    """name -> (row of places.json, outline in the model's own metres)"""
    nodes, ways = load(); out = {}
    for name, (way, ids, front, *model) in sites.items():
        ring = [nodes[n] for n in ways[way][:-1]] if isinstance(way, int) else list(way)
        if isinstance(front, tuple): a, b = ring[front[0]], ring[front[1]]; angle = atan2(b[1] - a[1], b[0] - a[0])
        else: angle = radians(180 - front)
        c, s = cos(angle), sin(angle)
        own = [(x*c + y*s, y*c - x*s) for x, y in ring]
        u, v = [(min(q) + max(q))/2 for q in zip(*own)]; x, y = u*c - v*s, u*s + v*c
        own = [(p - u, q - v) for p, q in own]
        if sum(p[0]*q[1] - p[1]*q[0] for p, q in zip(own, own[1:] + own[:1])) < 0: own.reverse()
        row = dict(name=name, lat=round(40.37 + y/KY, 8), lon=round(49.8425 + x/KX, 8), turn=round((180 - degrees(angle)) % 360, 3), replaces=ids, clear_m=0)
        if model: row['model'] = model[0]
        if ids[0] > 9000000000: row['outline'] = [[round(40.37 + q/KY, 8), round(49.8425 + p/KX, 8)] for p, q in ring]
        out[name] = (row, own)
    return out

def file(row): return row.get('model', row['name']) + '.glb'
def outline(model): return next(own for row, own in survey().values() if file(row) == model + '.glb')
def beside(name, way):
    """Another way of the map in the own metres of a place."""
    nodes, ways = load(); r = survey()[name][0]; X, Y, t = (r['lon'] - 49.8425)*KX, (r['lat'] - 40.37)*KY, radians(180 - r['turn'])
    return [((x - X)*cos(t) + (y - Y)*sin(t), (y - Y)*cos(t) - (x - X)*sin(t)) for x, y in (nodes[n] for n in ways[way][:-1])]

def radar():
    """The height of the ground from the space radar, without roofs, as the map maker reads it (before its smoothing under the roads)."""
    d = (source/'srtm-30m-n40e049.tif').read_bytes(); at, = struct.unpack_from('<I', d, 4); n, = struct.unpack_from('<H', d, at); tag = {}
    for i in range(n):
        t, kind, count = struct.unpack_from('<HHI', d, at + 2 + 12*i); size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 12: 8}[kind]*count
        where = at + 10 + 12*i if size <= 4 else struct.unpack_from('<I', d, at + 10 + 12*i)[0]
        if kind in (3, 4): tag[t] = struct.unpack_from('<%d%s' % (count, 'H' if kind == 3 else 'I'), d, where)
    side = tag[256][0]; w, h = (tag[322][0], tag[323][0]) if 322 in tag else (side, tag[278][0]); starts, sizes = tag.get(324) or tag[273], tag.get(325) or tag[279]; seen = {}
    def tile(k):
        if k not in seen:
            v = list(struct.unpack('<%dh' % (len(b := zlib.decompress(d[starts[k]:starts[k] + sizes[k]]))//2), b))
            if tag.get(317, (1,))[0] == 2:
                for r in range(0, len(v), w):
                    for i in range(r + 1, r + w): v[i] = (v[i] + v[i - 1] + 32768) % 65536 - 32768
            seen[k] = v
        return seen[k]
    across = -(-side//w); cell = lambda r, c: tile(r//h*across + c//w)[r % h*w + c % w]
    from functools import lru_cache
    low = lru_cache(None)(lambda r, c: min(cell(i, j) for i in (r - 1, r, r + 1) for j in (c - 1, c, c + 1)))
    bare = lru_cache(None)(lambda r, c: max(low(i, j) for i in (r - 1, r, r + 1) for j in (c - 1, c, c + 1)))
    def height(x, y):
        r, c = (41 - 40.37 - y/KY)*3600, (49.8425 + x/KX - 49)*3600; i, j = int(r), int(c); u, v = r - i, c - j
        return (bare(i, j)*(1 - v) + bare(i, j + 1)*v)*(1 - u) + (bare(i + 1, j)*(1 - v) + bare(i + 1, j + 1)*v)*u
    return height

if __name__ == '__main__':
    import sys
    if '--corners' in sys.argv:                      # help while building: the outline, and the ground under it against z = 0
        ground = radar()
        for name, (r, own) in survey().items():
            if len(sys.argv) > 2 and name not in sys.argv: continue
            t = radians(180 - r['turn']); X, Y = (r['lon'] - 49.8425)*KX, (r['lat'] - 40.37)*KY
            at = lambda u, v: ground(X + u*cos(t) - v*sin(t), Y + u*sin(t) + v*cos(t))
            w = min(24, 2*max(u for u, v in own)); z = max(at(w*i/10, min(v for u, v in own) - .5) for i in range(-4, 5))
            print(name, round(X), round(Y), 'turn', r['turn'], 'zero at', round(z, 1)); print('  ', ' '.join(f'({u:.1f},{v:.1f} g{at(u, v) - z:+.1f})' for u, v in own))
        sys.exit()
    rows = [r for r, _ in survey().values() if (root/file(r)).exists()]
    (root/'places.json').write_text(json.dumps(rows, indent=1) + '\n'); print(len(rows), 'places')
