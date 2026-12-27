"""Makes textures/: plaster, paving stone, roof, tiles, windows and the pictures in the shop windows. Everything is computed, no source needed.
nice blender -b --factory-startup -P textures.py [-- tile shop pane plain]"""
import sys, os
import numpy as np
from math import tau, pi, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures, atlas
from pictures import enc, band, normal, orm
from majolica import Tile, hexa
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a[::-1], q)       # rows from the top here, from the bottom in Blender
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['tile', 'shop', 'pane', 'plain']
BLUE, NIGHT, TURQ, WHITE, OCHRE, GREEN, ROSE, SKY = '285a88', '11304e', '62bcbd', 'eae8dc', 'c98b45', '2f7350', 'b0635c', '3f8fb4'          # round 2: no violet, vines nearly as much as ground


def plain():
    n = 1024; fine, mid, soft = band(n, 160, 480, 1), band(n, 14, 70, 2), band(n, 2, 7, 3); trowel = band(n, 10, 60, 4, .35, 1.6); crack = np.abs(band(n, 4, 16, 5)); c = np.clip(1 - crack/.012, 0, 1)*np.clip(band(n, 2, 6, 6) - .9, 0, 1)
    g = .90 + .012*fine + .014*mid + .022*soft + .010*trowel - .20*c; save('plaster_color', enc(np.stack([g, g*.997, g*.990], 2))); save('plaster_normal', normal(.5*fine + .55*mid + .5*trowel - 3*c, .045), 86); save('plaster_orm', orm(1 - .3*c, np.clip(.86 + .03*mid + .02*fine, 0, 1)), 80)
    grain = band(n, 180, 500, 11); spot = band(n, 60, 200, 12); g = .80 + .05*grain + .05*np.clip(spot - 1, 0, 2) - .06*np.clip(-spot - 1.1, 0, 2) + .03*band(n, 2, 6, 13); save('step_color', enc(np.repeat(g[..., None], 3, 2)), 88); save('step_normal', normal(.35*grain + .3*band(n, 20, 90, 14), .04), 84); save('step_orm', orm(np.ones((n, n)), np.clip(.72 + .05*spot, 0, 1)), 74)
    v, u = np.mgrid[:n, :n]/n; seam = np.minimum(u*4 % 1, 1 - u*4 % 1); a = .62 + .05*band(n, 3, 10, 21) + .03*band(n, 100, 300, 22) - .18*(seam < .012) + .05*((seam > .012) & (seam < .035)); save('roof_color', enc(np.repeat(a[..., None], 3, 2))); save('roof_normal', normal(band(n, 100, 300, 22)*.4 - 6*(seam < .012), .05), 86); save('roof_orm', orm(np.ones((n, n)), np.clip(.80 - .1*(band(n, 2, 5, 23) > .8), 0, 1)), 84)


def tile():
    D = {}
    def new(name, ground, wrap=False, seed=1): (x, y, w, h), (mw, mh) = atlas.PLACES[name]; c = Tile(mw, mh, w/mw, ground, wrap, seed); c.sy = (h/mh)/(w/mw); D[name] = c; return c
    # the wall over an arch: blue, turquoise vines, white flowers, a star in the corner
    c = new('spandrel', BLUE); m = (.33, c.high - .30); far = lambda x, y: np.hypot(x - m[0], y - m[1]) > .19 and x > .045 and y < c.high - .045
    c.scrolls(far, (.042, .092), .0150, TURQ, (TURQ, 'a9d6cc', GREEN, OCHRE), (WHITE, OCHRE, WHITE), (OCHRE, WHITE), seed=4, second='d3a468')
    c.disc(m, .160, OCHRE); c.disc(m, .143, GREEN); c.star(m, .135, 5, '8d4740', split='c98078'); c.line([(0, c.high - .012), (c.w, c.high - .012)], .030, TURQ); c.line([(.012, 0), (.012, c.high)], .030, TURQ); c.crackle(.15)
    # the band above: a green shield in the middle, green corners
    c = new('frieze', BLUE); H = c.high/2; shield = lambda x, y: abs(y - H) < (.165 - .165*max(0, (1.30 - x)/.36)**1.3 if x < 1.30 else .165 + .02*cos((x - 1.3)*17)) and x > .94
    c.scrolls(lambda x, y: .05 < y < c.high - .05 and x > .22 and not shield(x, y), (.038, .080), .0130, 'c9dcd8', ('c9dcd8', TURQ, OCHRE), (OCHRE, WHITE), (WHITE, OCHRE), seed=9, second=TURQ)
    p = [(.94, H), (1.04, H + .055), (1.10, H + .045), (1.18, H + .14), (1.30, H + .165), (1.44, H + .15), (1.55, H + .19), (1.70, H + .19)]; p = p + [(x, 2*H - y) for x, y in p[::-1][:-1]]; c.shape(p, GREEN, .4, OCHRE, .014); c.scrolls(lambda x, y: shield(x, y) and abs(y - H) < .13 and x > 1.06, (.035, .070), .008, '8fd0a0', ('8fd0a0', WHITE), (WHITE, OCHRE), (OCHRE, GREEN), seed=3, buds=False)
    for e in (0, 1): q = [(0, 0), (.30, 0), (.23, .05), (.19, .04), (.13, .12), (.06, .13), (.05, .20), (0, .22)]; c.shape([(x, y if e == 0 else c.high - y) for x, y in q], GREEN, .4, OCHRE, .012); c.flower((.07, .07 if e == 0 else c.high - .07), .035, 6, WHITE, OCHRE)
    c.border(.026, TURQ, 'tb'); c.border(.012, NIGHT, 'b'); c.crackle(.16)
    # the back wall: twelve-pointed flowers in a net of small petals
    c = new('stars', NIGHT, True); C = [(x*c.w/2*1., y*c.high/2) for x in (0, 1, 2) for y in (0, 1, 2) if (x + y) % 2 == 0]
    for a in C:
        for k in range(12): w = k*tau/12 + tau/24; r = .128; q = (a[0] + r*cos(w), a[1] + r*sin(w)); c.leaf((a[0] + .088*cos(w), a[1] + .088*sin(w)), (a[0] + .170*cos(w), a[1] + .170*sin(w)), .056, '2f8d90'); c.leaf((a[0] + .098*cos(w), a[1] + .098*sin(w)), (a[0] + .158*cos(w), a[1] + .158*sin(w)), .034, '1c4a45'); c.disc(q, .0075, 'c9a07a')
        for k in range(12): w = k*tau/12; c.leaf((a[0] + .150*cos(w), a[1] + .150*sin(w)), (a[0] + .215*cos(w), a[1] + .215*sin(w)), .030, '3f8f7a'); c.disc((a[0] + .110*cos(w), a[1] + .110*sin(w)), .006, '9fae74')
        c.flower(a, .088, 12, '37735a', '20371f', pointed=True); c.star(a, .082, 12, '9fae74', inner=.35); c.disc(a, .034, '2c4420')
        for k in range(6): w = k*tau/6 + tau/12; q = (a[0] + .200*cos(w), a[1] + .200*sin(w)); c.disc(q, .014, 'b06a35'); c.ring(q, .024, .008, '2f8d90')
    c.crackle(.20, dark=.13)
    # underside of the arches: green ovals in ochre rings on dark blue
    c = new('soffit', NIGHT, False)
    for i, x in enumerate((.225, .675)):
        for y in (0, .45, .90):
            y = y + .225*i
            for y_ in (y, y - .9): c._lay(x - .15, x + .15, y_ - .2, y_ + .2, lambda X, Y: np.hypot((X - x)/.72, Y - y_) - .150, OCHRE, .7); c._lay(x - .15, x + .15, y_ - .2, y_ + .2, lambda X, Y: np.hypot((X - x)/.72, Y - y_) - .134, GREEN, .5); c.flower((x, y_), .060, 6, 'c9d8b0', OCHRE); [c.leaf((x, y_ + e*.055), (x, y_ + e*.125), .032, '8fc08a') for e in (-1, 1)]; [c.flower((x + e*.175, y_ + f*.10), .030, 5, WHITE, OCHRE) for e in (-1, 1) for f in (-1, 1)]
            for y_ in (y - .225, y + .225): [c.line([(x + e*.03, y_ - .07), (x + e*.115, y_), (x + e*.03, y_ + .07)], .012, OCHRE) for e in (-1, 1)]; c.flower((x, y_), .032, 5, '9ccfc4', OCHRE)
    for x in (.018, .45, .882): c.line([(x, -.1), (x, 1)], .022, TURQ if x != .45 else OCHRE)
    c.crackle(.18)
    # portal: over the door, and the pale blue wall round its arch
    c = new('tympanum', '1d4a88'); inside = lambda x, y: x > .05 and .05 < y < .97 and not (y < .52 and y > .14 and x > .40)
    c.scrolls(inside, (.045, .095), .011, '6cc3d8', ('6cc3d8', '2f8a4c', WHITE), (WHITE, WHITE, 'd9a14c'), ('b5342c', 'c98a2c'), seed=12, second='cf8f2f'); q = [(.42, .33), (.50, .42), (.56, .40), (.62, .49), (1.1, .49)]; q += [(x, .66 - y) for x, y in q[::-1][:-1]]; c.shape(q, '2c7a3e', .4, 'd79a35', .02); c.scrolls(lambda x, y: x > .58 and abs(y - .33) < .12, (.03, .06), .010, 'e6e3cf', ('e6e3cf',), (WHITE,), ('d79a35',), seed=5, buds=False); c.border(.035, 'c4782a', 'ltb'); c.crackle(.12)
    c = new('sky', SKY); c.scrolls(lambda x, y: x > .05 and y < c.high - .05, (.07, .13), .011, 'cf9a45', ('cf9a45', '2f8a4c', 'cf9a45'), (WHITE, WHITE, 'dba24b'), ('b5342c', '2a4f9c'), seed=21, second='d9b25e'); c.border(.02, 'b5762c', 'lt'); c.crackle(.13)
    c = new('border', '173a6c', True)
    for i in range(2):
        x = .225 + .45*i; c._lay(x - .16, x + .16, 0, .2, lambda X, Y: np.hypot((X - x)/1.8, Y - .1) - .070, 'c98a35', .7); c._lay(x - .16, x + .16, 0, .2, lambda X, Y: np.hypot((X - x)/1.8, Y - .1) - .057, '2c7a3e', .5); [c.leaf((x, .1), (x + e*.09, .1), .05, WHITE) for e in (-1, 1)]; c.disc((x, .1), .012, 'b5342c'); q = (.45*i, .1); c.ring(q, .055, .012, 'c98a35'); c.flower(q, .036, 6, WHITE, 'b5342c')
        if i == 0: c.ring((.90, .1), .055, .012, 'c98a35'); c.flower((.90, .1), .036, 6, WHITE, 'b5342c')
    c.border(.014, 'c98a35', 'tb'); c.crackle(.15)
    # band under the upper windows: palmettes over a rolling vine
    c = new('palms', '17507f', True); c.border(.030, TURQ, 'tb')
    for i in range(2):
        x = .15 + .30*i
        for e in (-1, 1): c.line([(x + e*.086*sin(pi*q)**.8, .20 + .185*q + .012*sin(pi*q)) for q in np.linspace(0, 1, 14)], .012 + .014*np.sin(pi*np.linspace(0, 1, 14)), 'b7b36a'); c.spiral((x + e*.075, .115), .062, pi/2, .95, e, .014, '86c9cf', .30); c.leaf((x + e*.03, .16), (x + e*.10, .19), .030, '3aa19a'); c.flower((x + e*.075, .112), .022, 5, WHITE, OCHRE)
        c.leaf((x, .215), (x, .350), .075, '2f9a78', 'dfe3cf'); c.flower((x, .225), .030, 5, WHITE, OCHRE); c.leaf((x + .15, .24), (x + .15, .375), .036, 'b9d6cf'); c.leaf((x - .15, .24), (x - .15, .375), .036, 'b9d6cf')
    c.crackle(.15)
    c = new('impost', BLUE); c.scrolls(lambda x, y: .05 < x < .45 and .05 < y < .45, (.04, .072), .0135, TURQ, (OCHRE, TURQ), (WHITE, 'c9dcd8'), (OCHRE, BLUE), seed=8, second=OCHRE); c.mirrored(); c.leaf((.25, .06), (.25, .22), .07, OCHRE); c.border(.036, TURQ); c.crackle(.25)
    c = new('upper', BLUE); c.scrolls(lambda x, y: x > .03 and y < c.high - .03, (.036, .066), .0130, TURQ, ('c9dcd8', TURQ), (WHITE, WHITE), (OCHRE, TURQ), seed=6); [c.line([(0 + e, y0), (.032, y0 + .04), (0 + e, y0 + .08)], .014, 'd98f45') for y0 in (.12, .20, .28) for e in (0,)]; c.leaf((0, .02), (0, .14), .05, TURQ); c.disc((0, .24), .020, WHITE); c.crackle(.15)
    # the frames of the windows on the west side
    c = new('lace', '2f7f86'); 
    for i in range(3):
        for j, x in enumerate((.055, .110, .165)): y = .44*(i + .5*(j % 2))/3 + .02; [(c.ring((x, y + o), .036, .011, WHITE), c.flower((x, y + o), .018, 5, WHITE, NIGHT)) for o in (0, .44)]
    c.border(.022, 'e9e6dc', 'lr')
    c = new('rosette', '9b9168'); M = (.25, .3665)
    p = atlas.rosette(); c.shape(p, 'e4e2d6', .3); c.shape([(M[0] + (x - M[0])*.90, M[1] + (y - M[1])*.90) for x, y in p], NIGHT, .5); c.star(M, .175, 8, '7fc0bf', inner=.62); c.star(M, .125, 8, NIGHT, inner=.6); c.flower(M, .085, 8, WHITE, OCHRE); [c.leaf((M[0], M[1] + e*.19), (M[0], M[1] + e*.30), .05, '7fc0bf') for e in (-1, 1)]
    c = new('crest', '2f7f86'); c.scrolls(lambda x, y: .03 < x < .30 and .03 < y < .38, (.035, .060), .012, WHITE, (WHITE,), (WHITE,), (NIGHT,), seed=3, buds=False); c.mirrored(); c.leaf((.30, .06), (.30, .30), .08, WHITE, '2f7f86')
    for i, name in enumerate(atlas.NAMES):
        c = new(f'name{i}', BLUE, seed=i); c.scrolls(lambda x, y: .04 < x < .60 and .04 < y < c.high - .04, (.040, .075), .0140, TURQ, (OCHRE, TURQ, GREEN), (WHITE, TURQ), (OCHRE, WHITE), seed=30, second=OCHRE); [c.disc((.10 + 0*e, .11 + .20*e), .062, '2f8a5c') for e in (0, 1)]; [c.flower((.10, .11 + .20*e), .04, 6, WHITE, OCHRE) for e in (0, 1)]; c.mirrored(); hi = .175 if len(name) < 9 else .160; c.write(name, c.w/2 + .005, .122 - .005, hi, '0f2246', .040); c.write(name, c.w/2, .122, hi, 'f1efe6', .025); c.border(.022, OCHRE)
    n = atlas.SIZE; col, H, on = np.ones((n, n, 3))*hexa(NIGHT), np.zeros((n, n)), np.zeros((n, n), bool)
    for k, c in D.items():
        (x, y, w, h), _ = atlas.PLACES[k]; j = np.clip((np.arange(h) + .5)*c.ny/h, 0, c.ny - 1).astype(int); i = np.clip((np.arange(w) + .5)*c.nx/w, 0, c.nx - 1).astype(int); col[y:y + h, x:x + w] = c.rgb[j][:, i]; H[y:y + h, x:x + w] = c.h[j][:, i]; on[y:y + h, x:x + w] = True
    dull = band(n, 6, 40, 31)[..., None]; col = np.clip(col*(1 + .035*dull), 0, 1); save('tile_color', col, 91); f = lambda a: a.reshape(n//2, 2, n//2, 2).mean((1, 3)); nn = normal(f(H)[::-1]*1.0, .9)[::-1]; save('tile_normal', nn, 86); r = np.clip(.24 + .05*band(n//2, 20, 120, 33) + .20*np.clip(-f(H), 0, 1), .08, 1); save('tile_orm', orm(np.ones_like(r), r), 80)


def board(k, W, H):
    """One picture in a shop window: a pale green board with a fine double frame, a many-lobed arch with a person in it, two shields with lines of writing."""
    r = np.random.default_rng(500 + k); c = Tile(1.0, H/W, W, ['a9b795', 'b3bd9f', '9fb093'][k % 3]); hh = H/W; ink = '5d4a35'; dark = ['20303c', '3a2a20', '1d3a44', '43301f', '2a2f3f'][k % 5]
    c.rgb *= np.linspace(.86, 1.05, c.ny)[:, None, None]
    for o, w in ((.045, .008), (.062, .004), (.13, .006)): c.line([(o, o), (1 - o, o), (1 - o, hh - o), (o, hh - o), (o, o)], w, ink)
    top, low = hh - .17, hh*.33; mid = .5
    def lobes(R): return [(mid + R*(1 + .07*abs(cos(5*w)))*cos(w), top - .37 + R*(1 + .07*abs(cos(5*w)))*sin(w)*.95) for w in np.linspace(0, pi, 41)]
    frame = [(.17, low), (.83, low)] + lobes(.33)
    c.shape(frame, dark, 0, ink, .012); sky = [hexa(x) for x in (['c9b98a', '87a0a0', '6f8f98', 'bfa270', 'a7b0a2'][k % 5], dark)]
    X, Y = np.meshgrid(c.x, c.y); d = np.hypot(X - .5 - .12*r.normal(), Y - top + .30); m = (np.abs(c.rgb - hexa(dark)).sum(2) < .05); g = np.clip(1 - d/.42, 0, 1)[..., None]*.75; c.rgb = np.where(m[..., None], sky[1]*(1 - g) + sky[0]*g, c.rgb)
    keep = c.rgb.copy(); coat = ['3b2a22', '6b2f28', '27424f', '4c4a33', '2b2b30', '7a6a4a'][r.integers(6)]; skin = ['b78a63', 'a97c58', 'c0956f'][r.integers(3)]; x0 = .5 + r.uniform(-.05, .05); z0 = low + .36 + r.uniform(0, .05); s = .125
    c._lay(0, 1, low - .1, z0, lambda X, Y: np.maximum(np.hypot((X - x0)/.29, (Y - (z0 - .36))/.30) - 1, -1)*.2, coat, 0); c.shape([(x0 - .06, z0 - .02), (x0 + .06, z0 - .02), (x0 + .03, z0 - .22), (x0 - .02, z0 - .24)], ['d8cfb8', '8c8468', 'b9b2a0'][r.integers(3)], 0)
    for e in (-1, 1): c.line([(x0 + e*.21, z0 - .20), (x0 + e*.10, z0 - .30), (x0 + e*.03, z0 - .27)], [.09, .07, .04], coat); 
    c.disc((x0 - .01, z0 - .27), .028, skin); c.line([(x0, z0 - .05), (x0, z0 + .05)], .075, skin); c._lay(x0 - .1, x0 + .1, z0 - .05, z0 + .25, lambda X, Y: (np.hypot((X - x0)/.80, Y - (z0 + .10)) - s), skin, 0)
    if r.random() < .75:
        b = ['d9d5cb', '3a2c22', '77706a'][r.integers(3)]; long = r.uniform(.05, .16); c._lay(x0 - .16, x0 + .16, z0 - .25, z0 + .12, lambda X, Y: np.maximum(np.hypot((X - x0)/.80, (Y - (z0 + .06))/np.where(Y < z0 + .06, 1 + long*7, .8)) - s*1.0, .066 - np.hypot((X - x0)*1.05, (Y - (z0 + .125))/1.05)), b, 0); [c.line([(x0, z0 + .066), (x0 + e*.022, z0 + .062), (x0 + e*.042, z0 + .048)], [.014, .013, .006], b) for e in (-1, 1)]
    hat = ['d9d2c0', '7a2f2a', '2a2622', 'cfd8d2', '3b3430'][r.integers(5)]; c._lay(x0 - .16, x0 + .16, z0 + .1, z0 + .4, lambda X, Y: np.maximum(np.hypot((X - x0)/1.18, (Y - (z0 + .185))/.95) - s*1.02, (z0 + .165) - Y), hat, 0)
    if hat in ('d9d2c0', 'cfd8d2'): [c.line([(x0 - .12, z0 + .18 + .026*i), (x0 + .125, z0 + .195 + .024*i)], .006, 'a59c86') for i in range(4)]
    for e in (-1, 1): c.disc((x0 + e*.032, z0 + .115), .009, '2b1d14'); c.line([(x0 + e*.016, z0 + .135), (x0 + e*.050, z0 + .137)], .008, '3a2a1e')
    c.line([(x0, z0 + .115), (x0 + .012, z0 + .075)], .012, '8d6443'); light = 1 + .22*np.clip((x0 - X)/.2, -1, 1); c.rgb = np.where(np.abs(c.rgb - keep).sum(2)[..., None] > .02, np.clip(c.rgb*light[..., None]*(1 + .10*r.normal(size=(1, 1, 1))), 0, 1), c.rgb)
    c.line(frame + [frame[0]], .014, ink); c.line(lobes(.355), .008, ink)
    for e in (-1, 1): c.spiral((.5 + e*.37, top - .02), .045, 0, 1.2, e, .009, ink); c.leaf((.5 + e*.40, top - .09), (.5 + e*.34, top - .02), .03, 'a5573d')
    for i, (y, hgt, n) in enumerate(((low - .11, .13, 2), (low - .28, .13, 2))):
        p = [(.20, y - hgt/2), (.80, y - hgt/2), (.84, y - hgt*.2), (.87, y), (.84, y + hgt*.2), (.80, y + hgt/2), (.20, y + hgt/2), (.16, y + hgt*.2), (.13, y), (.16, y - hgt*.2)]; c.shape(p, 'bcc8a8', 0, ink, .006)
        for j in range(n):                                   # handwriting nobody can read from the street
            x = .5 - r.uniform(.18, .26)*(1 if i == 0 or j == 0 else .4); y1 = y + hgt*(.20 - .42*j); e = 1 - x; q = [(x, y1)]
            while q[-1][0] < e: q.append((q[-1][0] + r.uniform(.006, .014), y1 + r.uniform(-.013, .016)*(1.4 if i else 1)))
            c.line(q, .0055 if i == 0 else .008, '4a3b2c')
    return np.clip(c.rgb*(1 + .02*r.normal(size=c.rgb.shape[:2])[..., None]), 0, 1)


def shop():
    W, H = 341, 682; n = 2048; col = np.zeros((n, n, 3)); mr = np.zeros((n//2, n//2, 3)); y, x = np.mgrid[:H, :W]; x, y = (x + .5)/W, 1 - (y + .5)/H
    for k in range(18):
        r = np.random.default_rng(900 + k); a = board(k, 260, 520); room = np.ones((H, W, 3))*hexa('8fa893')*(.60 + .30*y[..., None]); room[(x < .10) | (x > .90)] *= .72; room[y < .06] = hexa('8a8f84')*.8
        bx, by = 260, 520; ox, oy = int(W*.5 - bx*.5 + r.integers(-8, 9)), H - 60 - by - r.integers(0, 12); sh = np.clip(1 - np.maximum(np.maximum(ox - 8 - x*W, x*W - ox - bx - 14), np.maximum(oy - (1 - y)*H, (1 - y)*H - oy - by - 14))/10, 0, 1)[..., None]*.25; room *= 1 - sh; room[oy:oy + by, ox:ox + bx] = a
        i, j = k % 6*W, k//6*H; lin = lambda q: np.where(q <= .04045, q/12.92, ((q + .055)/1.055)**2.4); col[j:j + H, i:i + W] = enc(np.clip(lin(room)*np.array([.72, .86, .80])*.80, 0, 1))        # through greenish glass
    save('shop_color', col, 90); d = np.clip(band(n//2, 3, 20, 41), -1, 2); save('shop_orm', orm(np.ones((n//2, n//2)), np.clip(.07 + .03*d, .03, 1)), 80)


def pane():
    W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = 1 - (v + .5)/H
    for k in range(32):
        r = np.random.default_rng(300 + k); D = np.stack([np.full((H, W), c) for c in (.022, .022, .019)], 2)*(1 + 1.3*np.exp(-((v - .95)/.25)**2)[..., None]); fold = np.sin(tau*(u*r.uniform(8, 13) + .05*np.sin(v*4 + k) + .22*np.sin(u*tau*1.6 + k))); shade = .78 + .15*fold + .07*np.sin(u*tau*29 + 2*fold)
        cloth = np.array([[.60, .66, .60], [.66, .68, .62], [.54, .62, .58], [.62, .60, .50]][r.integers(4)])*r.uniform(.85, 1.1); kind = k % 8       # white curtains, a little green through the glass
        if kind < 5: c = np.ones_like(u)*(.93 if kind != 3 else .70)
        elif kind == 5: a, b = r.uniform(.25, .42, 2); c = ((u < a*(1 + .25*np.cos(v*3))) | (u > 1 - b*(1 + .25*np.cos(v*3 + 1)))).astype(float)
        elif kind == 6: c = (v > r.uniform(.25, .6))*.96; shade = .9 + .02*np.sin(v*300)
        else: c = np.zeros_like(u)
        D = D*(1 - c[..., None]) + cloth*(shade*c)[..., None]; F0 = .10 + .04*r.random(); L = D.mean(2); q = ((F0 + L) - np.sqrt((F0 + L)**2 - .16*L*np.minimum(1, (F0 + L)**2/np.maximum(.16*L, 1e-6))))/.08; q = np.clip(q, .02, 1); b = np.clip(D/q[..., None], 0, 1); m = np.clip(1 - q, 0, 1); dust = np.clip(.5*np.exp(-v/.05) + .3*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); rough = .05 + .10*dust + .02*r.random()
        j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = b; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
    save('pane_color', enc(col), 88); save('pane_orm', mr[::2, ::2], 88)


for k in want: globals()[k]()
