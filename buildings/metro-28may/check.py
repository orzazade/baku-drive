"""Is May28.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of 28 May.
nice blender -b --factory-startup --python-exit-code 1 -P metro-28may/check.py -- <dir>/Metro.glb,<dir>/May28.glb [spoil=hole|twin|many|cut|light|door|name]     ends with 1 if anything is wrong"""
import os, sys, json, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); f = importlib.util.spec_from_file_location('metro_check', os.path.join(HERE, '..', 'metro', 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro)

JOINTS = [('May28Bay', 1, 'May28Bay', 0), ('May28EndEscalators', 1, 'May28Bay', 0), ('May28Bay', 1, 'May28End', 0), ('May28Side', 1, 'May28Side', 0), ('May28Long', 1, 'May28Long', 0),
          ('EscalatorFoot4', 1, 'EscalatorMiddle4', 0), ('EscalatorMiddle4', 1, 'EscalatorMiddle4', 0), ('EscalatorOpen4', 1, 'EscalatorOpen4', 0), ('EscalatorOpen4', 1, 'EscalatorHead4', 0)]


def eyes(st):
    """Where people stand: hall, platforms, steps and the way to Cəfər Cabbarlı, low hall, slope, pit, upstairs."""
    D = {d['name']: d for d in st['doors']}; a, t, f, c = D['platform'], D['escalators top'], D['escalators foot'], D['cabbarli']; out = [(x, y, 1.65) for x in np.arange(a['x'] + 1.2, a['x'] + 73, 7.7) for y in (-1.6, 1.9)]
    out += [(x, s*7.6, 1.65) for x in np.arange(2., 102, 12.3) for s in (-1, 1)] + [(x, s*10.5, .7) for x in (3., 51., 99.) for s in (-1, 1)] + [(a['x'] - 3., .8, 1.65), (f['x'] + 2, -1., 1.65)]
    out += [(c['x'] - 9., -1.5, 3.1), (c['x'] - 6., 1.5, 3.1), (c['x'] - 6., 5.6, 3.6), (c['x'] - 2., 6.4, 3.6)]
    for k in (.2, .5, .7, .86, .94): q = np.array([f['x'] - 5, 1.7])*(1 - k) + np.array([t['x'] + 4, t['z'] + 1.4])*k; out.append((q[0], 0., q[1] + .5))
    return out + [(t['x'] - d, y, t['z'] + 1.65) for d, y in ((3., 2.), (12., -5.), (16.5, 6.), (-9., 9.), (-16., 1.), (4., -11.), (12., 11.))]


def main():
    D = {d['name']: d for d in json.load(open(os.path.join(HERE, 'station.json')))['doors']}; gap = lambda d: ((d['x'] - .5, d['y'] - d['width']/2 - .05, d['z'] - .05), (d['x'] + .5, d['y'] + d['width']/2 + .05, d['z'] + d['height'] + .3)); c = D['cabbarli']; way = ((c['x'] - .02, 4.1, 1.9), (c['x'] + .1, 7.2, 5.)); t = D['escalators top']; slot = ((t['x'] + 1.7, -2.9, t['z'] - .55), (t['x'] + 2.7, 2.9, t['z'] - .01))          # the slot over the uppermost step, which is not in the pieces
    metro.main(dict(home=HERE, bay='May28Bay', joints=JOINTS, eyes=eyes, open=[gap(D['street']), gap(D['street 2']), way, slot], flat=('May28Lines', 'May28Exit', 'May28Board'), screens=('May28Screen', 'May28Rules')))


main()
