"""The lit things of the ground floor: shop windows with goods, signs, posters. One picture (textures/lit_color.jpg), drawn by code; names and pictures are invented.
`CELLS` says where each one lies on it, in pixels from the lower left corner."""
import numpy as np

W, H = 2048, 1024
CELLS = {**{f'window{i}': (i*290, 0, i*290 + 286, 560) for i in range(7)}, **{f'poster{i}': (i*256, 570, i*256 + 252, 1020) for i in range(3)},
         'sign0': (776, 874, 2044, 1020), 'sign1': (776, 722, 2044, 868), 'sign2': (776, 570, 2044, 716)}


def draw(out):
    from printed import Page
    from pictures import save, orm
    r = np.random.default_rng(28); P = Page(W, H, (.10, .09, .09)); bright = [(.93, .30, .28), (.98, .80, .25), (.35, .66, .86), (.96, .62, .74), (.50, .74, .42), (.97, .95, .90), (.62, .42, .74), (.93, .55, .20), (.80, .62, .42)]
    pick = lambda: np.array(bright[r.integers(len(bright))])*r.uniform(.75, 1.)
    for i in range(7):
        x0, y0, x1, y1 = CELLS[f'window{i}']; w = x1 - x0; food = i > 4; door = i == 3
        P.fade(x0, y0, x1, y1, (.52, .40, .30) if not food else (.55, .42, .22), (.95, .86, .70) if not food else (.98, .82, .45))
        for z in (.96,): [P.disc(x0 + w*a, y0 + 560*z, 13, (1, .99, .92), 7) for a in (.2, .5, .8)]
        if door:                                                              # a glass door: one sees the shop behind it
            P.fade(x0, y0, x1, y1, (.30, .24, .20), (.80, .70, .55)); P.rect(x0 + 30, y0 + 120, x1 - 30, y0 + 235, (.55, .16, .16))
            for q in range(26): P.rect(x := x0 + r.uniform(20, w - 60), z := y0 + 250 + 62*r.integers(4), x + r.uniform(16, 38), z + r.uniform(22, 52), pick())
            P.rect(x0 + w/2 - 8, y0, x0 + w/2 + 8, y1, (.16, .02, .04)); P.rect(x0 + w/2 - 24, y0 + 200, x0 + w/2 - 17, y0 + 300, (.8, .8, .78)); P.rect(x0 + w/2 + 17, y0 + 200, x0 + w/2 + 24, y0 + 300, (.8, .8, .78)); continue
        if i == 6:                                                            # a menu on the door of the food stall
            P.rect(x0 + 12, y0, x1 - 12, y1 - 60, (.20, .17, .15)); P.rect(x0 + 40, y0 + 150, x1 - 40, y1 - 100, (.93, .90, .82))
            for q in range(6): z = y1 - 165 - q*36; P.disc(x0 + 70, z + 8, 13, (.80, .45, .18)); P.rect(x0 + 95, z + 4, x0 + 95 + r.uniform(60, 110), z + 12, (.25, .2, .18))
            P.rect(x1 - 52, y0 + 40, x1 - 45, y0 + 150, (.8, .8, .8)); continue
        for s, z in enumerate((36, 190, 330, 450)):                          # shelves and what stands on them
            P.rect(x0 + 8, y0 + z - 9, x1 - 8, y0 + z, (.86, .80, .70) if not food else (.45, .32, .16)); a = x0 + 16
            while a < x1 - 40:
                k = r.integers(4); b = r.uniform(26, 58); t = r.uniform(.5, 1.)*(120 if s < 3 else 74); c = pick()
                if food: P.disc(a + b/2, y0 + z + 20, b/2, c*(1, .8, .5), 20) if k < 2 else P.rect(a + 5, y0 + z, a + b - 5, y0 + z + t*.7, c*(1, .9, .6))
                elif k == 0: P.disc(a + b/2, y0 + z + t*.32, b*.46, c, t*.33); P.disc(a + b/2, y0 + z + t*.72, b*.33, c*1.08); [P.disc(a + b/2 + e*b*.26, y0 + z + t*.72 + b*.28, b*.13, c*.9) for e in (-1, 1)]; [P.disc(a + b/2 + e*b*.11, y0 + z + t*.76, 2.6, (.08, .06, .05)) for e in (-1, 1)]          # a bear
                elif k == 1: P.rect(a, y0 + z, a + b - 3, y0 + z + t*.7, c); P.rect(a + b*.42, y0 + z, a + b*.54, y0 + z + t*.7, c*.6)          # a box with a ribbon
                elif k == 2: P.poly([(a, y0 + z), (a + b - 4, y0 + z), (a + b*.6, y0 + z + t*.62), (a + b*.32, y0 + z + t*.62)], c); P.disc(a + b*.46, y0 + z + t*.75, b*.2, (.92, .74, .60))          # a doll
                else: P.disc(a + b/2, y0 + z + b*.45, b*.45, c); P.disc(a + b*.38, y0 + z + b*.58, b*.13, c*.4 + .6)          # a ball
                a += b + r.uniform(1, 9)
        P.fade(x0, y0, x1, y0 + 24, (.40, .05, .07), (.46, .07, .09)) if not food else None
    A = lambda k: CELLS[k]
    x0, y0, x1, y1 = A('sign0'); P.fade(x0, y0, x1, y1, (.36, .02, .08), (.45, .03, .10)); P.text('LALƏ', (x0 + x1)/2, y0 + 36, 104, (1, .97, .95), fat=2.)          # the gift shop (invented)
    for e in (-1, 1):
        x = (x0 + x1)/2 + e*330; [P.disc(x + 15*np.sin(t), y0 + 82 + 15*np.cos(t), 13, (.95, .42, .46), 25, -t) for t in (-.7, 0, .7)]; P.rect(x - 2.5, y0 + 25, x + 2.5, y0 + 78, (.75, .85, .65))
    x0, y0, x1, y1 = A('sign1'); P.rect(x0, y0, x1, y1, (.06, .055, .05)); P.rect(x0 + 10, y0 + 10, x1 - 10, y0 + 14, (.85, .62, .22)); P.rect(x0 + 10, y1 - 14, x1 - 10, y1 - 10, (.85, .62, .22)); P.text('BAHAR QUTABXANA', (x0 + x1)/2, y0 + 46, 84, (.95, .74, .30), widest=1100)
    x0, y0, x1, y1 = A('sign2'); P.fade(x0, y0, x1, y1, (.93, .55, .06), (.99, .78, .14)); P.text('QUTAB · DÖNƏR · ÇAY', (x0 + x1)/2, y0 + 46, 84, (.62, .06, .05), widest=1120)
    x0, y0, x1, y1 = A('poster0'); P.fade(x0, y0, x1, y1, (.90, .12, .24), (.98, .30, .40)); P.disc(x0 + 126, y0 + 190, 92, (1, .84, .30)); P.text('YAY', x0 + 126, y0 + 350, 74, (1, 1, 1)); P.text('2+1', x0 + 126, y0 + 160, 74, (.75, .06, .15)); P.text('bütün həftə', x0 + 126, y0 + 40, 28, (1, 1, 1))
    x0, y0, x1, y1 = A('poster1'); P.fade(x0, y0, x1, y1, (.10, .08, .16), (.72, .36, .18)); [P.poly([(x0 + a, y0), (x0 + a + 46, y0), (x0 + a + 23, y0 + b)], (.05, .04, .08)) for a, b in ((6, 150), (52, 210), (100, 180), (150, 240), (200, 160))]; P.disc(x0 + 176, y0 + 330, 30, (.99, .88, .62)); P.text('ŞƏHƏR', x0 + 126, y0 + 392, 42, (1, .93, .80)); P.text('teatr 19.00', x0 + 126, y0 + 30, 26, (1, .9, .75))
    x0, y0, x1, y1 = A('poster2'); P.fade(x0, y0, x1, y1, (.03, .30, .46), (.40, .76, .88)); P.poly([(x0 + 60, y0 + 120), (x0 + 200, y0 + 120), (x0 + 176, y0 + 86), (x0 + 84, y0 + 86)], (.97, .97, .95)); P.poly([(x0 + 128, y0 + 128), (x0 + 128, y0 + 300), (x0 + 210, y0 + 135)], (1, 1, 1)); P.poly([(x0 + 120, y0 + 128), (x0 + 120, y0 + 270), (x0 + 62, y0 + 135)], (.98, .84, .36)); P.text('XƏZƏR', x0 + 126, y0 + 350, 54, (1, 1, 1)); P.text('dəniz günü', x0 + 126, y0 + 28, 28, (1, 1, 1))
    a = P.done(); save(out, 'lit_color', a, 86); save(out, 'lit_orm', orm(np.ones((64, 64)), np.full((64, 64), .16)), 80)
