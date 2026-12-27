"""The pictures of the three banners, one under the other in one sheet of 2048 x 1024."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from printed import Page

W, H = 2048, 1023


def sheet():
    p = Page(W, H, (.9, .9, .9)); h = 341; r = np.random.default_rng(8); w = (1., 1., 1.)
    y = 2*h      # a town by the sea
    p.fade(0, y, W, y + h, (.03, .30, .46), (.05, .47, .62)); p.disc(1700, y + 150, 74, (.98, .80, .36))
    for i, a in enumerate(((.10, .62, .70), (.05, .46, .58), (.02, .30, .44))):
        x = np.linspace(1240, W, 90); top = y + 128 - 36*i + 9*np.sin(x/52 + i*1.7); p.poly([(1240, y), *zip(x, top), (W, y)], a)
    p.poly([(1500, y + 128), (1640, y + 128), (1616, y + 104), (1524, y + 104)], w); p.poly([(1572, y + 136), (1572, y + 268), (1650, y + 136)], w); p.poly([(1562, y + 136), (1562, y + 240), (1508, y + 136)], (.92, .96, .98))
    p.rect(1236, y, 1242, y + h, w, .0); p.text('DƏNİZ GÜNLƏRİ', 90, y + 150, 128, w, 'left', 1080, fat=1.5); p.text('bulvarda hər axşam musiqi', 94, y + 72, 52, (.86, .95, .97), 'left', 1000)
    y = h        # red, as the big one on the photo
    p.rect(0, y, W, y + h, (.60, .07, .13)); p.rect(0, y, 380, y + h, (.90, .90, .88))
    for i, (x, t) in enumerate(((60, 150), (118, 214), (182, 118), (232, 176), (288, 134))): p.rect(x, y + 84, x + 48, y + 84 + t, (.60, .07, .13) if i % 2 == 0 else (.20, .24, .32))
    p.rect(40, y + 70, 346, y + 80, (.20, .24, .32)); p.text('ŞƏHƏR BİZİM EVİMİZDİR', 1214, y + 138, 122, w, 'middle', 1540, fat=1.5); p.text('küçəni təmiz saxlayaq', 1214, y + 62, 50, (.97, .82, .80), 'middle', 1200)
    y = 0        # trees
    p.fade(0, y, W, y + h, (.80, .88, .62), (.95, .96, .86)); p.rect(0, y, W, y + 44, (.20, .42, .20))
    for x in range(60, 720, 118): k = r.uniform(.8, 1.2); g = (.16 + .1*r.random(), .46 + .12*r.random(), .20); p.rect(x - 7, y + 40, x + 7, y + 40 + 90*k, (.36, .25, .16)); p.disc(x, y + 40 + 140*k, 54*k, g); p.disc(x + 24, y + 40 + 112*k, 38*k, g); p.disc(x - 26, y + 40 + 116*k, 36*k, g)
    p.text('HƏR HƏYƏTDƏ BİR AĞAC', 1380, y + 158, 112, (.10, .32, .16), 'middle', 1190, fat=1.5); p.text('yazda əkirik, yayda kölgəsində otururuq', 1380, y + 86, 46, (.22, .40, .22), 'middle', 1190)
    return np.concatenate([p.done(), p.done()[-1:]], 0)
