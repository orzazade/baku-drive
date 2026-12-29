"""The check of a station that is neither quite `shallow` nor quite `pylons`: metro/check.py, with the places where people stand put together from the parts it has. Used by the check.py of Cəfər Cabbarlı and of those after it."""
import os, json, importlib.util
from math import cos, sin, radians
import numpy as np
import deep_check as deep
from pylon_check import gap
f = importlib.util.spec_from_file_location('metro_check', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py')); metro = importlib.util.module_from_spec(f); f.loader.exec_module(metro)


def grid(xs, ys, z=1.65): return [(float(x), float(y), z) for x in xs for y in ys]


def common(st, z=.7):
    """Over the tracks, and along both edges."""
    out = []; L = st['length']
    for t in st['tracks']: y, e = t['y'], t['platform']['edge']; k = 1 if e > y else -1; out += [(x, float(y), z) for x in (3., L/2, L - 3.)] + [(x, e + k*1.1, 1.65) for x in np.arange(2., L, 11.7)]
    return out


def ways(st, top=((2., 0.), (5., 5.5), (6., -6.), (12.8, .2), (16., -7.), (16.5, 5.), (20.5, .4))):
    """Every way down (`run top` and `run foot`: one flight of several; escalators foot, escalators top, and the same with 2, 3 ...) from below to above, in the middle and on both sides, and the hall behind it: top = (how far from its edge, y)."""
    D = {d['name']: d for d in st['doors']}; out = []
    for k, t in D.items():
        if not k.startswith(('escalators top', 'run top')): continue
        f_ = D[k.replace('top', 'foot')]; a, b = np.array([f_['x'], f_['y'], f_['z'] + 1.7]), np.array([t['x'], t['y'], t['z'] + 1.7]); u = (b - a)[:2]/np.linalg.norm((b - a)[:2]); v = np.array([-u[1], u[0]]); far = np.linalg.norm((b - a)[:2])
        for q in np.linspace(.09, .93, max(5, int(far/6))): x = q*far; rise = b[2] - a[2]; up = float(np.clip((x - 3.)/max(far - 6., 1.), 0, 1)); h = a[2] + rise*up + (.35 if up < 1 else 0.); out += [(*(a[:2] + u*x + v*y), h) for y in (0., 1.55, -1.55)]
        out += [(*(b[:2] + u*d + v*y), b[2] - .05) for d, y in top] if k.startswith('esc') else []
    return out


def slots(st):
    """Over the first and the last step of every escalator, which are not in the pieces."""
    D = {d['name']: d for d in st['doors']}; out = []
    for k, t in D.items():
        if not k.startswith(('escalators top', 'run top')) or not st['escalators']: continue
        f_ = D[k.replace('top', 'foot')]; d = np.array([t['x'] - f_['x'], t['y'] - f_['y']]); u = np.round(d/np.linalg.norm(d), 3); v = np.array([-u[1], u[0]])
        for o, a, b in ((f_, 1.1, 3.3), (t, -3., -1.7)): q = np.array([[o['x'], o['y']] + u*w + v*y for w in (a, b) for y in (-3.2, 3.2)]); out.append(((*q.min(0), o['z'] - .55), (*q.max(0), o['z'] + .02)))
    return out


def level(st, off=.7):
    """The hall lies as high over the platform as metro-list has it."""
    L = next(s for s in json.load(open(os.path.join(deep.HERE, '..', 'metro-list', 'stations.json')))['stations'] if s['name'] == st['name']); P = {p['id']: p for p in L['ways_in']['points']}; want = L['depth']['value'] - (P.get('hall-A') or next(p for p in P.values() if p['what'] == 'hall'))['depth']
    return [] if abs(want - st['rise']) < off else [('way in', f"the hall lies {st['rise']:.1f} m over the platform, metro-list says {want:.1f}")]


def main(home, bay, joints, eyes, flat=(), screens=(), open_=(), more=None, least=250, off=.7, top=None, extra=()):
    """eyes: more places [(x, y, z)]; open_: names of doors beside the street doors through which one looks out of what is built; top: see `ways`; extra: further boxes (low, high) one looks out through."""
    st = json.load(open(os.path.join(home, 'station.json'))); D = {d['name']: d for d in st['doors']}
    def special(files, M, T, st, mats): return level(st, off) + deep.sharp(files[-1], deep.floors(M, st), least=least) + (more(files, M, T, st, mats) if more else [])
    metro.main(dict(home=home, bay=bay, joints=joints, eyes=lambda st: common(st) + (ways(st, top) if top else ways(st)) + list(eyes), open=[gap(d) for k, d in D.items() if k.startswith('street') or k in open_] + slots(st) + list(extra), flat=flat, screens=screens, more=special, known={'Tunnel': 'the dark strips over the joints of its rings (14 mm wide) look outward in Metro.glb'}))
