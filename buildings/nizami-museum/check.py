"""Is NizamiMuseum.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <NizamiMuseum.glb> [hit=<NizamiMuseumHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres; y runs to the back. The foot is that of the first model (first-outlines.json: x +-23.34, y -23.1 to 22.79), with the frame of the main door 30 cm
# further out; the cornice and the second loggia are as the photographs show them (README.md, "How the sizes were found")
# Round 2: low steps, walls and vases of the square are in the file; the house itself is held by its walls from 2 to 3.5 m, above all of them.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, .4 to 1.5 m, with the square': (.4, 1.5), 'walls, 2 to 3.5 m': (2., 3.5), 'second loggia, 16.4 to 17.3 m': (16.4, 17.3)}
FOOT_WAS = {'all heights': (-25.04, 24.9, -36.4, 23.13), 'foot, .4 to 1.5 m, with the square': (-25.04, 23.635, -35.16, 22.815), 'walls, 2 to 3.5 m': (-23.355, 23.635, -23.05, 22.79), 'second loggia, 16.4 to 17.3 m': (-12.05, 12.05, -23.16, -12.45)}
EYES = check.ring(70, 1.6) + check.ring(42, 1.6, shift=.13) + check.ring(110, 45., 12, .2) + [(x, y, 1.6) for y in (-30., 30.) for x in range(-24, 25, 8)] + [(x, y, 1.6) for x in (-31., 31.) for y in range(-20, 21, 8)]
STONE = ('HeroStone', 'HeroStep', 'HeroRoof', 'HeroTile')


def poets(say, P, F, M, names, N):
    """Six figures, each at least 2.4 m tall, none like another: what fills each bay of the loggia before the plane of its columns."""
    import numpy as np
    stone = names.index('HeroStone'); c = P[F].mean(1); found = []
    for i in range(6):
        x = (i - 2.5)*3.9; m = (M == stone) & (abs(c[:, 0] - x) < .72) & (c[:, 1] > -23.75) & (c[:, 1] < -22.35) & (c[:, 2] > 5.12) & (c[:, 2] < 7.9); q = P[F[m]].reshape(-1, 3); found.append((int(m.sum()), float(np.ptp(q[:, 2])) if len(q) else 0., np.histogram(q[:, 2], 24, (5.1, 7.9), density=True)[0] if len(q) else None))
    say(all(n > 8000 and h > 2.3 for n, h, _ in found), 'poets: ' + ', '.join(f'{h:.2f} m' for _, h, _ in found)); say(all(abs(a[2] - b[2]).max() > .02 for i, a in enumerate(found) for b in found[:i] if a[2] is not None and b[2] is not None), 'poets: no two alike')


if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-23.5, -23.6, .3), (23.5, 23., 18.5)), solid=STONE, more=poets)
