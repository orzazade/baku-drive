"""Group 5: on the big roads."""
import numpy as np
from math import cos, sin, pi, tau, radians
from shapes import Piece, turn, circle, lin, rounded
from textures import spot
from lights import square, POST, DARK
STEEL, BLACK, DKGREEN = 'a9adb0', '1d1f20', '1d3a30'


def beam(p, a, b, w, h, tint=STEEL, ends=False):
    """A square box beam in the plane of the arch, from a to b (x, z)."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b - a); n = np.array([-d[1], d[0]])*h/2; O = [a - n, b - n, b + n, a + n]; p.prism('StreetMetal', O, -w/2, w/2, 'y', tint)


def arch_frame(p, L, low=5.75, rows=(0, .62, 1.24, 1.86), t=.11):
    """Two posts and a ladder of four beams with cut corners, as on the airport road."""
    X = L/2; c = 1.0; top = low + rows[-1]
    for s in (-1, 1):
        x = s*X; p.box('StreetStone', (x - .45, -.45, -.5), (x + .45, .45, .12), '9d9a94', bevel=.03, skip='z'); p.box('StreetMetal', (x - .17, -.17, .10), (x + .17, .17, low + .1), STEEL); p.box('StreetMetal', (x - .30, -.30, .11), (x + .30, .30, .15), '8d9194')
        p.box('StreetMetal', (x - .22, -.22, low - .10), (x + .22, .22, low + .05), '969a9d'); p.prism('StreetMetal', [(x - s*.17, low - .10), (x - s*.17, low - .75), (x - s*.80, low - .10)][::1 if s < 0 else -1], -.06, .06, 'y', STEEL)
        beam(p, (x, low), (x, top - c*.62), .24, .26); beam(p, (x, top - c*.62 - .03), (x - s*c, top), .20, .22)
    for i, z in enumerate(rows): e = X - (0 if i < 3 else c - .05); p.box('StreetMetal', (-e, -.11, low + z - t), (e, .11, low + z + t), STEEL if i % 2 else 'b1b5b8')
    n = 6
    for i in range(1, n): x = -X + i*L/n; p.box('StreetMetal', (x - .08, -.085, low), (x + .08, .085, top), STEEL)
    # the way for the workers behind the boards
    p.box('StreetMetal', (-X + .2, .10, low + .06), (X - .2, .80, low + .10), '8a8e90'); p.box('StreetMetal', (-X + .2, .77, low + 1.05), (X - .2, .80, low + 1.09), STEEL); p.box('StreetMetal', (-X + .2, .77, low + .58), (X - .2, .80, low + .61), STEEL)
    for i in range(n + 1): x = -X + .22 + i*(L - .44)/n; p.box('StreetMetal', (x - .02, .765, low + .07), (x + .02, .805, low + 1.08), STEEL)


def lane_arch():
    p = Piece('LaneArch', 'Steel arch over one side of the airport road: speed and arrow for each of four lanes, board with news of the road; 17 m between the posts', limit=2500, hit=((-8.5, 0, 3.), (.9, .9, 6.))); L = 17.; arch_frame(p, L, 5.75, (0, .9, 1.8, 2.7), .15); p.about = dict(hit2=dict(middle=[8.5, 0, 3.0], size=[.9, .9, 6.0]), lanes=[-5.7, -1.9, 1.9, 5.7], clear=5.4)
    for x, k in zip((-5.7, -1.9, 1.9, 5.7), ('lane100', 'lane100', 'lane80', 'lane60')):
        p.box('StreetMetal', (x - .58, -.36, 5.55), (x + .58, -.10, 7.20), BLACK, bevel=.02); p.box('StreetScreen', (x - .54, -.366, 5.60), (x + .54, -.35, 7.15), 'ffffff', faces={'y': (spot(k), None, None)}, shift=(0, 0))
        p.box('StreetMetal', (x - .58, -.55, 7.20), (x + .58, -.12, 7.215), BLACK)
    p.box('StreetMetal', (-3.2, -.42, 7.28), (3.2, -.10, 8.74), BLACK, bevel=.02); p.box('StreetScreen', (-3.12, -.426, 7.34), (3.12, -.41, 8.68), 'ffffff', faces={'y': (spot('news1'), None, None)}, shift=(0, 0))
    for x in (-8.0, -4.2, 0., 4.2, 8.0): p.box('StreetMetal', (x - .02, .0, 8.4), (x + .02, .04, 9.75), STEEL)
    return p


def sign_arch():
    p = Piece('SignArch', 'Steel arch over one side of a big road with three boards that show the way; 15 m between the posts', limit=2500, hit=((-7.5, 0, 3.), (.9, .9, 6.))); L = 15.; arch_frame(p, L, 5.75, (0, .62, 1.24, 1.86)); p.about = dict(hit2=dict(middle=[7.5, 0, 3.0], size=[.9, .9, 6.0]), lanes=[-4.6, 0, 4.6], clear=5.4)
    for x, k in ((-4.6, 'way0'), (0., 'way2'), (4.6, 'way1')):
        p.box('StreetMetal', (x - 2.05, -.20, 5.52), (x + 2.05, -.14, 7.93), '8d9194'); p.box('StreetSigns', (x - 2.05, -.212, 5.52), (x + 2.05, -.195, 7.93), 'ffffff', faces={'y': (spot(k), None, None)})
        for q in (-1.2, 1.2): p.box('StreetMetal', (x + q - .05, -.145, 5.56), (x + q + .05, -.10, 7.90), STEEL)
    return p


def ad_column():
    p = Piece('AdColumn', 'Advertising column with a dome, dark green, three posters round it', limit=400); G = DKGREEN; n = 12
    p.lathe('StreetMetal', [(.74, -.05), (.74, .16), (.68, .20), (.66, .52), (.70, .56), (.66, .60)], n, G, sharp=30)
    for i in range(3):
        u = spot(('poster0', 'poster3', 'poster1')[i]); m = 4; a = [-pi/2 - pi/3 + i*tau/3 + j*tau/n for j in range(m + 1)]; R = .66
        for j in range(m): q, w = a[j], a[j + 1]; P = [(R*cos(q), R*sin(q), .60), (R*cos(w), R*sin(w), .60), (R*cos(w), R*sin(w), 2.60), (R*cos(q), R*sin(q), 2.60)]; N = [(cos(q), sin(q), 0), (cos(w), sin(w), 0), (cos(w), sin(w), 0), (cos(q), sin(q), 0)]; x0, x1 = [u[0] + (u[2] - u[0])*k/m for k in (j, j + 1)]; p.oriented('StreetSigns', P, N, [(x0, u[1]), (x1, u[1]), (x1, u[3]), (x0, u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff')
        with p.at(z=120*i - 150): p.box('StreetMetal', (R - .03, -.028, .57), (R + .025, .028, 2.64), G)
    p.lathe('StreetMetal', [(.66, 2.60), (.79, 2.66), (.80, 2.80), (.74, 2.86), (.62, 3.04), (.36, 3.22), (.10, 3.31), (.05, 3.42), (0, 3.56)], n, sharp=32, tints=[G]*4 + ['2a5144']*3 + ['b08a3a']*2); return p


def poster_case():
    p = Piece('PosterCase', 'Lit poster case of the pavement, 1.3 x 1.9 m, a poster on both sides, one foot', limit=400); F = '2b2e30'
    p.box('StreetStone', (-.42, -.26, -.06), (.42, .26, .05), '8f8c86', bevel=.01, skip='z'); p.box('StreetMetal', (-.24, -.07, .03), (.24, .07, .62), F); p.box('StreetMetal', (-.68, -.11, .60), (.68, .11, 2.62), F, bevel=.03)
    for s, k in ((0, 'poster1'), (180, 'poster2')):
        with p.at(z=s): p.box('StreetSigns', (-.58, -.116, .72), (.58, -.10, 2.48), 'ffffff', faces={'y': (spot(k), None, None)}); [p.box('StreetMetal', a, b, '53575a') for a, b in (((-.60, -.124, .69), (.60, -.10, .725)), ((-.60, -.124, 2.475), (.60, -.10, 2.51)), ((-.60, -.124, .72), (-.575, -.10, 2.48)), ((.575, -.124, .72), (.60, -.10, 2.48)))]
    p.box('StreetMetal', (-.62, -.08, 2.61), (.62, .08, 2.66), '53575a'); return p


def poster_lantern():
    p = Piece('PosterLantern', 'Black iron lantern of the avenues with a poster in it, on a stepped foot, a ball on top', limit=400); B = BLACK
    for w, a, b in ((.34, -.05, .09), (.26, .08, .20), (.13, .19, .42), (.24, .41, .50)): p.box('StreetMetal', (-w, -w*.8, a), (w, w*.8, b), B, bevel=.012, skip='z' if a < 0 else '')
    u = spot('poster0'); v = spot('poster3'); p.box('StreetSigns', (-.36, -.09, .60), (.36, .09, 1.86), 'ffffff', faces={'y': (u, None, None), 'Y': (v, None, None)})
    p.prism('StreetMetal', [(-.30, .50), (.30, .50), (.42, .62), (-.42, .62)], -.14, .14, 'y', B); p.prism('StreetMetal', [(-.42, 1.84), (.42, 1.84), (.46, 1.92), (.40, 2.0), (.18, 2.08), (-.18, 2.08), (-.40, 2.0), (-.46, 1.92)], -.15, .15, 'y', B)
    for x in (-.385, .385): p.box('StreetMetal', (x - .035, -.13, .60), (x + .035, .13, 1.86), B)
    p.lathe('StreetMetal', [(.06, 2.06), (.035, 2.12), (.07, 2.17), (.075, 2.22), (.05, 2.28), (0, 2.31)], 8, B); return p


def park_meter():
    p = Piece('ParkMeter', 'Pay machine for parking: dark pillar with a screen, keys and a small sun panel', limit=400)
    p.box('StreetMetal', (-.17, -.14, -.05), (.17, .14, .05), '3a3d40', skip='z'); p.box('StreetMetal', (-.14, -.11, .04), (.14, .11, 1.02), '2f4a78', bevel=.012); p.prism('StreetMetal', [(-.13, 1.0), (.13, 1.0), (.13, 1.62), (-.05, 1.62), (-.13, 1.46)], -.165, .165, 'x', '2b2f33')
    u = spot('meter'); p.box('StreetSigns', (-.12, -.136, 1.05), (.12, -.125, 1.43), 'ffffff', faces={'y': (u, None, None)}); u = spot('P'); p.box('StreetSigns', (-.09, -.118, .62), (.09, -.105, .80), 'ffffff', faces={'y': (u, None, None)})
    p.box('StreetMetal', (-.02, -.0, 1.60), (.02, .04, 1.80), '3a3d40')
    with p.at(x=22, at=(0, .02, 1.80)): p.box('StreetMetal', (-.15, -.11, -.012), (.15, .11, .012), '17263c')
    p.rod('StreetMetal', [(.10, .08, 1.60), (.10, .08, 1.90)], .006, 4, '1c1c1c'); return p


def park_sign():
    p = Piece('ParkSign', 'Parking sign with the plate for the paid hours, on a steel post', limit=400); p.rod('StreetSteel', [(0, 0, -.05), (0, 0, 2.95)], .028, 8, 'e6e8ea', caps=(False, True)); 
    for k, z0, z1, w in (('P', 2.28, 2.88, .30), ('pay', 1.86, 2.24, .29)): p.box('StreetSteel', (-w, -.045, z0), (w, -.033, z1), 'c9ccce'); p.box('StreetSigns', (-w, -.050, z0), (w, -.044, z1), 'ffffff', faces={'y': (spot(k), None, None)}); [p.box('StreetSteel', (-.045, -.036, z), (.045, .034, z + .03), 'c9ccce') for z in (z0 + .08, z1 - .11)]
    return p


def speed_camera():
    p = Piece('SpeedCamera', 'Black post with an arm of 2.6 m towards -X and two camera boxes, plate RADAR on the post', limit=400, hit=((0, 0, 2.5), (.3, .3, 5.))); square(p, 5.6, .16)
    p.prism('StreetMetal', [(-.045, 5.30), (.045, 5.30), (.045, 5.40), (-.045, 5.40)], -2.7, -.05, 'x', POST)
    for x, t in ((-2.45, 12), (-1.75, -8)):
        p.box('StreetMetal', (x - .02, -.02, 5.38), (x + .02, .02, 5.50), DARK)
        with p.at(z=t, x=8, at=(x, 0, 5.60)): p.box('StreetMetal', (-.13, -.30, -.12), (.13, .22, .12), BLACK, bevel=.012); p.box('StreetMetal', (-.15, -.40, .118), (.15, .18, .135), '3a3d3f'); p.box('StreetGlass', (-.10, -.306, -.09), (.10, -.295, .09), '1a2024')
    p.box('StreetMetal', (-.22, -.24, 1.5), (.22, -.06, 2.1), '7e8486', bevel=.012); p.box('StreetSigns', (-.30, -.10, 2.6), (.30, -.085, 3.2), 'ffffff', faces={'y': (spot('cam'), None, None)}); return p


def water_barrier():
    p = Piece('WaterBarrier', 'Water-filled plastic barrier, one red and one white, row of 2.4 m', 'run', 2.4, limit=400, hit=((0, 0, .4), (2.4, .5, .8))); O = [(.25, -.02), (.25, .14), (.13, .34), (.09, .76), (.06, .80), (-.06, .80), (-.09, .76), (-.13, .34), (-.25, .14), (-.25, -.02)]
    core = [(y*.80, z*.965 if z > .3 else z) for y, z in O]; g = .012; U = [(-1.2, 'd8d6d0', -1.2, -.6 - g), (0, 'c22a22', -.6 + g, .6 - g), (1.2, 'd8d6d0', .6 + g, 1.2)]
    def skin(o, x0, x1, c, caps):
        for k in range(len(o) - 1): (y0, z0), (y1, z1) = o[k], o[k + 1]; p.poly('StreetMetal', [(x0, y1, z1), (x0, y0, z0), (x1, y0, z0), (x1, y1, z1)][::-1], None, c, (.2, .1))
        for x, s, on in ((x0, -1, caps[0]), (x1, 1, caps[1])):
            if on: p.oriented('StreetMetal', [(x, *q) for q in o], [(s, 0, 0)]*len(o), o, [(0, 1, 8), (0, 8, 9), (1, 2, 7), (1, 7, 8), (2, 3, 6), (2, 6, 7), (3, 4, 5), (3, 5, 6)], c)
    for i, (_, c, x0, x1) in enumerate(U): skin(O, x0, x1, c, (i > 0, i < 2))
    skin(core, -.7, -.5, '5a5854', (False, False)); skin(core, .5, .7, '5a5854', (False, False))
    for x in (-1.2 + .30, 0, 1.2 - .30):
        c = 'c22a22' if x == 0 else 'd8d6d0'
        for s in (-1, 1): p.prism('StreetMetal', [(x - .11, .30), (x + .11, .30), (x + .08, .66), (x - .08, .66)], *sorted((s*.07, s*.145)), 'y', c)
        p.box('StreetMetal', (x - .05, -.04, .79), (x + .05, .04, .83), '3a3a38')
    return p


def works_fence():
    p = Piece('WorksFence', 'Steel fence of road works and events, 2.3 m with its feet, row of 2.4 m', 'row', 2.4, limit=400, hit=((0, 0, .55), (2.4, .1, 1.1))); c = 'b9bdbf'; r = .017
    p.rod('StreetMetal', [(-1.14, 0, .16), (-1.14, 0, .96), (-1.10, 0, 1.06), (-1.0, 0, 1.10), (1.0, 0, 1.10), (1.10, 0, 1.06), (1.14, 0, .96), (1.14, 0, .16)], r, 6, c); p.rod('StreetMetal', [(-1.14, 0, .20), (1.14, 0, .20)], r, 5, c, caps=(False, False))
    for i in range(17): x = -1.02 + i*.1275; p.rod('StreetMetal', [(x, 0, .20), (x, 0, 1.095)], .0065, 3, c, caps=(False, False))
    for x in (-.85, .85): p.rod('StreetMetal', [(x, -.28, -.02), (x, -.22, .03), (x, -.03, .20), (x, .03, .20), (x, .22, .03), (x, .28, -.02)], r*.9, 4, c)
    return p


def works_sign():
    p = Piece('WorksSign', 'Road works: limit 30 and the digging man on one stand with an orange lamp, stones on its feet', limit=400); g = '8a5a3a'; p.rod('StreetMetal', [(0, 0, .02), (0, 0, 2.10)], .02, 6, g)
    for t in (20, 140, 260): p.rod('StreetMetal', [(0, 0, .16), (.42*cos(radians(t)), .42*sin(radians(t)), -.02)], .014, 4, g)
    u = spot('thirty', 1); n = 18; a = np.arange(n)/n*tau; R = .31; O = [(R*cos(q), 1.66 + R*sin(q)) for q in a]; uv = lambda o: np.array([(u[0] + (u[2] - u[0])*(.5 + .5*x/R), u[1] + (u[3] - u[1])*(.5 + .5*(z - 1.66)/R)) for x, z in o]); p.prism('StreetSigns', O, -.040, -.026, 'y', 'ffffff', caps_uv=uv)
    d = spot('dig', 1); T = [(-.40, .68), (.40, .68), (0, 1.36)]; tv = lambda o: np.array([(d[0] + (d[2] - d[0])*(.5 + x/.80), d[1] + (d[3] - d[1])*(z - .68)/.70) for x, z in o]); p.prism('StreetSigns', T, -.038, -.025, 'y', 'ffffff', caps_uv=tv)
    with p.at(x=90, at=(0, .05, 2.17)): p.lathe('StreetMetal', [(0, -.04), (.08, -.03), (.095, 0), (.095, .07), (.08, .10), (0, .115)], 10, 'e8801c', sharp=40)
    for t in (20, 140): 
        with p.at(z=t + 20, at=(.34*cos(radians(t)), .34*sin(radians(t)), 0)): p.box('StreetStone', (-.18, -.09, -.02), (.18, .09, .10), 'c9b48c', bevel=.012, skip='z')
    return p


def lane_post():
    p = Piece('LanePost', 'Orange plastic post that parts lanes, 75 cm, bends when hit', limit=400, hit=None); p.lathe('StreetMetal', [(.12, -.02), (.12, .02), (.05, .045), (.04, .06), (.038, .30), (.038, .37), (.038, .48), (.038, .55), (.038, .71), (.03, .745), (0, .75)], 9, sharp=40, tints=['2a2a2a']*3 + ['e2571c']*1 + ['e2571c', 'f1f0ea', 'e2571c', 'f1f0ea', 'e2571c', 'e2571c', 'e2571c']); return p


def bend_board(way):
    """Sign 1.34 of the bends: one white arrow head on red, 1.2 x 0.6 m, in a white rim, on two posts. way 1 points to the right of the driver, -1 to the left."""
    side = 'Right' if way > 0 else 'Left'; p = Piece('BendBoard' + side, f'Red board with one white arrow head for sharp bends, points to the {side.lower()}, 1.2 x 0.6 m on two posts; row of 1.3 m', 'row', 1.3, limit=400, hit=((0, 0, .8), (1.2, .12, 1.6))); W, z0, z1 = .60, .92, 1.52; m = (z0 + z1)/2
    def plate(w, h, r, a, b, tint):
        O = [(sx*(w - r) + r*cos(q), m + sz*(h - r) + r*sin(q)) for sx, sz, q0 in ((1, -1, -pi/2), (1, 1, 0), (-1, 1, pi/2), (-1, -1, pi)) for q in (q0, q0 + pi/4, q0 + pi/2)]; p.prism('StreetMetal', O, a, b, 'y', tint)
    plate(W, .30, .035, -.050, -.034, 'e9e9e5'); plate(W - .022, .278, .022, -.053, -.049, 'bf1a1f')
    h, t, d = .245, .27, .26; x = -(t + d)/2; O = [(x, m - h), (x + t, m - h), (x + t + d, m), (x + t, m + h), (x, m + h), (x + d, m)]; p.prism('StreetMetal', [(way*a, b) for a, b in O][::way], -.056, -.052, 'y', 'f1f1ed')
    for q in (-.38, .38):
        p.rod('StreetSteel', [(q, 0, -.08), (q, 0, z1 + .04)], .030, 8, 'c9cccd', caps=(False, True))
        for z in (z0 + .10, z1 - .13): p.box('StreetSteel', (q - .05, -.036, z), (q + .05, .036, z + .035), 'b4b8ba')
        p.box('StreetStone', (q - .13, -.13, -.10), (q + .13, .13, .02), '94918b', bevel=.01, skip='z')
    return p


def bend_right(): return bend_board(1)


def bend_left(): return bend_board(-1)


def bin_(p, x, y, t, tint):
    """A plastic container of 1.1 cubic metres on wheels, its lid slightly open or shut."""
    with p.at(z=t, at=(x, y, 0)):
        lo, hi, z0, z1 = .56, .66, .16, 1.12; d0, d1 = .42, .53; B = [(-lo, -d0, z0), (lo, -d0, z0), (lo, d0, z0), (-lo, d0, z0)]; T = [(-hi, -d1, z1), (hi, -d1, z1), (hi, d1, z1), (-hi, d1, z1)]; M = 'StreetMetal'
        for i in range(4): j = (i + 1) % 4; p.poly(M, [B[i], B[j], T[j], T[i]], None, tint)
        p.poly(M, B[::-1], None, tint); p.box(M, (-hi - .03, -d1 - .03, z1 - .05), (hi + .03, d1 + .03, z1 + .01), tint)
        for q in (-.36, -.12, .12, .36): p.prism(M, [(-d0 - .02, .24), (-d0 + .05, .24), (-d1 + .05, 1.06), (-d1 - .02, 1.06)], q - .022, q + .022, 'x', tint)
        p.prism(M, [(-d1 - .03, z1), (d1 + .02, z1), (d1 + .02, z1 + .05), (.18, z1 + .22), (-.18, z1 + .22), (-d1 - .03, z1 + .05)], -hi - .02, hi + .02, 'x', lin(tint)*.8)
        for q in (-.45, .45):
            for e in (-.32, .32):
                with p.at(y=90, at=(q, e, .08)): p.lathe(M, [(0, -.025), (.08, -.022), (.08, .022), (0, .025)], 8, '1d1d1d', sharp=30)
        for q in (-hi - .02, hi + .02):
            with p.at(y=90, at=(q, 0, .98)): p.lathe(M, [(0, -.05), (.025, -.05), (.025, .05), (0, .05)], 6, '4a4d4c', sharp=30)


def bin_place():
    p = Piece('BinPlace', 'Place for three rubbish containers: limestone screen on three sides with a stone cap, concrete floor', limit=2500, hit=((0, .0, .8), (5.2, 2.0, 1.6))); W, D, H = 2.6, .95, 1.45; A = 'StreetAshlar'
    p.box('StreetStone', (-W + .1, -D - .25, -.20), (W - .1, D - .1, .04), '8f8b85', bevel=.015, skip='z')
    for (x0, y0), (x1, y1) in (((-W, D - .20), (W, D)), ((-W, -D), (-W + .20, D - .20)), ((W - .20, -D), (W, D - .20))): e = .0 if y0 > 0 else .002; p.box(A, (x0, y0, -.35), (x1, y1 - e, H), 'fbf4e6', skip='z'); 
    for (x0, y0), (x1, y1) in (((-W - .04, D - .24), (W + .04, D + .04)), ((-W - .04, -D - .04), (-W + .24, D - .24)), ((W - .24, -D - .04), (W + .04, D - .24))): p.box('StreetStone', (x0, y0, H - .01), (x1, y1 - (0 if y0 > 0 else .003), H + .07), 'd6c9ae', bevel=.012)
    bin_(p, -1.52, .02, 3, '3f7a4c'); bin_(p, .02, -.06, -2, '3a7146'); bin_(p, 1.50, .03, 5, '46605a')
    p.box('StreetStone', (-.78, -1.02, .03), (-.50, -.87, .20), 'a9845a', skip='z'); p.box('StreetMetal', (.70, -1.12, .03), (.98, -.86, .34), '26282a', bevel=.06); return p


PIECES = [ad_column, poster_case, poster_lantern, lane_arch, sign_arch, park_meter, park_sign, speed_camera, water_barrier, works_fence, works_sign, lane_post, bin_place, bend_right, bend_left]
