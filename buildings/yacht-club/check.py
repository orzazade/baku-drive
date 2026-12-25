"""Is the Yacht Club good enough for the game? The checks are in kit/check.py, the numbers of this place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <YachtClub.glb> hit=<YachtClubHit.glb> [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
HEIGHTS = {'all heights': (-1e9, 1e9), 'piles, -8.6 to -5 m': (-1e9, -5.), 'decks, -0.2 to 0.12 m': (-.2, .12), 'round house, 10 to 16.2 m': (10., 16.2), 'mast': (19., 30.)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
# Measured in photographs and on the street map, not taken from shape.py: README.md, "How the sizes were found"
WATER, DRUM, WING, HALL, WIDE = -4.4, 16.2, 6.9, 3.75, 13.3
MAP = {'quay, north': (-228.1, 44.4), 'quay, south': (-228.5, 25.5), 'head, east': (57.1, -35.1), 'head, north': (23.8, 49.5), 'arm, end': (-102.4, -209.6), 'arm, bend': (-52.1, -216.7)}


def club(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    d = of('Deck'); far = {k: np.hypot(*(d[:, :2] - p).T).min() for k, p in MAP.items()}; say(max(far.values()) < .3, f'corners of the deck within {max(far.values()):.2f} m of the street map ({len(MAP)} looked at, at most 0.3)'); say(np.abs(d[:, 2]).max() < .02, f'deck level to {np.abs(d[:, 2]).max()*100:.1f} cm')
    c = of('Clad'); r = np.hypot(c[:, 0], c[:, 1]); t = c[r < 14.2]; say(abs(t[:, 2].max() - DRUM) < .1, f'round house to {t[:, 2].max():.2f} m, {DRUM} in the photographs (within 0.1)'); g = of('Glass'); g = g[(g[:, 2] > 9) & (np.hypot(g[:, 0], g[:, 1]) < 15)]; w = np.hypot(g[:, 0], g[:, 1]).max(); say(abs(w - WIDE) < .1, f'its glass {w:.2f} m from the middle, {WIDE} in the photographs (within 0.1)')
    for name, box, h in (('north wing', (10, 32, 14, 36), WING), ('south wing', (2, 26, -41, -16), WING), ('low hall', (6, 40, -64, -45), HALL)): q = c[(c[:, 0] > box[0]) & (c[:, 0] < box[1]) & (c[:, 1] > box[2]) & (c[:, 1] < box[3]) & (c[:, 2] < 8)]; say(abs(q[:, 2].max() - h) < .1, f'{name} to {q[:, 2].max():.2f} m, {h} in the photographs (within 0.1)')
    p = of('Rust'); say(p[:, 2].min() <= WATER - 4., f'piles down to {p[:, 2].min():.2f} m, at least 4 m under the water at {WATER}'); deep = p[p[:, 2] < WATER - 4.]; k = len(np.unique(np.round(deep[:, :2]/1.5), axis=0)); say(k > 150, f'about {k} piles stand in the water (at least 150)')
    say(len(of('Light')) > 1000, f'lamps of their own material: {len(of("Light"))} corners')


if __name__ == '__main__':
    eyes = np.concatenate([ring(11., 1.7, 16, .1, x=-34., y=5.), ring(75., -2.4, 26), ring(140., -2.6, 20, .07, x=-60.), ring(110., 30., 18, .03), [(-200., 34., 1.7), (-150., 26., 1.7), (-90., 18., 1.7), (-40., 9., 1.7), (-240., 60., 2.), (-150., -80., -2.6), (-40., -110., -2.6)]])
    check.main(LINES, HEIGHTS, eyes, ((-60., -66., -4.), (57., 50., 17.)), solid=('Deck', 'Clad', 'White', 'Concrete', 'Rust', 'Timber', 'Dark', 'Frame', 'Light'), more=club, hull_slack=.60)          # fenders, kerbs and lamp heads reach past the hull
