"""Is 28 Mall good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MallTwentyEight.glb> hit=<MallTwentyEightHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Stone', 'Slate', 'Plate', 'Metal', 'White', 'Glass', 'Dark', 'Frame', 'Roof', 'Lit')
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 3 m': (1., 3.), 'high openings, 8 to 10 m': (8., 10.), 'cornices of the towers, 22 to 23 m': (22., 23.), 'hall on the roof, 29.8 to 30.6 m': (29.8, 30.6), 'masts, 33 to 36 m': (33., 36.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From the map (way 188605211) and the solved photographs, not from shape.py: README.md, "Sizes and how they were found"
MAP = [(-39.7, 49.6), (-40.1, 34.9), (-37.0, 34.8), (-36.8, 22.9), (-56.8, -45.4), (-55.7, -47.5), (-38.9, -48.0), (-38.8, -49.3), (-23.9, -49.4), (-24.0, -48.0), (42.7, -47.8), (42.8, -49.3), (56.7, -49.7), (56.6, -35.5), (54.8, -35.6), (54.1, 37.0), (56.0, 37.0), (55.9, 49.0), (41.8, 49.6), (41.8, 47.4), (-24.3, 47.0), (-24.2, 49.2)]
DOMES = [(49.7, -42.6), (48.9, 42.6), (-32.0, 42.3), (-31.4, -42.5)]; DOME, MAST, HEAD, STEP, SLATE = 29.5, 34.85, 11.78, 7.93, 19.72


def mall(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    s = of('Stone'); s = s[(s[:, 2] > -4) & (s[:, 2] < 15)][:, :2]; miss = [np.hypot(*(s - m).T).min() for m in np.array(MAP)]; say(max(miss) < 1.6, f'the corners of the map lie {np.median(miss):.1f} m from the walls in the middle, at most {max(miss):.1f} m')
    m = of('Metal'); z = [m[np.hypot(*(m[:, :2] - d).T) < 3.][:, 2].max() for d in DOMES]; say(max(abs(np.array(z) - DOME)) < .4, f'four domes, {min(z):.1f} to {max(z):.1f} m high (photographs {DOME})')
    f = of('Frame'); z = [f[np.hypot(*(f[:, :2] - d).T) < 1.][:, 2].max() for d in DOMES]; say(max(abs(np.array(z) - MAST)) < .5, f'masts {min(z):.1f} to {max(z):.1f} m (photographs {MAST})')
    t = P[F[M == names.index('Lit')]]; t = t[(t[..., 0] > 54).all(1) & (np.abs(t[..., 1]) < 32).all(1) & (t[..., 2] < 12.5).all(1) & (t[..., 2] > .05).all(1)]; d = t.reshape(-1, 3); g = []
    for lo, hi in sorted(zip(t[..., 1].min(1), t[..., 1].max(1))):          # pictures less than a metre apart belong to one bay
        if g and lo - g[-1][1] < 1.: g[-1][1] = max(g[-1][1], hi)
        else: g.append([lo, hi])
    c = [(lo + hi)/2 for lo, hi in g]
    say(len(c) == 8 and max(abs(np.diff(c) - STEP)) < .1 and abs(np.mean(c)) < .4, f'{len(c)} lit bays on the square, {np.mean(np.diff(c)):.2f} m apart (photographs 8, {STEP})'); say(abs(d[:, 2].max() - HEAD) < .15, f'their heads at {d[:, 2].max():.2f} m (photographs {HEAD})')
    q = of('Slate'); say(abs(q[(q[:, 0] > 54) & (np.abs(q[:, 1]) > 18)][:, 2].max() - SLATE) < .25, f'the slate storey ends at {q[(q[:, 0] > 54) & (np.abs(q[:, 1]) > 18)][:, 2].max():.2f} m (photographs {SLATE})'); say(P[:, 2].min() < -3, f'the foot goes down to {P[:, 2].min():.2f} m')


if __name__ == '__main__':
    eyes = ring(82, 1.6, 20) + ring(110, 1.6, 14, .2) + ring(230, 3., 10, .1) + ring(420, 95., 12, .3) + ring(120, 45., 12, .1) + ring(90, 130., 8)
    land = ([(-600, -600, -.03), (600, -600, -.03), (600, 600, -.03), (-600, 600, -.03)], [(0, 1, 2), (0, 2, 3)])
    check.main(LINES, HEIGHTS, eyes, ((-57., -50., .5), (57., 50., 31.)), solid=ALL, more=mall, hull_slack=1.8, ground=land)
