"""Is the Central Library of Science good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ScienceLibrary.glb> hit=<ScienceLibraryHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
LINES = json.load(open(os.path.join(here, 'lines.json'))) if os.path.exists(os.path.join(here, 'lines.json')) else {}
HEIGHTS = {'all heights': (-1e9, 1e9), 'terrace, .3 to 1.0 m': (.3, 1.), 'panels, 9 to 11 m': (9., 11.), 'glass, 14 to 18 m': (14., 18.), 'roofs of the wings, 21 to 22.3 m': (21., 22.3), 'high walls, over 25 m': (25., 1e9)}
ring = check.ring; EYES = ring(110, 1.6) + ring(85, 1.6, shift=.13) + ring(140, 70., 12, .2) + [(-4., y, 1.6) for y in range(-60, -24, 9)] + [(x, -40., 1.6) for x in range(-50, 50, 9)] + [(-54., y, 1.6) for y in range(-30, 30, 9)] + [(56., y, 1.6) for y in range(-30, 30, 9)]; BOX = ((-49., -34., .3), (49., 34., 26.5))


def own(say, P, F, M, names, N):
    at = lambda *b: P[np.all([(P[:, i] > lo) & (P[:, i] < hi) for i, (lo, hi) in enumerate(b)], 0)]; near = lambda what, got, want, off=.06: say(abs(got - want) < off, f'{what} {got:.2f} m; wanted {want:.2f}')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m')
    near('tip of the south roof', at((-47, -45), (-34, -33), (18, 24))[:, 2].max(), S.ROOF[0][2]); near('the same roof at its kink', at((-46.4, -46.2), (S.KINK - .05, S.KINK + .05), (18, 24))[:, 2].max(), S.ROOF[0][1]); near('its west end', at((-46.4, -46.2), (1.2, 1.6), (18, 24))[:, 2].max(), S.ROOF[0][0])
    near('stone tower', at((-34.1, -28), (-34.1, -28), (22.8, 25))[:, 2].max(), S.TOWER[3] + .03); near('glass box', at((-47.7, -47.5), (12.4, 32), (24, 26))[:, 2].max(), S.BOXTOP + .04); near('wall behind the bar', at((-48.7, 48), (33, 33.7), (25, 27.5))[:, 2].max(), S.BACK[2] + .05)


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=('HeroStone', 'HeroStep', 'HeroRoof'), more=own)
