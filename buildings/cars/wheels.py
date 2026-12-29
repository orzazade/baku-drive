"""Wheels: a tyre with grooves, a barrel, brake disc, and a face cut out of one turned plate."""
import numpy as np
from skin import Disc, carve, rounded, oval, unit
from shapes import I3
import skin as sk


def spokes(n, inner, outer, hub, rim, twist=0., split=0., round_=.012, phase=0):
    """Openings between n spokes: half angle taken by a spoke at the hub and at the rim, in metres of width.
    split > 0 cuts every spoke into two with a slim opening."""
    out = []
    for i in range(n):
        a = 2 * np.pi * i / n + phase
        b = a + 2 * np.pi / n
        ha, ra = inner / hub / 2, outer / rim / 2
        arc = [(rim, q + twist) for q in np.linspace(a + ra, b - ra, 7)]
        core = [(hub, b - ha), (hub, a + ha)] if (b - ha) - (a + ha) > .16 else [(hub * 1.0, (a + b) / 2)]
        if len(core) == 2: core = [(hub, q) for q in np.linspace(b - ha, a + ha, 3)]
        p = np.array([(r * np.cos(q), r * np.sin(q)) for r, q in arc + core])
        rr = [round_] + [0] * 5 + [round_] + ([round_] + [0] * (len(core) - 2) + [round_] if len(core) > 1 else [round_ * .7])
        out.append(rounded(p, rr))
        if split:
            h, k = split / rim / 2, split * .35 / hub / 2
            p = np.array([(r * np.cos(q), r * np.sin(q)) for r, q in
                          [(rim * .985, a - h + twist), (rim * .985, a + h + twist), (hub * 1.25, a + k), (hub * 1.25, a - k)]])
            out.append(rounded(p, .005))
    return out


def cast(bag, o, M, R, w, st, width):
    """A cast wheel: spokes with a face, bevels and deep sides that run from the hub into the well of the rim."""
    k = st['cast']
    n, pair, wide, narrow, dish = k['n'], k['pair'], k['wide'], k['narrow'], k['dish']
    bag.put(o, M)
    own = lambda P, N, q: np.stack([np.arctan2(P[:, 1], P[:, 0]) / 2 / np.pi % 1, np.hypot(P[:, 0], P[:, 1]) / R * .96], -1)
    r = np.linspace(.17 * R, .945 * R, 9)
    t = (r - r[0]) / (r[-1] - r[0])
    top = -.017 - dish * np.sin(np.pi * np.clip(t * .92 + .02, 0, 1)) ** .8 * (1 - .15 * t)
    for i in range(n):
        for s in ((-1, 1) if pair else (0,)):
            a = 2 * np.pi * i / n + s * pair * (.30 + .70 * t ** 1.15)
            half = (wide * (1 - t) + narrow * t + .016 * t ** 9) / 2
            c = np.stack([r * np.cos(a), r * np.sin(a)], -1)
            d = unit(np.gradient(c, axis=0)); e = np.stack([-d[:, 1], d[:, 0]], -1)
            prof = [(-1.16, -.036 * (1 - .2 * t)), (-1.0, -.0072), (-.72, -.0026), (0, 0.), (.72, -.0026), (1.0, -.0072), (1.16, -.036 * (1 - .2 * t))]
            L = [np.column_stack([c + e * (half * u)[:, None], top + h]) for u, h in prof]
            for j, tile in ((0, 'alloydark'), (1, st['tile']), (4, st['tile']), (5, 'alloydark')): bag.grid(tile, np.stack([L[j], L[j + 1]]), own, flip=True)
            bag.grid(st['tile'], np.stack(L[2:5]), own, flip=True)
        if 'web' in k:
            j = 1 + int(np.searchsorted(r, r[0] + (r[-1] - r[0]) * .12)); u = np.linspace(-1, 1, 5)
            a = 2 * np.pi * i / n + pair * (.30 + .70 * t ** 1.15)[:, None] * u
            W = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), top[:, None] - k['web'] + 0 * u], -1)
            bag.grid('alloydark', W[:j + int(len(r) * k.get('reach', .62))], own)
    # Well of the rim with its step, hub, bolts in their seats, cap.
    bag.turned(st['tile'], [(R * .985, -.017), (R * .955, -.0185), (R * .925, -.030), (R * .905, -.046), (R * .90, -.075)], 64, own, crease=.5)
    z = float(top[0])
    bag.turned(st['tile'], [(R * .33, z - .034), (R * .315, z - .010), (R * .285, z - .003), (R * .15, z - .001), (R * .145, z - .006)], 40, own, crease=.5)
    bag.turned('alloydark', [(R * .138, z - .008), (R * .136, z + .0012), (R * .126, z + .0024), (R * .110, z + .0020), (0, z + .0026)], 32, own, crease=.4)
    for i in range(st['nuts']):
        a = 2 * np.pi * (i + .5) / st['nuts']
        bag.put(o + M @ [R * .228 * np.cos(a), R * .228 * np.sin(a), z - .003], M)
        bag.turned('gap', [(.0142, .0024), (.0132, .0029), (0, .0029)], 14)
        bag.turned('steel', [(.0088, .0025), (.0086, .0052), (.0060, .0066), (0, .0066)], 6)
    bag.put(o + M @ [R * .93, 0, -.024], M)
    bag.turned('rubber', [(.004, 0), (.004, .020), (.003, .022), (0, .022)], 8)
    bag.put()


PERFORMANCE = {'MidWedge', 'RearCoupe', 'GrandTourer', 'WingHyper', 'Roadster', 'SportSaloon', 'HotHatch', 'SportUtility'}

STYLES = {
    # tile of the face, openings (fractions of the rim radius are filled in below), dish, nuts
    'five': dict(tile='alloy', f=lambda R: spokes(5, .058, .070, .33 * R, .87 * R), nuts=5),
    'five_fat': dict(tile='alloy', f=lambda R: spokes(5, .057, .084, .36 * R, .87 * R, round_=.02), nuts=5),
    'five_split': dict(tile='alloy', f=lambda R: spokes(5, .060, .098, .32 * R, .88 * R, split=.036), nuts=5),
    'six': dict(tile='alloy', f=lambda R: spokes(6, .062, .066, .40 * R, .86 * R, round_=.016), nuts=6),
    'six_split': dict(tile='alloy', f=lambda R: spokes(6, .056, .080, .40 * R, .87 * R, split=.030), nuts=6),
    'seven': dict(tile='alloy', f=lambda R: spokes(7, .040, .046, .34 * R, .88 * R), nuts=5),
    'cast10': dict(tile='alloy', cast=dict(n=10, pair=0, wide=.046, narrow=.025, dish=.016), nuts=5, f=None),
    'cross5': dict(tile='alloy', cast=dict(n=5, pair=.225, wide=.046, narrow=.036, dish=.024, web=.016, reach=.72), nuts=5, f=None),
    'twin5': dict(tile='alloy', cast=dict(n=5, pair=.235, wide=.036, narrow=.027, dish=.020), nuts=5, f=None),
    'blade10': dict(tile='alloydark', cast=dict(n=5, pair=.30, wide=.030, narrow=.020, dish=.026, web=.014, reach=.60), nuts=5, f=None),
    'split6': dict(tile='alloydark', cast=dict(n=6, pair=.210, wide=.033, narrow=.022, dish=.030, web=.015, reach=.46), nuts=5, f=None),
    'ten': dict(tile='alloy', f=lambda R: spokes(10, .026, .030, .36 * R, .89 * R, round_=.008), nuts=5),
    'turbine': dict(tile='alloy', f=lambda R: spokes(9, .034, .042, .40 * R, .88 * R, twist=.20, round_=.01), nuts=5),
    'dark': dict(tile='alloydark', f=lambda R: spokes(5, .050, .092, .32 * R, .89 * R, split=.040), nuts=5),
    'holes8': dict(tile='alloy', f=lambda R: [oval((.62 * R * np.cos(a), .62 * R * np.sin(a)), .139 * R, .201 * R, 24, a) for a in np.arange(8) * np.pi / 4], nuts=5),
    # Pressed steel with slots round the edge.
    'steel': dict(tile='steelrim', steel=True, nuts=4, f=lambda R: [oval((.70 * R * np.cos(a), .70 * R * np.sin(a)), .040 * R + .004, .10 * R, 20, a, 3) for a in np.arange(12) * np.pi / 6]),
    'steel_cap': dict(tile='steelrim', steel=True, cap='chrome', nuts=0, f=lambda R: [oval((.74 * R * np.cos(a), .74 * R * np.sin(a)), .035 * R + .003, .11 * R, 18, a, 3) for a in np.arange(12) * np.pi / 6]),
    'steel_black': dict(tile='blackrim', steel=True, nuts=5, f=lambda R: [oval((.66 * R * np.cos(a), .66 * R * np.sin(a)), .095 * R, .13 * R, 20, a, 2.6) for a in np.arange(8) * np.pi / 4]),
    'truck': dict(tile='steelrim', steel=True, deep=True, nuts=6, f=lambda R: [oval((.66 * R * np.cos(a), .66 * R * np.sin(a)), .085 * R, .13 * R, 20, a, 2.4) for a in np.arange(6) * np.pi / 3]),
    # A plastic trim over the steel wheel.
    'trimmed': dict(tile='alloy', f=lambda R: spokes(8, .050, .060, .42 * R, .80 * R, round_=.012), nuts=0, trim=True),
}


def wheel(bag, y, x, R, width, rim, style, turn=0., seed=0, steer=0.):
    """One wheel on the +x side, its outer tyre wall at x. R rolling radius, rim: radius of the metal."""
    bag.wheels.append((x, y, R, width, rim))
    st = STYLES[style]
    c, s = np.cos(turn), np.sin(turn)
    # Local z looks out along +x; x and y turn with the wheel. Then a little steering round the upright.
    M = np.array([[0, 0, 1.], [c, -s, 0], [s, c, 0]])
    q = np.array([[np.cos(steer), -np.sin(steer), 0], [np.sin(steer), np.cos(steer), 0], [0, 0, 1]])
    M = q @ M
    o = np.array([x, y, R]) - q @ [0, 0, 0]
    bag.put(o, M)
    n = 56
    w = width
    rb = rim + .004                                # where the tyre meets the metal
    # Outer wall, shoulder, tread with three grooves, inner wall. Heights run from 0 (outside) to -w.
    b = min(.012, w * .06)
    wall = [(rb, -.020), (rb + .006, -.008), (rb + (R - rb) * .33, .0), (rb + (R - rb) * .62, -.002), (R - .020, -.012), (R - .0065, -.026)]
    wall = wall[::-1]
    uvw = lambda P, N, g: np.stack([np.arctan2(P[:, 1], P[:, 0]) / 2 / np.pi % 1, np.clip((np.hypot(P[:, 0], P[:, 1]) - rb) / (R - rb), 0, 1)], -1)
    def ring(tile, prof, uv, crease=.75):
        # The angle runs on without a jump at the seam.
        def f(P, N, g):
            t = uv(P, N, g); t[:, 0] = 1 - g[:, 0] if tile == 'tyre' else g[:, 0]; return t      # the writing on the wall runs clockwise
        bag.turned(tile, prof, n, f, crease)
    ring('tyre', wall, uvw)
    g = .0075
    zs = [-.026]
    tread = [(R - .0065, -.026)]
    for k in (.24, .5, .76):
        z = -.026 - (w - .052) * k
        h = w * .022
        tread = tread[:]
        tread += [(R - .0008 * abs(k - .5) * 4, z + h), (R - g, z + h * .8), (R - g, z - h * .8), (R - .0008 * abs(k - .5) * 4, z - h)]
    tread += [(R - .0065, -w + .026)]
    tread = tread[::-1]
    ring('tread', tread, lambda P, N, t: np.stack([t[:, 0], np.clip(-P[:, 2] / w, 0, 1)], -1), .5)
    ring('tyre', [(R - .0065, -w + .026), (R - .03, -w + .008), (rb, -w + .012)][::-1], uvw)
    # Rim flange and barrel.
    f = -.014 if not st.get('deep') else -.02
    ring(st['tile'] if st.get('steel') or st.get('cast') else 'alloy', [(rim + .006, f - .008), (rim + .007, f), (rim + .002, f + .002), (rim - .010, f - .004), (rim - .014, f - .018)],
         lambda P, N, t: np.stack([t[:, 0], np.full(len(P), .97)], -1))
    ring('barrel', [(rim - .014, f - .018), (rim - .024, -w * .45), (rim - .030, -w + .03)], lambda P, N, t: np.stack([t[:, 0], np.clip(-P[:, 2] / w, 0, 1)], -1))
    bag.turned('under', [(rim - .029, -w + .03), (0, -w + .031)], 24)
    bag.turned('under', [(0, -w + .024), (rim * .6, -w + .020), (rb + .002, -w + .014)], 24)
    # Dish depth sets the clearance for the rotor behind the pressed steel face.
    if st.get('steel'):
        z = -.132 if st.get('deep') else -.076
        bag.turned('disc', [(rim*.73, z-.012), (rim*.73, z), (rim*.42, z)], 32)
        bag.turned('steel', [(rim*.42, z), (rim*.40, z+.012), (0, z+.012)], 24)
        bag.box('steel', (rim*.60, 0, z), (rim*.25, rim*.44, .035), .007)
    else:
        if bag.name in PERFORMANCE:
            # Machined edges on a ventilated rotor.
            for radius in (.53, .65, .71):
                bag.turned('satin', [(rim * radius, -w * .56 + .001), (rim * radius - .002, -w * .56 + .001)], 40)
        bag.turned('disc', [(rim * .74, -w + .05), (rim * .74, -w * .56), (rim * .40, -w * .56)], 40)
        bag.turned('steel', [(rim * .40, -w * .56), (rim * .38, -w * .40), (0, -w * .40)], 24)
        a = np.array([-1, 0]) if seed % 2 else np.array([1, 0])
        a = np.array([c * a[0] + s * a[1], -s * a[0] + c * a[1]])
        T = np.array([[a[0], -a[1], 0], [a[1], a[0], 0], [0, 0, 1.]])
        bag.box('caliper' if bag.name in PERFORMANCE else 'satin', (a[0] * rim * .62, a[1] * rim * .62, -w * .52), (rim * .26, rim * .55, .06), .012, 1, M=T)
    if not st.get('steel'):
        # Fine lathe lines on the disc and a machined step around the rim.
        bag.turned('satin',[(rim*.731,-w*.56+.0013),(rim*.715,-w*.56+.0013)],40)
        bag.turned('chrome',[(rim+.004,f+.0006),(rim+.001,f+.0028),(rim-.003,f+.0012)],56)
        if bag.name in PERFORMANCE:
            # Radial rows of drilled holes, set just ahead of the rotor surface.
            for d in range(22):
                for i in range(3):
                    theta=2*np.pi*d/22+i*.037
                    radius=rim*(.491+i*.092)
                    bag.put(o+M@[radius*np.cos(theta),radius*np.sin(theta),-w*.56+.0016],M)
                    bag.turned('gap',[(.0038,0),(0,0)],7)
            bag.put(o,M)
    if st.get('cast'):
        cast(bag, o, M, rim, w, st, width)
        return
    # The face.
    face = rim - .012
    deep = -.10 if st.get('deep') else -.045 if st.get('steel') else -.012
    if st.get('steel'):
        prof = np.array([(0, deep + .008), (rim * .28, deep + .008), (rim * .36, deep + .004), (rim * .47, deep - .012), (rim * .60, deep + .012), (rim * .78, deep + .010), (rim * .92, deep - .018), (rim, deep - .024)])
    elif st.get('trim'):
        prof = np.array([(0, .000), (rim * .25, .001), (rim * .5, -.001), (rim * .8, -.006), (rim, -.016)])
    else:
        prof = np.array([(0, deep - .014), (rim * .20, deep - .013), (rim * .36, deep - .010), (rim * .65, deep - .001), (rim * .88, deep - .002), (rim, deep - .012)])
    depth = sk.smooth(prof.tolist(), True)
    D = Disc(face, depth)
    # Disc gives (depth, a, b); bring it to local (a, b, depth).
    bag.put(o, M @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]))
    lines, regions = [], []
    holes = st['f'](rim)
    from shapes import centre_in, inside
    for h in holes:
        lines.append(('window', h, True)); regions.append((tuple(centre_in(h)), dict(tile='gap', drop=True)))
    t = np.linspace(0, 2 * np.pi, 65)[:-1]
    g = np.array([(r * np.cos(a), r * np.sin(a)) for r, k in ((.93, 48), (.8, 40), (.64, 32), (.5, 28), (.40, 24), (.31, 20), (.22, 14), (.12, 8)) for a in np.arange(k) * 2 * np.pi / k]) * rim
    g = g[~np.any([inside(g, h) for h in holes], axis=0)]
    regions.append(((face * .985 * np.cos(.02), face * .985 * np.sin(.02)), dict(tile=st['tile'], uv=lambda P, N, q: np.stack([np.arctan2(q[:, 1], q[:, 0]) / 2 / np.pi % 1, np.hypot(q[:, 0], q[:, 1]) / rim * .96], -1))))
    kinds = {'window': (0, .0035 if not st.get('steel') else .0022, .030 if not st.get('steel') else .006), 'rim': (0, .003, .012)}
    carve(D, lines, regions, bag, border=np.stack([np.cos(t), np.sin(t)], -1) * face, levels=g, step=.020, own_kinds=kinds, default=dict(tile=st['tile']))
    bag.put(o, M)
    z0 = float(depth(np.array([0.]))[0])
    if st.get('cap'):
        bag.turned('chrome', [(rim * .47, z0 - .012), (rim * .46, z0 + .008), (rim * .36, z0 + .026), (rim * .16, z0 + .036), (0, z0 + .038)], 36, crease=1.)
    elif st.get('deep'):
        bag.turned('steelrim', [(rim * .27, z0 - .01), (rim * .26, z0 + .05), (rim * .2, z0 + .065), (0, z0 + .067)], 24, lambda P, N, g: np.stack([g[:, 0], np.full(len(P), .3)], -1))
    else:
        bag.turned('trim' if st.get('steel') else 'satin', [(rim * .165, z0 - .006), (rim * .165, z0 + .004), (rim * .14, z0 + .007), (0, z0 + .009)], 24)
    k = st['nuts']
    for i in range(k):
        a = 2 * np.pi * (i + .5) / k
        r = .31 * rim if st.get('steel') else .255 * rim
        zz = float(depth(np.array([r]))[0])
        bag.put(o + M @ [r * np.cos(a), r * np.sin(a), zz], M)
        bag.turned('steel', [(.0105, -.004), (.0105, .009), (.007, .013), (0, .013)], 8)
    bag.put(o + M @ [rim * .91, 0, f - .005], M)
    bag.turned('rubber', [(.004, 0), (.004, .022), (.003, .024), (0, .024)], 8)
    bag.put()
