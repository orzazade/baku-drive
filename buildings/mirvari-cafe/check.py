"""Is the Mirvari cafe good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MirvariCafe.glb> hit=<MirvariCafeHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
HEIGHTS = {'all heights': (-1e9, 1e9), 'low storey, -2.5 to -0.8 m': (-2.5, -.8), 'edge of the floor, -0.5 to 0 m': (-.5, .0), 'petals, 3 to 5.8 m': (3., 5.8)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# Measured in two photographs and on the street map, not taken from shape.py: README.md, "How the sizes were found"
TIPS, PEAK, CROWN, STACK = 11.4, 5.60, 3.9, 8.05


def cafe(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    s = of('Shell', 'Ceiling'); d = np.hypot(s[:, 0], s[:, 1]); a = np.degrees(np.arctan2(s[:, 1], s[:, 0])); far = [d[np.abs((a - t + 180) % 360 - 180) < 6].max() for t in -67.5 + 45*np.arange(8)]
    say(max(abs(x - TIPS) for x in far) < .25, f'eight tips {min(far):.2f} to {max(far):.2f} m from the middle, {TIPS} on the street map (within 0.25)')
    say(abs(s[:, 2].max() - PEAK) < .15, f'petals up to {s[:, 2].max():.2f} m, {PEAK} in the photographs (within 0.15)'); c = s[d < .3][:, 2].max(); say(abs(c - CROWN) < .15, f'middle of the shell at {c:.2f} m, {CROWN} in the photographs (within 0.15)')
    f = of('Pebble'); f = f[(f[:, 2] < .02) & (np.hypot(f[:, 0], f[:, 1]) > 6.9)]; t = np.degrees(np.arctan2(f[:, 1], f[:, 0])); say(all((np.abs((t - x + 180) % 360 - 180) < 5).any() for x in -90. + 45*np.arange(8)), 'eight feet stand on the floor')
    say(abs(P[:, 2].max() - STACK) < .1, f'chimney to {P[:, 2].max():.2f} m, {STACK} in the photographs (within 0.1)'); say(P[:, 2].min() <= -5.75, f'foot at {P[:, 2].min():.2f} m, at least 3 m under the paving at -2.75')
    n = len(of('Light')); say(n > 100, f'lamps of their own material: {n} corners')


if __name__ == '__main__':
    eyes = np.concatenate([ring(16., 1.7, 22), ring(16., -1.1, 16, .05), ring(45., .4, 22, .07), ring(60., 24., 16, .03), ring(2.5, 1.9, 10, .1)])
    check.main(LINES, HEIGHTS, eyes, ((-10., -11., -2.5), (10., 10., 6.)), solid=('Shell', 'Ceiling', 'Pebble', 'Slate', 'Marble', 'Granite', 'Panel', 'Dark', 'Light'), more=cafe)
