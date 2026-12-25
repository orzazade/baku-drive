"""Are the pieces of the funicular good enough for the game? The checks are in kit/check.py, the numbers of each piece here. The name of the file tells which one is meant.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <FunicularLower.glb> [hit=<FunicularLowerHit.glb>] [list=30]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
name = os.path.splitext(os.path.basename([a for a in sys.argv[sys.argv.index('--') + 1:] if a.endswith('.glb') and '=' not in a][0]))[0]; ALL = (-1e9, 1e9)
def sizes(rows, deep):
    """rows: (what, function of the corners by material, wanted, at most beside it)."""
    def known(say, P, F, M, names, N):
        of = lambda *k: P[np.unique(F[np.isin(M, [i for i, n in enumerate(names) if n in k])])]
        t = P[F[M == names.index('HeroShell')]] if 'HeroShell' in names else np.zeros((0, 3, 3)); of.panes = float(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()/4)      # one side of the glass in the roof, square metres
        for what, f, want, off in rows: is_ = float(f(of)); say(abs(is_ - want) <= off, f'{what}: {is_:.2f}, wanted {want:.2f} (at most {off:.2f} beside it)')
        say(P[:, 2].min() <= deep, f'foot at {P[:, 2].min():.2f} m, at least {-deep:.1f} m below zero')
    return known
def near(of, s):
    """Height of the shining top of the rail at s metres, between the two corners that lie next to it."""
    q = of('HeroSteel'); q = q[(abs(q[:, 1] + s) < 7) & (abs(q[:, 2] - Z(-q[:, 1])) < .012)]; q = q[q[:, 0] > 0]; x = q[:, 0].max(); q = q[q[:, 0] > x - .001]; q = q[np.argsort(q[:, 1])]; return np.interp(-s, q[:, 1], q[:, 2])
def apart(of, s): q = of('HeroSteel'); q = q[(abs(q[:, 1] + s) < 7) & (abs(q[:, 2] - Z(-q[:, 1])) < .006)]; return np.ptp(q[:, 0]) - 1.20 - .052
def gate(of, s):
    """Free height over the rails and free width between the stones."""
    y = -s; q = of('HeroStone'); q = q[(abs(q[:, 1] - y) < 1.1) & (abs(q[:, 0]) < 6)]; over = q[(abs(q[:, 0]) < 2.0) & (q[:, 2] > Z(s) + 2.)]
    if not len(over): return 0., 0.          # no gate there
    top = over[:, 2].min() - Z(s); side = q[(q[:, 2] > Z(s) + 1.) & (q[:, 2] < Z(s) + 3.5)]; return top, side[side[:, 0] > 0][:, 0].min() - side[side[:, 0] < 0][:, 0].max()
mid = lambda q, x, w: q[abs(q[:, 0] - x) < w]
Z = lambda s: .066*s + .0002965*s*s          # height of the line over its lower end
PIECES = {      # outer lines at some heights (low x, high x, low y, high y), what the eyes look at, eyes, sizes
    'FunicularLower': dict(heights={'all heights': ALL, 'roof, over 6.6 m': (6.6, 1e9)}, box=((-9, -17, .2), (9, 9, 9.)), slack=.6,
        eyes=[(x, -34., .1) for x in (-24, -12, 0, 12, 24)] + [(x, -21.5, .0) for x in (-5, 2, 7)] + [(-8., -16., 1.6), (8., -16., 1.6), (0., -15.6, 1.6)] + [(s*30., y, 8.) for s in (-1, 1) for y in (-14, 0, 16)] + [(0., 26., 6.5), (0., 40., 11.)] + check.ring(90, 38., 14, .2) + check.ring(70, 18., 10, .1),
        sizes=[('glass in the roof, no pane missing', lambda of: of.panes, 444.31, 3.), ('highest point of the front arch', lambda of: mid(of('HeroSteel'), 0, 1.)[:, 2][mid(of('HeroSteel'), 0, 1.)[:, 1] < -15].max(), 10.98, .06), ('its lean over the feet, forward', lambda of: of('HeroSteel')[:, 1].min(), -17.21, .08), ('width of the glass front', lambda of: np.ptp(of('HeroGlass')[of('HeroGlass')[:, 1] < -12.6][:, 0]), 10.6, .05), ('foot of the steps', lambda of: of('HeroStone')[of('HeroStone')[:, 1] < -19.4][:, 1].min(), -20.2, .15)], deep=-3.),
    'FunicularUpper': dict(heights={'all heights': ALL, 'roof, over 4.8 m': (4.8, 1e9)}, box=((-19, -29, .2), (26, 16, 9.)), slack=.6,
        eyes=[(-27.5, 26.6, 2.8), (.2, 38.4, 3.), (35.7, 24.6, 4.5), (3., 14., 1.7), (-8., 22., 1.7), (14., 24., 1.7), (32., 6., 1.7), (-28., 6., 1.7), (-22., 12., 1.7), (3.2, -45., -5.), (3.2, -34., -2.6), (-16., -44., -4.), (22., -44., -4.), (-30., -20., 3.), (36., -18., 3.)] + check.ring(100, 45., 14, .2) + check.ring(80, 20., 10, .1),
        sizes=[('glass in the roof, no pane missing', lambda of: of.panes, 1319.95, 6.), ('highest point, arch of the cafe', lambda of: of('HeroSteel')[of('HeroSteel')[:, 0] < -15][:, 2].max(), 11.12, .07), ('highest point, arch of the hall', lambda of: of('HeroSteel')[of('HeroSteel')[:, 0] > 22][:, 2].max(), 9.83, .07), ('highest point, arch over the track', lambda of: of('HeroSteel')[of('HeroSteel')[:, 1] < -28][:, 2].max(), 9.96, .07), ('top of the glass house', lambda of: of('HeroFrame')[:, 2].max(), 4.71, .05)], deep=-3.),
    'FunicularCar': dict(heights={'all heights': ALL}, box=((-1.1, -4, .6), (1.1, 4, 2.9)), slack=.5, eyes=[(x, y, z) for x in (-7, 0, 7) for y in (-12, 0, 12) for z in (1.7, 7.) if x or y] + [(0., 1., 12.)],
        sizes=[('width of the body', lambda of: np.ptp(of('HeroPaint')[:, 0]), 2.45, .08)], deep=.0),
    'FunicularTrack': dict(heights={'all heights': ALL}, box=((-1.38, -3, -.4), (1.38, 3, .0)), slack=.05, eyes=[(x, y, z) for x in (-5, 0, 5) for y in (-8, 0, 8) for z in (1.7, 6.)],
        sizes=[('length', lambda of: np.ptp(of('HeroPaint')[:, 1]), 6., .001), ('from rail to rail', lambda of: 2*np.median(abs(of('HeroSteel')[of('HeroSteel')[:, 2] > .001][:, 0])), 1.20, .06), ('top of the rails', lambda of: of('HeroSteel')[:, 2].max(), .0, .01)], deep=-1.5),
    'FunicularWalk': dict(heights={'all heights': ALL}, box=((-.5, -3, -.1), (.6, 3, 1.)), slack=.3, eyes=[(x, y, z) for x in (-5, 0, 5) for y in (-8, 0, 8) for z in (1.7, 6.)],
        sizes=[('length', lambda of: np.ptp(of('HeroStone')[:, 1]), 6., .001)], deep=-1.5),
    'FunicularLine': dict(heights={'all heights': ALL}, box=((-3, -402, 0.), (3, 0, 70.)), slack=.30, eyes=[(x, -s, Z(s) + h) for s in range(-6, 411, 16) for x, h in ((-7., 2.), (8., 2.4), (0., 9.))] + [(x, -s, Z(s) + 2.) for s in (231, 347) for x in (-2., 2.)] + [(s*60., y, 60.) for s in (-1, 1) for y in (-60, -200, -340)],
        sizes=[('length on the map', lambda of: -of('HeroSteel')[of('HeroSteel')[:, 1] < -395][:, 1].min(), 403.3, .05), ('top of the rails at 100 m', lambda of: near(of, 100.), Z(100.), .01), ('top of the rails at 205 m', lambda of: near(of, 205.), Z(205.), .01), ('top of the rails at 300 m', lambda of: near(of, 300.), Z(300.), .01), ('from track to track in the loop', lambda of: apart(of, 205.), 2.80, .02),
               ('free height of the lower gate', lambda of: gate(of, 236.)[0], 4.20, .02), ('free height of the upper gate', lambda of: gate(of, 342.)[0], 4.20, .02), ('free width of the gates', lambda of: gate(of, 236.)[1], 5.40, .03)], deep=-.70)}
FEET = {'FunicularLower': {'all heights': (-13.218, 13.218, -20.263, 15.03), 'roof, over 6.6 m': (-6.584, 6.584, -17.201, 15.03)},
        'FunicularUpper': {'all heights': (-20.241, 27.303, -29.66, 16.7), 'roof, over 4.8 m': (-20.241, 27.303, -29.66, 15.965)},
        'FunicularLine': {'all heights': (-5.12, 5.12, -403.519, 0.0)},
        'FunicularCar': {'all heights': (-1.24, 1.24, -4.455, 4.654)},
        'FunicularTrack': {'all heights': (-1.39, 1.39, -3.0, 3.0)},
        'FunicularWalk': {'all heights': (-0.55, 0.62, -3.191, 3.0)}}
if __name__ == '__main__':
    p = PIECES[name]; check.main(FEET.get(name, {}), p['heights'], p['eyes'], p['box'], solid=('HeroStone', 'HeroShell', 'HeroGlass', 'HeroFrame', 'HeroPaint', 'HeroSteel'), more=sizes(p['sizes'], p['deep']), hull_slack=p['slack'])
