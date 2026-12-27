"""The check of a station close under the street: metro/check.py with the places where people stand and the ways out that such a station has. Used by the check.py of each of them."""
import os, json, importlib.util
import numpy as np
f = importlib.util.spec_from_file_location('metro_check', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro)


def eyes(st):
    """Platform (middle, both edges, over the tracks), stairs, hall: at every end that has stairs."""
    D = {d['name']: d for d in st['doors']}; out = [(x, y, 1.65) for x in np.arange(2., st['length'], 8.3) for y in (-3.3, .1, 3.3)] + [(x, s*5.6, 1.2) for x in (4., 51., 98.) for s in (-1, 1)]
    for e in ('', ' 2'):
        if 'street' + e not in D: continue
        k = 1 if D['street' + e]['x'] > 50 else -1; top, foot = D['escalators top' + e], D['escalators foot' + e]
        for q in (.05, .3, .5, .75, .97): out.append((foot['x'] + (top['x'] - foot['x'])*q, 1.4 - 2.8*q, foot['z'] + (top['z'] - foot['z'])*q + 1.7))
        out += [(top['x'] + k*d, y, top['z'] + 1.65) for d, y in ((2., 0.), (5., 5.5), (6., -6.), (12.8, .2), (16., -7.), (16.5, 5.), (20.5, .4))]
    return out


def gap(d):
    """The opening of a door that lies along x (the way in from a passage at the side)."""
    return (d['x'] - d['width']/2 - .06, d['y'] - .5, d['z'] - .05), (d['x'] + d['width']/2 + .06, d['y'] + .5, d['z'] + d['height'] + .12)


def main(home, name, joints, flat=(), screens=()):
    D = [d for d in json.load(open(os.path.join(home, 'station.json')))['doors'] if d['name'].startswith('street')]; metro.main(dict(home=home, bay=joints[0][0], joints=joints, eyes=eyes, open=[gap(d) for d in D], flat=flat, screens=screens,
        known={'Tunnel': 'the dark strips over the joints of its rings (14 mm wide) look outward in Metro.glb'}))
