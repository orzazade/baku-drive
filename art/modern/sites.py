"""Where the modern places stand. Run it (plain python3) to write places.json.
Frame: metres, x east = (lon - 49.8425) * KX, y north = (lat - 40.37) * KY. `angle` is the model's own +X, counterclockwise from east;
its front looks along its own -Y. Zero is the middle of the box round its foot, in the model's own directions."""
from math import cos, sin, radians, degrees, atan2
from pathlib import Path
import gzip, json

root = Path(__file__).resolve().parent
source = root.parents[1]/'mapdata/source'
KX, KY = 84931.25, 111041.76

# name: the OSM ways it takes the place of (the first is its outline), and where the front looks: a bearing in degrees,
# or the two corners of the outline it runs between, from left to right seen from outside
sites = {
    'BakuCircus': ([95198493], 256.),
    'DenizMall': ([732972138, -3444, -3445, -3446, -3447, -3448], 300.),    # to the square with the main door; the five small houses are older than the mall
    'PortBakuTower1': ([152193991], (7, 6)),          # its nose, to the avenue
    'PortBakuTower2': ([997697649], (4, 3)),
    'PortBakuMall': ([286020273, 153131528], (0, 22)),    # the round front on the avenue, and the homes that climb behind it
    'AbsheronHotel': ([153128834], (8, 14)),
    'WhiteCityHotel': ([249004049, 373755972], (3, 0)),    # the broad side, to the north-east; with the entrance hall before it
    'FourSeasons': ([152190583], (4, 5)),              # the long side on the avenue
}

def load():
    nodes, ways = {}, {}
    for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz'):
        for e in json.load(gzip.open(source/f))['elements']:
            if e['type'] == 'node': nodes[e['id']] = ((e['lon'] - 49.8425)*KX, (e['lat'] - 40.37)*KY)
            if e['type'] == 'way': ways[e['id']] = e['nodes']
    return nodes, ways

def survey():
    """name -> (row of places.json, outline in the model's own metres)"""
    nodes, ways = load(); out = {}
    for name, (ids, front) in sites.items():
        ring = [nodes[i] for i in ways[ids[0]][:-1]]
        if isinstance(front, tuple): a, b = ring[front[0]], ring[front[1]]; angle = atan2(b[1] - a[1], b[0] - a[0])
        else: angle = radians(180 - front)
        c, s = cos(angle), sin(angle)
        own = [(x*c + y*s, y*c - x*s) for x, y in ring]
        u, v = [(min(q) + max(q))/2 for q in zip(*own)]; x, y = u*c - v*s, u*s + v*c
        out[name] = (dict(name=name, lat=round(40.37 + y/KY, 8), lon=round(49.8425 + x/KX, 8), turn=round((180 - degrees(angle)) % 360, 3),
                          replaces=ids, clear_m=0), [(x - u, y - v) for x, y in own])
    return out

if __name__ == '__main__':
    rows = [r for r, _ in survey().values() if (root/(r['name'] + '.glb')).exists()]
    (root/'places.json').write_text(json.dumps(rows, indent=1) + '\n'); print(len(rows), 'places')
