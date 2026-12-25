"""Is the Baku Crystal Hall good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <CrystalHall.glb> hit=<CrystalHallHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Skin', 'Metal', 'Steel', 'Siding', 'Roof', 'Glass', 'Frame', 'Pave')
HEIGHTS = {'all heights': (-1e9, 1e9), 'widest line of the skin, 8 to 9 m': (8., 9.), 'low points of the edge, 19 to 20 m': (19., 20.), 'tops of the kites, 23 to 24 m': (23., 24.2)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From the first model, the photographs and the papers, not from shape.py: README.md, "How the sizes were found"
WIDE, LONG = 84.31, 103.71; BAYS, PANELS, TOPS, LOWS = 36, 180, 23.65, 19.55


def hall(say, P, F, M, names, N):
    faces = lambda *k: np.isin(M, [i for i, n in enumerate(names) if n in k]); of = lambda *k: P[np.unique(F[faces(*k)])]
    s = of('Skin'); w, l = np.abs(s[:, 0]).max(), np.abs(s[:, 1]).max(); d = max(abs(w - WIDE), abs(l - LONG)); say(d < .35, f'skin {2*w:.2f} x {2*l:.2f} m, the first model {2*WIDE} x {2*LONG}: {d*100:.0f} cm (at most 35)')
    # the outline as seen from outside: height of the upper edge all the way round
    e = of('Metal'); a = np.arctan2(e[:, 1]/LONG, e[:, 0]/WIDE); top = e[:, 2] > 23.2
    b = np.sort(a[top]); n = (np.diff(np.concatenate([b, [b[0] + 2*np.pi]])) > .05).sum(); say(n == BAYS, f'{n} tops round the edge, {BAYS} in the photographs')
    t = s[s[:, 2] > 21.5][:, 2]; say(abs(t.max() - TOPS) < .4, f'tops of the cloth at {t.max():.2f} m, {TOPS} in the photographs (within 0.4)')
    c = of('Skin'); c = c[c[:, 2] > 17]; u = np.arctan2(c[:, 1]/LONG, c[:, 0]/WIDE); q = np.abs(c[:, 0]/WIDE)**3.45 + np.abs(c[:, 1]/LONG)**3.45; j = np.flatnonzero(np.diff(b) > .05); v = []
    for lo, hi in zip(b[j], b[j + 1]): i = np.flatnonzero((u > lo) & (u < hi)); v.append(c[i[np.argmin(q[i])]][2])
    v = np.array(v); say(np.abs(v - LOWS).max() < .5, f'low points between them at {v.min():.2f} to {v.max():.2f} m, {LOWS} in the photographs (within 0.5)')
    f = np.flatnonzero(faces('Skin'))
    # five flat sheets to a bay: two halves of the kite, two above, and the folded one below counted once
    low = P[np.unique(F[f])]; feet = low[(low[:, 2] < .75)]; q = np.sort(np.arctan2(feet[:, 1]/LONG, feet[:, 0]/WIDE)); m = (np.diff(np.concatenate([q, [q[0] + 2*np.pi]])) > .05).sum(); say(m == BAYS, f'{m} feet on the ground, so {m*5} panels, {PANELS} in the papers')
    i = names.index('Led'); L = P[F[M == i]].reshape(-1, 3, 3).mean(1); on = np.abs(L[:, 2]) > 1.6; say((M == i).sum() > 30000 and L[on][:, 2].max() > 20 and L[on][:, 2].min() < 3, f'{(M == i).sum()//12:,} lamps from {L[on][:, 2].min():.1f} to {L[on][:, 2].max():.1f} m, a material of their own')
    roof = of('Roof'); say(24.5 < roof[:, 2].max() < 27.5, f'roof up to {roof[:, 2].max():.2f} m'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__':
    glb = [a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]
    def more(say, *a): hall(say, *a); t = check.tint(glb, 'Skin')[1].mean(); say(t > .19, f'cloth {t:.2f} bright (at least 0.19): no shade of the bars run over the sheets')
    # round the hall on lines of its own shape, a rectangle with very round corners
    oval = lambda k, z, n, t=0.: [(*(np.array([k*WIDE*np.cos(a), k*LONG*np.sin(a)])*(abs(np.cos(a))**3.45 + abs(np.sin(a))**3.45)**(-1/3.45)), z) for a in np.linspace(0, 2*np.pi, n, endpoint=False) + t]
    eyes = oval(1.09, 1.7, 40) + oval(1.09, 1.7, 20, .06) + oval(1.45, 1.7, 14) + oval(1.3, 12., 14, .1) + oval(1.5, 45., 10) + oval(.75, 32., 8) + oval(.925, 2.2, 36, .087) + oval(2.6, 4., 8, .2)
    check.main(LINES, HEIGHTS, eyes, ((-86, -105, .3), (86, 105, 25.)), solid=ALL, more=more, hull_slack=.6)
