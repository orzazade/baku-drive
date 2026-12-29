"""What a station says about riding: `tracks` (open ends, where a train stops, which doors open), `waiting` (where people stand), `benches` (where they sit) and `entrances` (the mouths in the street, on the map). Plain python3; laying.py and nizami_station.py add it to station.json, riding_check.py proves it."""
import json, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
NOSE, PITCH, CARS, RAIL = 10.553, 20.04, 5, -1.10
R = lambda v: round(float(v), 3) + 0.
# seats on a bench: x of each, how far before the wall (-y) and how high one sits; one looks to -y; 'folded': the seat hangs up against its back, at is where one would sit
SIT = {'Bench': ((-.66, 0, .66), -.21, .45), 'GenclikSeat': ((-.25, .25), -.22, .43), 'NerimanovSeat': ((0,), -.2, .42), 'SahilSeat': ((-.53, 0, .53), -.33, .45, 'folded'), 'IcherBench': ((-.5, 0, .5), -.31, .445)}


def tables(*homes): return {t['name']: t for h in homes for t in json.load(open(os.path.join(h, 'pieces.json')))}


def turned(p, e): a = math.radians(e.get('turn', 0)); c, s = math.cos(a), math.sin(a); return (e['x'] + c*p[0] - s*p[1], e['y'] + s*p[0] + c*p[1], e['z'] + p[2])


def tracks(rows, kinds):
    """rows: dicts with y (middle of the track), edge (y of the platform's edge), from, to (its ends), ends (x0, x1), travel (1 or -1: the way trains run, on the right hand); kinds: of the tunnel at both ends."""
    out = []; half = (CARS - 1)*PITCH/2 + NOSE
    for q in rows:
        m = q.get('middle', (q['from'] + q['to'])/2); d = 1 if q['edge'] > q['y'] else -1; name = q.get('name', f"track at y = {'+' if q['y'] > 0 else '-'}{abs(q['y']):.2f}")
        out.append(dict(name=name, y=R(q['y']), z=RAIL, ends=[dict(x=R(x), y=R(q['y']), z=RAIL, direction=[w, 0, 0], kind=k) for x, w, k in zip(q['ends'], (-1, 1), kinds)], platform={'edge': R(q['edge']), 'from': R(q['from']), 'to': R(q['to'])},
                        stops=[dict(travel=t, usual=t == q['travel'], head=[R(m + t*half), R(q['y']), RAIL], middle_of_head_car=R(m + t*(CARS - 1)*PITCH/2), doors='left' if d*t > 0 else 'right') for t in (q['travel'], -q['travel'])]))
    return out


def boxes(pieces, T):
    out = []
    for e in pieces:
        for h in T.get(e['name'], {}).get('hit', ()):
            m, s = h['middle'], h['size']; c = [turned((m[0] + i*s[0]/2, m[1] + j*s[1]/2, m[2] + k*s[2]/2), e) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; lo, hi = [min(q[k] for q in c) for k in range(3)], [max(q[k] for q in c) for k in range(3)]
            if hi[2] > .12 and lo[2] < 1.9: out.append((lo, hi))
    return out


def waiting(rows, B, keep, n=32, seed=7, z=0., deep=2.1):
    """n spots along the edges, most of them near where the doors will open, turned to the track; a few look along the platform. keep: doors (x, y) that stay free."""
    r = random.Random(seed); out = []; tries = 0
    while len(out) < n and tries < 20000:
        tries += 1; q = rows[len(out) % len(rows)]; d = 1 if q['edge'] > q['y'] else -1; m = q.get('middle', (q['from'] + q['to'])/2); door = m + (r.randrange(5) - 2)*PITCH + r.choice((-6.975, -2.325, 2.325, 6.975)); x = door + r.gauss(0, 1.3); y = q['edge'] + d*(.85 + (deep - .85)*r.random()**1.4)
        if not q['from'] + 1.5 < x < q['to'] - 1.5: continue
        if any(lo[0] - .36 < x < hi[0] + .36 and lo[1] - .36 < y < hi[1] + .36 for lo, hi in B): continue
        if any(math.hypot(x - w['at'][0], y - w['at'][1]) < 1.05 for w in out) or any(math.hypot(x - a, y - b) < 1.6 for a, b in keep): continue
        if any((y - k['edge'])*(1 if k['edge'] > k['y'] else -1) < .8 for k in rows if abs(k['edge'] - y) < 3 and k is not q): continue
        look = -90*d if r.random() < .72 else r.choice((0, 180)); out.append(dict(at=[R(x), R(y), R(z)], turn=round((look + r.gauss(0, 14)) % 360)))
    assert len(out) >= 20, f'only {len(out)} spots found'; return sorted(out, key=lambda w: (w['at'][1] > 0, w['at'][0]))


def benches(pieces, T):
    out = []
    for e in pieces:
        q = T.get(e['name'], {}).get('sit') or SIT.get(e['name'])
        for w, S in T.get(e['name'], {}).get('sits', []): out += [dict(at=[R(v) for v in turned(turned((x, S[1], S[2]), dict(x=0, y=0, z=0, turn=w)), e)], turn=round((e.get('turn', 0) + w - 90) % 360), bench=e['name']) for x in S[0]]          # a bench with several sides: (turn of the side, seats)
        if q and abs(e['z']) < .3: out += [dict(at=[R(v) for v in turned((x, q[1], q[2]), e)], turn=round((e.get('turn', 0) - 90) % 360), bench=e['name'], **({'folded': True} if len(q) > 3 else {})) for x in q[0]]
    return out


def entrances(name, place, doors):
    """The entrances of OpenStreetMap in the axes of the station, each with the street door that lies nearest."""
    S = next(s for s in json.load(open(os.path.join(HERE, '..', 'metro-list', 'stations.json')))['stations'] if s['name'] == name); a = math.radians(place['turn']); kx, ky = 111320*math.cos(math.radians(40.40)), 111050.; street = [d for d in doors if d['name'].startswith('street')]; out = []
    for e in S['entrances']:
        n, w = (e['lat'] - place['lat'])*ky, (e['lon'] - place['lon'])*kx; x, y = w*math.sin(a) + n*math.cos(a), -w*math.cos(a) + n*math.sin(a); d = min(street, key=lambda d: math.hypot(d['x'] - x, d['y'] - y)); out.append(dict(node=e['osm_node'], number=e.get('number'), lat=e['lat'], lon=e['lon'], x=R(x), y=R(y), door=d['name'], away=round(math.hypot(d['x'] - x, d['y'] - y), 1)))
    return out


def fields(name, pieces, doors, rows, kinds, homes, place, **k):
    T = tables(*homes); return dict(tracks_note='x, y, z in the axes of the station, z on the top of the rail. ends: where the laid tunnel and rails stop, direction: outwards; the stopper (TunnelEnd, TunnelRibEnd, TunnelBoxEnd) that stands there goes when a tunnel is joined. stops: head = the nose of a train of five cars, travel: along +x or -x, usual: trains run on the right hand; doors: side that opens, seen the way it runs',
        tracks=tracks(rows, kinds), waiting_note='turn: the way a person looks, 0 is +x, against the clock', waiting=waiting(rows, boxes(pieces, T), [(d['x'], d['y']) for d in doors if abs(d['z']) < .5], **k), benches=benches(pieces, T), entrances=entrances(name, place, doors))
