"""Is ADNSU.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ADNSU.glb> [hit=<ADNSUHit.glb>] [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
HEIGHTS = {'all heights': (-1e9, 1e9), 'windows of the ground floor, 1 to 3 m': (1., 3.), 'top windows of the old house, 15.6 to 17.6 m': (15.6, 17.6), 'over 21 m': (21., 1e9)}
LINES = json.load(open(os.path.join(here, 'lines.json')))          # low x, high x, low y, high y at these heights
BOX = ((-58., -66., .3), (59., 58., 23.)); SOLID = ('HeroPlaster', 'HeroBrick', 'HeroStone', 'HeroRoof')
EYES = [(x, y, 1.6) for x in range(-60, 71, 13) for y in (-77., -100.)] + [(x, y, 1.6) for y in range(-60, 71, 13) for x in (-74., -100., 70., 95.)] + [(x, y, 1.6) for x in range(-50, 61, 11) for y in (74., 100.)] + check.ring(150, 60., 18, .2) + check.ring(190, 120., 12, .1) + [(6., -20., 60.), (24., 5., 40.), (-9., -12., 30.), (42., -40., 45.)]
# Measured on the street map and in photographs, not taken from shape.py: README.md, "How the sizes were found"
MAP = {'corner at the avenue': (-59.92, -67.72), 'south corner': (59.65, -67.70), 'bend by the square': (-58.41, -1.10), 'second bend': (-44.42, 24.20), 'north step': (45.60, 51.10), 'round corner': (53.50, 67.70)}
TOWER, EAVE, FLAT, GABLES = 23.52, 20.03, 16.45, (-29.33, 29.00)


def known(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    wall = of('HeroPlaster', 'HeroBrick', 'HeroStone'); far = {k: np.hypot(*(wall[:, :2] - p).T).min() for k, p in MAP.items() if k != 'corner at the avenue'}; say(max(far.values()) < .45, f'corners within {max(far.values()):.2f} m of the street map ({len(far)} looked at, at most 0.45: ledges stand out)')
    def size(what, got, want, off): got = float(got); say(abs(got - want) <= off, f'{what}: {got:.2f} m, on the photographs {want:.2f} (at most {off:.2f} beside it)')
    at = lambda q, x, y: q[(q[:, 0] > x[0]) & (q[:, 0] < x[1]) & (q[:, 1] > y[0]) & (q[:, 1] < y[1])]
    size('top of the tower', at(of('HeroPlaster'), (-61, -52), (-69, -60))[:, 2].max(), TOWER, .10); size('stone eave of the old house', at(of('HeroStone'), (40, 61), (-69, -67))[:, 2].max(), EAVE, .10); size('flat roof on the side street', at(of('HeroPlaster'), (59.3, 61), (0, 50))[:, 2].max(), FLAT, .12)
    s = of('HeroStone'); s = s[(s[:, 2] > 21.) & (s[:, 1] < -66.5)]
    for g in GABLES: q = s[abs(s[:, 0] - g) < 6]; size(f'middle of the round gable at {g:.0f}', (q[:, 0].min() + q[:, 0].max())/2 if len(q) else 0., g, .10)
    f = of('HeroPane'); f = f[(f[:, 1] < -67.2) & (f[:, 0] > -50)]; d = [int(((z0 < f[:, 2]) & (f[:, 2] < z1)).sum()) for z0, z1 in ((.3, 3.), (5., 7.8), (10., 12.7), (15.4, 17.9))]; say(min(d) > 150, f'panes in all four rows along the avenue: {d} corners, each more than 150')
    say(P[:, 2].min() <= -2.99, f'foot at {P[:, 2].min():.2f} m, at least 3 m below the station side, 1.3 m below the lowest pavement'); x = at(wall, (50, 61), (-69, -60)); say(x[:, 2].min() <= -2.99, f'at the low corner the wall goes down to {x[:, 2].min():.2f} m')


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, BOX, solid=SOLID, more=known, hull_slack=1.15)
