"""Is SOCAR Tower good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <SocarTower.glb> hit=<SocarTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape
from check import ring
ALL = ('Glass', 'Frame', 'Dark', 'Metal', 'Tile', 'White', 'Wood', 'Pave', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'lower storeys, 40 to 42 m': (40., 42.), 'waist, 108 to 111 m': (108., 111.), 'widest ledges, 155 to 165 m': (155., 165.), 'crown, 200 to 206 m': (200., 206.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights: what the photographs gave (README.md, "How the sizes were found")


def tower(say, P, F, M, names, N):
    """The measured plan at every height, the tips, the foot, and how far it is from the first model."""
    of = lambda n: P[np.unique(F[np.isin(M, [i for i, k in enumerate(names) if k == n])])]; glass = of('Glass'); tip = of('White'); tip = tip[tip[:, 2] > 150]
    say(abs(tip[:, 2].max() - shape.TIP) < .1, f'white tip of the back sail {tip[:, 2].max():.2f} m, from photographs {shape.TIP:.2f}, known height 209'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground'); worst = 0.
    for z in range(30, 175, 11):
        q = glass[(np.abs(glass[:, 2] - z) < 2.5) & (np.hypot(glass[:, 0], glass[:, 1] - 2) < 45) & (glass[:, 0] > -32)]; o = shape.outline(float(z), 40); o = np.concatenate([o + (np.roll(o, -1, 0) - o)*u for u in np.linspace(0, 1, 30)[:-1]]); d = np.min(np.linalg.norm(q[:, None, :2] - o[None], axis=2), 1); worst = max(worst, float(d.max())); print(f'     {z} m: {d.max():.2f}', q[d.argmax()].round(1)) if d.max() > 1.8 else None
    say(worst < 1.8, f'no pane of the tower lies further than {worst:.2f} m from the measured plan (at most 1.8: the free ends of the sails)'); old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['SocarTower']['lines']
    for h, l in old.items():
        a = np.concatenate([np.array(q) for q in l]); o = shape.outline(float(h), 30); print(f'     at {float(h):5.1f} m: x {o[:, 0].min():6.1f} to {o[:, 0].max():5.1f}, y {o[:, 1].min():6.1f} to {o[:, 1].max():5.1f}; first model x {a[:, 0].min():6.1f} to {a[:, 0].max():5.1f}, y {a[:, 1].min():6.1f} to {a[:, 1].max():5.1f}')


if __name__ == '__main__':
    eyes = ring(150, 1.7, 10) + ring(95, 1.7, 7, .3) + ring(300, 5., 5, .1) + ring(260, 120., 7, .2) + ring(200, 240., 4) + ring(120, 175., 5, .5) + [(8., -44., 1.7), (-20., -60., 1.7), (40., -8., 1.7), (30., 40., 1.7), (-10., 50., 1.7), (-2., -24., 1.7), (-22., -30., 1.7)]
    check.main(LINES, HEIGHTS, eyes, ((-72, -70, .5), (74, 54, shape.TIP)), solid=ALL, more=tower, hull_slack=1.)
