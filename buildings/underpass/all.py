"""Lays every underpass and the ways in of every station and says what could not be laid. No Blender.
python3 underpass/all.py [net=<id or part of the name>] [write=<file.json>]     ends with 1 if a piece is missing somewhere. Half a minute on four processors."""
import json, os, sys
from math import sin, cos, hypot, radians
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import lay


def nets():
    f = lambda n: json.load(open(os.path.join(HERE, '..', 'metro-list', n + '.json')))
    stations = f('stations')['stations']
    for s in stations:
        for p in s['ways_in']['points']:
            if (s['name'], p['id']) in MOVED: e, n = MOVED[s['name'], p['id']]; p['lon'] += e/(111320*cos(radians(p['lat']))); p['lat'] += n/110574
    rows = f('underpasses')['underpasses']
    for u in rows:
        gone = GONE.get(u['id'], ())
        if gone: u['points'] = [p for p in u['points'] if p['id'] not in gone]; u['links'] = [l for l in u['links'] if l['from'] not in gone and l['to'] not in gone]
    return [('underpass', u['id'], u) for u in rows] + [('station', s['name'], s['ways_in']) for s in stations]


# Mouths that something of our own models stands in, metres to the east and north. Koroğlu: the post of the canopy before the doors of the glass hall.
# Ends of underpasses that come up inside one of our own buildings: the far end of this one lies in the Bus Terminal.
GONE = {'u1514065889': ('n13831808106', 'n13831808110', 'n13831802995', 'n13831802994', 'n11813198969', 'n13831808109', 'n13831808108', 'n13831808108-foot')}
# Memar Əcəmi-2: the doors of its eastern hall (a guessed place) stood in the passage of Memar Əcəmi, 40 m on.
MOVED = {('Koroğlu', 'n5160776207'): (4.13, -11.8), ('Memar Əcəmi-2', 'hall-B'): (-44., 10.), ('Memar Əcəmi-2', 'cross-B2'): (-7., 3.), ('Memar Əcəmi-2', 'n5024318147-corner'): (-7., 3.)}


SAND, GREY = ('Nəriman Nərimanov', 'Gənclik', 'İnşaatçılar', '20 Yanvar', 'Xalqlar Dostluğu'), ('Neftçilər', 'Əhmədli', 'Həzi Aslanov', 'Qara Qarayev', 'Ulduz', 'Nəsimi', 'Koroğlu', 'Dərnəgül', 'Avtovağzal', 'Memar Əcəmi-2')


def style(kind, name):
    """Which look a net has. Stations: from their photos. Underpasses: no photo is tied to one of them, so by turns; most are pale, as the photos of passages under the avenues are."""
    if kind == 'station': return 'Sand' if name in SAND else 'Grey' if name in GREY else 'Pale'
    k = sum(ord(c)*(i + 1) for i, c in enumerate(name)) % 5; return 'Pale' if k < 3 else 'Grey' if k == 3 else 'Sand'


NAMES = {'Nəriman Nərimanov': 'NameNerimanov', 'Gənclik': 'NameGenclik', 'Ulduz': 'NameUlduz', 'Koroğlu': 'NameKoroglu', 'Qara Qarayev': 'NameQarayev', 'Neftçilər': 'NameNeftciler', 'Xalqlar Dostluğu': 'NameXalqlar', 'Əhmədli': 'NameEhmedli', 'Həzi Aslanov': 'NameAslanov', 'Cəfər Cabbarlı': 'NameCabbarli', 'Elmlər Akademiyası': 'NameElmler',
         'İnşaatçılar': 'NameInsaatcilar', '20 Yanvar': 'Name20Yanvar', 'Memar Əcəmi': 'NameEcemi', 'Memar Əcəmi-2': 'NameEcemi', 'Nəsimi': 'NameNesimi', 'Azadlıq prospekti': 'NameAzadliq', 'Dərnəgül': 'NameDernegul', 'Avtovağzal': 'NameAvtovagzal', '8 Noyabr': 'Name8Noyabr'}
OPEN = 11.1                     # the roofs and the iron rail are built for a cutting this long


def named(piece, st): return piece if piece == 'HubLamp' else st + piece


def over(kind, name):
    """What stands over the mouths, from photos: a green roof at Azadlıq prospekti, a pointed one at Avtovağzal, an iron rail at Nəsimi, nothing at the others. Underpasses: every fifth an iron rail, a guess."""
    if kind == 'station': return {'Azadlıq prospekti': 'RoofGreen', 'Avtovağzal': 'RoofPoint', 'Memar Əcəmi-2': 'RoofPoint', 'Nəsimi': 'RailIron'}.get(name)
    return 'RailIron' if sum(map(ord, name)) % 5 == 0 else None


def side(title, i):
    """On which side of the first step its sign stands: 1 on the left, as always, -1 where a house or a road is closer than 1.2 m there and further off on the right."""
    q = lay.terrain.STREET.get(title)
    if not q: return 1
    def room(s):
        v = s*(i[6]*2.35 + .95); a = radians(i[4]); x, y = i[1] - .25*cos(a) - v*sin(a), i[2] - .25*sin(a) + v*cos(a)
        return min([lay.terrain.to_line(x, y, *h[k], *h[(k + 1) % len(h)]) for h in q['houses'] for k in range(len(h))] + [lay.terrain.to_line(x, y, *r[:4]) - r[4]/2 for r in q['roads']] + [9.])
    return 1 if room(1) > 1.2 or room(-1) <= room(1) else -1


def dressed(plan, st, kind, title):
    """The laid pieces with the style in their names, and what stands in and round them. Again (name, x, y, z, turn, sx, sy)."""
    out = [(named(p, st), *v) for p, *v in plan]; put = lambda i, name, u, v, h=0., turn=0., sx=1., sy=1.: out.append((name, i[1] + cos(radians(i[4]))*u - sin(radians(i[4]))*v, i[2] + sin(radians(i[4]))*u + cos(radians(i[4]))*v, i[3] + h, i[4] + turn, sx, sy)); half = lambda i: lay.W/2*i[6]
    first = None; way = 0
    for n, i in enumerate(plan):
        if i[0] == 'DoorToHall': put(i, 'HallBehind', 0, 0, sx=.4 if any(j is not i and j[0] == i[0] and hypot(j[1] - i[1], j[2] - i[2]) < 9 for j in plan) else 1., sy=i[6])
        if i[0] == 'Mouth': first = i; put(i, 'SignMetro' if kind == 'station' else 'SignWay', -.25, side(title, i)*(half(i) + .95), turn=-90)          # its face to those who come along the pavement
        if i[0][:5] == 'Front':
            put(i, NAMES[title] if kind == 'station' else 'NamePassage', .25*i[5], 0, -.42 if i[0] == 'Front3' else .1, sy=min(1., i[6])); o = over(kind, title); x = hypot(i[1] - first[1], i[2] - first[2]) + .61*i[5]
            if o: put(first, o, 0, 0, sx=x/OPEN, sy=first[6])
        if i[0] in ('Passage', 'PassageB'):          # every wall thing has its back to the wall; the left wall is turned by 0, the right one by 180
            way += 1; w = half(i); k = way % 9; s = i[5]
            if k == 2: put(i, 'ShopWindow1', 2*s, w)
            if k == 5: put(i, 'ShopWindow2', 2*s, -w, turn=180)
            if k == 7: put(i, 'Stall', 2*s, w)
            if k == 4: put(i, 'SignBoard', 2*s, -w, turn=180)
            if k in (0, 3): put(i, 'SignExit', 3*s, 0, turn=90 if i[6] > 0 else 0)
            m = plan[n + 1] if n + 1 < len(plan) else None
    for n, i in enumerate(plan):         # a kiosk beside the doors
        if i[0] == 'DoorToHall':
            near = [j for j in plan if j[0] in ('Passage', 'PassageB') and abs(hypot(j[1] + cos(radians(j[4]))*4*j[5] - i[1], j[2] + sin(radians(j[4]))*4*j[5] - i[2])) < 6]
            if near: j = near[-1]; put(j, 'Kiosk', 2*j[5], -half(j), turn=180)
    return out


def one(q): kind, name, net = q; return lay.whole(net, name)


def laid(rows):
    """[(pieces, net)] for rows of nets(). Four at a time where the system can do that."""
    if sys.platform != 'linux' or len(rows) < 4: return [one(q) for q in rows]
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as p: return p.map(one, rows, chunksize=1)


def main():
    o = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); count = {}; bad = 0; every = {}; rows = [q for q in nets() if 'net' not in o or o['net'] in q[1]]
    for (kind, name, net), (out, n) in zip(rows, laid(rows)):
        c = count.setdefault(kind, dict(all=0, laid=0, above=0, clash=0, mouths=0, moved=[], pieces=0, out=0)); c['all'] += 1; c['out'] += len(n.out)
        for i, why in n.out.items(): print(f'{kind} {name}: mouth {i} left out, {why}')
        if not n.L: c['above'] += 1; print(f'{kind} {name}: nothing under the ground'); continue
        n.moved.update({k: d for k, (d, _) in n.shift.items() if d > .01}); c['turned'] = c.get('turned', 0) + sum(t for _, t in n.shift.values())
        g, x = lay.gaps(out), lay.clashes(out); no = [t for t in n.notes if 'NOT' in t]; ok = not (g or no); c['laid'] += ok and not x; c['clash'] += bool(x); bad += not ok; c['mouths'] += sum(i[0] == 'Mouth' for i in out); c['two in one'] = c.get('two in one', 0) + sum('one mouth' in t for t in n.notes); c['moved'] += list(n.moved.values()); c['pieces'] += len(out); every[name] = out
        if n.narrow < 1: print(f'{kind} {name}: laid {n.narrow} as wide')
        far = {k: round(v, 1) for k, v in n.moved.items() if v > 10}
        if not ok or x or far or 'net' in o: print(f"{kind} {name}: {len(out)} pieces" + (f', GAPS {g[:4]}' if g else '') + (f', {no}' if no else '') + (f', run into each other {len(x)}: {x[:3]}' if x else '') + (f', mouths or doors moved {far}' if far else ''))
        if 'net' in o: print('  ' + '\n  '.join(n.notes)); [print('   ', i[0], *(round(v, 2) for v in i[1:])) for i in out]
    for k, c in count.items(): m = sorted(c.pop('moved')); print(k, c, f'{len(m)} mouths or doors moved, middle {m[len(m)//2]:.1f} m, most {m[-1]:.1f} m' if m else '')
    if 'write' in o: json.dump(every, open(o['write'], 'w'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
