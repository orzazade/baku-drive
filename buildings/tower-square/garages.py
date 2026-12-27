"""The low stone row between the garden of the Maiden Tower and the avenue (OpenStreetMap w447360329): garages with red gates at one end, small shops with glass at the other."""
from house import *
OX, OY = -443., -466.; q = lambda *P: [(x - OX, y - OY) for x, y in P]
A, B, C, D = q((-451.2, -476.7), (-430.2, -462.6), (-434.5, -456.2), (-455.6, -470.3)); F, SPLIT = -1.02, 9.6
def gate(u, w, h, small=False):
    """A red plank gate with iron straps."""
    poly = m.rect(u, w, F, F + h); red = lin('6a2a1c')
    def f(o):
        reveal(o, .29, foot=True); n = 1 if small else 2; m.flat(m.grow(poly, .09), -.262, 'HeroDark', DARK)
        for i in range(n):
            x0 = u - w/2 + w*i/n + .006; x1 = u - w/2 + w*(i + 1)/n - .006; k = max(3, round((x1 - x0)/.16))
            for j in range(k): m.box(x0 + (x1 - x0)*j/k + .002, x0 + (x1 - x0)*(j + 1)/k - .002, -.25, -.20, F - .03, F + h - .01, mat='HeroWood', tone=red*(.9 + .08*(j % 3)), bevel=.004)
            for z in (.35, h - .45): m.box(x0 + .02, x1 - .06, -.202, -.188, F + z, F + z + .08, mat='HeroIron', tone=BLACK, bevel=0)
    return Opening(u, F, w, h, f, poly)
def glass(u, z0, w, h, k): return win(u, z0, w, h, 0., wood=2, cols=() if w < 1.3 else (.5,), bars=(), deep=.16, kind=(24 + k,), sill=False, frame=.05)
def build():
    W = np.hypot(B[0] - A[0], B[1] - A[1]); t = (np.array(B) - A)/W; o = np.array([t[1], -t[0]]); s = tuple(np.array(A) + t*SPLIT); s2 = tuple(np.array(A) + t*SPLIT + o*.0); T1, T2 = F + 3.55, F + 3.15
    ashlar(A, s, F - 1.6, T1, [gate(1.6, 2.2, 2.45), gate(4.35, 1.05, 2.1, True), gate(7.2, 2.3, 2.45)], seed=1, low=.20, high=.27, length=(.22, .42)); ashlar(s2, B, F - 1.6, T2, [glass(2.4, F + .15, 1.7, 2.1, 1), glass(5.7, F + .9, 1.2, 1.2, 3), glass(8.6, F + .1, 1.3, 2.2, 5), glass(12.2, F + .1, 1.5, 2.2, 6)], seed=2, low=.24, high=.30, length=(.4, .9))
    ashlar(B, C, F - 1.6, T2, seed=3); k = np.array(D) - A; m2 = tuple(np.array(s) + k); ashlar(C, m2, F - 1.6, T2, seed=4, length=(.5, 1.)); ashlar(m2, D, F - 1.6, T1, seed=5, length=(.5, 1.)); ashlar(D, A, F - 1.6, T1, seed=6)
    ashlar(s, m2, T2 - .3, T1, seed=7, drips=False)
    coping([A, s, m2, D], T1, out=.10, high=.14, deep=.34, closed=True, inner=T1 - .32); lid([A, s, m2, D], T1 - .26, SAND*.8); coping([s, B, C, m2], T2, out=.10, high=.14, deep=.34, closed=True, inner=T2 - .32); lid([s, B, C, m2], T2 - .26, SAND*.8)
    for i, u in enumerate((SPLIT + .7, SPLIT + 4.1, SPLIT + 10.2)): x, y = np.array(A) + t*u + o*.4; pot(x, y, F, .24, .4, 70 + i, square=True)
    with side(A, B) as L_:
        for u in (3.2, 5.6, SPLIT + 1.1, SPLIT + 4.3, SPLIT + 7.2, SPLIT + 10.4): m.box(u - .16, u + .16, .0, .09, F + 2.75, F + 2.86, mat='HeroIron', tone=BLACK, bevel=.01); m.box(u - .12, u + .12, .01, .08, F + 2.70, F + 2.752, mat='HeroLamp', tone=(.9, .8, .55), bevel=0)
        m.box(-.05, L_ + .05, -.34, 1.5, F - 1.2, F + .004, mat='HeroPave', tone=GREY*.9, bevel=.012)
def hull(): t = np.array(B) - A; t /= np.hypot(*t); o = np.array([t[1], -t[0]]); m.hull_prism([A, B, C, D], F - 2., F + 3.6); m.hull_prism([tuple(np.array(A) + o*1.5), tuple(np.array(B) + o*1.5), B, A], F - 2., F)
