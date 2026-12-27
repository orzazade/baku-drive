"""Is FillingStation<n>.glb good enough for the game? The checks are in kit/check.py, what only a filling station needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FillingStation3.glb [hit=<dir>/FillingStation3Hit.glb] [measure=1] [spoil=lane|roof|lamps]
spoil breaks the station in memory (a pump on the lane, a roof one metre lower, no lamps); then the check has to fail. lines.json holds the outer lines of the finished models."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from places import P as PLACES
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]; NAME = os.path.basename(path)[:-4]; p = PLACES[NAME]
HEIGHTS = {'all heights': (-1e9, 1e9), 'ground': (-3.3, 2.), 'roof': (4.4, 1e9)}; f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)).get(NAME, {}) if os.path.exists(f) else {}
x0, x1, y0, y1 = LINES.get('all heights', (-20, 20, -20, 20)); mx, my, r = (x0 + x1)/2, (y0 + y1)/2, max(x1 - x0, y1 - y0)/2
EYES = check.ring(r + 12, 1.3, 20, 0., mx, my) + check.ring(r + 40, 1.6, 20, .15, mx, my) + check.ring(r + 45, 30., 10, .3, mx, my) + [(x, y + s*3.1, 1.3) for x, y in p['isles'] for s in (-1, 1)]


def more(say, P, F, M, names, N):
    P = P.copy(); bad = OPT.get('spoil'); at = lambda k: M == names.index(k)
    if bad == 'roof': P[:, 2] = np.where(P[:, 2] > 4.3, P[:, 2] - 1., P[:, 2])
    LAMP, GLOW = ('Lamp', 'Lamp') if p.get('night') else ('HeroLamp', 'HeroGlow')
    if bad == 'lamps': k = ~at(LAMP); F, N, M = F[k], N[k], M[k]
    t = P[F]; lo, hi = t[:, :, 2].min(1), t[:, :, 2].max(1)
    if bad == 'lane' and p['lanes']: a, b = map(np.array, p['lanes'][0]); t = np.concatenate([t, [[(*((a + b)/2 + d), 1.) for d in ((-.5, 0), (.5, 0), (0, .5))]]]); lo, hi = t[:, :, 2].min(1), t[:, :, 2].max(1)
    def close(q, a, b): a, b = np.array(a), np.array(b); d = b - a; s = np.clip(((q - a)@d)/(d@d), 0, 1); return np.linalg.norm(q - a - s[..., None]*d, axis=-1)
    low = (lo < 4.4) & (hi > .05)
    for a, b in p['lanes']: d = close(t[low][:, :, :2], a, b).min() if low.any() else 99.; say(d >= 2.1, f'lane of the map through the station: nothing under 4.4 m stands nearer than {d:.2f} m to its middle (at least 2.10)')
    # along every island a car 1.9 m wide and 1.6 m high passes on both sides, inside the station
    for x, y in p['isles']:
        for s in (-1, 1):
            a, b = sorted((y + s*.70, y + s*2.9)); q = low & (t[:, :, 0].max(1) > x - 4.5) & (t[:, :, 0].min(1) < x + 4.5) & (t[:, :, 1].max(1) > a) & (t[:, :, 1].min(1) < b) & (hi > .2); say(not q.any(), f'2.2 m free beside the island at {x}, {y}, side {s:+d}; {q.sum()} triangles in the way')
    for q in p['roofs']:
        e = (t[:, :, 0].min(1) > q[0] - .02) & (t[:, :, 0].max(1) < q[1] + .02) & (t[:, :, 1].min(1) > q[2] - .02) & (t[:, :, 1].max(1) < q[3] + .02); u = lo[e & (N[:, 2] < -.9) & (lo > q[4] - .2) & (hi - lo < .01)]; say(len(u) and u.min() >= q[4] - .09 and q[4] >= 4.4, f'underside of the roof at {u.min() if len(u) else 0:.2f} m (at least 4.40)')
        top = hi[e].max(); say(abs(top - q[4] - q[5]) < .1, f'its edge ends at {top:.2f} m')
    n = (at(LAMP) & (N[:, 2] < -.9)).sum()//2 if LAMP in names else 0; say(n >= 2, f'{n} lamps under the roof'); say(p['board'] is None or (at(GLOW) & (N[:, 2] > -.9)).sum() > 2000, 'prices shine')
    say(P[:, 2].min() < -3., f'goes down to {P[:, 2].min():.2f} m')


check.MAX_BYTES = 6_000_000
check.main(LINES, HEIGHTS if 'measure' in OPT or 'roof' in LINES else {}, EYES, ((x0, y0, .05), (x1, y1, 6.4)), solid=('HeroPaint', 'HeroConcrete', 'HeroSteel', 'HeroLamp', 'HeroGlow', 'Lamp'), more=more, hull_slack=8.)          # the hull leaves the roof out, which reaches up to 7.6 m beyond the outermost island
