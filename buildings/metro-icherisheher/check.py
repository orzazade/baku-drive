"""Is Icherisheher.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of İçərişəhər.
nice blender -b --factory-startup --python-exit-code 1 -P metro-icherisheher/check.py -- <dir>/Metro.glb,<dir>/Icherisheher.glb [spoil=hole|twin|many|cut|light|door|name|round|blank|niche|lamp|blur]     ends with 1 if anything is wrong
Of its own: the front door on its place of the map and the escalators down towards Sahil (`round`: the station turned round), a picture to both sides on every pillar (`blank`), the map of the lines on plain wall and in full view (`niche`), a square lamp every 3.33 m (`lamp`), the piece of fortress at the far end, pictures sharp enough (`blur`)."""
import os, sys, json, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); f = importlib.util.spec_from_file_location('metro_check', os.path.join(HERE, '..', 'metro', 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro); sys.path.insert(1, os.path.join(HERE, '..', 'metro')); import deep_check as deep

BAYS = [f'IcherBay{i}' for i in (1, 2, 3, 4)]
JOINTS = [(a, 1, b, 0) for a, b in zip(BAYS, BAYS[1:] + BAYS[:1])] + [('IcherEndEscalators', 1, 'IcherBay1', 0), ('IcherBay3', 1, 'IcherEnd', 0), ('IcherSide', 1, 'IcherSide', 0), ('IcherWall', 1, 'IcherWall', 0), ('IcherEdge', 1, 'IcherEdge', 0), ('IcherCeiling', 1, 'IcherCeiling', 0),
          ('IcherSlopeFoot', 1, 'IcherSlope', 0), ('IcherSlope', 1, 'IcherSlope', 0), ('IcherSlope', 1, 'IcherArrive', 0), ('IcherArrive', 1, 'IcherSlopeHead', 0)]
XF, XC, YA, YB, YC, HIGH, LOW, DX, NY = 14.5, -16.4, -30.8, 33.5, -1.7, 14.0, .45, 7.8, 4.4          # the pyramid, as in icher_top.py


def eyes(st):
    """Where people stand: hall, platforms, low hall, slope, under the glass, and at the street before the doors."""
    D = {d['name']: d for d in st['doors']}; a, t, f, s = (D[k] for k in ('platform', 'escalators top', 'escalators foot', 'street')); out = [(x, y, 1.65) for x in np.arange(a['x'] + 1.2, a['x'] + 49, 5.3) for y in (-1.6, 1.9)]
    out += [(x, k*7.4, 1.65) for x in np.arange(2., 102, 12.3) for k in (-1, 1)] + [(x, k*10.5, .7) for x in (3., 51., 99.) for k in (-1, 1)] + [(a['x'] - 3., .8, 1.65), (f['x'] + 1., -1., 1.65)]
    for k in (.2, .5, .7, .86, .94): q = np.array([f['x'] - 5, 1.7])*(1 - k) + np.array([t['x'] + 4, t['z'] + 1.4])*k; out.append((q[0], 0., q[1] + .5))
    return out + [(t['x'] - x, -y, t['z'] + 1.65) for x, y in ((1.2, 2.), (3., -7.), (3., 8.), (7., 0.), (10., -14.), (10., 18.), (-6., 7.3), (-12.5, -.5), (12., 0.))]


def air():
    """Boxes (in the coordinates of IcherTop) that fill the air outside the glass; a look that leaves through the glass ends in one of them. What stands inside is still seen from its right side or it is a fault."""
    B = [((XF + 1.2, -90, .02), (90, 90, 60)), ((-90, -90, .02), (XC - .4, 90, 60)), ((-90, -90, HIGH + .6), (90, 90, 90)), ((DX + .05, -NY + .4, .02), (XF + 2, NY - .4, 60))]; n = 60
    for i in range(n): a, b = XC + (XF - XC)*i/n, XC + (XF - XC)*(i + 1)/n; k = (b - XC)/(XF - XC); B += [((a - .3, -90, .02), (b + .3, YC + (YA - YC)*k - .5, 60)), ((a - .3, YC + (YB - YC)*k + .5, .02), (b + .3, 90, 60)), ((a - .05, -90, LOW + (HIGH - LOW)*(1 - (a - XC)/(XF - XC)*1.) + .4), (b + .05, 90, 60))]
    return B


def special(files, M, T, st, mats):
    bad = deep.way_in(st, {'street': 5158426525}) + deep.sharp(files[-1], deep.floors(M, st), blur=BLUR[0]); D = {d['name']: d for d in st['doors']}; s = deep.Station(M, st, mats, 0.); a = D['platform']['x']; X = np.arange(a + .1, a + 49.8, .1)
    for k in (-1, 1):
        n = [(u, v) for u, v in deep.runs(X, [(lambda q: q[2] < .6 and q[1].startswith(('IcherBay', 'IcherEnd')))(s.look((x, k*2.9, .4), (0, k, 0))) for x in X])]
        if len(n) != 8: bad.append(('hall', f'{len(n)} pillars at y {"<>"[k > 0]} 0, eight wanted'))
        for i in range(8):          # the middle of pillar i, as in icher_station.py
            x = a + 4.21 + i*5.91
            for y, zs, g, what in ((2.9, (1.6, 2.15), k, 'hall'), (8., (1.4, 1.9), -k, 'train')):
                for half in ((-.65, -.2), (.2, .65)):          # the cut between two pieces runs through the picture; at four places of each half, for the booth stands before some of them
                    q = [s.look((x + o, k*y, z), (0, g, 0))[0] for o in half for z in zs]
                    if 'Print' not in q: bad.append(('hall', f'no picture to the {what} on {"one half of" if half[0] < 0 else "the other half of"} pillar {i + 1} at y {"<>"[k > 0]} 0 but {q[0]}'))
    x = deep.runs(np.arange(a + .02, a + 49.9, .02), [s.look((x, .3, 1.65), (0, 0, 1))[0] == 'Lamp' for x in np.arange(a + .02, a + 49.9, .02)]); c = np.array([(u + v)/2 for u, v in x if v - u > .3]); c = c[np.r_[True, np.diff(c) > 1.]] if len(c) else c          # two panes make one lamp
    if len(c) != 15 or (np.abs(np.diff(c) - 3.3293) > .06).any(): bad.append(('hall', f'{len(c)} square lamps along the hall, 15 wanted, 3.33 m apart'))
    q = [s.look((a + 40, y, 1.6), (1, 0, 0)) for y in np.linspace(-1.2, 1.2, 9)]
    if sum(m == 'Split' for m, *_ in q) < 6: bad.append(('hall', 'no piece of fortress in split stone at the far end'))
    maps = [e for e in st['pieces'] if e['name'] == 'IcherLines']; plain = [(e['x'] - 6*(e['turn'] == 180), np.sign(e['y'])) for e in st['pieces'] if e['name'] == 'IcherWallPlain']
    if len(maps) != 2: bad.append(('track', f'{len(maps)} maps of the lines, one behind each track wanted'))
    for e in maps:
        lo, hi = T['IcherLines']['size']['x']; g = -1 if e['turn'] == 180 else 1; u, v = sorted((e['x'] + g*lo, e['x'] + g*hi)); k = np.sign(e['y']); free = np.arange(u, v, .1); free = [x for x in free if not any(x0 - .01 <= x <= x0 + 6.01 and y == k for x0, y in plain)]
        if free: bad.append(('track', f'the map of the lines hangs over wall with niches at x = {free[0]:.1f}'))
        q = [s.look((e['x'] + g*x, k*7.5, 1.65), (0, k*4.88, .62 - 1.65)) for x in np.arange(-4.2, .9, .3)]
        if sum(m[1] == 'IcherLines' for m in q) < .9*len(q): bad.append(('track', 'one does not see the red line from the platform'))
    return bad


BLUR = [1.]
def blur(M, T, st, mats): BLUR[0] = .3
def niche(M, T, st, mats): [e.update(name='IcherWall') for e in st['pieces'] if e['name'] == 'IcherWallPlain']
SPOILS = dict(round=deep.turn_round, blank=deep.paint('IcherBay2', 'Print'), niche=niche, lamp=deep.paint('IcherCeiling', 'Lamp'), blur=blur)


def main():
    t = {d['name']: d for d in json.load(open(os.path.join(HERE, 'station.json')))['doors']}['escalators top']; turned = lambda lo, hi: ((t['x'] - hi[0], -hi[1], t['z'] + lo[2]), (t['x'] - lo[0], -lo[1], t['z'] + hi[2])); slot = ((t['x'] + 1.7, -3.1, t['z'] - .55), (t['x'] + 2.7, 3.1, t['z'] - .01))          # the slot over the uppermost step, which is not in the pieces
    metro.main(dict(home=HERE, bay='IcherBay1', joints=JOINTS, eyes=eyes, open=[*[turned(*b) for b in air()], slot], flat=('IcherExit', 'IcherCeiling', 'IcherLines'), screens=('IcherScreen', 'IcherWallScreen', 'IcherExit', 'IcherInfo'), more=special, spoils=SPOILS))


main()
