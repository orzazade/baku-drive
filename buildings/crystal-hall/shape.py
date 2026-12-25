"""The form of the hall as numbers. x across (short), y along (long), z up from the plaza, as in first-outlines.json. How they were found: README.md, "How the sizes were found"."""
import numpy as np

PLACE = ((656.8, -2868.8, -27.5), 91.)
N = 36                                              # bays; five panels each: a kite folded along its middle, two triangles above and two below
HX, HY, POWER = 80.62, 99.98, 3.45                  # half axes and roundness of the line on which the feet of the kites stand
Z0 = -3.2
# out from that line, height: top and foot of a kite, its two side corners, the valley between two tops, the head of the opening between two feet
TOP, FOOT, SIDE, VALLEY, HEAD = (-1.92, 23.65), (0., 0.), (3.90, 8.40), (-6.40, 19.55), (-1.35, 3.95)
WALL, EAVE, EAVE_Z, CROWN = -10.4, -7.1, 18.95, 25.3          # the red wall, the edge of the roof (out, height), the middle of the roof

_t = np.linspace(0, 2*np.pi, 7201); _c, _s = np.cos(_t), np.sin(_t); _P = np.stack([HX*np.sign(_c)*np.abs(_c)**(2/POWER), HY*np.sign(_s)*np.abs(_s)**(2/POWER)], 1); _l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]); ROUND = _l[-1]


def plan(s, out=0.):
    """The point at the share s of the way round, `out` metres outside the line, and the direction outwards. s = 0 lies in the middle of the short front end (-y)."""
    u = (np.asarray(s, float) % 1)*ROUND; u = (u + .75*ROUND) % ROUND; f = lambda a: np.stack([np.interp(a % ROUND, _l, _P[:, i]) for i in (0, 1)], -1); d = f(u + 1.2) - f(u - 1.2); d /= np.linalg.norm(d, axis=-1, keepdims=True); n = np.stack([d[..., 1], -d[..., 0]], -1); return f(u) + n*np.asarray(out, float)[..., None], n


def node(kind, k, inside=0.):
    """A corner of the skin in space. kind: one of TOP, FOOT, SIDE, VALLEY, HEAD; k: bay (the last three lie half a bay on)."""
    s = (k + (0 if kind in (TOP, FOOT) else .5))/N; p, _ = plan(s, kind[0] - inside); return np.array([*p, kind[1]])
