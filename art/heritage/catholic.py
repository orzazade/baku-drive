"""The Catholic church of the Immaculate Conception (Paolo Ruggero, 2007): a steep stone roof like a tent with a glass gable to the yard, a slab of a bell
tower on legs with rows of slits, a stone block that carries a tall Mary, and a long wall with a hanging roof beside the yard."""
from old import *
wall_, light_, roof_, pave = ('e0c48e', STONE), ('ead3a3', STONE), ('e3cba0', STONE), ('cfa586', STONE)
conc, iron, wood_, red, brass = 'e6dcc6', '35332f', '9a7446', '7d1f26', 'd9b45a'
glass_, dusk = ('5d8785', PANE), ('4a565a', PANE)
S, N, A = -46.4, -32.4, -39.4                            # the nave's south side, north side, middle line
G0, G1, EAVE, TOP = 4.3, 36.2, 6.7, 19.6                 # its west gable, east end, foot and ridge of the roof

def nave():
    h = (N - S)/2; t = 1.05; rise = TOP - EAVE; sl = hypot(h, rise)
    with frame(G0, A, -pi/2):                            # the west gable, seen from the yard: x to the right is south
        inner = lambda z: (h - t)*(1 - (z - EAVE)/(rise - 1.9)); zt = EAVE + rise - 1.9
        plate(glass_, [(-(h - t), EAVE), (h - t, EAVE), (0, zt)], .75); m.face(light_, (-h, 0, EAVE), (-(h - t), 0, EAVE), (0, 0, zt), (0, 0, TOP)); m.face(light_, (h - t, 0, EAVE), (h, 0, EAVE), (0, 0, TOP), (0, 0, zt))
        m.face(conc, (-(h - t), 0, EAVE), (-(h - t), .75, EAVE), (0, .75, zt), (0, 0, zt)); m.face(conc, (h - t, .75, EAVE), (h - t, 0, EAVE), (0, 0, zt), (0, .75, zt))
        for i in range(1, 8):                               # joints in the stone frame
            for s in (-1, 1): z = EAVE + rise*i/8.6; a = h*(1 - (z - EAVE)/rise); b = max(0, inner(z - .35)); beam('b9a67c', (s*a, -.01, z), (s*b, -.01, z - .35), .02, 3)
        for i in range(6): z = EAVE + .05 + 1.62*i; w = inner(z); beam('e9e8e3', (-w, .68, z), (w, .68, z), .05, 4) if w > .3 else None
        for i in range(-4, 5): x = i*1.28; z = EAVE + (rise - 1.9)*(1 - abs(x)/(h - t)); beam('e9e8e3', (x, .68, EAVE), (x, .68, z), .045, 4)
        for i, (x, z, c) in enumerate(((-2.2, 8.5, '7a5f58'), (1.5, 9.2, '8f865c'), (.4, 11.4, '4f7088'), (-1., 12.6, '8f865c'), (2.6, 7.6, '4f7088'), (-3.6, 7.4, '8f865c'), (.9, 13.6, '7a5f58'), (-.6, 9.9, '6d5a72'))):
            m.face((c, PANE), *[(x + (.5 + .2*(j % 2))*cos(tau*j/5 + i), .72, z + (.6 + .2*(j % 3))*sin(tau*j/5 + i)) for j in range(5)])
        # below the glass: a band, a strip window and the doors beside the stone block
        quad(wall_, -h, h, 5.3, EAVE, 0); bay(wall_, -h, -2.9, 3.35, 5.3, [win(-4.95, 3.95, 3., 1.05, 'flat', dusk, iron, .25, 3, ())]); quad(wall_, -2.9, h, 0, 5.3)
        bay(wall_, -h, -2.9, 0, 3.35, [([(0, 0), (0, .5)], doors, (-4.95, .12, 3.1, 2.75, 'flat'), {})]); box(conc, -4.95, -.2, 3., 3.7, .5, .34, 'b')
    q0, q1 = G0, G1                                  # the two slopes, a little thick, with joints between the slabs
    m.face(roof_, (q0, S - .25, EAVE - .1), (q1, S - .25, EAVE - .1), (q1, A, TOP + .02), (q0, A, TOP + .02)); m.face(roof_, (q1, N + .25, EAVE - .1), (q0, N + .25, EAVE - .1), (q0, A, TOP + .02), (q1, A, TOP + .02))
    for y, s in ((S - .25, 1), (N + .25, -1)):
        m.face(roof_, *[(q0, y, EAVE - .5), (q1, y, EAVE - .5), (q1, y, EAVE - .1), (q0, y, EAVE - .1)][::s]); m.face(conc, *[(q0, y, EAVE - .5), (q0, y + s*1.7, EAVE - .5), (q1, y + s*1.7, EAVE - .5), (q1, y, EAVE - .5)][::s])
        for i in range(1, 6): x = q0 + (q1 - q0)*i/6; beam('b9a67c', (x, y, EAVE - .08), (x, A, TOP + .02), .025, 3)
        for i in range(1, 7): u = i/7; beam('b9a67c', (q0, y + (A - y)*u, EAVE - .1 + (TOP - EAVE + .1)*u), (q1, y + (A - y)*u, EAVE - .1 + (TOP - EAVE + .1)*u), .02, 3)
        m.face(roof_, *[(q0 - .02, y, EAVE - .5), (q0 - .02, y, EAVE - .1), (q0 - .02, y + s*.25, EAVE - .1 + .25*(TOP - EAVE)/h), (q0 - .02, y + s*.3, EAVE - .5)][::s])
    beam(light_, (q0, A, TOP + .03), (q1, A, TOP + .03), .09, 4)
    with edge((G1, S), (G1, N)): m.face(wall_, (-h - .25, 0, EAVE - .5), (h + .25, 0, EAVE - .5), (h + .25, 0, EAVE - .1), (0, 0, TOP + .02), (-h - .25, 0, EAVE - .1)); quad(wall_, -h, h, 0, EAVE - .5)
    with edge((G0, S), (G1, S)):                           # the south side: pillars under the eaves, glass behind them
        w = G1 - G0; n = 13; u = w/n
        for i in range(n): x = -w/2 + u*(i + .5); hole_ = [win(x, .9, u - .7, 4.6, 'flat', dusk, iron, .1, 1, (.3, .7))]; bay(wall_, x - u/2, x + u/2, 0, EAVE - .5, hole_, 1.4)
        for i in range(n + 1): x = min(w/2 - .3, max(-w/2 + .3, -w/2 + u*i)); box(light_, x, .3, FOOT, .56, .9, EAVE - .5 - FOOT, 'ut')
        flat(pave, -w/2, w/2, 0, 1.4, .14); quad(pave, -w/2, w/2, 0, .14); 
        for x, s in ((-w/2 + .03, 1), (w/2 - .03, -1)): m.face(wall_, *[(x, 0, 0), (x, 0, EAVE - .5), (x, 1.4, EAVE - .5), (x, 1.4, 0)][::-s])
    foot(wall_, [(G0, S), (G1, S), (G1, N), (G0, N)])
def doors(y):
    x, w, h, z = -4.95, 3.1, 2.75, .12; quad(iron, x - w/2, x + w/2, z, z + h, y)
    for i in range(3):
        c = x + w*((i + .5)/3 - .5); box(wood_, c, y - .05, z, w/3 - .05, .08, h - .05, 'b')
        for j in range(4): slab('b08a58', c, y - .09, z + .12 + j*.64, w/3 - .25, .52, .025)

def tower():
    x0, x1, y0, y1, zb, zt = -1.2, 7.6, -32.2, -27.4, 5.9, 38.6; p = rect(x0, x1, y0, y1)
    for i, w in edges(p):
        h = w/2; spans = [(-h*.72, h*.72)] if w < 6 else [(-h*.86, -h*.06), (h*.06, h*.86)]
        quad(wall_, -h, h, zb, 8., 0); z = 8.; n = 29; u = 1.02
        for r in range(n):
            bay(wall_, -h, h, z, z + u, [([(0, 0), (0, .3)], iron, ((a + b)/2, z + .43, b - a, .13, 'flat'), {}) for a, b in spans])
            for a, b in spans:
                k = max(2, round((b - a)/.85))
                for j in range(1, k): slab(wall_, a + (b - a)*j/k, .14, z + .43, .12, .13, .13)
            z += u
        quad(wall_, -h, h, z, zt)
    lid(roof_, p, zt); lid(conc, p, zb, True); course(light_, p, [(zt - .16, 0), (zt - .16, .06), (zt + .02, .06), (zt + .06, -.3)])
    c = ((x0 + x1)/2, (y0 + y1)/2); beam(iron, (*c, zt), (*c, zt + 4.1), .1, 4); beam(iron, (c[0] - 1.15, c[1], zt + 2.75), (c[0] + 1.15, c[1], zt + 2.75), .09, 4)
    for x in (x0 + .45, x0 + 3.4): box(light_, x, y0 + .45, FOOT, .9, .9, zb - FOOT, 'ut')
    box(wall_, x0 + 1., y1 - .3, FOOT, 2., .6, zb - FOOT, 'ut'); prism(wall_, rect(x0 + 5.2, x1, y0 - .15, y1), FOOT, zb)
    box(conc, x0 + 2.6, y0 + 2.6, 2.9, 3.6, 1.6, .22)      # the landing of the stair and its flights
    for i in range(12): box(conc, x0 + .8 + .3*i, y1 - 1.5, .24*i, .32, 1.4, .24)
    railing(iron, [(x0 + .85, y0 + 1.85), (x0 + 4.3, y0 + 1.85)], 3.12, .95, .16)

def mary(x, y, z):
    """Mary in a long cloak, looking to the yard's gate (west)."""
    n = 14; k = 'cdb283'; rings = [(0., .98, .84, 0), (.25, .95, .8, 0), (1.2, .8, .7, 0), (2.4, .74, .64, .02), (3.3, .84, .68, .05), (3.9, .92, .66, .05), (4.35, .82, .58, .02), (4.7, .56, .5, -.02), (4.95, .46, .47, -.08), (5.3, .47, .5, -.12), (5.6, .38, .42, -.1), (5.8, .18, .2, -.06), (5.86, .04, .05, -.05)]
    box('bfa070', x, y, z, 1.9, 1.9, .3, 'u'); z += .3
    with frame(x, y, -pi/2):                               # its own front looks along -y here
        def at(i, j): h, a, b, d = rings[i]; t = tau*j/n; f = 1 + (.05 if j % 2 else -.03)*(i < 5); return (a*.86*cos(t)*f, b*.86*sin(t)*f + d, z + h*1.06)
        for i in range(len(rings) - 1):
            for j in range(n): m.face(k, at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))
        for h, r in ((5.2, .27), ): p = [[(r*e*cos(tau*i/8), -.36 - .13*g, z + h + r*1.3*e*sin(tau*i/8)) for i in range(8)] for e, g in ((1, 0), (.7, .8))]; [m.face('b89a6c', p[0][i - 1], p[0][i], p[1][i], p[1][i - 1]) for i in range(8)]; m.face('b89a6c', *p[1])
        beam(k, (.62, -.22, z + 3.75), (-.2, -.62, z + 3.45), .24, 6); beam(k, (-.62, -.22, z + 3.95), (.16, -.62, z + 4.15), .22, 6); beam('b89a6c', (.1, -.66, z + 4.15), (.32, -.66, z + 4.3), .1, 5)
        beam('b89a6c', (.05, -.7, z + 3.5), (.02, -.76, z + .5), .05, 4)

def yard():
    p = [(-36.4, -45.), (-5.7, -45.), (-5.7, -36.6), (G0, -36.6), (G0, -32.2), (-1.2, -32.2), (-1.2, -28.9), (-36.4, -28.9)]
    prism(pave, p, FOOT, .12); lid(pave, p, .12)
    b = rect(-5.7, G0, -45., -36.6); foot(wall_, b)      # the stone block
    for i, w in edges(b):
        h = w/2
        if i == 1: continue
        ops = [([(0, 0), (0, .3)], dusk, (-4.1 + .95*j, 1.4, .3, 3.2, 'flat'), {}) for j in range(6)] if i == 2 else [win(-1.7, 3.9, .6, .6, 'flat', dusk, iron, .25, 0, ()), win(-.2, 2.2, .6, .6, 'flat', dusk, iron, .25, 0, ())] if i == 0 else []
        bay(wall_, -h, h, 0, 7.6, ops)
        if i == 3: slab(red, 0, 0, 6.2, 6.3, .85, .08); letters(brass, 'MÜQƏDDƏS MƏRYƏM KATOLİK KİLSƏSİ', 0, -.09, 6.45, .42, .04, 5.9)
    lid(roof_, b, 7.6); course(light_, b, [(7.44, 0), (7.44, .03), (7.62, .03), (7.62, -.35)]); mary(-1.6, -41.2, 7.6)
    # the wall with the hanging roof and its mosaic
    q = rect(-36.4, -1.2, -29.4, -28.9); foot(wall_, q)
    with edge((-36.4, -29.4), (-1.2, -29.4)):
        w = 35.2; h = w/2; bay(wall_, -h, h, 0, 6.2, [([(0, 0), (0, .16)], 'c9beb0', (4., 1.35, 14., .85, 'flat'), {})])
        for i in range(28):                                # figures of the mosaic
            x = -2.7 + .5*i; k = ('7a3b3b', '3f4a66', 'e9e2d2', '6d6a5a', 'a5752f')[i*3 % 5]; plate(k, [(x - .17, 1.42), (x + .17, 1.42), (x + .12, 1.86), (x - .12, 1.86)], .14); plate('d9b995', [(x + .09*cos(tau*j/6), 1.98 + .1*sin(tau*j/6)) for j in range(6)], .13)
        for i in range(14):
            x = -h + .4 + (w - .8)*i/13; f = [(x - .16, 0, 5.55), (x - .16, -2.8, 6.02), (x - .16, -2.8, 6.2), (x - .16, 0, 6.2)]; g = [(a + .32, b, c) for a, b, c in f]; m.face(conc, *f); m.face(conc, *g[::-1]); m.face(conc, f[0], g[0], g[1], f[1]); m.face(conc, g[1], g[2], f[2], f[1])
        box(conc, 0, -1.25, 6.2, w, 3.5, .22); box(iron, 0, -1.25, 6.42, w - .1, 3.4, .06, 'u')
    with edge((-1.2, -28.9), (-36.4, -28.9)): quad(wall_, -17.6, 17.6, 0, 6.2)
    with edge((-36.4, -28.9), (-36.4, -29.4)): quad(wall_, -.25, .25, 0, 6.2)
    box(light_, -34.2, -37.2, .1, .5, 3., 2.6)               # the small wall by the gate

def wings():
    """The parish house behind: no photo shows it, so it is kept plain."""
    p = [(7.6, N), (26.7, N), (G1, N), (G1, 44.8), (2.6, 44.8), (2.6, 35.4), (26.8, 35.4), (26.8, 15.1), (3.5, 15.1), (3.5, 3.8), (26.6, 3.8), (26.6, -24.6), (7.6, -24.6)]
    foot(wall_, p); T = 7.; lid('a9a49a', p, T)
    for i, w in edges(p):
        if i in (0, 1, 12): quad(wall_, -w/2, w/2, 0, T); continue
        h = w/2; n = max(1, int(w/3.3)); xs = [w*((j + .5)/n - .5) for j in range(n)]
        bay(wall_, -h, h, 0, 3.5, [win(x, 1., 1.5, 1.6, 'flat', dusk, 'dedcd6', .2, 1, ()) for x in xs]); bay(wall_, -h, h, 3.5, T, [win(x, 4.4, 1.5, 1.6, 'flat', dusk, 'dedcd6', .2, 1, ()) for x in xs]); slab(light_, 0, 0, 3.45, w, .14, .05)
    course(light_, p, [(T - .3, 0), (T - .3, .16), (T, .16), (T + .3, .1), (T + .3, -.25), (T, -.25)])

def build(outline): nave(); tower(); yard(); wings()
