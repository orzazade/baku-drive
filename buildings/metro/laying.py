"""The list that says where every piece of a station stands: station.json. Plain python3, for the stations after Nizami."""
import json, math, os
from math import sqrt
import riding


class Station:
    EDGE, TRACK, WALL = 9.05, 10.50, 12.40          # edge of the platform, middle of the track, wall behind it, as in Nizami
    DEEP = dict(foot=5.0, middle=4.3301, head=4.4)
    TUBES = dict(round=('Tunnel', 'TunnelEnd'), ribs=('TunnelRibBend', 'TunnelRibEnd'), box=('TunnelBoxBend', 'TunnelBoxEnd'))          # kinds of track.json: ten metres, and what shuts it
    KIND, OUT = 'round', 20.          # the tunnel at the ends, how far it is laid

    def __init__(s, name, line, length, edge=9.05): s.name, s.line, s.length = name, line, length; s.L, s.doors, s.escalators, s.rows = [], [], [], []; k = edge - s.EDGE; s.EDGE, s.TRACK, s.WALL = edge, s.TRACK + k, s.WALL + k

    @staticmethod
    def R(v): return round(float(v), 4) + 0.

    def put(s, name, x, y=0., z=0., turn=0): s.L.append(dict(name=name, x=s.R(x), y=s.R(y), z=s.R(z), turn=turn % 360))

    def both(s, name, x, y, z, length): s.put(name, x, y, z); s.put(name, x + length, -y, z, 180)

    def tracks(s, wall='TrackWallStone', walllength=6., mouth='TunnelMouth'):
        """Edges, walls, rails and tunnels on both sides, from x = 0 to the length of the platform."""
        put, L, T = s.put, s.length, s.TRACK
        for i in range(round(L/6.)): s.both('PlatformEdge', i*6., s.EDGE, 0, 6.)
        for i in range(round(L/walllength)): s.both(wall, i*walllength, s.WALL, 0, walllength)
        s.rails(-1 - s.OUT, L + 1 + s.OUT, T); tube, stop = s.TUBES[s.KIND]
        for k in (1, -1):
            y = k*T
            put(mouth, L, y, 0, 0) if k > 0 else put(mouth, 0, y, 0, 180)
            put(mouth + 'Left', 0, y, 0, 180) if k > 0 else put(mouth + 'Left', L, y, 0, 0)
            for i in range(round(s.OUT/10)): (put(tube, L + 1 + 10*i, y), put(tube, -11 - 10*i, y)) if k > 0 else (put(tube, L + 11 + 10*i, y, 0, 180), put(tube, -1 - 10*i, y, 0, 180))
            put(stop, L + 1 + s.OUT, y); put(stop, -1 - s.OUT, y, 0, 180)
            s.rows.append({'y': y, 'edge': k*s.EDGE, 'from': 0., 'to': L, 'ends': (-1 - s.OUT, L + 1 + s.OUT), 'travel': -k})

    def rails(s, a, b, T, sides=(1, -1)):
        """Rails from a to b: tens, and twos for the rest."""
        piece, short = ('TrackNewBend', 'TrackNewShort') if s.KIND == 'ribs' else ('Track', 'TrackShort'); n = int((b - a + .01)//10); m = round((b - a - 10*n)/2); assert abs(a + 10*n + 2*m - b) < 1e-6, 'an even number of metres, please'
        for x, k, w in [(a + 2*i, short, 2.) for i in range(m)] + [(a + 2*m + 10*i, piece, 10.) for i in range(n)]:
            if 1 in sides: s.put(k, x, T)
            if -1 in sides: s.put(k, x + w, -T, 0, 180)

    def slope(s, x, z, n, foot='EscalatorFoot', middle='EscalatorMiddle', head='EscalatorHead', last=()):
        """Escalators from the comb at x up towards -x. last: names for the uppermost pieces of the slope. Gives back where the floor above begins."""
        pieces = [middle]*(n - len(last)) + list(last); bend = 2.5 - sqrt(2.5**2 - 1.25**2); t = math.tan(math.radians(30)); s.put(foot, x, 0, z, 180); x -= s.DEEP['foot']; z += bend + .75*t
        for k in pieces: s.put(k, x, 0, z, 180); x -= s.DEEP['middle']; z += 2.5
        s.put(head, x, 0, z, 180); return x - s.DEEP['head'], z + bend + .15*t, [foot, *pieces, head]

    def four(s, N, comb, n, lanes=(-2.34, -.78, .78, 2.34), z=0., down=None):
        """The steel tunnel of pylons.py from the comb at x = comb up towards -x, n times 2.5 m; the last two are N + Arrive. Lays the pieces and the escalators, gives back x and z of the end of the landing. down: how many of the lanes run down."""
        pieces = [N + 'SlopeFoot', *[N + 'Slope']*(n - 2), N + 'Arrive', N + 'SlopeHead']; bend = 2.5 - sqrt(2.5**2 - 1.25**2); t = math.tan(math.radians(30)); x, h = comb, z; down = len(lanes)//2 if down is None else down
        for k, (l, u) in zip(pieces, [(5.0, bend + .75*t)] + [(4.3301, 2.5)]*(n - 2) + [(8.6603, 5.0), (4.4, bend + .15*t)]): s.put(k, x, 0, h, 180); x -= l; h += u
        for i, y in enumerate(lanes): s.escalators.append(dict(step='EscalatorStep', y=y, every=.405, speed=.75, runs='down' if i < down else 'up', pieces=pieces, start=[s.R(comb), 0., s.R(z)], turn=180))
        return x, h

    def door(s, name, what, x, y, z, turn, width, height, **k): s.doors.append(dict(name=name, what=what, x=s.R(x), y=s.R(y), z=s.R(z), turn=turn, width=width, height=height, **k))

    KX, KY = 111320*math.cos(math.radians(40.40)), 111050.          # metres per degree, as in metro-list/make.py

    def on_map(s, places, turn):
        """For save(map=...): where the point (0, 0) lies, so that the doors named in places {door: (lat, lon)} come as near as they can to them. turn: compass bearing of +x."""
        D = {d['name']: d for d in s.doors}; r = math.radians(turn); u, v = (math.sin(r), math.cos(r)), (-math.cos(r), math.sin(r)); q = [(la - (D[k]['x']*u[1] + D[k]['y']*v[1])/s.KY, lo - (D[k]['x']*u[0] + D[k]['y']*v[0])/s.KX) for k, (la, lo) in places.items()]
        return dict(lat=round(sum(a for a, _ in q)/len(q), 7), lon=round(sum(b for _, b in q)/len(q), 7), turn=turn, note='place of x = 0, y = 0; turn: compass bearing of +x, y runs to the left of it. The hall upstairs is level with the street')

    def by_middle(s, turn=0, x=None):
        """For save(map=...): from the middle of the platform in metro-list, for stations whose street doors lead into passages. turn: 180 if +x runs against the bearing there."""
        q = next(t for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'metro-list', 'stations.json')))['stations'] if t['name'] == s.name); m = q['platform_middle']; b = round((m['turn'] + turn) % 360, 2); r = math.radians(b); x = s.length/2 if x is None else x
        return dict(lat=round(m['lat'] - x*math.cos(r)/s.KY, 7), lon=round(m['lon'] - x*math.sin(r)/s.KX, 7), turn=b, street_over_platform=q['depth']['value'], street_sure=q['depth']['sure'], note='place of x = 0, y = 0; turn: compass bearing of +x, y runs to the left of it. The street doors lead into the passages; `entrances` are their mouths in the street')

    def save(s, home, file, rise, crowd={}, **more):
        more.update(riding.fields(s.name, s.L, s.doors, s.rows, (s.KIND, s.KIND), (os.path.dirname(os.path.abspath(__file__)), home), more['map'], **crowd))
        q = lambda L: ',\n  '.join(json.dumps(d, ensure_ascii=False) for d in L); extra = ''.join(f' {json.dumps(k)}: ' + ('[\n  ' + q(v) + ']' if isinstance(v, list) and v and isinstance(v[0], dict) else json.dumps(v, ensure_ascii=False)) + ',\n' for k, v in more.items())
        with open(os.path.join(home, 'station.json'), 'w') as f:
            f.write('{"name": %s, "line": %s, "length": %s, "rise": %s,\n "files": ["Metro", %s],\n "files_note": "pieces that are not in the second file come from the first, which all stations share",\n%s "doors_note": "turn: the way one looks when one walks through the opening from the street towards the trains; 0 is +x. x, y, z: middle of the sill",\n "doors": [\n  %s],\n "escalators_note": "EscalatorStep runs along `path` of the pieces, one every `every` metres; on the slope each step lies 0.351 m farther and 0.2025 m higher",\n "escalators": [\n  %s],\n "pieces": [\n  %s]}\n' % (json.dumps(s.name, ensure_ascii=False), json.dumps(s.line), s.length, s.R(rise), json.dumps(file), extra, q(s.doors), q(s.escalators), q(s.L)))
        print(len(s.L), 'pieces stand in', s.name, '; the upper floor lies', round(rise, 3), 'm over the platform')


class Shallow(Station):
    """A station close under the street: one platform between the tracks, stairs and a hall at both ends. The same end twice; the one at -x is turned round.
    WELL: length of the piece with the stairs (shallow.py), RISE: how high the hall lies over the platform."""
    WELL, RISE, KIND = 15.2, 5.44, 'box'

    def __init__(s, name, line, length): super().__init__(name, line, length, 4.2)

    def end(s, k, name, x, y=0., z=0., turn=0):
        """x from the end of the platform outwards, y to the left of the way out; k = 0: the end at +x, 1: at -x."""
        s.put(name, s.length + x, y, z, turn) if k == 0 else s.put(name, -x, -y, z, turn + 180)

    def ends(s, well, hall, street):
        """Stairs, halls and doors. street: x in the hall, y, width, height of the way in from the passages."""
        for k in (0, 1):
            s.end(k, well, 0); s.end(k, hall, s.WELL, 0, s.RISE); n = ' 2' if k else ''; g = 1 - 2*k; at = lambda x: s.length + x if k == 0 else -x; back = 180*(1 - k); x, y, w, h = street
            s.door('street' + n, 'from the passage under the street into the hall with the turnstiles', at(s.WELL + x), g*y, s.RISE, (270 if y > 0 else 90) if k == 0 else (90 if y > 0 else 270), w, h, square=True)
            s.door('escalators top' + n, 'top of the stairs (this station has no escalators)', at(s.WELL), 0, s.RISE, back, 5.8, 2.7, square=True); s.door('escalators foot' + n, 'foot of the stairs', at(1.), 0, 0, back, 5.8, 2.5, square=True); s.door('platform' + n, 'from the stairs to the platform', at(0.), 0, 0, back, 5.8, 2.5, square=True)


class Columns(Shallow):
    """Two rows of columns and goods as most of these stations have them. N: beginning of the names of its own pieces."""
    def __init__(s, name, line, length, N, well=None, rise=None): super().__init__(name, line, length); s.N = N; s.WELL, s.RISE = well or s.WELL, rise or s.RISE

    def edges(s, piece): [e.update(name=piece) for e in s.L if e['name'] == 'PlatformEdge']

    def bays(s, bay, n, end, columns=(), at=None):
        """n bays between two end pieces of length `end`; columns: (piece, y, turn(i)) that stand in the middle of each bay."""
        for i in range(n):
            s.put(s.N + 'Bay', end + i*bay)
            for piece, y, *t in columns: s.put(piece(i, y) if callable(piece) else piece, end + (i + .5)*bay, y, 0, t[0](i) if t else 0)
        s.put(s.N + 'End', end + n*bay); s.put(s.N + 'End', end, turn=180)

    def lifts(s, k, piece, lanes, runs):
        """The escalators inside one piece at end k (0: +x, 1: -x). lanes as in the piece, seen going up; runs: `up` or `down` for each."""
        x = s.length if k == 0 else 0.; s.escalators += [dict(step='EscalatorStep', y=s.R(y), every=.405, speed=.5, runs=d, pieces=[piece], start=[x, 0., 0.], turn=0 if k == 0 else 180) for y, d in zip(lanes, runs)]

    def two(s, wells, hall, street=(17.9, 8.5, 2.6, 2.25), runs=('down', 'up')):
        """Both ends when they differ: wells: for k = 0 (+x) and 1 (-x) a dict with piece, length, rise and lanes of the escalators (none: stairs only). After it s.at(k) says for which end `end` and `gates` work."""
        s.wells = wells
        for k, w in enumerate(wells):
            s.at(k); n = len(s.doors); s.end(k, w['piece'], 0); s.end(k, hall, s.WELL, 0, s.RISE); q = ' 2' if k else ''; g = 1 - 2*k; at = lambda x: s.length + x if k == 0 else -x; back = 180*(1 - k); x, y, W, h = street; what = 'escalators' if w.get('lanes') else 'stairs (no escalators at this end)'
            s.door('street' + q, 'from the passage under the street into the hall with the turnstiles', at(s.WELL + x), g*y, s.RISE, (270 if y > 0 else 90) if k == 0 else (90 if y > 0 else 270), W, h, square=True)
            for name, t, u, z, hh in (('escalators top', 'top of the ' + what, s.WELL, s.RISE, 2.7), ('escalators foot', 'foot of the ' + what, 1., 0, 2.5), ('platform', 'from the way up to the platform', 0., 0, 2.5)): s.door(name + q, t, at(u), 0, z, back, 5.8, hh, square=True)
            if w.get('lanes'): s.lifts(k, w['piece'], w['lanes'], runs)

    def at(s, k): s.WELL, s.RISE = s.wells[k]['length'], s.wells[k]['rise']

    def walls(s, names, posters=(), z=2.02, low=1.05, off=.001):
        """names: (piece, x) on both walls ({1: piece, -1: piece} if they differ); posters: x of the shared posters."""
        for k, t in ((1, 0), (-1, 180)):
            for piece, x in names: s.put(piece[k] if isinstance(piece, dict) else piece, x, k*(s.WALL - off), z, t)
            for i, x in enumerate(posters): s.put(('AdTea', 'AdSea', 'AdBooks')[(i + (k < 0)) % 3], x, k*(s.WALL - off), low, t)

    def goods(s, screens=(), clock=3.22, cam=2.75, hang=3.22):
        L = s.length
        for k in (1, -1):
            s.put('TunnelClock', 0., k*s.TRACK, clock, 90); s.put('TunnelClock', L, k*s.TRACK, clock, 270); s.put('Camera', 0., k*3.18, cam, 90); s.put('Camera', L, k*3.18, cam, 270)
            for x in (1.2, L - 1.2): s.put('Bin', x, k*2.6)
        for x in screens: s.put(s.N + 'Screen', x, 0, hang, 90)

    def gates(s, k, x=12.5, sign=2.05, n=6, boards=True, wide=8.5, row=True, own=False, shift=False):
        """The hall upstairs at end k as in shallow.hall: turnstiles across at x, booth, machines, map, boards. shift: the wall at -wide has a door too, machines and map make room."""
        U, R, end, N = s.WELL, s.RISE, s.end, s.N; b = '2' if k else ''
        if boards: end(k, N + 'Trains' + b, U - 1.2, 0, R + sign, 90); end(k, N + 'Exit' + b, U + 1.4, 0, R + sign, 270)
        if own:          # slim ones of steel, of the station's own file
            [end(k, N + 'Turnstile', U + x, -2.72 + i*.84, R, 90) for i in range(7)]; end(k, N + 'Cell', U + x - .2, -5.6, R, 270); [end(k, N + 'Turnstile', U + x, 3.75 + i*.84, R, 90) for i in range(5)]; end(k, N + 'Fence', U + x, -8.4, R, 90)
        for i in range(0 if own else n): end(k, 'Turnstile' if i < n//2 else 'TurnstileBack', U + x, -2.55 + i*.9, R, 90)
        if not own: end(k, 'EscalatorBooth', U + x - 1.3, -2.7, R, 270)
        if row and not own: [end(k, 'TurnstileBack', U + x, 3.75 + i*.9, R, 90) for i in range(5)]; end(k, 'TurnstileEnd', U + x, 3.75 + 5*.9, R, 90); [end(k, 'GlassFence', U + x, y, R, 90) for y in (-8.4, -6.54, -4.68)]
        [end(k, 'TicketMachine', U + q, -wide + .01, R, 180) for q in ((20.1, 21.2) if shift else (15.2, 16.3))]; end(k, 'LineMap', U + (15. if shift else 18.6), -wide + .01, R + 1.0, 180); end(k, 'Bin', U + 20.8, 5.2, R)


class Deep(Columns):
    """A deep station with platforms outside the pylons, whose escalators end in a low hall under the street like those of `Shallow`; that hall lies at -x."""
    def __init__(s, name, line, length, N, edge=9.05): Station.__init__(s, name, line, length, edge); s.N = N

    KIND = 'round'

    def top(s, x, z, hall, street, both=False):
        """The hall whose edge at the escalators lies at x, floor at z. street: x in the hall, y, width, height of the way in; both: one on each side."""
        s.WELL, s.RISE = -x, z; s.end(1, hall, s.WELL, 0, z); u, y, w, h = street
        for i, k in enumerate((1, -1) if both else (1,)): s.door('street' + (' 2' if i else ''), 'from the passage under the street into the hall with the turnstiles', x - u, k*y, z, 270 if k > 0 else 90, w, h, square=True)


class Modern(Columns):
    """A station whose way up is a chain of flights. After `ways` s.WELL and s.RISE are where the halls begin, as for the others."""
    def __init__(s, name, line, length, N, edge=6.): Station.__init__(s, name, line, length, edge); s.N = N

    def climb(s, k, piece, x, z, lanes, runs, foot=None, name=None):
        """One flight at end k: x from the end of the platform outwards to its foot, z its floor. name: number in the doors `run foot`, `run top`."""
        X = lambda u: s.length + u if k == 0 else -u; s.end(k, piece, x, 0, z); t = s.T[piece]
        s.escalators += [dict(step='EscalatorStep', y=s.R(y), every=.405, speed=.5, runs=d, pieces=[piece], start=[s.R(X(x)), 0., s.R(z)], turn=0 if k == 0 else 180) for y, d in zip(lanes, runs)]; back = 180*(1 - k); q = f' {name}' if name else ''
        for a, u, h, b in (('run top' if name else 'escalators top', x + t['length'], z + t['rise'], 2.7), ('run foot' if name else 'escalators foot', x + 1., z, 2.5)): s.door(a + (q if name else ' 2' if k else ''), ('top' if 'top' in a else 'foot') + ' of the escalators' + (', flight ' + str(name) if name else ', the last ones before the hall'), X(u), 0, h, back, 5.2, b, square=True)

    def street(s, k, hall, x=17.9, y=8.5, w=2.6, h=2.25):
        """The hall upstairs at s.WELL, s.RISE and its door."""
        s.end(k, hall, s.WELL, 0, s.RISE); g = 1 - 2*k; s.door('street' + (' 2' if k else ''), 'from the passage under the street into the hall with the turnstiles', s.length + s.WELL + x if k == 0 else -s.WELL - x, g*y, s.RISE, (270 if y > 0 else 90) if k == 0 else (90 if y > 0 else 270), w, h, square=True)
