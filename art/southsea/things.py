"""Writes things.json: paved ground round the places, and the lamps of the square. Plain python3. Says how many lamps it dropped because they
would stand in a house, on a road or in the water. The places are guesses, only the kind of lamp and the paving are seen on photos."""
from math import hypot, dist
from pathlib import Path
import json
import sites

KX, KY = sites.KX, sites.KY; nodes, ways = sites.load(); root = Path(__file__).resolve().parent; survey = sites.survey()
W = lambda i: [nodes[n] for n in ways[i]]
def hull(p):
    p = sorted(set(p)); out = []
    for q in (p, p[::-1]):
        h = []
        for a in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0])*(a[1] - h[-2][1]) - (h[-1][1] - h[-2][1])*(a[0] - h[-2][0]) <= 0: h.pop()
            h.append(a)
        out += h[:-1]
    return out
def wider(p, d):
    """The hull of the points, d further out, corners cut round."""
    from math import cos, sin, tau
    return hull([(x + d*cos(tau*i/16), y + d*sin(tau*i/16)) for x, y in p for i in range(16)])
def inside(q, r):
    x, y = q; c = False
    for (a, b), (d, e) in zip(r, r[1:] + r[:1]):
        if (b > y) != (e > y) and x < (d - a)*(y - b)/(e - b) + a: c = not c
    return c
def off(q, a, b):
    L = (b[0] - a[0])**2 + (b[1] - a[1])**2; t = max(0, min(1, ((q[0] - a[0])*(b[0] - a[0]) + (q[1] - a[1])*(b[1] - a[1]))/L)) if L else 0
    return hypot(q[0] - a[0] - t*(b[0] - a[0]), q[1] - a[1] - t*(b[1] - a[1]))
def walk(ring, step):
    """Points at even steps along a closed line, with the way it goes there."""
    line = ring + ring[:1]; total = sum(dist(a, b) for a, b in zip(line, line[1:])); n = round(total/step); at, out, k = 0., [], 0
    for a, b in zip(line, line[1:]):
        L = dist(a, b)
        while k < n and k*total/n <= at + L: t = (k*total/n - at)/L; out.append(((a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t), ((b[0] - a[0])/L, (b[1] - a[1])/L))); k += 1
        at += L
    return out

ids = {n: [q for i in r['replaces'][:3] for q in W(i)] for n, (r, _) in survey.items()}
halls = [q for n in ('HarbourHallWest', 'HarbourHallEast', 'HarbourHouse') for q in ids[n]]
grounds = [('FlagPole', ids['FlagPole'], 13, 'photo'), ('CrystalHall', ids['CrystalHall'], 46, 'photo'), ('AquaticsCentre', ids['AquaticsCentre'], 24, 'photo'), ('StoneMuseum', ids['StoneMuseum'], 15, 'photo'),
           ('HarbourHalls', halls, 8, 'photo'), ('TvTower', ids['TvTower'], 6, 'guess')]
back = lambda q: [round(40.37 + q[1]/KY, 7), round(49.8425 + q[0]/KX, 7)]
areas = [dict(kind='plaza', name=n, seen=s, outline=[back(q) for q in wider(p, d)]) for n, p, d, s in grounds]

from math import atan2, degrees
houses = [b for b in json.loads((root.parents[1]/'target/city-try/houses.json').read_text())]
rings = [r for b in houses for r in b['rings'] or []]; solid = [W(i) for r, _ in survey.values() for i in r['replaces']]
roads = [(p, q, s['width']/2) for s in sites.roads() for p, q in zip(s['line'], s['line'][1:])]
spots = [s for name, d, step in (('FlagPole', 10, 34), ('CrystalHall', 34, 32), ('AquaticsCentre', 18, 36)) for s in walk(wider(ids[name], d), step)]
lamps, dropped = [], 0
for q, (u, v) in spots:
    if any(inside(q, r) or min(off(q, a, b) for a, b in zip(r, r[1:] + r[:1])) < 2 for r in solid + [r for r in rings if dist(r[0], q) < 200]) or any(off(q, a, b) < w + 1 for a, b, w in roads): dropped += 1; continue
    lat, lon = back(q); lamps.append(dict(lat=lat, lon=lon, turn=round((degrees(atan2(u, v)) + 90) % 360, 1), height_m=11, kind='SquareLamp', seen='kind from photos, place guessed'))
(root/'things.json').write_text(json.dumps(dict(note='Paved ground round the places of art/southsea, and the lamps of the flag square. Lawns and roads of the map stay as they are.', areas=areas, lamps=lamps, trees=[], walls=[]), indent=1) + '\n')
print(len(areas), 'grounds', len(lamps), 'lamps', dropped, 'dropped')
