"""Is MuseumCentre.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MuseumCentre.glb> [hit=<MuseumCentreHit.glb>] [list=30] [measure=1]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, museum as S
HEIGHTS = {'all heights': (-1e9, 1e9), 'columns, 8 to 10 m': (8., 10.), 'beam, 17.2 to 18 m': (17.2, 18.), 'top, over 21 m': (21., 1e9)}
FOOT_WAS = {'all heights': (-27.175, 27.175, -28.62, 22.475), 'columns, 8 to 10 m': (-26.579, 26.579, -24.479, 21.879), 'beam, 17.2 to 18 m': (-26.35, 26.35, -21.65, 21.65), 'top, over 21 m': (-26.47, 26.47, -21.77, 21.77)}
BOX = ((-27., -26., .3), (27., 23., 21.)); SOLID = ('HeroStone', 'HeroStep', 'HeroRoof')
EYES = [(x, -52., 1.7) for x in range(-48, 49, 12)] + [(x, -32., 1.7) for x in range(-24, 25, 8)] + [(x, -19., 3.6) for x in (-23.5, -11.7, 0., 11.7, 23.5)] + [(s*50., y, 1.7) for s in (-1, 1) for y in (-20, 0, 20)] + [(s*31., y, 1.7) for s in (-1, 1) for y in (-14, 4, 18)] + [(x, 40., 1.7) for x in range(-36, 37, 12)] + check.ring(120, 60., 14, .2) + check.ring(80, 30., 10, .1)


def known(say, P, F, M, names, N):
    """The sizes that the solved photographs gave (README.md)."""
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]; stone, step, glass = of('HeroStone'), of('HeroStep'), of('HeroDome'); at = lambda *b: stone[np.all([(stone[:, i] > lo) & (stone[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    def size(what, got, want, off): got = float(got); say(abs(got - want) <= off, f'{what}: {got:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    end = lambda a, f, no=0.: f(a) if len(a) else no
    size('length over the ledge', np.ptp(at((-40, 40), (-30, 30), (20., 20.3))[:, 0]), 54.3, .15); size('depth over the ledge', np.ptp(at((-40, 40), (-30, 30), (20., 20.3))[:, 1]), 44.9, .15); size('top of the wall', end(at((-24, 24), (-22., -21.5), (21, 22))[:, 2], np.max), 21.45, .06)
    size('floor of the open front', end(at((-15, 15), (-22.4, -22.1), (1, 3))[:, 2], np.max, 0.) or end(step[(step[:, 1] > -22.4) & (step[:, 1] < -17.) & (abs(step[:, 0]) < 15)][:, 2], np.max), S.FL, .03); size('foot of the stairs', end(step[:, 1], np.min), S.PF - S.TREAD*13, .05); size('top of the dome', end(glass[np.hypot(glass[:, 0], glass[:, 1] - .2) < 1.5][:, 2], np.max), 26.85, .15)
    for k, x in enumerate(S.FRONT):                               # twelve columns, each alone with air round it
        a = at((x - 1.1, x + 1.1), (S.YF - 1.1, S.YF + 1.1), (8., 11.)); w = np.ptp(a[:, 0]) if len(a) else 0.; (1.36 < w < 1.52) or say(False, f'column {k + 1} is {w:.2f} m thick, wanted 1.36 to 1.52')
    a = np.array([S.X, S.YR]); half = sum(len(at((s*S.X - 1., s*S.X + 1.), (y - .9, y + .9), (8., 11.))) > 60 for s in (-1, 1) for y in S.SIDE); say(half == 18, f'{half} half columns on the two sides, wanted 18')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=.60)
