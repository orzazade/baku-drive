"""Where the places of the south shore stand. Run it (plain python3) to write places.json.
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
    'FlagPole': ([152301644, 249237684, 249237683], 333.),       # to the bay, where the great stairs come down; the other two are its glass lifts
    'CrystalHall': ([249204041], 271.),                          # the long side towards the flag
    'TvTower': ([1375091334, 1375055409, 1375055410, 1375055411, 1375055412, 1375055413, 1375055414, 1375055415, 1375055416], 115.),    # along the slope: the ground before this side is as high as the middle
    'AquaticsCentre': ([355136732], 97.),                        # the long glass side towards the sea road
    'StoneMuseum': ([1082401221], 329.),                         # the old power station; the gables to the flag
    'HarbourHallWest': ([358729465], 158., 'HarbourHall'),       # two twins, one model: the gables to the water
    'HarbourHallEast': ([358729463], 158., 'HarbourHall'),
    'HarbourHouse': ([358729466], 158.),                         # the low house between them
}

def load():
    """The older copy of a node or a way wins."""
    nodes, ways = {}, {}
    for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz', 'osm-more-southwest-2026-12-24.json.gz'):
        for e in json.load(gzip.open(source/f))['elements']:
            if e['type'] == 'node': nodes.setdefault(e['id'], ((e['lon'] - 49.8425)*KX, (e['lat'] - 40.37)*KY))
            if e['type'] == 'way': ways.setdefault(e['id'], e['nodes'])
    return nodes, ways

def roads():
    """Every way for cars, from the map itself: the finished city of today ends before these places. The widths are only a guess by kind."""
    nodes, ways = load(); out, seen = [], set()
    wide = dict(motorway=14, trunk=14, primary=12, secondary=10, tertiary=8, motorway_link=6, trunk_link=6, primary_link=6, secondary_link=6, tertiary_link=6, residential=6, unclassified=6, living_street=5, service=4)
    for f in ('osm-central-baku-2026-12-23.json.gz', 'osm-more-2026-12-24.json.gz', 'osm-more-southwest-2026-12-24.json.gz'):
        for e in json.load(gzip.open(source/f))['elements']:
            g = e.get('tags') or {}
            if e['type'] == 'way' and e['id'] not in seen and g.get('highway') in wide and g.get('tunnel') in (None, 'no'):
                seen.add(e['id']); out.append(dict(id=e['id'], kind=g['highway'], name=g.get('name', ''), width=wide[g['highway']], line=[nodes[n] for n in e['nodes'] if n in nodes]))
    return out

def survey(more=()):
    """name -> (row of places.json, outline in the model's own metres); with `more` ways, name -> their points in the same metres"""
    nodes, ways = load(); out = {}
    for name, (ids, front, *model) in sites.items():
        ring = [nodes[i] for i in ways[ids[0]][:-1]]
        if isinstance(front, tuple): a, b = ring[front[0]], ring[front[1]]; angle = atan2(b[1] - a[1], b[0] - a[0])
        else: angle = radians(180 - front)
        c, s = cos(angle), sin(angle)
        own = [(x*c + y*s, y*c - x*s) for x, y in ring]
        u, v = [(min(q) + max(q))/2 for q in zip(*own)]; x, y = u*c - v*s, u*s + v*c
        out[name] = (dict(name=name, lat=round(40.37 + y/KY, 8), lon=round(49.8425 + x/KX, 8), turn=round((180 - degrees(angle)) % 360, 3),
                          replaces=ids, clear_m=0, **({'model': model[0]} if model else {})), [(x - u, y - v) for x, y in own])
        if more: out[name] = [[(x*c + y*s - u, y*c - x*s - v) for x, y in (nodes[i] for i in ways[w])] for w in more]
    return out

if __name__ == '__main__':
    rows = [r for r, _ in survey().values() if (root/(r.get('model', r['name']) + '.glb')).exists()]
    (root/'places.json').write_text(json.dumps(rows, indent=1) + '\n'); print(len(rows), 'places')
