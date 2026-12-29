"""The check of a deep station built with pylons.py: metro/check.py with the places where people stand there, the street doors on their places of the map, pictures sharp enough. Used by the check.py of each of them."""
import os, json, importlib.util
from math import cos, sin, radians
import numpy as np
import deep_check as deep
f = importlib.util.spec_from_file_location('metro_check', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro)


def ends(st): return [e for e in ('', ' 2', ' 3') if 'escalators top' + e in {d['name'] for d in st['doors']}]


def eyes(hall):
    """hall: from and to where the middle hall runs."""
    def f(st):
        D = {d['name']: d for d in st['doors']}; out = [(x, y, 1.65) for x in np.arange(hall[0] + 1.2, hall[1] - .5, 4.7) for y in (-1.6, 1.9)]; ys = [t['y'] for t in st['tracks']]
        for y in ys: k = 1 if y > 0 else -1; out += [(x, y - k*3.1, 1.65) for x in np.arange(2., st['length'], 12.3)] + [(x, float(y), .7) for x in (3., 51., 99.)]
        for e in ends(st):
            t, f_ = D['escalators top' + e], D['escalators foot' + e]; k = 1 if t['x'] > f_['x'] else -1; out += [(f_['x'] - k*1., -1., f_['z'] + 1.65)]
            for q in (.2, .5, .7, .86, .94): a, b = np.array([f_['x'] + k*5, f_['z'] + 1.7]), np.array([t['x'] - k*4, t['z'] + 1.4]); a = a*(1 - q) + b*q; out.append((a[0], 0., a[1] + .5))
            out += [(t['x'] + k*d, y, t['z'] + 1.65) for d, y in ((1.2, 2.), (2.5, -6.2), (5.5, 4.), (7.5, 0.), (-3.2, 5.), (1.65, 6.6))]
        for d in st['doors']:
            if d['name'].startswith('street'): a = radians(d['turn']); out += [(d['x'] + cos(a)*q, d['y'] + sin(a)*q, d['z'] + 1.65) for q in (1., 3.)]
        return out
    return f


def gap(d):
    """A box round the opening of a street door."""
    a = radians(d['turn']); w = d['width']/2 + .06; x, y = w*abs(sin(a)) + .4*abs(cos(a)), w*abs(cos(a)) + .4*abs(sin(a)); return (d['x'] - x, d['y'] - y, d['z'] - .1), (d['x'] + x, d['y'] + y, d['z'] + d['height'] + .25)


def main(home, N, bay, joints, hall, streets, flat=(), screens=(), more=None, least=250):
    st = json.load(open(os.path.join(home, 'station.json'))); D = {d['name']: d for d in st['doors']}; slots = []
    for e in ends(st): t = D['escalators top' + e]; f_ = D['escalators foot' + e]; k = 1 if t['x'] > f_['x'] else -1; q = sorted((t['x'] - k*1.7, t['x'] - k*2.7)); slots.append(((q[0], t['y'] - 3.1, t['z'] - .55), (q[1], t['y'] + 3.1, t['z'] - .01)))          # over the uppermost step, which is not in the pieces
    def special(files, M, T, st, mats): return deep.way_in(st, streets) + deep.sharp(files[-1], deep.floors(M, st), least=least) + (more(files, M, T, st, mats) if more else [])
    metro.main(dict(home=home, bay=bay, joints=joints, eyes=eyes(hall), open=[gap(d) for k, d in D.items() if k.startswith('street')] + slots, flat=flat, screens=screens, more=special, spoils=dict(swap=deep.swap_streets, round=deep.turn_round), known={'Tunnel': 'the dark strips over the joints of its rings (14 mm wide) look outward in Metro.glb'}))
