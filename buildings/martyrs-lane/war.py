"""The memorial to the Turkish soldiers, the memorial stone to the British soldiers, the sign and the torch at the entrance of the alley.
On the soldiers' plaques and stones no names stand; dates and dedications as on the photos."""
import bpy, os
import numpy as np
from math import sin, cos, pi, tau, hypot
from laid import Piece, turn, skin, lin
import cut

RED, GREY, PINK, SAND, WARM = '7d4038', 'a9a69f', 'c6b196', 'd9bd88', 'd8c9a6'
FONT = None


def letters(p, mat, text, at, size, tint, deep=.012, wide=None, serif=True, bold=.0, track=1.04, slant=None):
    """Standing letters on a wall that looks to -y: `at` is the middle of the line at its foot. slant: 4x4 for another place."""
    global FONT
    if FONT is None: FONT = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Inter.woff2'))
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = FONT; c.size = size/.727; c.align_x = 'CENTER'; c.extrude = deep/2; c.offset = bold; c.space_character = track; c.resolution_u = 3 if size > .1 else 2 if size > .04 else 1; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); V = np.array([v.co[:] for v in m.vertices]); F = np.array([t.vertices[:] for t in m.loop_triangles]); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    k = min(1., wide/np.ptp(V[:, 0])) if wide else 1.; K, j = np.unique(np.round(V, 5), axis=0, return_inverse=True); F = j.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; W = np.stack([K[:, 0]*k, -K[:, 2] + deep/2 - deep, K[:, 1]*k], 1)
    with p.at(slant if slant is not None else turn(at=at)): skin(p, mat, W + (np.array(at) if slant is not None else 0), F, tint)


def moon(p, mat, at, r, tint, t=.02, star=True, slant=None):
    """Crescent and five-pointed star, standing off a wall that looks to -y: the horns look up, the star over them."""
    a = np.linspace(-1.16*pi, .16*pi, 22) + 0; out = [(r*cos(q), r*sin(q)) for q in a]; b = np.linspace(.10*pi, -1.10*pi, 20); i = [(.80*r*cos(q), .17*r + .80*r*sin(q)) for q in b]
    with p.at(slant if slant is not None else turn(at=at)):
        P = out + i; p.prism(mat, P, -t, .004, 'y', tint)
        if star: S = [((.36, .15)[k % 2]*r*cos(k*pi/5 + pi/2), .98*r + (.36, .15)[k % 2]*r*sin(k*pi/5 + pi/2)) for k in range(10)]; p.prism(mat, S, -t, .004, 'y', tint)


def eight(w, d, c): return [(-w, -d + c), (-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c)]


def taper(p, mat, A, B, z0, z1, tint, caps=(True, True), n=1):
    """A straight-sided body between two outlines with as many corners."""
    A, B = np.array(A), np.array(B); m = len(A)
    for k in range(n):
        a, b = A + (B - A)*k/n, A + (B - A)*(k + 1)/n; u, v = z0 + (z1 - z0)*k/n, z0 + (z1 - z0)*(k + 1)/n
        for i in range(m): j = (i + 1) % m; p.poly(mat, [(*a[i], u), (*a[j], u), (*b[j], v), (*b[i], v)], tint=tint)
    if caps[0]: p.poly(mat, [(*q, z0) for q in A][::-1], tint=tint)
    if caps[1]: p.poly(mat, [(*q, z1) for q in B], tint=tint)


def desk(p, P, Q, t, tint, foot, dark='6f675b'):
    """A leaning stone slab on a dark set-back foot. P: outline of its top on the ground (against the clock), Q: height of each corner, foot: how far the foot stands back."""
    n = len(P); c = np.mean(P, 0); top = [(*a, z) for a, z in zip(P, Q)]; low = [(x, y, z - t) for x, y, z in top]; p.poly('Granite', top, tint=tint); p.poly('Granite', low[::-1], tint=tint)
    for i in range(n): j = (i + 1) % n; p.poly('Granite', [low[i], low[j], top[j], top[i]], tint=tint)
    B = [tuple(np.array(a) + (c - np.array(a))/np.linalg.norm(c - np.array(a))*foot) for a in P]; A_ = np.linalg.lstsq(np.column_stack([np.array(P), np.ones(n)]), np.array(Q), rcond=None)[0]; h = [float(np.dot(A_, (*b, 1))) - t + .01 for b in B]
    for i in range(n): j = (i + 1) % n; p.poly('Granite', [(*B[i], -3.), (*B[j], -3.), (*B[j], h[j]), (*B[i], h[i])], tint=dark)


def TurkishMemorial():
    p = Piece('TurkishMemorial', "Memorial to the Turkish soldiers of 1918: eight-sided shaft of polished red granite, 7 m, on three steps between leaning slabs", limit=30000, seed=31)
    for i in range(3): p.box('Granite', (-1.22 - .0*i, -2.55 + i*.34, -3. if i == 0 else i*.15 - .02), (1.22, -1.5, (i + 1)*.15), GREY, bevel=.006)
    p.prism('Granite', [(-1.24, -1.55), (1.24, -1.55), (2.1, -.8), (2.1, .8), (1.24, 1.7), (-1.24, 1.7), (-2.1, .8), (-2.1, -.8)], -3., .45, 'z', GREY)
    for e in (-1, 1):
        for f in (-1, 1):
            P = [(e*1.27, f*2.62), (e*4.45, f*2.62), (e*3.0, f*1.05), (e*1.27, f*1.05)]; Q = [.34, .34, .92, .92]; k = e*f
            P, Q = (P, Q) if k < 0 else (P[::-1], Q[::-1]); desk(p, P, Q, .11, PINK, .42)
    w, d, c = 1.10, .93, .48; low = eight(w, d, c); high = eight(.47, .42, .235); z0, z1, zj = .45, 7.0, 2.42; at = lambda z: np.array(low)*(1 - (z - z0)/(z1 - z0)) + np.array(high)*(z - z0)/(z1 - z0)
    p.prism('Polished', [tuple(q*1.05) for q in at(z0)], .43, .53, 'z', RED); a, b = at(z0)*1.0, at(zj)*1.0; k = lambda q, o: q*(1 + o/np.linalg.norm(q, axis=1)[:, None]); taper(p, 'Polished', k(a, .02), k(b, .055), .5, zj, RED, n=2)
    for u, v in ((zj - .02, 4.87), (4.885, 6.985)): taper(p, 'Polished', at(u), at(v), u, v, RED, n=2)
    taper(p, 'Polished', at(4.86)*.985, at(4.90)*.985, 4.86, 4.90, 'd9cfc4'); taper(p, 'Polished', at(6.985)*.97, at(7.03)*.97, 6.98, 7.03, RED)
    lean = lambda z, o=0.: turn(x=np.degrees(np.arctan((d - .42)/(z1 - z0)))*-1, at=(0, at(z)[1][1] - o, z)); moon(p, 'Marble', None, .23, 'f4f1ea', slant=lean(2.98))
    # the plate with the dedication in front; its long text is a field of fine lines, the last two lines can be read
    s = turn(x=-4.0, at=(0, -d - .015, .53))
    with p.at(s):
        p.box('Polished', (-.60, -.055, -.05), (.60, .05, 1.84), RED, bevel=.006); r = p.r; z = 1.70
        for n in (12, 10, 8):
            for i in range(n):
                L = r.uniform(.30, .50); x = -L
                while x < L: q = r.uniform(.03, .11); p.box('Marble', (x, -.0585, z - .020), (min(x + q, L), -.054, z), 'b98f82', skip='Y'); x += q + .016
                z -= .040
            z -= .045
    letters(p, 'Marble', 'RUHLARI ŞAD OLSUN', (0, -.055, .20), .052, 'ead9d0', .006, 1.0, slant=s); letters(p, 'Marble', '15 EYLÜL 1999', (0, -.055, .10), .052, 'ead9d0', .006, 1.0, slant=s); return p


def TurkishWall():
    p = Piece('TurkishWall', 'leaning granite wall round the Turkish memorial, 4 m, with a row of dark plaques (crescent and star, no names)', 'run', 4., limit=9000, seed=32, hit=((0, .1, .5), (4, 1.5, 1.))); H = 2.; O = [(-.62, .36), (.72, .98), (.80, .98), (.80, .84), (.70, .84), (-.62, .24)]
    n = 16
    for i in range(n): a, b = -H + i*4/n, -H + (i + 1)*4/n; p.prism('Granite', O, a + .004*(i > 0), b - .004*(i < n - 1), 'x', PINK, caps=(i > 0, i < n - 1))
    p.prism('Granite', [(-.59, .34), (.70, .94), (.70, .86), (-.59, .26)], -H, H, 'x', '6b5f52', caps=(False, False)); p.prism('Granite', [(-.22, -3.), (.62, -3.), (.62, .86), (-.22, .45)], -H, H, 'x', '7b7165', caps=(False, False)); tilt = np.degrees(np.arctan2(.62, 1.34))
    for i in range(9):
        x = (i - 4)*4/9
        with p.at(turn(x=tilt - 90, at=(x, -.02, .36 + .60*.62/1.34 + .002))): p.box('Marble', (-.150, -.014, -.215), (.150, .02, .215), 'd9d6cf'); p.box('Polished', (-.140, -.018, -.205), (.140, .0, .205), '17191d'); moon(p, 'Marble', (0, -.017, .055), .075, 'efece4', .004)
    return p


def flagpole(p):
    """A pole of 8 m. The cloth is a small flag of flag-pole/, which the game moves (flag-pole/places.json)."""
    p.lathe('Steel', [(0, -1.5), (.055, -1.5), (.055, 0), (.055, .02), (.05, 2.5), (.036, 7.9), (.030, 7.98), (0, 8.0)], 12, 'c6cacf'); p.lathe('Iron', [(0, -.2), (.16, -.2), (.16, .015), (.06, .03), (0, .03)], 14, '8d9094', sharp=20)
    with p.at(at=(0, 0, 8.07)): p.blob('Gilt', (.05, .05, .06), 10, 7, 'ffd070')


def FlagTurkey(): p = Piece('FlagTurkey', 'pole of 8 m for the flag of Turkey', limit=4000, seed=33, hit=((0, 0, 1.5), (.2, .2, 3.))); flagpole(p); return p
def FlagAzerbaijan(): p = Piece('FlagAzerbaijan', 'pole of 8 m for the flag of Azerbaijan', limit=4000, seed=34, hit=((0, 0, 1.5), (.2, .2, 3.))); flagpole(p); return p


def BritishMemorial():
    p = Piece('BritishMemorial', 'Memorial stone to the British soldiers of 1918 and 1919: a plain wall of pale limestone, 3 m wide, on a foot of shell stone', limit=60000, seed=35); r = p.r; W = 1.5; M = 'Granite'
    # foot: shell limestone full of small holes, eight blocks
    x = -W - .015; cuts = np.r_[0, np.cumsum(r.uniform(.8, 1.2, 8))]; cuts = cuts/cuts[-1]*3.03
    for a, b in zip(cuts[:-1], cuts[1:]):
        n, m = 25, 19; H = r.random((m, n)); H = np.where(H < .13, r.uniform(.006, .016, (m, n)), r.uniform(0, .003, (m, n))); G = np.array([[(x + a + .002 + (b - a - .004)*u, -.366 + (H[i, j] if 0 < i < m - 1 and 0 < j < n - 1 else .022), -.02 + .345*v) for j, u in enumerate(np.linspace(0, 1, n))] for i, v in enumerate(np.linspace(0, 1, m))])
        p.grid(M, G, 'b3a585', tints=(lin('c0b08c')*r.uniform(.88, 1.06)*np.where(H > .005, .62, 1.)[..., None])); p.box(M, (x + a + .002, -.350, -3.), (x + b - .002, .36, .325), 'a89e89')
    tone = lambda: lin(WARM)*r.uniform(.94, 1.04)
    for z0, z1, q in ((.32, .53, (-W, -.52, .47, W)), (.533, 1.757, (-W, W)), (1.76, 1.985, (-W, -.9, .12, .82, W))):
        for a, b in zip(q[:-1], q[1:]): p.box(M, (a + .0012, -.34, z0), (b - .0012, .34, z1), tone(), bevel=.004)
    for a, b in ((-W - .02, -.4), (-.397, .62), (.623, W + .02)): p.box(M, (a, -.36, 1.982), (b, .36, 2.06), tone(), bevel=.008)
    x0, x1, z0, z1 = -1.24, 1.24, .55, 1.74
    for a, b, c, d in ((x0 - .03, x1 + .03, z1, z1 + .03), (x0 - .03, x1 + .03, z0 - .03, z0), (x0 - .03, x0, z0, z1), (x1, x1 + .03, z0, z1)): p.box(M, (a, -.355, c), (b, -.33, d), 'c0b7a4', bevel=.006)
    q = (x0, -.42, .41, x1)
    for a, b in zip(q[:-1], q[1:]): p.box(M, (a + .003, -.350, z0 + .003), (b - .003, -.33, z1 - .003), lin('cfc1a0')*r.uniform(.97, 1.03), bevel=.003)
    for a in (x0 + .05, -.42, .41, x1 - .05):
        for z in (z0 + .05, z1 - .05):
            with p.at(turn(at=(a, -.35, z))): p.blob('Bronze', (.010, .007, .010), 7, 5, '6d5a35')
    ink = '575144'; say = lambda t, x, z, s, w: letters(p, M, t, (x, -.3496, z), s, ink, .0022, w)
    for t, z, s in (('1918 - 1919', 1.52, .068), ('THOSE HONOURED HERE', 1.30, .046), ('DIED IN THE SERVICE OF', 1.222, .046), ('THEIR COUNTRY AND LIE', 1.144, .046), ('BURIED IN AZERBAIJAN', 1.066, .046), ('THEIR NAME LIVETH', .90, .046), ('FOR EVERMORE', .822, .046)): say(t, -.005, z, s, .78)
    # the side panels: the regiments can be read; where the names of the fallen stand there are only fine lines
    for c, L in ((-.83, (('ROYAL NAVY', 2), ('ROYAL MARINE LIGHT INF', 2), ('ROYAL FIELD ARTILLERY', 2), ('ROYAL ENGINEERS', 2), ('ROYAL WARWICKSHIRE REGT', 5), ('GLOUCESTERSHIRE REGIMENT', 2), ('WORCESTERSHIRE REGIMENT', 8))), (.825, (('NORTH STAFFORDSHIRE REGT', 13), ('SEAFORTH HIGHLANDERS', 2), ('CAMERON HIGHLANDERS', 2), ('MACHINE GUN CORPS (MOTORS)', 2), ('ROYAL ARMY SERVICE CORPS', 2), ('84TH PUNJABIS', 2)))):
        z = 1.665
        for t, n in L:
            say(t, c, z, .036, .72); z -= .028
            for i in range(n):
                for u in ((-.20, .20) if n > 2 else (0,)):
                    w = r.uniform(.07, .13); a = c + u - w
                    while a < c + u + w: q = r.uniform(.015, .05); p.box(M, (a, -.3508, z - .0045), (min(a + q, c + u + w), -.3492, z + .0045), '857d6b', skip='Y'); a += q + .010
                z -= .0225
            z -= .026
    return p


def AlleySign():
    p = Piece('AlleySign', 'Sign wall at the entrance: gilded ŞƏHİDLƏR XİYABANI between twin columns, cornice with small niches, a trough of flowers', limit=60000, seed=36); W = 3.35; r = p.r; import lane
    p.box('Limestone', (-W + .1, .02, -3.), (W - .1, .62, 2.62), SAND); p.box('Limestone', (-W, -.30, -3.), (W, .66, .28), SAND, bevel=.012); p.box('Limestone', (-W, -.22, .27), (W, .5, .98), SAND, bevel=.01)
    p.box('Limestone', (-W - .04, -.27, .97), (W + .04, .55, 1.06), 'e0c591', bevel=.015)
    p.box('Limestone', (-W + .02, -.24, 2.42), (W - .02, .64, 2.72), SAND, bevel=.008); lane.hanging(p, -W + .02, W - .02, 36, -.243, 2.72, 'Limestone', 'dfc48f', 1., ends=True); p.box('Limestone', (-W + .02, -.24, 2.70), (W - .02, .6, 3.03), SAND); p.box('Limestone', (-W - .10, -.46, 3.02), (W + .10, .74, 3.13), 'e0c591', bevel=.018)
    for e in (-1, 1):
        for x in (2.62, 3.02):
            with p.at(at=(e*x, -.06, 1.05)):
                p.box('Limestone', (-.17, -.17, 0), (.17, .17, .07), SAND, bevel=.01); p.lathe('Limestone', [(.0, .06), (.155, .06), (.165, .09), (.155, .12), (.125, .135), (.135, .16), (.115, .18), (.108, .20), (.098, 1.08), (.112, 1.09), (.112, 1.115), (.10, 1.13), (0, 1.13)], 8, SAND, sharp=20, start=pi/8)
                for i, (h, q) in enumerate(((1.12, .105), (1.17, .13), (1.23, .155), (1.29, .17))): p.prism('Limestone', [(q*(1 + .10*(k % 2))*cos(k*tau/16), q*(1 + .10*(k % 2))*sin(k*tau/16)) for k in range(16)], h, h + .065, 'z', 'e0c591')
                p.box('Limestone', (-.18, -.18, 1.345), (.18, .18, 1.39), SAND, bevel=.006)
        p.box('Polished', (e*3.0 - .22, -.232, .42), (e*3.0 + .22, -.20, .80), '14161a'); [p.box('Limestone', (e*3.0 + a, -.245, c), (e*3.0 + b, -.2, d), 'e0c591', bevel=.006) for a, b, c, d in ((-.27, .27, .80, .85), (-.27, .27, .37, .42), (-.27, -.22, .42, .80), (.22, .27, .42, .80))]
    # carved field with the name
    p.box('Limestone', (-1.58, -.02, 1.14), (1.58, .03, 2.30), 'd2b47d', bevel=.006); [p.box('Limestone', (a, -.05, c), (b, .02, d), 'e0c591', bevel=.008) for a, b, c, d in ((-1.62, 1.62, 2.29, 2.335), (-1.62, 1.62, 1.105, 1.15), (-1.62, -1.575, 1.15, 2.29), (1.575, 1.62, 1.15, 2.29))]
    for i in range(36):
        for j in range(12):
            x, z = -1.53 + i*.0874, 1.19 + j*.0965
            if abs(x) < 1.24 and 1.31 < z < 2.13: continue
            with p.at(turn(y=45*(i + j), at=(x, -.021, z))): p.prism('Limestone', [(.040, 0), (.012, .012), (0, .040), (-.012, .012), (-.040, 0), (-.012, -.012), (0, -.040), (.012, -.012)], -.010, .004, 'y', 'e6cd9a')
    p.box('Limestone', (-1.28, -.035, 1.29), (1.28, .0, 2.15), 'd8bb84', bevel=.01); letters(p, 'Gilt', 'ŞƏHİDLƏR', (0, -.034, 1.775), .30, 'ffc95a', .05, 2.3, bold=.002, track=1.22); letters(p, 'Gilt', 'XİYABANI', (0, -.034, 1.375), .30, 'ffc95a', .05, 2.3, bold=.002, track=1.22)
    # the trough with flowers
    p.box('Limestone', (-2.45, -.92, -3.), (2.45, -.2, .30), SAND, bevel=.01); p.box('Limestone', (-2.38, -.86, .28), (2.38, -.2, .90), SAND, bevel=.008); p.box('Limestone', (-2.46, -.94, .89), (2.46, -.2, .97), 'e0c591', bevel=.012); p.box('Leaf', (-2.3, -.80, .95), (2.3, -.26, .985), '2b2417')
    for i in range(900):
        x, y = r.uniform(-2.25, 2.25), r.uniform(-.76, -.30); h = r.uniform(.04, .16)
        with p.at(turn(z=r.uniform(0, 360), x=r.uniform(-25, 25), at=(x, y, .97 + h*.5))): p.blob('Leaf' if i % 5 < 3 else 'Petals', (.05, .045, h*.6) if i % 5 < 3 else (.044, .044, .026), 6, 3, ('41582a', '51692f', '384d25')[i % 3] if i % 5 < 3 else ('e6b81e', 'efe9dc', '8d1f3c', 'e6b81e')[i % 4], rough=.35)
    return p


def TorchColumn():
    p = Piece('TorchColumn', 'Steel column of 11 m with a bronze bowl; its fire is a part of its own', limit=4000, seed=37, hit=((0, 0, 1.5), (.7, .7, 3.)))
    p.lathe('Limestone', [(0, -3.), (.62, -3.), (.62, .30), (.58, .34), (0, .34)], 24, SAND, sharp=20); z = [.33, 3.1, 5.9, 8.7, 10.55]
    for i in range(4): a, b = .30 - .028*i, .30 - .028*(i + 1); p.lathe('Steel', [(0, z[i]), (a, z[i]), (b + .012, z[i + 1] - .03), (b + .03, z[i + 1] - .025), (b + .03, z[i + 1]), (0, z[i + 1])], 24, 'b9bec4', sharp=20)
    p.lathe('Bronze', [(0, 10.5), (.22, 10.5), (.30, 10.56), (.62, 10.68), (.84, 10.80), (.90, 10.90), (.86, 10.98), (.76, 11.0), (.70, 10.96), (.30, 10.86), (0, 10.84)], 32, '8d7444', sharp=35); return p


def TorchFire():
    import flame
    p = Piece('TorchFire', 'The fire in the bowl of TorchColumn, material Flame, on the same spot', hit=None, limit=6000, seed=38); p.about = {'hangs': True}
    with p.at(at=(0, 0, 10.9 - .72)): flame.fire(p)
    return p


PIECES = [TurkishMemorial, TurkishWall, FlagTurkey, FlagAzerbaijan, BritishMemorial, AlleySign, TorchColumn, TorchFire]
