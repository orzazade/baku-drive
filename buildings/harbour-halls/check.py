"""Are the harbour buildings good enough for the game? The checks are in kit/check.py, the numbers of this place here. The file name says which piece it is.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Name>.glb hit=<Name>Hit.glb [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from check import ring
NAME = os.path.splitext(os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]))[0]
if NAME not in ('HarbourHallWest', 'HarbourHallEast', 'HarbourHouse'): sys.exit(f'no piece is called {NAME}')
HALL = NAME != 'HarbourHouse'
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 9 to 11.5 m': (9., 11.5), 'main cornice, 15.1 to 15.2 m': (15.1, 15.2), 'gables, above 18.5 m': (18.5, 30.)} if HALL else {'all heights': (-1e9, 1e9), 'foot, -3 m': (-9., -2.9), 'bronze block, 7 to 9.8 m': (7., 9.8), 'eave, 10.6 to 11 m': (10.6, 11.), 'raised roof, above 14 m': (14., 30.)}
f = os.path.join(here, 'lines.json'); LINES = json.load(open(f)).get(NAME, {}) if os.path.exists(f) else {}          # low x, high x, low y, high y at these heights
# Read off the photographs of 2015 and 2019 and the street map, not taken from shape.py (README.md, "How the sizes were found")
MAP = (21.52, 48.33)                                              # way 358729465 and 358729463


def own(say, P, F, M, names, N):
    of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
    say(P[:, 2].min() <= -2.99, f'goes down to {P[:, 2].min():.2f} m')
    if HALL:
        r = of('Rough'); r = r[(r[:, 2] > 1) & (r[:, 2] < 13.6)]; w, l = np.ptp(r[:, 0]), np.ptp(r[:, 1]); say(abs(w - MAP[0]) < .1 and abs(l - MAP[1]) < .1, f'walls {w:.2f} by {l:.2f} m, the street map has {MAP[0]} by {MAP[1]}')
        c = of('Cast'); s = c[np.abs(c[:, 1] + MAP[1]/2) < .9]
        for what, half, want in (('main cornice', 11.2, 15.18), ('first step', 9.5, 16.79), ('second step', 7.2, 18.31), ('top step', 5.2, 19.78)): q = s[np.abs(np.abs(s[:, 0]) - half) < .15]; say(abs(q[:, 2].max() - want) < .12, f'{what} to {q[:, 2].max():.2f} m, {want} in the photographs (within 0.12)')
        g = of('Pane'); south = g[g[:, 1] < -MAP[1]/2 + .5]; k = len(np.unique(np.round(south[(south[:, 2] > 8.) & (south[:, 2] < 11.)][:, 0]/3.47 + .5))); say(k == 6, f'{k} bays in the sea front, 6 in the photograph'); east = g[g[:, 0] > MAP[0]/2 - .5]; k = len(np.unique(np.round(east[(east[:, 2] > 8.) & (east[:, 2] < 11.)][:, 1]/6. + .5))); say(k == 8, f'{k} bays in the long side, 8 in the photograph')
        stair = of('Frame'); n = ((stair[:, 0] > 12.) & (stair[:, 2] > 1)).sum(); say((n > 500) == NAME.endswith('East'), f"fire stair: {'there' if n > 500 else 'none'}")
    else:
        e = of('Roof'); q = e[(e[:, 2] > 10.6) & (e[:, 2] < 11.)]; say(abs(q[:, 2].max() - 10.98) < .1, f'eave to {q[:, 2].max():.2f} m, 10.9 to 11.1 in the photograph'); say(abs(e[:, 2].max() - 15.4) < .2, f'raised roof to {e[:, 2].max():.2f} m, 15.4 in the photograph (within 0.2)')
        z = of('Bronze')[:, 2].max(); say(abs(z - 7.65) < .15, f'bronze to {z:.2f} m, 7.6 to 7.8 in the photograph')


if __name__ == '__main__':
    r = 42. if HALL else 34.; eyes = ring(r, 1.6, 20, .1) + ring(110., 1.6, 12, .2) + ring(130., 60., 16) + ring(300., 90., 8, .2)
    check.main(LINES, HEIGHTS, eyes, ((-10.7, -24.1, .3), (10.7, 24.1, 19.7)) if HALL else ((-11., -16., .3), (12., 24., 14.)), solid=('Rough', 'Cast', 'Roof', 'Granite', 'Bronze', 'Board', 'Pane', 'Alu', 'Frame'), more=own, hull_slack=.80)
