"""Is Little Venice good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <LittleVenice.glb> hit=<LittleVeniceHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, carve, shape as S
HEIGHTS = {'all heights': (-1e9, 1e9), 'kerbs, .1 to .3 m': (.1, .3), 'decks of the bridges, 3 to 3.25 m': (3., 3.25), 'roofs, 9 to 10 m': (9., 10.02)}
LINES = json.load(open(os.path.join(here, 'lines.json'))) if os.path.exists(os.path.join(here, 'lines.json')) else {}
# from outside, from the hill, from the boats on both long canals, from the terrace and the lawns
EYES = check.ring(115, 1.6) + check.ring(135, 45., 16, .2) + [(*S.world(p, q), z) for p, q, z in [(13.4, q, .9) for q in (-70., -52., -20., -2., 12., 28., 40., 60.)] + [(-17.2, q, .9) for q in (-70., -56., -30., -10., 6., 22.)] + [(-24., q, 1.6) for q in range(-75, 26, 16)] + [(33., q, 1.6) for q in range(-75, 86, 16)] + [(-2., -20., 1.6), (-10., -34., 1.6), (6., -34., 1.6), (-9., -66., 1.6), (-26., 45., 1.6), (-14., 76., .9), (8., 33.4, .9)]]


def own(say, P, F, M, names, N):
    def top(p, q, r, z0, z1): x, y = S.world(p, q); a = P[(np.hypot(P[:, 0] - x, P[:, 1] - y) < r) & (P[:, 2] > z0) & (P[:, 2] < z1)]; return a[:, 2].max() if len(a) else -99.
    say(P[:, 2].min() <= S.FOOT + .01, f'foot at {P[:, 2].min():.2f} m, 3 m below the park'); t = P[F]; pool = M == names.index('HeroPool')
    say(pool.any() and abs(t[pool][:, :, 2].max() - S.FLOOR) < .02, f'floor of the canals at {t[pool][:, :, 2].max():.2f} m')
    say(abs(np.linalg.norm(N[pool]*.5, axis=1).sum()) > 0 and (N[pool][:, 2] > 0).all(), 'the floor looks up')
    for what, spot, want in (('kerb of the basin', (28.9, 20., 3., .1, .4), .24), ('deck of the north bridge', (18., 47.8, 3., 2.9, 3.3), 3.2), ('deck of the south bridge', (18., -33.4, 3., 2.9, 3.3), 3.2), ('roof of the north house', (-2., 55., 14., 9.5, 10.1), S.TOP), ('roof of the middle house', (-4., 15., 14., 9.5, 10.1), S.TOP)):
        h = top(*spot); say(abs(h - want) < .08, f'{what} {h:.2f} m; from photographs {want}')
    q = P[(P[:, 2] > S.WATER) & (P[:, 2] < 1.2)]; c, s = S.world(1, 0); u = q[:, 0]*c + q[:, 1]*s; v = -q[:, 0]*s + q[:, 1]*c; free = ~((np.abs(u - 13.6) < 1.5) & (np.abs(v - 47.8) < 2.))
    say(free.all(), f'a boat 3 m wide passes under the north bridge ({(~free).sum()} corners in the way)')


def land():
    """The park round the kerb and the sheet of water, which hide what goes down behind them."""
    pool = carve.inset(carve.closed([S.world(*x) for x in S.POOL]), S.WIDE - .06); far = [(-160., -160.), (160., -160.), (160., 160.), (-160., 160.)]; V, F = carve.fill([carve.closed(far), pool]); W, G = carve.fill([pool])
    return np.concatenate([np.column_stack([V, np.zeros(len(V))]), np.column_stack([W, np.full(len(W), S.WATER)])]), np.concatenate([np.asarray(F), np.asarray(G) + len(V)])


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-44., -88., .3), (43., 88., 10.)), solid=('HeroStone', 'HeroStep'), more=own, ground=land())
