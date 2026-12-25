"""Is Deniz Mall good enough for the game? The checks are in kit/check.py, the numbers of this building here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <DenizMall.glb> hit=<DenizMallHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
ALL = ('Shell', 'White', 'Dark', 'Zinc', 'Glass', 'Bud', 'Frame', 'Mesh', 'Deck')
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 3 m': (1., 3.), 'valleys of the shells, 24.5 to 27 m': (24.5, 27.), 'tips of the shells, 37 to 39.5 m': (37., 39.5), 'red sheets, 46 to 48 m': (46., 48.), 'cap, 68 to 72 m': (68., 72.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# From the map (way 732972138) and the solved photographs, not from shape.py: README.md, "How the sizes were found"
TIP, VALLEY, TOP, TIP_Z, ARCH = 88.2, 63.7, 71.1, 39.0, (50.0, 71.3)
AT, TURN = (-431.8, -1305.3), 120.; FIRST = 277.6                   # place and turn of the first model; compass direction of the shell over the front
# The outline of the map, metres east and north of its middle
MAP = [(-61.7, -17.0), (-85.1, 4.8), (-86.3, 7.8), (-87.4, 10.7), (-86.0, 13.5), (-84.7, 16.2), (-54.6, 31.6), (-56.6, 64.5), (-53.2, 70.7), (-45.7, 71.6), (-16.1, 62.0), (5.8, 86.3), (11.5, 87.4), (16.7, 84.7), (32.9, 55.4), (65.5, 57.0), (69.8, 53.9), (71.2, 47.7), (61.8, 16.0), (85.0, -7.0), (85.5, -12.0), (81.2, -17.2), (55.0, -31.2), (55.7, -65.5), (52.7, -70.7), (46.1, -71.4), (16.9, -61.7), (-5.2, -84.8), (-11.5, -86.6), (-17.2, -83.4), (-31.1, -55.5), (-64.4, -56.9), (-70.3, -53.7), (-71.7, -46.9)]


def mall(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    s = of('Shell', 'White'); s = s[(np.hypot(s[:, 0], s[:, 1]) > 40) & (s[:, 2] > 22)]; r = np.hypot(s[:, 0], s[:, 1]); a = np.degrees(np.arctan2(s[:, 1], s[:, 0]))
    # compass direction of a point of the file: x looks to TURN + 90, y to TURN
    az = (TURN + 90 - a) % 360; far, near, zt = [], [], []
    for k in range(8):
        d = (az - FIRST - 45*k + 180) % 360 - 180; q = np.abs(d) < 3; i = np.argmax(np.where(q, r, 0)); far.append(r[i]); zt.append(s[i, 2]); e = (az - FIRST - 45*k - 22.5 + 180) % 360 - 180; near.append(r[np.abs(e) < .35].max())
    say(max(abs(np.array(far) - TIP)) < .5, f'the eight tips lie {min(far):.2f} to {max(far):.2f} m from the middle, towards {FIRST} and every 45 degrees on (map and photographs {TIP})')
    say(max(abs(np.array(near) - VALLEY)) < .6, f'the valleys between them {min(near):.2f} to {max(near):.2f} m (map {VALLEY})'); say(max(abs(np.array(zt) - TIP_Z)) < .8, f'the tips are {min(zt):.1f} to {max(zt):.1f} m high (photographs {TIP_Z})')
    say(abs(P[:, 2].max() - TOP) < .5, f'highest point {P[:, 2].max():.2f} m (photographs {TOP})'); say(P[:, 2].min() <= -3.19, f'the foot goes down to {P[:, 2].min():.2f} m')
    b, c = radians(TURN + 90), radians(TURN); X = np.array([sin(b), cos(b)]); Y = np.array([sin(c), cos(c)]); w = s[:, :1]*X + s[:, 1:2]*Y; i = np.floor((np.degrees(np.arctan2(w[:, 0], w[:, 1])) % 360)*4).astype(int); o = np.zeros((1440, 2)); R = np.hypot(*w.T)
    for j in np.argsort(R): o[i[j]] = w[j]
    o = o[np.hypot(*o.T) > 30]; miss = [np.hypot(*(o - m).T).min() for m in MAP]; say(max(miss) < 2.6, f'corners of the map outline lie {np.median(miss):.1f} m from the edge of the shells in the middle, at most {max(miss):.1f} m')
    h = of('White'); t = radians(-22.4); q = h[:, :2]@np.array([[cos(t), sin(t)], [-sin(t), cos(t)]])
    for name, u, v in (('front', q[:, 0], -q[:, 1]), ('right', -q[:, 1], -q[:, 0]), ('back', q[:, 0], q[:, 1]), ('left', q[:, 1], q[:, 0])):
        on = (np.abs(v - ARCH[1]) < .4) & (h[:, 2] < 12); say(on.any() and abs(np.abs(u[on]).max() - ARCH[0]) < .3 and abs(h[on, 2].max() - 10.1) < .3, f'arch on the {name}: {2*np.abs(u[on]).max() if on.any() else 0:.1f} m wide, {h[on, 2].max() if on.any() else 0:.1f} m high')


if __name__ == '__main__':
    eyes = ring(140, 1.6, 16) + ring(105, 1.6, 12, .2) + ring(260, 3., 12, .1) + ring(520, 95., 12, .3) + ring(170, 60., 12, .1) + ring(120, 160., 8)
    land = ([(-600, -600, -.03), (600, -600, -.03), (600, 600, -.03), (-600, 600, -.03)], [(0, 1, 2), (0, 2, 3)])
    check.main(LINES, HEIGHTS, eyes, ((-88., -88., .5), (88., 88., 71.)), solid=ALL, more=mall, hull_slack=1.2, ground=land)
