"""The list that says where every piece of a station stands: station.json. Plain python3, for the stations after Nizami."""
import json, math, os
from math import sqrt


class Station:
    EDGE, TRACK, WALL = 9.05, 10.50, 12.40          # edge of the platform, middle of the track, wall behind it, as in Nizami
    DEEP = dict(foot=5.0, middle=4.3301, head=4.4)

    def __init__(s, name, line, length, edge=9.05): s.name, s.line, s.length = name, line, length; s.L, s.doors, s.escalators = [], [], []; k = edge - s.EDGE; s.EDGE, s.TRACK, s.WALL = edge, s.TRACK + k, s.WALL + k

    @staticmethod
    def R(v): return round(float(v), 4) + 0.

    def put(s, name, x, y=0., z=0., turn=0): s.L.append(dict(name=name, x=s.R(x), y=s.R(y), z=s.R(z), turn=turn % 360))

    def both(s, name, x, y, z, length): s.put(name, x, y, z); s.put(name, x + length, -y, z, 180)

    def tracks(s, wall='TrackWallStone', walllength=6., mouth='TunnelMouth'):
        """Edges, walls, rails and tunnels on both sides, from x = 0 to the length of the platform."""
        put, L, T = s.put, s.length, s.TRACK
        for i in range(round(L/6.)): s.both('PlatformEdge', i*6., s.EDGE, 0, 6.)
        for i in range(round(L/walllength)): s.both(wall, i*walllength, s.WALL, 0, walllength)
        n = math.ceil((L + 48)/10)
        for i in range(n): s.both('Track', L/2 - n*5 + i*10., T, 0, 10.)
        for k in (1, -1):
            y = k*T
            put(mouth, L, y, 0, 0) if k > 0 else put(mouth, 0, y, 0, 180)
            put(mouth + 'Left', 0, y, 0, 180) if k > 0 else put(mouth + 'Left', L, y, 0, 0)
            for i in range(2): (put('Tunnel', L + 1 + 10*i, y), put('Tunnel', -11 - 10*i, y)) if k > 0 else (put('Tunnel', L + 11 + 10*i, y, 0, 180), put('Tunnel', -1 - 10*i, y, 0, 180))
            put('TunnelEnd', L + 21, y); put('TunnelEnd', -21, y, 0, 180)

    def slope(s, x, z, n, foot='EscalatorFoot', middle='EscalatorMiddle', head='EscalatorHead', last=()):
        """Escalators from the comb at x up towards -x. last: names for the uppermost pieces of the slope. Gives back where the floor above begins."""
        pieces = [middle]*(n - len(last)) + list(last); bend = 2.5 - sqrt(2.5**2 - 1.25**2); t = math.tan(math.radians(30)); s.put(foot, x, 0, z, 180); x -= s.DEEP['foot']; z += bend + .75*t
        for k in pieces: s.put(k, x, 0, z, 180); x -= s.DEEP['middle']; z += 2.5
        s.put(head, x, 0, z, 180); return x - s.DEEP['head'], z + bend + .15*t, [foot, *pieces, head]

    def door(s, name, what, x, y, z, turn, width, height, **k): s.doors.append(dict(name=name, what=what, x=s.R(x), y=s.R(y), z=s.R(z), turn=turn, width=width, height=height, **k))

    KX, KY = 111320*math.cos(math.radians(40.40)), 111050.          # metres per degree, as in metro-list/make.py

    def on_map(s, places, turn):
        """For save(map=...): where the point (0, 0) lies, so that the doors named in places {door: (lat, lon)} come as near as they can to them. turn: compass bearing of +x."""
        D = {d['name']: d for d in s.doors}; r = math.radians(turn); u, v = (math.sin(r), math.cos(r)), (-math.cos(r), math.sin(r)); q = [(la - (D[k]['x']*u[1] + D[k]['y']*v[1])/s.KY, lo - (D[k]['x']*u[0] + D[k]['y']*v[0])/s.KX) for k, (la, lo) in places.items()]
        return dict(lat=round(sum(a for a, _ in q)/len(q), 7), lon=round(sum(b for _, b in q)/len(q), 7), turn=turn, note='place of x = 0, y = 0; turn: compass bearing of +x, y runs to the left of it. The hall upstairs is level with the street')

    def save(s, home, file, rise, **more):
        q = lambda L: ',\n  '.join(json.dumps(d, ensure_ascii=False) for d in L); extra = ''.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n' for k, v in more.items())
        with open(os.path.join(home, 'station.json'), 'w') as f:
            f.write('{"name": %s, "line": %s, "length": %s, "rise": %s,\n "files": ["Metro", %s],\n "files_note": "pieces that are not in the second file come from the first, which all stations share",\n%s "doors_note": "turn: the way one looks when one walks through the opening from the street towards the trains; 0 is +x. x, y, z: middle of the sill",\n "doors": [\n  %s],\n "escalators_note": "EscalatorStep runs along `path` of the pieces, one every `every` metres; on the slope each step lies 0.351 m farther and 0.2025 m higher",\n "escalators": [\n  %s],\n "pieces": [\n  %s]}\n' % (json.dumps(s.name, ensure_ascii=False), json.dumps(s.line), s.length, s.R(rise), json.dumps(file), extra, q(s.doors), q(s.escalators), q(s.L)))
        print(len(s.L), 'pieces stand in', s.name, '; the upper floor lies', round(rise, 3), 'm over the platform')


class Shallow(Station):
    """A station close under the street: one platform between the tracks, stairs and a hall at both ends. The same end twice; the one at -x is turned round.
    WELL: length of the piece with the stairs (shallow.py), RISE: how high the hall lies over the platform."""
    WELL, RISE = 15.2, 5.44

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
