"""What the places on the south shore share: everything of `../north/kit.py` (which brings `../places/stone.py`), told that this is the folder."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import sites                                          # ours, before the ones beside the other kits
sites.centre = lambda p: tuple((min(q) + max(q))/2 for q in zip(*p))
sys.path.append(str(here.parent/'north')); sys.path.append(str(here.parent/'places'))
import kit
from kit import *
here = Path(__file__).resolve().parent               # the star above brought the other folder's
kit.here = kit.workshop.root = here
FOOT = -3.                                            # every model goes this deep into the ground, the city is not flat

def pane_(k): return (k, PANE)
def paint(k): return (k, PAINT)

def at(r, a, z=0.):
    """A point on a circle round zero; a = 0 is the front (-Y), growing to the right seen from outside."""
    return (r*sin(a), -r*cos(a), z)

def ring_wall(k, r0, r1, z0, z1, a0, a1, n=1):
    """A piece of round wall that looks outward, radius r0 at the foot and r1 at the top."""
    for i in range(n):
        a, b = a0 + (a1 - a0)*i/n, a0 + (a1 - a0)*(i + 1)/n
        m.face(k, at(r0, a, z0), at(r0, b, z0), at(r1, b, z1), at(r1, a, z1))

def ring_flat(k, r0, r1, z0, z1, a0, a1, n=1, down=False):
    """A flat or sloping piece between two radii, r0 inside."""
    for i in range(n):
        a, b = a0 + (a1 - a0)*i/n, a0 + (a1 - a0)*(i + 1)/n
        p = (at(r0, a, z0), at(r1, a, z1), at(r1, b, z1), at(r0, b, z0))
        if r0 < .001: p = p[:3]
        m.face(k, *(p[::-1] if down else p))

@contextmanager
def tangent(r, a):
    """A frame that stands on the circle: x to the right along it, -y outward."""
    x, y, _ = at(r, a)
    with frame(x, y, a): yield
