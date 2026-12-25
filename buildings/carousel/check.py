"""Is the carousel good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- Carousel.glb hit=CarouselHit.glb [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, -3 m': (-9., -2.9), 'arches, 3.4 to 4.4 m': (3.4, 4.4), 'cornice, 5.4 to 6.3 m': (5.4, 6.3), 'cupola, above 10.5 m': (10.5, 20.)}
f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)) if os.path.exists(f) else {k: [0]*4 for k in HEIGHTS}          # low x, high x, low y, high y at these heights
# Read off the photograph of 26 September 2016, not taken from shape.py (README.md, "How the sizes were found"); heights there count from the terrace, .30 above zero
T = .30
SEEN = {'top of the cornice': (6.08, 'Paint', 9.08, 9.16), 'top of the shells': (6.50, 'Paint', 9.05, 9.6), 'slab on the piers': (2.95, 'Marble', 9.05, 9.6)}


def own(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; r = lambda q: np.hypot(q[:, 0], q[:, 1])
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    m = of('Marble'); q = m[(r(m) > 9.0) & (r(m) < 9.3) & (m[:, 2] > T + .5) & (m[:, 2] < T + 2.4)]; a = np.sort(np.degrees(np.arctan2(q[:, 0], -q[:, 1]))); n = int((np.diff(np.r_[a, a[0] + 360]) > 8).sum()); say(n == 10, f'{n} piers, 10 fit the photograph best')
    c = of('Landscape'); c = c[c[:, 2] > 4]; a = np.sort(np.degrees(np.arctan2(c[:, 0], -c[:, 1]))); n = int((np.diff(np.r_[a, a[0] + 360]) > 3).sum()); say(n == 20, f'{n} painted panels, 18 degrees apart in the photograph')
    for what, (h, k, r0, r1) in SEEN.items(): q = of(k); a = np.abs((np.degrees(np.arctan2(q[:, 0], -q[:, 1])) + 9) % 18 - 9); q = q[(r(q) > r0) & (r(q) < r1) & (q[:, 2] < T + h + .60) & (q[:, 2] > T + h - .6) & ((a < 2.4) if 'cornice' not in what else (a > 2.6) & (a < 4.2))][:, 2].max() - T; say(abs(q - h) < .10, f'{what} at {q:.2f} m over the terrace, {h} in the photograph (within 0.10)')
    q = P[r(P) < .8][:, 2].max() - T; say(abs(q - 11.48) < .15, f'tip of the cupola at {q:.2f} m over the terrace, 11.48 in the photograph (within 0.15)')
    # the turning part: a mesh of its own, zero on the axis, nothing of the house in its way
    turn = lambda k: k.startswith('Turn'); t, h = of(*[k for k in names if turn(k)]), of(*[k for k in names if not turn(k)]); say(len(t) > 1000, f'the turning part has {len(t):,} corners in its own materials'); R, z0, z1 = r(t).max(), t[:, 2].min(), t[:, 2].max()
    c = [(q[:, 0].min() + q[:, 0].max())/2 for q in (t, t[:, [1, 0]])]; say(max(map(abs, c)) < .01, f'its middle lies {max(map(abs, c))*100:.1f} cm from the axis (at most 1)')
    tri = P[F[~np.isin(M, [i for i, n in enumerate(names) if turn(n)])]].mean(1); near = tri[(np.hypot(tri[:, 0], tri[:, 1]) < R + .15) & (tri[:, 2] > z0 + .01) & (tri[:, 2] < z1)]; v = h[(r(h) < R + .15) & (h[:, 2] > z0 - .02) & (h[:, 2] < z1 + .02)]; say(not len(near) and not len(v), f'it turns freely: {len(near) + len(v)} spots of the house within {R + .15:.2f} m of the axis between {z0:.2f} and {z1:.2f} m')


def nodes(path):
    """The two objects of the file: where they stand."""
    import struct
    with open(path, 'rb') as g: b = g.read(20); n = struct.unpack('<I', b[12:16])[0]; return json.loads(g.read(n))


if __name__ == '__main__':
    path = [x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][0]; d = nodes(path); name = os.path.splitext(os.path.basename(path))[0]; own_ = own
    def more(say, *a): own_(say, *a); say([k['name'] for k in d['nodes']] == [name, name + 'Turn'] and not any(set(k) & {'translation', 'rotation', 'matrix', 'scale'} for k in d['nodes']), 'two objects, ' + ' and '.join(k['name'] for k in d['nodes']) + ', both with their zero on the axis')
    eyes = ring(19., 1.9, 24, .1) + ring(11.3, 1.9, 20, .3) + ring(45., 1.6, 12, .2) + ring(60., 40., 12) + ring(200., 90., 8, .2)
    check.main(LINES, HEIGHTS, eyes, ((-15.5, -15.5, .4), (15.5, 15.5, 9.)), solid=('Marble', 'Paint', 'Landscape', 'Bulb', 'Pane', 'Frame', 'Paving', 'TurnPaint', 'TurnPanel', 'TurnBrass'), more=more, hull_slack=.35)
