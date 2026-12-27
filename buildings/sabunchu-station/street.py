"""What stands on the pavement and hangs on the walls at eye height: lit windows and boards, air conditioners, the round advertising
column. Places from the photographs of 2019, 2022 and 2023 (README.md). Local axes as in kit/mason.py."""
import numpy as np
from math import pi, tau, sin, cos
import mason as m
from shops import CELLS, W, H

GR, BLACK = -3., np.array([.020, .021, .022])


def lit(poly, d, cell):
    """A piece of the lit picture on a flat outline."""
    p = np.array(poly, float); lo, hi = p.min(0), p.max(0); a, b, c, e = CELLS[cell]; t = (p - lo)/(hi - lo); m.flat(p, d, 'HeroLit', tone=(1, 1, 1), uv=np.stack([(a + 1.5 + t[:, 0]*(c - a - 3))/W, (b + 1.5 + t[:, 1]*(e - b - 3))/H], 1))


def sign(u, z, w, h, out, cell):
    """A box with a lit front on the wall. u, z: its middle."""
    m.box(u - w/2, u + w/2, -.03, out - .012, z - h/2, z + h/2, mat='HeroIron', tone=BLACK*1.5, bevel=.006)
    k = h - .05; g = (CELLS[cell][2] - CELLS[cell][0])/(CELLS[cell][3] - CELLS[cell][1]); c = min(1., (w - .05)/k/g); a, b, x, y = CELLS[cell]; q = (x - a)*(1 - c)/2          # the middle of a long board, never stretched
    p = m.rect(u, w - .05, z - k/2, z + k/2); m.flat(p, out, 'HeroLit', tone=(1, 1, 1), uv=np.array([(a + q + 2, b + 2), (x - q - 2, b + 2), (x - q - 2, y - 2), (a + q + 2, y - 2)])/[W, H])


def aircon(u, z, d, w=.84, h=.60):
    """The outer box of an air conditioner on two brackets, its fan behind a grid. d: the wall."""
    t = np.array([.50, .50, .47])*(.86 + .14*abs(sin(u*7.1 + z))); y = d + .37; m.box(u - w/2, u + w/2, d + .09, y, z, z + h, mat='HeroIron', tone=t, bevel=.012); x = u - w*.12; r = h*.40
    m.flat(m.disc(x, z + h/2, r, 20), y + .003, 'HeroIron', tone=(.05, .05, .052)); a = tau*np.arange(20)/20
    for s in (r, r*.62): m.tube([(x + s*cos(q), y + .012, z + h/2 + s*sin(q)) for q in np.linspace(0, tau, 17)], .008, 4, 'HeroIron', t*.9)
    m.boxes([(x, y + .012, z + h/2)], (2*r, .012, .012), 'HeroIron', t*.9, 0); m.boxes([(x, y + .010, z + h/2)], (.012, .012, 2*r), 'HeroIron', t*.9, 0); m.boxes([(u + w*.38, y + .004, z + h*.5)], (.10, .01, h*.6), 'HeroIron', t*.72, 0)
    m.boxes([(u + e*w*.34, d + .20, z - .03) for e in (-1, 1)], (.045, .40, .05), 'HeroIron', (.25, .25, .25), 0); m.tube([(u + w*.44, d + .12, z + .1), (u + w*.55, d + .04, z + .12), (u + w*.57, d + .03, z + .85)], .016, 5, 'HeroIron', (.5, .5, .48))


COLUMN = (-22.4, -13.0)          # the round column, 2023. The kiosk and the walls of the way down of 2019 are gone on the photograph of January 2022
def square(): column()


def column():
    """A round advertising column with three posters and a hat."""
    x, y = COLUMN; r = .68; m.turned(x, -y, [(r + .10, GR), (r + .10, .30), (r + .02, .38), (r, .42), (r, 3.02), (r + .05, 3.06), (r + .26, 3.16), (r + .26, 3.24), (r + .06, 3.36), (.40, 3.58), (.12, 3.70), (.004, 3.72)], 24, False, 'HeroIron', BLACK*1.6)
    for i in range(3):
        a, b, c, e = CELLS[f'poster{i}']; n = 9; t = tau*i/3 + np.linspace(-.93, .93, n); P = np.array([(x + (r + .012)*cos(q), -y + (r + .012)*sin(q), z) for z in (.66, 2.86) for q in t]); N = np.array([(cos(q), sin(q), 0) for q in t]*2); f = np.linspace(1, 0, n)
        m.put('HeroLit', P, N, m.grid_faces(n, 2), np.array([((a + 2 + v*(c - a - 4))/W, (z)/H) for z in (b + 2, e - 2) for v in f]), (1, 1, 1))


def hull(): x, y = COLUMN; m.hull_box(x - .6, x + .6, y - .6, y + .6, GR, 3.3)
