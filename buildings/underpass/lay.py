"""The laying rule: a net of points and links becomes a list of pieces. Plain code, no Blender: the map program copies it.

Plan in metres, x east, y north, z up, z = 0 at the lowest stair of the net. Angles against the clock from x, degrees.
Every height is a whole number of steps of 15 cm. The street edge of a mouth lies on the step nearest to the ground there; terrain.py says where the ground, the roads and the houses are and finds the place.
A laid piece is (name, x, y, z, turn, sx, sy): first stretched by sx along its own x and sy along its own y, then turned, then moved. Names come without the style.

Every piece ends in a flat upright cut with the same picture: a right-angled opening W wide and H high. So a piece may be stretched along x and across, and still fits.

Joints
  Turn       two arms of one width, bend up to 95 degrees. A wedge round the inner corner. Stretched by tan(a/2)/tan(b/2) and cos(a/2)/cos(b/2) (b: the angle it was built for) it has exactly the angle a.
  crossing   all other points. Round the point lie triangles with one common side length L: an Arm for each way that begins (base = its width), and Sides with a wall that fill the angles between them.
             Any triangle with two equal sides is the built one stretched in x and y, so any number of ways, any widths and any angles fit."""
import terrain
from math import atan2, asin, sin, cos, tan, hypot, degrees, radians, sqrt, pi, ceil

W, H = 4.5, 2.5                 # the built width and height of the opening
WIDE = 8.                       # the built width of PassageWide
DEEP = 4.5                      # floor of a passage under the street
FLIGHT, REST, FRONT, LONG, SHORT = 3., 1.5, 1.6, 4., 1.
RISE, GO = .15, .3              # one step
INNER = {10: 'FlightIn', 5: 'FlightIn5', 2: 'FlightIn2', 1: 'FlightIn1'}          # steps under a ceiling
TURNS = (30, 60, 90)            # the angles the three wedges are built for
SIDE, ARM = 90, 90              # the angle at the tip of the built triangles
LEAN = .8                       # the shortest a flight is drawn: treads of 24 instead of 30 cm
SHARP = 40.                     # two ways may not leave a point closer than this
DOOR = 3.                       # the doors stand this far before the point of the hall


def angle(p, q): return atan2(q[1] - p[1], q[0] - p[0])
def far(p, q): return hypot(q[0] - p[0], q[1] - p[1])
def gap(a, b): d = abs(a - b) % (2*pi); return min(d, 2*pi - d)


class Net:
    """points: {id: [x, y, z, what]}; links: [[from, to, kind, width]]. kind: passage or stairs. notes: what the rule had to change."""
    def __init__(s, points, links): s.P, s.L, s.notes, s.moved, s.kind, s.out = points, links, [], {}, {}, {}
    def arms(s, i): return [(k, l[1] if l[0] == i else l[0], l[3]) for k, l in enumerate(s.L) if i in l[:2]]
    def swap(s, old, new):
        for l in s.L:
            for e in (0, 1):
                if l[e] == old: l[e] = new
        s.L = [l for n, l in enumerate(s.L) if l[0] != l[1] and not any({*l[:2]} == {*m[:2]} for m in s.L[:n])]; s.P.pop(old, None)


def read(net):
    """What of a net of the list is ours: from the street down to the doors of the hall. Stairs and escalators behind the hall belong to metro/."""
    o = net['points'][0]; kx = 111320*cos(radians(o['lat'])); inside = {'platform', 'escalator top', 'escalator foot'}; P, L, notes = {}, [], []
    for p in net['points']: P[p['id']] = [(p['lon'] - o['lon'])*kx, (p['lat'] - o['lat'])*110574, -float(p['depth']), p['what'], p.get('depth_sure', p['sure'])]
    halls = {i for i, p in P.items() if p[3] == 'hall'}; behind = set(); todo = [i for i, p in P.items() if p[3] in inside]       # everything reached from the platform without a way through a hall
    while todo:
        i = todo.pop()
        if i in behind or i in halls: continue
        behind.add(i); todo += [b if a == i else a for a, b in ((l['from'], l['to']) for l in net['links']) if i in (a, b)]
    if not halls: behind = set()
    for l in net['links']:
        a, b = l['from'], l['to']
        if a in behind or b in behind or l['kind'] == 'lift': continue
        if P[a][2] >= 0 and P[b][2] >= 0: continue          # over the ground
        kind = 'passage' if abs(P[a][2] - P[b][2]) < .01 else 'stairs'
        if l['kind'] not in ('passage', 'stairs'): notes.append(f"{l['kind']} laid as {kind}")
        L.append([a, b, kind, float(l['width'])])
    half = {i for i, p in P.items() if -3.5 <= p[2] < 0}; used = {i for l in L for i in l[:2]}; n = Net({i: p[:4] for i, p in P.items() if i in used}, L); n.notes = notes
    for i, p in n.P.items():
        if p[2] < 0: p[2] = -DEEP                           # flat at first: `floors` gives the real heights when the plan is tidy
    for i in list(n.P):                                     # a bend half way down a stair: the stair goes straight
        A = n.arms(i)
        if n.P[i][2] < 0 and i in half and len(A) == 2: (k, a, w), (m, b, v) = A; n.L[k] = [a, b, 'stairs', w]; n.L.pop(m); n.P.pop(i)
    for l in n.L: l[2] = 'passage' if n.P[l[0]][2] == n.P[l[1]][2] else 'stairs'
    return n


def spread(n, i):
    """How far from the point each arm begins: {link: distance}, and the common side L of the triangles (None: no crossing here). Turn, end and mouth have no crossing."""
    A = sorted((angle(n.P[i], n.P[j]) % (2*pi), k, w) for k, j, w in n.arms(i)); m = len(A)
    hall = n.P[i][3] == 'hall'
    if m < 2: return {k: DOOR if hall else 0. for _, k, _ in A}, None
    if m == 2 and not hall and A[0][2] == A[1][2] < 6.5:
        b = pi - gap(A[0][0], A[1][0])
        if b < radians(95): return {k: A[0][2]/2*tan(b/2) for _, k, _ in A}, None
    side = max(w for _, _, w in A)/sqrt(2)
    while any(asin(A[j][2]/2/side) + asin(A[(j + 1) % m][2]/2/side) > (A[(j + 1) % m][0] - A[j][0]) % (2*pi) + 1e-9 for j in range(m)):
        side *= 1.01
        if side > (9 if hall else 40): break
    side *= 1.05 if hall else 1
    if hall: return {k: max(DOOR, sqrt(side*side - w*w/4)) for _, k, w in A}, None        # the doors stand round the hall and do not touch
    return {k: sqrt(side*side - w*w/4) for _, k, w in A}, side


def tidy(n):
    """Makes the net layable. Every change is noted."""
    even(n)
    for _ in range(200):
        if not (join(n) or over(n) or fold(n) or straight(n) or sharp(n) or short(n)): return n
    n.notes.append('NOT DONE after 200 changes'); return n


def even(n):
    """Where one way goes on as another and both are narrow, both take one width: stairs that of the passage, a passage that of the longer one. Widths in the list are guesses."""
    for _ in range(9):
        for i in n.P:
            A = n.arms(i)
            if len(A) != 2 or A[0][2] == A[1][2] or max(A[0][2], A[1][2]) >= 6.5: continue
            (k, a, w), (m, b, v) = sorted(A, key=lambda q: (n.L[q[0]][2] == 'stairs', -far(n.P[i], n.P[q[1]]))); n.L[m][3] = w


def join(n):
    """Two points in one spot."""
    I = list(n.P)
    for a in I:
        for b in I:
            if a < b and far(n.P[a], n.P[b]) < .3 and abs(n.P[a][2] - n.P[b][2]) < .01:
                keep, lose = (a, b) if n.P[a][3] == 'hall' or n.P[b][3] != 'hall' else (b, a); n.swap(lose, keep); return True


def over(n):
    """Two passages that run through each other: they meet in a crossing."""
    for k, (a, b, kind, w) in enumerate(n.L):
        for m, (c, d, other, v) in enumerate(n.L[:k]):
            if kind != 'passage' or other != 'passage' or {a, b} & {c, d} or n.P[a][2] != n.P[c][2]: continue
            p, q, e, f = n.P[a], n.P[b], n.P[c], n.P[d]; ux, uy, vx, vy = q[0] - p[0], q[1] - p[1], f[0] - e[0], f[1] - e[1]; z = ux*vy - uy*vx
            if abs(z) < 1e-6: continue
            s = ((e[0] - p[0])*vy - (e[1] - p[1])*vx)/z; t = ((e[0] - p[0])*uy - (e[1] - p[1])*ux)/z
            if not (0 < s < 1 and 0 < t < 1): continue
            x = f'{a}x{c}'; n.P[x] = [p[0] + ux*s, p[1] + uy*s, p[2], 'crossing']; n.L[k] = [a, x, kind, w]; n.L[m] = [c, x, other, v]; n.L += [[x, b, kind, w], [x, d, other, v]]; n.notes.append(f'{x}: two passages run through each other, a crossing made'); return True


def fold(n):
    """A way that runs back over itself at a point with two arms: leave the point out."""
    for i in list(n.P):
        A = n.arms(i)
        if len(A) == 2 and n.P[i][3] != 'hall' and gap(angle(n.P[i], n.P[A[0][1]]), angle(n.P[i], n.P[A[1][1]])) < radians(SHARP):
            (k, a, w), (m, b, v) = A; kind = 'stairs' if n.P[a][2] != n.P[b][2] else 'passage'; n.notes.append(f'{i}: runs back over itself, left out'); n.P.pop(i); n.L[k] = [a, b, kind, w]; n.L.pop(m); return True


def straight(n):
    """A point on a straight way is not needed."""
    for i in list(n.P):
        A = n.arms(i)
        if len(A) != 2 or n.P[i][3] == 'hall' or A[0][2] != A[1][2]: continue
        (k, a, w), (m, b, _) = A; p, q, r = n.P[a], n.P[i], n.P[b]; d = far(p, r)
        if d < .3 or abs((r[0] - p[0])*(q[1] - p[1]) - (r[1] - p[1])*(q[0] - p[0]))/d > .1 or gap(angle(q, p), angle(q, r)) < radians(150): continue
        if n.L[k][2] != n.L[m][2] and not (r[2] == 0 or p[2] == 0): continue
        if n.L[k][2] == n.L[m][2] == 'stairs' and not (p[2] < q[2] < r[2] or p[2] > q[2] > r[2]): continue
        n.L[k] = [a, b, 'stairs' if p[2] != r[2] else 'passage', w]; n.L.pop(m); n.P.pop(i); return True


def sharp(n):
    """Two ways that leave a point side by side: the second begins further along the first, where the angle is 55 degrees, or at its end."""
    for i in list(n.P):
        if n.P[i][3] == 'hall': continue
        A = sorted(n.arms(i), key=lambda a: angle(n.P[i], n.P[a[1]]) % (2*pi))
        if len(A) < 3: continue
        for j in range(len(A)):
            a, b = A[j], A[(j + 1) % len(A)]; g = gap(angle(n.P[i], n.P[a[1]]), angle(n.P[i], n.P[b[1]]))
            if g >= radians(SHARP): continue
            # along: the level way that is shorter; stairs can not carry a second way
            la, lb = (far(n.P[i], n.P[x[1]]) for x in (a, b)); sa, sb = (n.L[x[0]][2] == 'stairs' for x in (a, b))
            if sa and sb:         # stairs and an escalator side by side, or two mouths of one wide stair
                p, q = n.P[a[1]], n.P[b[1]]
                if far(p, q) > 8 or len(n.arms(a[1])) > 1 or len(n.arms(b[1])) > 1: n.notes.append(f'{i}: two stairs side by side'); continue
                n.notes.append(f'{a[1]} and {b[1]}: two stairs side by side, one mouth'); p[0], p[1] = (p[0] + q[0])/2, (p[1] + q[1])/2; n.L.pop(b[0]); n.P.pop(b[1]); return True
            on, off = (b, a) if sa else (a, b) if sb else (a, b) if la <= lb else (b, a); p, e, t = n.P[i], n.P[on[1]], n.P[off[1]]; L = far(p, e); u = ((e[0] - p[0])/L, (e[1] - p[1])/L); s = (t[0] - p[0])*u[0] + (t[1] - p[1])*u[1]; h = abs((t[0] - p[0])*u[1] - (t[1] - p[1])*u[0]); at = s - h/tan(radians(55))
            if at < L - 2*W and at > .3:
                x = f'{i}+'
                while x in n.P: x += '+'
                n.P[x] = [p[0] + u[0]*at, p[1] + u[1]*at, p[2], 'crossing']; w = n.L[on[0]][3]; n.L[on[0]] = [i, x, 'passage', w]; n.L.append([x, on[1], 'passage', w]); n.L[off[0]][n.L[off[0]].index(i)] = x; n.notes.append(f'{i}: a way begins {at:.1f} m further along its neighbour')
            else:
                l = n.L[off[0]]; l[l.index(i)] = on[1]; n.notes.append(f'{i}: a way begins at the end of its neighbour ({on[1]})')
                if any({*l[:2]} == {*m[:2]} for m in n.L if m is not l) or l[0] == l[1]: n.L.remove(l)
            return True


def short(n):
    """A link too short for its two joints: its points become one."""
    S = {i: spread(n, i)[0] for i in n.P}
    for k, (a, b, kind, w) in enumerate(n.L):
        if kind != 'passage' or far(n.P[a], n.P[b]) >= S[a][k] + S[b][k] - 1e-6: continue
        if 'hall' in (n.P[a][3], n.P[b][3]): continue        # the doors then stand at the joint
        A = [n.P[j] for i in (a, b) for m, j, _ in n.arms(i) if m != k]; c, d = len(n.arms(a)), len(n.arms(b))
        if c == d == 2 and gap(angle(n.P[a], A[0]), angle(n.P[b], A[1])) < radians(SHARP):          # the way turns back: the two bends are pulled apart, not made one
            p, q = n.P[a], n.P[b]; u = angle(p, q); need = (S[a][k] + S[b][k] - far(p, q))/2 + .01; p[0] -= cos(u)*need; p[1] -= sin(u)*need; q[0] += cos(u)*need; q[1] += sin(u)*need; n.notes.append(f'{a} and {b}: pulled apart by {2*need:.1f} m'); return True
        p, q = n.P[a], n.P[b]; f = .5 if c == d else 0. if c > d else 1.
        n.notes.append(f'{a} and {b}: {far(p, q):.1f} m apart, made one'); m = [p[0] + (q[0] - p[0])*f, p[1] + (q[1] - p[1])*f, p[2], 'crossing']; n.P[a] = m; n.swap(b, a); return True


def run(name, x, y, z, a, d, w, out, wide=False):
    """d metres of passage from (x, y) in direction a: pieces of 4 m, the rest in pieces of 1 m, all stretched by one factor. Shorter than half a metre: one piece of 1 m squeezed."""
    if d < .004: return
    k = max(1, round(d)); s = d/k; t = 0.; sy = w/(WIDE if wide else W)
    for i in range(k//4 + k % 4):
        long = i < k//4; out.append(((name if wide or i % 2 == 0 else name + 'B') if long else name.replace('Passage', 'Short'), x + cos(a)*t, y + sin(a)*t, z, degrees(a), s, sy)); t += s*(4 if long else 1)


def flights(n):
    """n steps as pieces of ten, five, two and one."""
    out = []
    for k in INNER: out += [k]*(n//k); n %= k
    return out


def way(n, x, y, z, a, d, to, w, out, wide=False, even=True):
    """d metres of covered way from (x, y, z) in direction a to the height `to`. even: the flights lie spread along it, so that it follows the street; else the level part comes at the lower end. False: too short for its steps."""
    N = round(abs(to - z)/RISE); up = to > z; F = flights(N); c, s = cos(a), sin(a)
    if N*GO*LEAN > d + 1e-6: return False
    f = min(1., d/(N*GO)) if N else 1.; e = max(0., d - N*GO*f); tens = N//10; groups = [[10] for _ in range(tens)] + ([F[tens:]] if F[tens:] else []); m = len(groups)
    if not m: rest = [e]
    elif not even or e/(m + 1) < 1: rest = [e] + [0.]*m if up else [0.]*m + [e]
    else: rest = [e/(m + 1)]*(m + 1)
    t = 0.
    for g, r in enumerate(rest):
        run('PassageWide' if wide else 'Passage', x + c*t, y + s*t, z, a, r, w, out, wide); t += r
        for k in (groups[g] if g < m else []):
            l = k*GO*f; h = k*RISE
            if up: z += h; t += l; out.append((INNER[k], x + c*t, y + s*t, z, degrees(a) + 180, f, w/W))
            else: out.append((INNER[k], x + c*t, y + s*t, z, degrees(a), f, w/W)); z -= h; t += l
    return True


# ---- the open cutting: (flights, landing, stretch along). The better ones first. With two flights the roof begins 3 m under the street and the rest of the steps lies under it.
CUTTINGS = ((3, 1, 1.), (3, 1, LEAN), (3, 0, 1.), (3, 0, LEAN), (2, 0, 1.), (2, 0, LEAN))
def cutting(kind): up, rest, f = kind; return (up*FLIGHT + rest*REST + FRONT)*f          # from the street edge to where the passage begins
def opened(kind): up, rest, f = kind; return (up*FLIGHT + rest*REST + .35)*f             # as far as the ground is gone


def stairs(n, k, low, high, begin, out, style):
    """From the joint of the lower point up to the street: the covered part, then an open cutting whose upper end lies at the point."""
    p, q = n.P[low], n.P[high]; w = n.L[k][3]; a = angle(p, q); c, s = cos(a), sin(a); sy = w/W; back = degrees(a) + 180; b0 = begin[low].get(k, 0.); up, rest, f = kind = n.kind.get(high, CUTTINGS[0]); T = cutting(kind); D = far(p, q) - b0
    if p[3] == 'hall': out.append(('DoorToHall', p[0] + c*b0, p[1] + s*b0, p[2], back, 1., sy))
    if D < T - 1e-6 or not way(n, p[0] + c*b0, p[1] + s*b0, p[2], a, D - T, q[2] - 1.5*up, w, out, even=False): n.notes.append(f'NOT LAID {low} to {high}: {D:.1f} m'); return
    t = b0 + D; put = lambda name, l: (out.append((name, p[0] + c*t, p[1] + s*t, q[2], back, f, sy)), t - l*f)[1]
    out.append(('Mouth', p[0] + c*t, p[1] + s*t, q[2], back, 1., sy))
    for i in range(1, up + 1):
        t = put(f'Flight{i}', FLIGHT)
        if i == 1 and rest: t = put('Rest1', REST)
    put(f'Front{up}', FRONT)


def lay(n, style=''):
    """[(name, x, y, z, turn, sx, sy)] for a tidied net."""
    out = []; S = {i: spread(n, i) for i in n.P}; begin = {i: S[i][0] for i in n.P}
    for i, p in n.P.items():
        A = sorted((angle(p, n.P[j]) % (2*pi), k, w) for k, j, w in n.arms(i)); side = S[i][1]; z = p[2]
        if side is None:
            if len(A) == 1 and p[3] not in ('street', 'hall'): a, k, w = A[0]; out.append(('End', p[0], p[1], z, degrees(a) + 180, 1., w/W))
            if len(A) == 2 and p[3] != 'hall':
                b = pi - gap(A[0][0], A[1][0])
                if b > 1e-3:          # the wedge: its tip is the inner corner, its x runs from one cut to the other
                    (u, _, w), (v, _, _) = A
                    if (v - u) % (2*pi) > pi: u, v = v, u
                    m = u + ((v - u) % (2*pi))/2; t = w/2/cos(b/2); built = radians(min(TURNS, key=lambda q: abs(q - degrees(b)))); out.append((f'Turn{round(degrees(built))}', p[0] + cos(m)*t, p[1] + sin(m)*t, z, degrees(m) - 90, sin(b/2)/sin(built/2)*w/W, cos(b/2)/cos(built/2)*w/W))
            continue
        for j, (a, k, w) in enumerate(A):
            r = begin[i][k]; out.append(('Arm', p[0], p[1], z, degrees(a), r/(W/2), w/W)); v = A[(j + 1) % len(A)]; e = asin(min(1, w/2/side)); f = asin(min(1, v[2]/2/side)); free = (v[0] - a) % (2*pi) - e - f
            if side*free < .002: continue
            m = max(1, ceil(free/radians(100)))
            for q in range(m): h = free/m; half = side*sin(h/2); slim = half < .8; out.append(('SideSlim' if slim else 'Side', p[0], p[1], z, degrees(a + e + h*(q + .5)), side*cos(h/2)/(W/2), half/(.5 if slim else W/2)))
        out.append(('HubLamp', p[0], p[1], z, degrees(A[0][0]), 1., 1.))
    for k, (a, b, kind, w) in enumerate(n.L):
        if kind == 'stairs': low, high = (a, b) if n.P[a][2] < n.P[b][2] else (b, a); stairs(n, k, low, high, begin, out, style); continue
        p, q = n.P[a], n.P[b]; g = angle(p, q); u, v = begin[a][k], begin[b][k]; d = far(p, q) - u - v
        if d < 0:                 # a hall that lies too near: its doors stand at the joint
            i = a if p[3] == 'hall' else b
            if n.P[i][3] != 'hall': n.notes.append(f'NOT LAID {a} to {b}: {-d:.1f} m short'); continue
            n.moved[i] = max(n.moved.get(i, 0), -d); u += d*(i == a); d = 0.
        for i, at, turn in ((a, u, 180), (b, u + d, 0)):
            if n.P[i][3] == 'hall': out.append(('DoorToHall', p[0] + cos(g)*at, p[1] + sin(g)*at, n.P[i][2], degrees(g) + turn, 1., w/W))
        if not way(n, p[0] + cos(g)*u, p[1] + sin(g)*u, p[2], g, d, q[2], w, out, w >= 6.5): n.notes.append(f'NOT LAID {a} to {b}: {d:.1f} m for {round(abs(q[2] - p[2])/RISE)} steps')
    return out


def whole(net, title=None):
    """A net of the list, laid on its ground: (pieces, tidied net). When its ways run into each other it is laid narrower: the widths are guesses. n.out: mouths for which there is no room, and why."""
    S = terrain.site(net, title); out, n = laid(net, S)
    # A mouth without a place: once more with the passages only as deep as their ceiling needs, so the stairs are shorter. The deeper one stays unless that brings a mouth back.
    if n.out and S.ground:
        S.deep = terrain.UNDER; other, m = laid(net, S)
        if len(m.out) < len(n.out) and not clashes(other): out, n = other, m; n.notes.append('laid less deep')
    return out, n


def laid(net, S):
    for f in (1., .9, .8, .7):
        n = read(net)
        for l in n.L: l[3] *= f
        tidy(n); n.narrow = f; terrain.floors(n, S); ways = terrain.without_mouths(n)
        if f < 1: n.notes.append(f'laid {f:.1f} as wide')
        if not clashes(lay(ways)) or f == .7: break
    n = terrain.mouths(n, ways, S); return lay(n), n


# ---- is there a gap? the cuts of every piece: (x, y, z, direction it looks to), in the piece's own axes before stretching; the opening is W wide there
def cuts(name):
    if name in ('Passage', 'PassageB', 'PassageWide'): return [(0, 0, 0, 180), (LONG, 0, 0, 0)]
    if name in ('Short', 'ShortWide'): return [(0, 0, 0, 180), (SHORT, 0, 0, 0)]
    if name in ('End', 'DoorToHall', 'Mouth'): return [(0, 0, 0, 180 if name != 'Mouth' else 0)]
    if name == 'Arm': return [(W/2, 0, 0, 0)]
    if name[:8] == 'FlightIn': k = int(name[8:] or 10); return [(0, 0, 0, 180), (k*GO, 0, -k*RISE, 0)]
    if name[:-1] == 'Flight': i = int(name[-1]); return [(0, 0, -1.5*(i - 1), 180), (FLIGHT, 0, -1.5*i, 0)]
    if name == 'Rest1': return [(0, 0, -1.5, 180), (REST, 0, -1.5, 0)]
    if name[:-1] == 'Front': return [(0, 0, -1.5*int(name[-1]), 180), (FRONT, 0, -1.5*int(name[-1]), 0)]
    if name[:4] == 'Turn': b = radians(int(name[4:])/2); return [(-W/2*sin(b), -W/2*cos(b), 0, 180 - degrees(b)), (W/2*sin(b), -W/2*cos(b), 0, degrees(b))]
    return []


def corners(item):
    """The two lower corners of every cut of a laid piece, on the plan: [(left, right, z, name)]."""
    name, x, y, z, a, sx, sy = item; c, s = cos(radians(a)), sin(radians(a)); out = []; w = WIDE if 'Wide' in name else W
    for u, v, h, d in cuts(name):
        e = radians(d + 90); E = []
        for g in (1, -1): X, Y = (u + cos(e)*w/2*g)*sx, (v + sin(e)*w/2*g)*sy; E.append((x + c*X - s*Y, y + s*X + c*Y))
        out.append((E[0], E[1], z + h, name))
    return out


def gaps(out, near=.003):
    """Cuts that no other piece closes."""
    C = [c for i in out for c in corners(i)]; bad = []
    for i, (l, r, z, name) in enumerate(C):
        if not any(j != i and far(l, q[1]) < near and far(r, q[0]) < near and abs(z - q[2]) < near for j, q in enumerate(C)): bad.append((name, round((l[0] + r[0])/2, 2), round((l[1] + r[1])/2, 2), round(z, 2)))
    return bad


def ground(item):
    """The plan of a laid piece, and how low and high it reaches. For the search of pieces that run into each other."""
    name, x, y, z, a, sx, sy = item; c, s = cos(radians(a)), sin(radians(a))
    if name in ('Mouth', 'HubLamp'): return None         # they stand over the ground or hang from the ceiling
    w = (WIDE if 'Wide' in name else W)/2
    if name == 'Arm': O = [(0, 0), (W/2, -W/2), (W/2, W/2)]
    elif name[:4] == 'Side': h = .5 if name == 'SideSlim' else W/2; O = [(0, 0), (W/2, -h), (W/2, h)]
    elif name[:4] == 'Turn': b = radians(int(name[4:])/2); O = [(0, 0), (-W*sin(b), -W*cos(b)), (W*sin(b), -W*cos(b))]
    else:
        l = {'Passage': LONG, 'PassageB': LONG, 'PassageWide': LONG, 'Short': SHORT, 'ShortWide': SHORT, 'Rest1': REST}.get(name, int(name[8:] or 10)*GO if name[:8] == 'FlightIn' else FLIGHT if name[:6] == 'Flight' else FRONT if name[:5] == 'Front' else .3); O = [(0, -w), (l, -w), (l, w), (0, w)]
    lo, hi = {'Flight1': (z - 1.4, z + 1), 'Flight2': (z - 3, z + 1), 'Flight3': (z - 4.5, z + 1), 'Rest1': (z - 1.5, z + 1), 'Front2': (z - 3, z + 1), 'Front3': (z - 4.5, z + 1)}.get(name, (z - int(name[8:] or 10)*RISE, z + 2.8) if name[:8] == 'FlightIn' else (z, z + 2.8)); return [(x + c*u*sx - s*v*sy, y + s*u*sx + c*v*sy) for u, v in O], lo - .2, hi


def meet(A, B):
    """How deep two convex plans run into each other."""
    m = 1e9
    for O in (A, B):
        for p, q in zip(O, O[1:] + O[:1]):
            l = far(p, q)
            if l < 1e-6: continue
            nx, ny = (q[1] - p[1])/l, (p[0] - q[0])/l; a = [x*nx + y*ny for x, y in A]; b = [x*nx + y*ny for x, y in B]; m = min(m, max(a) - min(b), max(b) - min(a))
    return m


def clashes(out, allow=.03):
    """Pieces that run into each other. Neighbours in one joint do not count."""
    G = [(i, g) for i, g in ((i, ground(i)) for i in out) if g]; C = {}; bad = []
    for i, _ in G:
        for l, r, z, _ in corners(i): C.setdefault(id(i), []).append(((l[0] + r[0])/2, (l[1] + r[1])/2))
    for j, (a, (O, lo, hi)) in enumerate(G):
        for b, (Q, l2, h2) in G[j + 1:]:
            if abs(a[1] - b[1]) + abs(a[2] - b[2]) > 40 or lo >= h2 or l2 >= hi or (a[1] == b[1] and a[2] == b[2] and a[0][:3] in ('Arm', 'Sid') and b[0][:3] in ('Arm', 'Sid')): continue
            if any(far(p, q) < .01 for p in C.get(id(a), []) for q in C.get(id(b), [])): continue
            m = meet(O, Q)
            if m > allow: bad.append((a[0], b[0], round(m, 1), round(a[1]), round(a[2])))
    return bad
