"""Is the Absheron Hotel good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <AbsheronHotel.glb> hit=<AbsheronHotelHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Stone', 'White', 'Glass', 'Rail', 'Dark', 'Frame', 'Roof')
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 3 m': (1., 3.), 'slab round the glass foot, 14 m': (13.9, 14.3), 'canopy over the hall, 17.9 to 18.3 m': (17.9, 18.3), 'balconies, 45 to 50 m': (45., 50.), 'roof, 89.2 to 90.4 m': (89.2, 90.4), 'plant house, 95 m and up': (95., 96.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From the map (way 153128834) and the solved photographs, not from shape.py: README.md, "Sizes and how they were found"
MAP = [(-25.5, -15.7), (-26.0, -29.9), (-23.7, -35.5), (-17.0, -39.8), (-8.0, -42.0), (.6, -42.2), (8.1, -41.5), (17.7, -38.3), (24.3, -33.5), (28.5, -25.6), (21.9, 3.3), (24.8, 26.9), (23.8, 33.1), (18.7, 38.1), (11.8, 41.0), (3.8, 42.2), (-6.7, 41.4), (-15.2, 39.4), (-23.2, 35.3), (-28.0, 29.6), (-27.7, 15.0)]
FLOORS, STEP, FIRST, TOP, ROOF, GLASS, HALL = 18, 3.72, 19.64, 84.08, 90.1, 30.1, [(-45.8, -29.7), (-48.6, -1.9), (-46.0, 22.5)]


def hotel(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    w = of('White', 'Glass', 'Frame'); w = w[(w[:, 2] > 60) & (w[:, 2] < 88)][:, :2]; t = np.arctan2(w[:, 1], w[:, 0]); miss = []
    for x, y in MAP: d = np.abs((t - np.arctan2(y, x) + np.pi) % (2*np.pi) - np.pi) < .05; miss.append(abs(np.hypot(*w[d].T).max() - np.hypot(x, y)))
    print('   ', [round(float(v), 1) for v in miss]) if max(miss) > 4.8 else None; say(max(miss) < 4.8, f'outline of the tower against the map: {np.median(miss):.1f} m off in the middle, at most {max(miss):.1f} m')
    r = of('Rail'); r = r[(np.abs(r[:, 1]) > 30) & (r[:, 2] > 16)]; z = np.unique(r[:, 2].round(1)); g = np.split(z, np.nonzero(np.diff(z) > 1.5)[0] + 1); lo = np.array([q[0] for q in g]) - .06
    say(len(lo) == FLOORS, f'{len(lo)} balconies on each round end (photographs {FLOORS})'); say(max(abs(np.diff(lo)[:-1] - STEP)) < .12, f'{np.mean(np.diff(lo)[:-1]):.2f} m from floor to floor (photographs {STEP})'); say(abs(lo[0] - FIRST) < .15 and abs(lo[-1] - TOP) < .15, f'the lowest at {lo[0]:.2f} m, the highest at {lo[-1]:.2f} m (photographs {FIRST}, {TOP})')
    q = of('White'); e = q[(np.abs(q[:, 0] + 30.15) < .1) & (q[:, 2] > 88)]; say(len(e) and abs(e[:, 2].mean() - ROOF) < .6, f'edge of the roof at x {e[:, 0].mean():.1f}, {e[:, 2].mean():.1f} m high (photographs -30.2, {ROOF})')
    a = of('Glass'); a = a[(a[:, 0] < -25.2) & (a[:, 0] > -25.4) & (a[:, 2] > 40) & (np.abs(a[:, 1]) < 16)]; say(abs(np.ptp(a[:, 1]) - GLASS) < .3, f'the big glass front is {np.ptp(a[:, 1]):.1f} m wide (photographs {GLASS})')
    c = q[(q[:, 2] > 17.8) & (q[:, 2] < 18.3)][:, :2]; m = [np.hypot(*(c - h).T).min() for h in HALL]; say(max(m) < 1.2, f'edge of the canopy at most {max(m):.1f} m from the photographs'); say(P[:, 2].min() < -3, f'the foot goes down to {P[:, 2].min():.2f} m')


if __name__ == '__main__':
    eyes = [(x - 18, y, z) for x, y, z in ring(88, 1.6, 20) + ring(120, 1.6, 14, .2)] + ring(230, 3., 12, .1) + ring(420, 95., 12, .3) + ring(130, 45., 12, .1) + ring(110, 170., 8)
    land = ([(-600, -600, -.03), (600, -600, -.03), (600, 600, -.03), (-600, 600, -.03)], [(0, 1, 2), (0, 2, 3)])
    check.main(LINES, HEIGHTS, eyes, ((-72., -43., .5), (29., 43., 95.)), solid=ALL, more=hotel, hull_slack=1.8, ground=land)
