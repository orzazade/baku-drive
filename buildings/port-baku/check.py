"""Is Port Baku good enough for the game? The checks are in kit/check.py, the numbers of these buildings here. The file name says which of the three is looked at.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PortBakuMall.glb> hit=<PortBakuMallHit.glb> [list=30] [measure=1]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, shape as S
NAME = os.path.basename([x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][0])[:-4]; ALL = ('Glass', 'Frame', 'Dark', 'Plate', 'Clad', 'Pave', 'Stone', 'Roof', 'Glow', 'Neon')
HEIGHTS = {'PortBakuTower1': {'all heights': (-1e9, 1e9), 'foot, 0 to 0.3 m': (-.1, .3), 'widest, 40 to 50 m': (40., 50.), 'top, 122 to 125 m': (122., 125.)}, 'PortBakuTower2': {'all heights': (-1e9, 1e9), 'hall, 5 to 9 m': (5., 9.), 'widest, 50 to 60 m': (50., 60.), '110 to 120 m': (110., 120.), 'top, over 141 m': (141.8, 1e9)},
           'PortBakuMall': {'all heights': (-1e9, 1e9), 'shops, 1 to 4 m': (1., 4.), 'canopy, 14 to 15.8 m': (14., 15.8), 'flats, 30 to 45 m': (30., 45.), 'flats, 70 to 90 m': (70., 90.), 'roofs, over 112 m': (112., 1e9)}}[NAME]
LINES = json.load(open(os.path.join(here, 'lines.json'))).get(NAME, {})          # low x, high x, low y, high y at these heights (README.md, "How the sizes were found")


def near(P, z0, z1, spots, what, say, most):
    """How far each corner of the plan is from the nearest corner of the model at that height."""
    Q = P[(P[:, 2] > z0) & (P[:, 2] < z1)][:, :2]; d = [float(np.hypot(*(Q - c).T).min()) for c in S.local(NAME, np.asarray(spots, float))]; say(max(d) < most, f'{what}: at most {max(d):.2f} m from the model (at most {most})')


def own(say, P, F, M, names, N):
    top, low = P[:, 2].max(), P[:, 2].min(); say(low <= -3., f'foot at {low:.2f} m, at least 3 m below the pavement')
    if NAME == 'PortBakuTower1':
        say(abs(top - S.T1['high'] - .14) < .3, f'highest point {top:.2f} m; from photographs 125'); near(P, -1., .5, [S.T1[k] for k in ('nw', 'ne', 'se', 'sw')], 'the four corners of the map outline at the foot', say, .5)
        c = S.corners1(np.array([45., 125.])); near(P, 44., 47., [k[0] for k in c], 'the corners at the widest height', say, 1.6); near(P, 124., 125.2, [k[1] for k in c], 'the corners at the top', say, .5)
    elif NAME == 'PortBakuTower2':
        say(abs(top - S.T2['high']) < 1.2, f"highest point {top:.2f} m; from photographs {S.T2['high']}"); near(P, -1., .5, S.RING2, 'the corners of the map outline at the foot', say, .7)
        front = S.local(NAME, S.RING2[4:5])[0]; back = S.local(NAME, S.RING2[[0, 9]]).mean(0); a = (front - back)/np.hypot(*(front - back)); reach = lambda z0, z1: ((P[(P[:, 2] > z0) & (P[:, 2] < z1)][:, :2] - back)@a).max(); d = [reach(50, 60) - reach(1, 3.5), reach(50, 60) - reach(150, 170)]; say(13. < d[1] < 20., f'the front leans back {d[1]:.1f} m from its widest height to the top (photograph: 15 to 18)')
        Q = P[(np.abs((P[:, :2] - back)@a) < 1.) & (P[:, 2] < 160)]; say(abs(Q[:, 2].max() - S.T2['low']) < 1.5, f"north edge {Q[:, 2].max():.2f} m; from photographs {S.T2['low']}")
    else:
        from flats import steps, z_
        near(P, 1., 15., [S.E1, S.NE, S.NW], 'corners of the round mall on the map', say, .9); near(P, 1., 8., S.SHOPS[[1, 3, 5]], 'corners of the shops on the map', say, 1.2); near(P, 20., 56., S.OFFICE, 'corners of the office house on the map', say, .3)
        for w in S.WINGS:
            a0, a1 = w['a']; b = steps(w); mid = lambda y: S.local(NAME, S.ab((a0 + a1)/2, y)[None])[0]; out = []
            for k in range(6): c = mid(b[k] + 9.); Q = P[(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) < 11.) & (P[:, 2] < z_(w['first'] + 2*k) + 3.)]; out.append(abs(Q[Q[:, 2] < z_(w['first'] + 2*k) + 1.2][:, 2].max() - z_(w['first'] + 2*k) - .9) < .4)
            c = mid((b[6] + S.BACK)/2); Q = P[np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) < 60.]; say(all(out), f"house in the {w['name']}: six steps of two floors, tower of {w['first'] + 18} floors")
        T = P[P[:, 2] > 112.]; say(abs(top - 121.) < 1.5, f'highest roof {top:.2f} m; from photographs 118 to 122'); R = P[(P[:, 2] > 15.) & (P[:, 2] < 15.92)]; say(len(R) > 100, f'rim of the canopy at {S.RIM} m')


def eyes():
    r = check.ring; T = np.array([(*S.local('PortBakuMall', np.array([p]))[0], 0) for p in ((60., 100.),)])[0]; at = lambda *q: [(*map(float, S.local(NAME, np.array([(x, y)], float))[0]), z) for x, y, z in q]
    if NAME == 'PortBakuTower1': return at((60, 10, 1.7), (110, 50, 1.7), (5, 60, 1.7), (0, 140, 1.7), (60, 170, 1.7), (120, 130, 1.7), (40, 30, 1.7), (-40, 50, 25), (150, 90, 60)) + r(150, 2., 12) + r(190, 70., 12, .2) + r(170, 175., 9) + r(700, 12., 8)
    if NAME == 'PortBakuTower2': return at((205, 130, 1.7), (216, 165, 1.7), (255, 165, 1.7), (285, 215, 1.7), (175, 220, 1.7), (225, 275, 1.7), (300, 160, 1.7), (232, 178, 1.7)) + r(150, 2., 12) + r(190, 80., 12, .2) + r(190, 215., 9) + r(700, 12., 8)
    return at((-46, -14, 1.7), (-9, 26, 1.7), (8, 40, 1.7), (30, 52, 1.7), (22, 110, 1.7), (0, 180, 1.7), (-160, 80, 1.7), (-190, 160, 1.7), (-60, 270, 1.7), (106, 52, 1.7), (150, 90, 1.7), (52, 44, 1.7), (182, 150, 1.7), (165, 215, 1.7), (60, 215, 1.7), (-100, 24, 1.7), (73, 2, 1.7), (-40, 45, 17.6), (-100, 55, 17.6), (0, 62, 17.6), (-46, 100, 17.6), (-103, 110, 17.6)) + [(x, y, z) for x, y, _ in at((60, -150, 0), (-120, -120, 0), (240, 20, 0), (-260, 150, 0), (-60, 380, 0), (200, 330, 0), (0, -400, 0)) for z in (6., 90., 210.)] + r(800, 20., 6)


if __name__ == '__main__':
    box = {'PortBakuTower1': ((-31, -29, .3), (31, 29, 125.)), 'PortBakuTower2': ((-34, -38, .3), (34, 34, 158.)), 'PortBakuMall': ((-76, -88, .3), (239, 125, 118.))}[NAME]
    check.main(LINES, HEIGHTS, eyes(), box, solid=ALL, more=own, hull_slack={'PortBakuMall': 6.5, 'PortBakuTower1': 1.5, 'PortBakuTower2': 9.}[NAME])          # the hulls leave out paving and small canopies
