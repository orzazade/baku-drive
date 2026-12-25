"""Are the houses of the Museum of Art good enough for the game? The checks are in kit/check.py, the numbers of these houses here. The file name says which of the two is looked at.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ArtMuseum1.glb> hit=<ArtMuseum1Hit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
NAME = os.path.basename([x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][0])[:-4]; ONE = NAME == 'ArtMuseum1'
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .5 to 1.4 m': (.5, 1.4), 'main floor, 8 to 10 m': (8., 10.), 'top': (17., 1e9) if ONE else (20.5, 1e9)}
LINES = json.load(open(os.path.join(here, 'lines.json'))).get(NAME, {})          # low x, high x, low y, high y at these heights (README.md, "How the sizes were found")
# at 1.6 m one ray to the school met the edge between two stones exactly and slipped through a closed wall; rays 2 mm beside it do not
EYES = check.ring(75, 1.6) + check.ring(48, 1.6 if ONE else 1.65, shift=.13) + check.ring(95, 45., 12, .2) + ([(x, -31., 1.6) for x in range(-16, 17, 4)] + [(-24., y, 1.6) for y in range(-22, 24, 6)] if ONE else [(x, -36., 1.6) for x in range(-22, 22, 5)] + [(-28., y, 1.6) for y in range(-25, 30, 7)] + [(12., 4., 1.6), (2., 10., 1.6)])


def own(say, P, F, M, names, N):
    at = lambda z0, z1, *b: P[(P[:, 2] > z0) & (P[:, 2] < z1) & np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]
    say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the pavement')
    if ONE:
        q = at(.5, 1.4, (-16.6, 15.7), (-23.9, 24.1)); w = q[:, 0].max() - q[:, 0].min(); say(abs(w - 2*S.X - 2*S.PD) < .1, f'width of the house at its foot {w:.2f} m (map: 31.7)')
        for what, box, want in (('top of the cornice, garden corner', ((-16.6, -11.), (-25., -13.4)), S.CORN),): z = at(11., S.CORN + .03, *box)[:, 2].max(); say(abs(z - want) < .06, f'{what} {z:.2f} m; from photographs {want}')
        q = at(4., 6.5, (-10.5, -3.), (-40., -23.9)); say(abs(-q[:, 1].min() + S.YF - S.PORCH) < .3, f'the porches stand {-q[:, 1].min() + S.YF:.2f} m out; from photographs {S.PORCH}')
        z = P[:, 2].max(); say(abs(z - 23.83) < .1, f'top of the flagpole {z:.2f} m')
    else:
        q = at(.5, 1.4, (-24., 21.5), (-28., -22.)); w = q[:, 0].max() - q[:, 0].min(); say(abs(w - 42.35) < .5, f'width of the front at its foot {w:.2f} m (map: 41.9 to 42.4)')
        z = P[:, 2].max(); say(abs(z - S.GABLE) < .4, f'top of the gable {z:.2f} m; from photographs {S.GABLE}')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-15., -23., .3), (15., 22., 12.)) if ONE else ((-22., -26., .3), (19., 29., 16.)), solid=('HeroStone', 'HeroStep', 'HeroZinc'), more=own)
