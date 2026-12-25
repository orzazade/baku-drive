"""Is the Parachute Tower good enough for the game? The checks are in kit/check.py, the numbers of this tower here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ParachuteTower.glb> hit=<ParachuteTowerHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
HEIGHTS = {'all heights': (-1e9, 1e9), 'stone house, 2 to 4.4 m': (2., 4.4), 'steel at 12 to 16 m': (12., 16.), 'clock, 43.5 to 49.4 m': (43.5, 49.4), 'lookout, 63.6 to 65.1 m': (63.6, 65.1)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# Measured in three photographs, not taken from shape.py: README.md, "How the sizes were found"
TIP, WIDE, LEGS = 74.4, 9.12, {9.23: 2.98, 17.58: 2.77, 25.98: 2.51, 34.56: 2.28, 53.73: 1.745, 59.26: 1.575}
LAMPS = ('Line', 'Frame', 'Clock', 'Red', 'Green', 'Blue')


def tower(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    say(abs(P[:, 2].max() - TIP) < .1, f'top at {P[:, 2].max():.2f} m, {TIP} in the photographs (within 0.1)'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m down')
    c = P[(P[:, 2] > 43.7) & (P[:, 2] < 49.2)]; w = np.ptp(c[:, :2], axis=0); say(np.all(np.abs(w - WIDE) < .25), f'clock decks {w[0]:.2f} x {w[1]:.2f} m, {WIDE} in the photographs (within 0.25)')
    s = of('Steel'); far = 0.
    for z, h in LEGS.items():
        q = s[np.abs(s[:, 2] - z) < .10]; q = q[(np.abs(np.abs(q[:, 0]) - np.abs(q[:, 1])) < .35) & (np.abs(q[:, 0]) > h*.8) & (np.abs(q[:, 0]) < h*1.2)]; far = max(far, abs(np.abs(q[:, :2]).mean() - h) if len(q) else 9.)
    say(far < .15, f'legs within {far:.2f} m of the photographs at {len(LEGS)} heights (at most 0.15)')
    n = {k: len(of(k)) for k in LAMPS}; say(all(v > 20 for v in n.values()), f'lamps of their own material: {n}'); r = of('Red'); say(r[:, 2].max() > 74., 'red lamp on the tip')
    k = of('Clock'); say(all((k[:, 2] > a).any() and (k[:, 2] < b).any() for a, b in ((46.9, 46.1),)) and all(np.any(d > 4.4) for d in (k[:, 0], -k[:, 0], k[:, 1], -k[:, 1])), 'figures on all four sides of both decks')


if __name__ == '__main__':
    eyes = np.concatenate([ring(12., 1.7, 22), ring(45., 1.7, 22, .07), ring(60., 24., 16, .03), ring(90., 70., 14, .1)])
    check.main(LINES, HEIGHTS, eyes, ((-5., -5., 0.), (6., 5., 74.)), solid=('Steel', 'Plate', 'Stone', 'Dark', *LAMPS), more=tower, hull_slack=.10)          # the leaves of the palms reach past the hull
