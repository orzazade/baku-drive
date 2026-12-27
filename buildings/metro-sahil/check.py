"""Is Sahil.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Sahil.
nice blender -b --factory-startup --python-exit-code 1 -P metro-sahil/check.py -- <dir>/Metro.glb,<dir>/Sahil.glb [spoil=hole|twin|many|cut|light|door|name|swap|round|dark|knots|blur]     ends with 1 if anything is wrong
Of its own: both street doors on their places of the map (`swap`: way in and way out exchanged, `round`: the station turned round), three bands of light all along the hall (`dark`), the band of knots on every pillar and all round the hall upstairs (`knots`), four pillars on each side, brown marble in the middle of the wall behind the track, pictures sharp enough (`blur`)."""
import os, sys, json, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); f = importlib.util.spec_from_file_location('metro_check', os.path.join(HERE, '..', 'metro', 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro); sys.path.insert(1, os.path.join(HERE, '..', 'metro')); import deep_check as deep

JOINTS = [('SahilBay', 1, 'SahilBay', 0), ('SahilEndEscalators', 1, 'SahilBay', 0), ('SahilBay', 1, 'SahilEnd', 0), ('SahilSide', 1, 'SahilSide', 0), ('SahilWall', 1, 'SahilWall', 0), ('SahilWallBrown', 1, 'SahilWallBrown', 0), ('SahilEdge', 1, 'SahilEdge', 0),
          ('SahilSlopeFoot', 1, 'SahilSlope', 0), ('SahilSlope', 1, 'SahilSlope', 0), ('SahilSlope', 1, 'SahilArrive', 0), ('SahilArrive', 1, 'SahilSlopeHead', 0)]


def eyes(st):
    """Where people stand: hall, platforms, low hall, slope, round hall, the two ways to the street."""
    D = {d['name']: d for d in st['doors']}; a, t, f, s, s2 = (D[k] for k in ('platform', 'escalators top', 'escalators foot', 'street', 'street 2')); out = [(x, y, 1.65) for x in np.arange(a['x'] + 1.2, a['x'] + 25, 4.7) for y in (-1.6, 1.9)]
    out += [(x, k*7.4, 1.65) for x in np.arange(2., 102, 12.3) for k in (-1, 1)] + [(x, k*10.5, .7) for x in (3., 51., 99.) for k in (-1, 1)] + [(a['x'] - 3., .8, 1.65), (f['x'] + 1., -1., 1.65)]
    for k in (.2, .5, .7, .86, .94): q = np.array([f['x'] - 5, 1.7])*(1 - k) + np.array([t['x'] + 4, t['z'] + 1.4])*k; out.append((q[0], 0., q[1] + .5))
    return out + [(t['x'] - d, y, t['z'] + 1.65) for d, y in ((1.2, 2.), (2.5, -6.2), (5.5, 4.), (7.5, 0.), (-3.2, 5.), (1.65, 6.6))] + [(q['x'] + .7, q['y'] - np.sign(q['y'])*d, q['z'] + 1.65) for q in (s, s2) for d in (3., 6.5)]


def special(files, M, T, st, mats):
    bad = deep.way_in(st, {'street': 11760387618, 'street 2': 5158432039}) + deep.sharp(files[-1], deep.floors(M, st), blur=BLUR[0]); D = {d['name']: d for d in st['doors']}; s = deep.Station(M, st, mats, 0.); a = D['platform']['x']; X = np.arange(a + .5, a + 26, .1)
    for y in (0., -1.30, 1.30):          # straight up: a band of light over the head
        dark = [x for x in X if s.look((x, y, 1.65), (0, 0, 1))[0] != 'Lamp']
        if len(dark) > .04*len(X): bad.append(('hall', f'the band of light at y = {y} is dark over {len(dark)*.1:.1f} of {len(X)*.1:.0f} m, first at x = {dark[0]:.1f}'))
    for k in (-1, 1):
        n = deep.runs(X, [s.look((x, 0, 1.2), (0, k, 0))[2] < 4. for x in X])
        if len(n) != 4: bad.append(('hall', f'{len(n)} pillars at y {"<>"[k > 0]} 0, four wanted'))
        for u, v in n:
            q = [s.look((x, k*2.5, 2.42), (0, k, 0))[0] for x in np.arange(u + .75, v - .75, .1)]          # the ends slant away
            if q.count('Print') < .9*len(q): bad.append(('hall', f'no band of knots on the pillar from x = {u:.1f} to {v:.1f}'))
        w = [s.look((x, k*8., 1.2), (0, k, 0))[0] for x in np.arange(.5, 102, 1.)]; b = w.count('MarbleBrown')
        if not 25 <= b <= 45 or 'Stone' not in w[:6] or 'Stone' not in w[-6:]: bad.append(('track', f'brown marble on {b} of 102 m behind the track at y {"<>"[k > 0]} 0, cream stone wanted at both ends'))
    t = D['escalators top']; up = deep.Station(M, st, mats, t['z']); c = (t['x'] - 1.65, 0., t['z'] + 2.80); q = [up.look(c, (np.cos(g), np.sin(g), 0))[0] for g in np.radians(np.arange(2, 362, 5.))]
    if q.count('Print') < .97*len(q): bad.append(('round hall', f'the band of knots is missing in {len(q) - q.count("Print")} of {len(q)} directions'))
    gates = [e for e in st['pieces'] if e['name'].startswith('SahilGate')]
    if len(gates) != 12: bad.append(('round hall', f'{len(gates)} turnstiles, 12 wanted'))
    return bad


BLUR = [1.]
def blur(M, T, st, mats): BLUR[0] = .3
SPOILS = dict(swap=deep.swap_streets, round=deep.turn_round, dark=deep.paint('SahilBay', 'Lamp'), knots=deep.paint('SahilTop', 'Print'), blur=blur)


def main():
    D = {d['name']: d for d in json.load(open(os.path.join(HERE, 'station.json')))['doors']}; gap = lambda d: ((d['x'] - 2.3, d['y'] - .5, d['z'] - .1), (d['x'] + 2.3, d['y'] + .5, d['z'] + 4.6)); t = D['escalators top']; slot = ((t['x'] + 1.7, -3.1, t['z'] - .55), (t['x'] + 2.7, 3.1, t['z'] - .01))          # the slot over the uppermost step, which is not in the pieces
    metro.main(dict(home=HERE, bay='SahilBay', joints=JOINTS, eyes=eyes, open=[gap(D['street']), gap(D['street 2']), slot], flat=('SahilLines', 'SahilExit'), screens=('SahilScreen', 'SahilScreens'), more=special, spoils=SPOILS))


main()
