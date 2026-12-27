"""Fetches the makers of metro-icherisheher/ (nothing of them is copied here) and adds what only the single building needs: a dark lid over the way down, walls under the ground."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path[:0] = [os.path.join(root, 'metro-icherisheher'), os.path.join(root, 'metro'), os.path.join(root, 'kit')]
import numpy as np
import icher_top as top, icher_print, steel
from core import Part, LOOK, ART, turn
from stations import flat
import shape as s

for k in ('XF', 'XC', 'YA', 'YB', 'YC', 'HIGH', 'LOWZ', 'DX', 'NY'): assert getattr(top, k) == getattr(s, k), k
DARK, STONE = '141618', 'cbb893'


def closed(make):
    """Runs a maker with every bar closed at both ends: in the station nobody sees them, from the street and from a hill one does. Upright bars are 6 mm broader (12 at the tip), so that they do not share a plane with the bars they cross."""
    bar = top.beam
    def beam(p, a, b, w, h, *q, **k):
        a, b = np.asarray(a, float), np.asarray(b, float); t = (b - a)/np.linalg.norm(b - a)*.002; post = np.hypot(*(b - a)[:2]) < 1e-6; tip = np.hypot(a[0] - s.XC, a[1] - s.YC) < .2; bar(p, a + t, b - t, w + (.012 if tip else .006)*post, h, *q, **{**k, 'ends': True})
    top.beam = beam
    try: return make()
    finally: top.beam = bar


def lid():
    """The station below is not built yet: the pit of the escalators and the mouth of the tunnel are shut with plain dark plates."""
    p = Part('Lid', 'dark plates over the way down'); w = top.NW; b = top.XB; flat(p, 'Paint', [(b, -w, 0), (0, -w, 0), (0, w, 0), (b, w, 0)], (0, 0, 1), DARK); flat(p, 'Paint', [(b - .02, -w - .2, -.2), (b - .02, w + .2, -.2), (b - .02, w + .2, 3.2), (b - .02, -w - .2, 3.2)], (1, 0, 0), DARK); return p


def under():
    """Walls of stone below zero round the whole outline, for ground that falls, longer feet for the porch, posts that shut the slit beside the front of the doors, the ends of the kerb."""
    p = Part('Under', 'walls below the ground'); a, b = s.YA - 1.2, s.YB + 1.2; x = s.XF - .12
    def edge(P, k):          # the foot of an upright glass wall, .15 m outside of it: where it meets x, and its two ends
        e = s.C - P; e = e/np.linalg.norm(e); n = np.array([-e[1], e[0]]); n = n if n[1]*k > 0 else -n; q = P + n*.15; return q + e*((x - q[0])/e[0]), q, e
    l, q0, e0 = edge(s.A, -1); r, q1, e1 = edge(s.B, 1); t = np.linalg.solve(np.stack([e0, -e1], 1), q1 - q0)[0]; tip = q0 + e0*t
    O = [(s.XE - .01, a + .01), (s.XE - .01, b - .01), (x, b - .01), tuple(r), tuple(tip), tuple(l), (x, a + .01)]; area = sum(O[i - 1][0]*O[i][1] - O[i][0]*O[i - 1][1] for i in range(len(O)))
    for i in range(len(O)):
        c, d = np.array(O[i]), np.array(O[(i + 1) % len(O)]); L = np.linalg.norm(d - c)
        if L < .02: continue
        n = np.array([d[1] - c[1], c[0] - d[0]]); n = n*np.sign(area); k = max(1, round(L/4))
        for j in range(k): u, v = c + (d - c)*j/k, c + (d - c)*(j + 1)/k; h = 0. if i == 0 else .02; flat(p, 'Split', [(*u, -3.), (*v, -3.), (*v, h), (*u, h)], (*n, 0), STONE)
    [p.rod('Metal', [(s.XF + 2.3, k*4.15, -1.5), (s.XF + 2.3, k*4.15, .015)], .195, 16, 'aeb2b5') for k in (-1, 1)]
    for k in (-1, 1): p.box('Paint', (s.DX - .13, *sorted((k*(s.NY - .006), k*(s.NY + .10)))[:1], .70), (s.DX + .11, *sorted((k*(s.NY - .006), k*(s.NY + .10)))[1:], float(s.roof(s.DX)) + .02), 'e3e2dc')
    for y, k in ((a, -1), (-s.NY - .3, 1), (s.NY + .3, -1), (b, 1)): flat(p, 'Granite', [(s.XE, y, .355), (s.XE + .05, y, .355), (s.XE + .05, y, .40), (s.XE, y, .40)], (0, k, 0), 'ddceb2')
    w = (s.NY - .20)/4
    for k in (-1, 1):          # strips behind the joints between the leaves
        for i in range(5): y = k*(.14 + i*w); p.box('Metal', (s.DX - .040, y - .055, .0), (s.DX - .024, y + .055, 2.44), 'b9bcbf', skip='z')
    for z0, z1 in ((0, .05), (2.37, 2.45)): p.box('Metal', (s.DX - .039, -s.NY, z0), (s.DX - .025, s.NY, z1), 'b9bcbf', skip='z')
    e = (e0 - e1)/np.linalg.norm(e0 - e1)          # the foot of stone at the tip, where the two upright walls meet
    with p.at(turn(z=np.degrees(np.arctan2(e[1], e[0])) + 45, at=(*s.C, 0))): p.box('Granite', (-.166, -.166, -.3), (.166, .166, .304), 'd8c7a4', skip='z')
    return p


def parts(): return {'top': closed(lambda: top.top(shut=True)).done(), 'glass': closed(top.glass).done(), 'porch': top.porch().done(), 'lid': lid().done(), 'under': under().done()}
