"""Where every house of West Town stands. Run it (plain python3) to write places.json and to see the errors.

Frame: metres, x east, y north, as the city builder has them. The estate has its own grid: `u` to the south-west, `v` to the
north-west, turned by GRID from east, counted from ORIGIN. All roofs are read from the satellite picture of 12 October 2025 in
that grid. The picture looks from the side, so a roof stands LEAN metres per metre of height away from its foot."""
from math import cos, sin, radians, hypot
from pathlib import Path
import json

root = Path(__file__).resolve().parent
KX, KY = 84931.25, 111041.76
ORIGIN, GRID = (1320.0, 5960.0), 210.4
LEAN = (.384, .073)
FLOOR = 3.15
YARD, TOWER, SCHOOL = 46.7, 53.4, 14.2      # heights of the roof edge

SW, NW, NE, SE = 0, -90, 180, 90            # which way a front looks, seen from the grid

# name: model, OSM way (None: a number of our own), roof centre u, v, roof height, own turn against the grid, front, size of the walls
houses = {
    'WestTownSlab1': ('WestTownSlab', 1124456230, -57.0, -85.1, YARD, -1.9, SW, (56.6, 20.6)),
    'WestTownSlab2': ('WestTownSlab', 1124456229,   0.0, -85.2, YARD, -1.9, NE, (56.6, 20.6)),
    'WestTownSlab3': ('WestTownSlab', 1124456231,  55.4, -85.4, YARD, -1.9, SW, (56.6, 20.6)),
    'WestTownSlab4': ('WestTownSlab', 1124456232, 111.7, -85.4, YARD, -1.9, NE, (56.6, 20.6)),
    'WestTownPair1A': ('WestTownBlockA', 1234233177, -31.0,   4.2, YARD, 0, NW, (29.3, 20.6)),
    'WestTownPair1B': ('WestTownBlockB', None,        -1.6,   9.9, YARD, 0, NW, (29.3, 20.6)),
    'WestTownPair2A': ('WestTownBlockA', 1202364696,  37.3, -23.2, YARD, 0, NW, (29.3, 20.6)),
    'WestTownPair2B': ('WestTownBlockB', None,        66.6, -12.8, YARD, 0, NW, (29.3, 20.6)),
    'WestTownPair3A': ('WestTownBlockA', 1234233178, 122.2, -15.1, YARD, 0, NE, (29.3, 20.6)),
    'WestTownPair3B': ('WestTownBlockB', None,       127.9,  14.2, YARD, 0, NE, (29.3, 20.6)),
    'WestTownSingle1': ('WestTownSingle', 1202364697, -81.2, -13.8, YARD, 0, SE, (34.4, 20.6)),
    'WestTownSingle2': ('WestTownSingle', 1234233176,  30.1,  35.4, YARD, .6, SW, (34.4, 20.6)),
    'WestTownTower1': ('WestTownTower', 1202364472, -193.1,  -9.4, TOWER, -30.6, NW, (34.4, 20.6)),
    'WestTownTower2': ('WestTownTower', 1310833989, -137.1,  11.6, TOWER, 0, NE, (34.4, 20.6)),
    'WestTownTower3': ('WestTownTower', 1310833988,  -80.0,  44.4, TOWER, .9, NE, (34.4, 20.6)),
    'WestTownTower4': ('WestTownTower', 1202364471,  -22.6,  76.9, TOWER, 2.4, NE, (34.4, 20.6)),
    'WestTownTower5': ('WestTownTower', 1202364470,   33.9, 108.9, TOWER, 2.0, NE, (34.4, 20.6)),
}
# Not houses to live in. The school is one model of two wings, its centre is the middle of both.
others = {
    'LandauSchool': ('LandauSchool', [1310833991, 1310833990], 79.7, 68.5, SCHOOL, 0, SE, (75.1, 46.5)),
    'WestTownKindergarten': ('WestTownKindergarten', None, 172.0, 7.5, 7.6, 0, NW, (40.0, 15.0)),
    'WestTownGate': ('WestTownGate', None, 153.0, 21.0, 4.6, 0, NW, (14.0, 10.0)),
    'WestTownSportsHall': ('WestTownSportsHall', None, 139.0, 60.5, 8.0, 0, NW, (39.0, 20.0)),
}

def world(u, v):
    a = radians(GRID)
    return ORIGIN[0] + u*cos(a) + v*sin(a), ORIGIN[1] + u*sin(a) - v*cos(a)

def grid(x, y):
    a = radians(GRID); x -= ORIGIN[0]; y -= ORIGIN[1]
    return x*cos(a) + y*sin(a), x*sin(a) - y*cos(a)

def degrees_of(x, y):
    return [round(40.37 + y/KY, 8), round(49.8425 + x/KX, 8)]

def place(row):
    """Foot in metres and the angle of the model's own +X."""
    _, _, u, v, h, own, front, _ = row
    # The lean of a low roof ends at its foot, too.
    return world(u - LEAN[0]*h, v - LEAN[1]*h), GRID + own + front + 90

def corners(row, grow=0.):
    (x, y), a = place(row)
    c, s = cos(radians(a)), sin(radians(a)); w, d = (q/2 + grow for q in row[7])
    return [(x + c*i*w - s*j*d, y + s*i*w + c*j*d) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

def manifest():
    out, own = [], 9000000201
    for name, row in {**houses, **others}.items():
        (x, y), a = place(row); lat, lon = degrees_of(x, y)
        ids = row[1]
        item = dict(name=name, model=row[0], lat=lat, lon=lon, turn=round((180 - a) % 360, 3), replaces=ids if isinstance(ids, list) else [ids], clear_m=0)
        if ids is None:
            item['replaces'] = [own]; own += 1
            item['outline'] = [degrees_of(*q) for q in corners(row)]
        out.append(item)
    return out

if __name__ == '__main__':
    items = manifest()
    (root/'places.json').write_text(json.dumps(items, indent=1) + '\n')
    print(len(items), 'places')
    osm = root.parents[1]/'target/westtown/osm.json'
    if osm.exists():
        ways = {e['id']: e for e in json.loads(osm.read_text())['elements'] if e['type'] == 'way'}
        def middle(q): return [(min(c) + max(c))/2 for c in zip(*q)]
        total = []
        done = set()
        for name, row in houses.items():
            if name.endswith('B'): continue
            rows = [row] + ([houses[name[:-1] + 'B']] if name.endswith('A') else [])
            ring = [grid((p['lon'] - 49.8425)*KX, (p['lat'] - 40.37)*KY) for p in ways[row[1]]['geometry']]
            a, b = middle([grid(*q) for r in rows for q in corners(r)]), middle(ring)
            total.append(hypot(a[0] - b[0], a[1] - b[1]))
            print(f'{name:16} OSM - ours: {b[0]-a[0]:+.1f} {b[1]-a[1]:+.1f}')
        print('rms %.2f m, max %.2f m' % ((sum(t*t for t in total)/len(total))**.5, max(total)))
