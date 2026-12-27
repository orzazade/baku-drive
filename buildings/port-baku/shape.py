"""The shape of Port Baku as numbers read off photographs and the map (README.md, "How the sizes were found").
All plans are in one set of metres: x to the east, y to the north, from the point 40.3745 N, 49.861 E, so that the three files fit each other; `use(name)` turns them into
the axes of one file as in first-outlines.json. Heights count from the zero of each file."""
import numpy as np
import curtain as cw

OFF = np.array([1571.0, 499.6])             # what to add to come to the metres of the city
PLACE = {'PortBakuMall': ((1498.7, 606.6, -23.7), -14.3), 'PortBakuTower1': ((1636.0, 601.8, -24.1), -11.7), 'PortBakuTower2': ((1805.2, 714.8, -22.2), -10.1)}
FOOT = -3.2


def use(name): (x, y, _), t = PLACE[name]; cw.set_frame(t, (x - OFF[0], y - OFF[1], 0.))


def local(name, p):
    """Points of the plan in the axes of one file."""
    (x, y, _), t = PLACE[name]; a = np.radians(-t); p = np.asarray(p, float); d = p[..., :2] - [x - OFF[0], y - OFF[1]]; q = np.stack([d[..., 0]*np.cos(a) + d[..., 1]*np.sin(a), -d[..., 0]*np.sin(a) + d[..., 1]*np.cos(a)], -1); return q if p.shape[-1] == 2 else np.concatenate([q, p[..., 2:]], -1)


def area(p): p = np.asarray(p, float); q = np.roll(p, -1, 0); return float((p[:, 0]*q[:, 1] - p[:, 1]*q[:, 0]).sum()/2)


# --- tower 1: a round north side that stands upright, two flat sides and a narrow flat front that bulge with the height --------------------------------------------
T1 = dict(nw=(31.9, 114.3), ne=(89.6, 127.6), se=(76.7, 76.6), sw=(63.1, 73.8), high=125., storey=4.2, line=12.0, roof=120.4)
ARC1 = np.array([(31.9, 114.3), (39.4, 121.9), (51.5, 127.3), (65.0, 130.1), (78.2, 129.9), (89.6, 127.6)])
def _circle(p): A = np.column_stack([2*p, np.ones(len(p))]); c = np.linalg.lstsq(A, (p**2).sum(1), rcond=None)[0]; return c[:2], float(np.sqrt(c[2] + c[:2]@c[:2]))
MID1, RAD1 = _circle(ARC1)
BULGE = (np.array([-4., 12., 45., 85., 125.]), np.array([0., 1.6, 3.8, 1.9, -3.0]))          # how far the front stands out from its foot; the two sides .65 of it


def smooth(x, k, y):
    k, y = np.asarray(k, float), np.asarray(y, float); h = np.diff(k); s = np.diff(y)/h; d = np.zeros(len(y)); d[1:-1] = (s[:-1]*h[1:] + s[1:]*h[:-1])/(h[1:] + h[:-1]); d[0] = 2*s[0] - d[1]; d[-1] = 2*s[-1] - d[-2]; x = np.clip(np.asarray(x, float), k[0], k[-1]); i = np.clip(np.searchsorted(k, x, side='right') - 1, 0, len(k) - 2); t = (x - k[i])/h[i]; H = h[i]
    return (2*t**3 - 3*t*t + 1)*y[i] + (t**3 - 2*t*t + t)*H*d[i] + (-2*t**3 + 3*t*t)*y[i + 1] + (t**3 - t*t)*H*d[i + 1]


def _cross(p, d, q, e): c = d[0]*e[1] - d[1]*e[0]; w = q - p; return p + d*((w[..., :1]*e[1] - w[..., 1:]*e[0])/c)


def corners1(z):
    """The four corners of tower 1 at the heights z: north-west, south-west, south-east, north-east, each (n, 2)."""
    z = np.atleast_1d(np.asarray(z, float)); b = smooth(z, *BULGE)[:, None]; A, B, C, D = [np.array(T1[k]) for k in ('nw', 'ne', 'se', 'sw')]; out = []
    unit = lambda v: v/np.hypot(*v); w, s, e = unit(D - A), unit(C - D), unit(B - C); right = lambda v: np.array([v[1], -v[0]]); W, S, E = A + right(w)*b*.65, D + right(s)*b, C + right(e)*b*.65
    def ring(p, d, near):
        f = p - MID1; k = (f*d).sum(1); r = np.sqrt(k*k - (f*f).sum(1) + RAD1**2); a, c = p + d*(-k - r)[:, None], p + d*(-k + r)[:, None]; return np.where((np.hypot(*(a - near).T) < np.hypot(*(c - near).T))[:, None], a, c)
    return ring(W, w, A), _cross(W, w, S, s), _cross(S, s, E, e), ring(E, e, B)


# --- tower 2: a leaf with a flat north side; it grows towards the avenue up to a third of its height and then leans back; the top edge falls to the north --------------
RING2 = np.array([(198.4, 236.6), (203.3, 217.4), (215.2, 202.6), (225.5, 193.6), (236.2, 186.0), (242.0, 187.0), (250.3, 198.6), (256.8, 210.9), (261.5, 229.1), (258.9, 249.0)])          # against the clock, from the north-west corner past the front
NORTH2 = np.array([.2009, -.9796])          # from the north side to the front
DEEP2 = float(((RING2 - RING2[0])@NORTH2).max())
LEAN2 = (np.array([-4., 17., 37., 56., 77., 99., 118., 145., 164.]), np.array([-.1, .5, 1.6, 2.2, 1.3, -.6, -3.4, -9.6, -15.3]))
T2 = dict(high=162., low=141.5, storey=4.23, line=9.4)


def at2(p, z):
    """A spot of the plan of the foot carried up to the height z."""
    p = np.asarray(p, float); d = (p - RING2[0])@NORTH2; k = smooth(z, *LEAN2)/DEEP2; return np.concatenate([p + (d*k)[..., None]*NORTH2, np.broadcast_to(np.asarray(z, float), d.shape)[..., None]], -1)


def top2(q): d = (np.asarray(q, float)[..., :2] - RING2[0])@NORTH2; t = np.clip(d/(DEEP2 - 15.), -.02, 1.02); return T2['low'] + (T2['high'] - T2['low'])*t + 8.*np.clip(t*t*(1 - t), 0, 1)          # the edge bows upwards by 1.2 m (photograph of 2023)


def rim2(p):
    """How high the slanting edge lies over a spot of the plan of the foot, for the front leans."""
    z = np.full(np.shape(np.asarray(p))[:-1], 150.)
    for _ in range(12): z = top2(at2(p, z))
    return z


# --- the low glass hall at the foot of tower 2 (round 2, photograph of 2023): its roof rises from the west end to the tower -----------------------------------------------
HALL_FRONT = np.array([(183.6, 191.2), (188., 188.4), (195., 185.9), (206., 184.1), (218., 183.3), (229., 183.8), (236.6, 185.6)]); HALL_BACK = np.array([(200.4, 229.2), (186.4, 228.)])
def hall_top(p): return 9. + 4.6*(np.asarray(p, float)[..., 0] - 183.6)/52.8


# --- the round mall and the three houses of flats on it -------------------------------------------------------------------------------------------------------------------
ARC = np.array([(-136.4, 67.7), (-129.8, 59.2), (-119.7, 50.8), (-107.8, 42.6), (-96.1, 36.4), (-84.6, 32.5), (-74.6, 30.3), (-61.8, 28.8), (-49.8, 29.3), (-36.4, 30.4), (-21.9, 35.2), (-6.9, 43.4), (2.7, 50.2), (13.5, 59.9)])
SE, E1, NE, NW, SW = (13.5, 59.9), (8.0, 79.9), (-34.4, 245.0), (-172.9, 209.7), (-136.4, 67.7)
O, U, N = np.array([8., 79.9]), np.array([.9687, .2483]), np.array([-.2483, .9687])          # the axes of the flats: a to the east, b to the north
def ab(a, b): return O + np.multiply.outer(np.asarray(a, float), U) + np.multiply.outer(np.asarray(b, float), N)
DECK, FLOOR, STEP = 15.9, 3.2, 18.          # the garden on the mall, floor to floor of the flats, how far each step lies behind the one before
WINGS = [dict(name='east', a=(-34.4, 0.), b=0., first=10), dict(name='middle', a=(-89.5, -57.8), b=12.4, first=8), dict(name='west', a=(-142.8, -116.5), b=24.1, first=6)]
BACK, BAR = 170.5, 140.                     # the north side of the flats, and where the lower house across the north begins
RIM = 15.9

# --- the shops between the towers and the beige office house -------------------------------------------------------------------------------------------------------------------
SHOPS = np.array([(56.1, 56.3), (163.8, 128.8), (163.3, 130.9), (158.3, 151.5), (144.1, 209.8), (16.7, 178.2), (41.7, 68.3)])
OFFICE = np.array([(12., 196.), (17., 178.), (144., 210.), (140., 227.)])
