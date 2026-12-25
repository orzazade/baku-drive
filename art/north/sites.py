"""Where the models of the north stand. Run it (plain python3) to write places.json.
Frame: metres, x east = (lon - 49.8425) * KX, y north = (lat - 40.37) * KY. `angle` is the model's own +X, counterclockwise from east;
its front looks along its own -Y. Zero is the middle of the box round its foot, in the model's own directions."""
from math import cos, sin, radians, degrees, atan2
from pathlib import Path
import gzip, json

root = Path(__file__).resolve().parent
source = root.parents[1]/'mapdata/source'
KX, KY = 84931.25, 111041.76

# name: OSM ways it takes the place of, and the two corners of the first one its front runs between, from left to right seen from outside
sites = {
    'BahramovStadium': ([95164014], (0, 1)),
    'GanjlikMall': ([674677959], (2, 0)),
    'ConventionCentre': ([399442046], (4, 10)),
    'HeydarSportsComplex': ([75093736], None),
    'HyattRegency': ([148789253, 148789252], (4, 5)),
}
ROUND = 41.6                    # own +X of the round arena: its doors look at the avenue in the south-east
# The four entrances of the metro (OSM nodes 5165707434, 5165707433, 5165707432, 5165707431): middle, and where the opening looks (bearing).
METRO = {'DernegulMetro1': (1741.2, 6178.2, 242.), 'DernegulMetro2': (1706.5, 6088.3, 30.),
         'DernegulMetro3': (1542.2, 6103.7, 330.), 'DernegulMetro4': (1548.6, 6184.3, 210.)}
METRO_SIZE = (6.6, 20.4)

def load():
    nodes, ways = {}, {}
    for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz'):
        for e in json.load(gzip.open(source/f))['elements']:
            if e['type'] == 'node': nodes[e['id']] = ((e['lon'] - 49.8425)*KX, (e['lat'] - 40.37)*KY)
            if e['type'] == 'way': ways[e['id']] = e['nodes']
    return nodes, ways

def degrees_of(x, y):
    return round(40.37 + y/KY, 8), round(49.8425 + x/KX, 8)

def survey():
    """name -> (row of places.json, outline in the model's own metres)"""
    nodes, ways = load(); out = {}
    for name, (ids, front) in sites.items():
        ring = [nodes[i] for i in ways[ids[0]][:-1]]
        if front:
            a, b = ring[front[0]], ring[front[1]]; angle = atan2(b[1] - a[1], b[0] - a[0])
        else: angle = radians(ROUND)
        c, s = cos(angle), sin(angle)
        own = [(x*c + y*s, y*c - x*s) for x, y in ring]
        u, v = [(min(q) + max(q))/2 for q in zip(*own)]
        lat, lon = degrees_of(u*c - v*s, u*s + v*c)
        out[name] = (dict(name=name, lat=lat, lon=lon, turn=round((180 - degrees(angle)) % 360, 3), replaces=ids, clear_m=0),
                     [(x - u, y - v) for x, y in own])
    # The map knows the stadium as a sports ground, not as a house, so its outline comes along.
    ring = [nodes[i] for i in ways[sites['BahramovStadium'][0][0]][:-1]]
    out['BahramovStadium'][0].update(replaces=[9000000305], outline=[list(degrees_of(x, y)) for x, y in ring])
    for n, (name, (x, y, turn)) in enumerate(METRO.items()):
        lat, lon = degrees_of(x, y); a = radians(180 - turn); w, d = METRO_SIZE
        ring = [(i*w/2, j*d/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out[name] = (dict(name=name, model='DernegulMetro', lat=lat, lon=lon, turn=turn, replaces=[9000000301 + n], clear_m=0,
                          outline=[list(degrees_of(x + p*cos(a) - q*sin(a), y + p*sin(a) + q*cos(a))) for p, q in ring]), ring)
    return out

if __name__ == '__main__':
    rows = [r for r, _ in survey().values() if (root/(r.get('model', r['name']) + '.glb')).exists()]
    (root/'places.json').write_text(json.dumps(rows, indent=1) + '\n'); print(len(rows), 'places')
