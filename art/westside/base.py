"""What the places of the west share: everything of `../heritage/old.py` (walls with real holes, mouldings, windows), which brings
`../north/kit.py` and `../places/stone.py`, told that this is the folder."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import sites                                          # ours, before the ones beside the other kits
sites.centre = lambda p: tuple((min(q) + max(q))/2 for q in zip(*p))
sys.path += [str(here.parent/f) for f in ('heritage', 'north', 'places')]
import old, kit
from old import *
sys.path.insert(0, str(here.parent/'westside'))         # and our files first: heritage has names of its own
here = Path(__file__).resolve().parent               # the star above brought the other folder's
kit.here = kit.workshop.root = old.here = here

def pane_(k): return (k, PANE)
def paint(k): return (k, PAINT)

def cell(k, x0, x1, z0, z1, a, b, c, d, deep=.3, frame_='4a3a2e', glass_=pane_('6f8494'), bars=1, cross=(.68,), y=0., side=None, e=.07):
    """The cheapest honest window: a piece of wall with a hole, a frame and a pane set back. a..b wide, c..d high."""
    hole(k, x0, x1, z0, z1, a, b, c, d, deep, side, None, y); i = y + deep
    quad(frame_, a, b, c, d, i); w = (b - a)/(bars + 1); cuts = [c] + [c + (d - c)*s for s in cross] + [d]
    for j in range(bars + 1):
        for p, q in zip(cuts, cuts[1:]): quad(glass_, a + j*w + (e if j == 0 else e/2), a + (j + 1)*w - (e if j == bars else e/2), p + (e if p == c else e/2), q - (e if q == d else e/2), i - .03)

def cooler(x, z, y=0.):
    """The white box of an air conditioner under a window."""
    box('e4e4e0', x, y - .2, z, .8, .38, .55, 'b'); quad('8d9294', x - .3, x + .12, z + .07, z + .48, y - .395)

GLAZE = 4
def glaze(k): return (k, GLAZE)
def big_glass(mats):
    """A fifth material for glass walls: smooth, without the curtains of the window pane. A model may still use only four."""
    n = 256; v, u = np.mgrid[:n, :n]/n; rng = np.random.default_rng(11)
    mat = mats[PAINT].copy(); mat.name = 'WestGlass'
    picture(mat, 'WestGlass', (236 + 9*np.sin(tau*u)*np.cos(tau*v) + rng.normal(0, 1.5, (n, n)))/255)
    b = mat.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .12; b.inputs['Metallic'].default_value = .25; mats.append(mat)
