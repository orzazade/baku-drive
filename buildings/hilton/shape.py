"""Where things stand, solved from seven photographs (README.md, "Shape"). Axes here: x to the right when one looks at the front on the square, y to the back, z up,
metres. The file is turned by half a turn at the end, so that place and turn of first-outlines.json stay as they are."""
import numpy as np
from math import hypot, sqrt

XL, XLs, XRs, XR = -44.7, -43.5, 41.52, 42.53          # corners of the front, and where the bent part begins and ends
NB, SB, SBx = (39.11, 8.85), (-46.0, 13.6), -30.9      # back corners; the south block of the back stands out from SBx on
BACK = 8.85
FX = np.array([-46., -43.4, -34., -24., -14., -5., -.95, 6., 15., 24., 33., 41.6, 44.]); FY = np.array([-12.2, -11.9, -11., -10.45, -10.55, -11.05, -11.7, -12.8, -14.3, -14.95, -15.2, -15.05, -14.95])


def _spline(x, y):
    """A natural cubic curve through the points."""
    n = len(x); h = np.diff(x); A = np.eye(n); r = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2*(h[i - 1] + h[i]), h[i]; r[i] = 3*((y[i + 1] - y[i])/h[i] - (y[i] - y[i - 1])/h[i - 1])
    c = np.linalg.solve(A, r); b = np.diff(y)/h - h*(2*c[:-1] + c[1:])/3; d = np.diff(c)/(3*h)
    def f(q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, n - 2); t = q - x[i]; return y[i] + b[i]*t + c[i]*t*t + d[i]*t**3
    return f
front = _spline(FX, FY)

# --- heights ---
BASE = 21.1; STRIP = [24.15 + 3.15*i for i in range(16)]; BAND = (74.2, 78.35); GLASS = 81.7; ROOF = 82.5
# --- the round body ---
AX, AY = .06, -1.45
_z, _r = (0., 24.15, 71.4, 94., 110.), (9.7, 10.52, 12.1, 12.5, 12.6)
def radius(z): return np.interp(z, _z, _r)
def rim(x, y): return 93.4 - .070*(x - AX) - .170*(y - AY)          # its top is cut off aslant: high in front, low at the back


def cone_edge(y, z, side, out=0.):
    """x where the round body comes out of a wall y(x) at the height z. side: -1 left, 1 right."""
    lo, hi = (AX, AX + side*20.); g = lambda x: hypot(x - AX, float(y(x)) - out - AY) - float(radius(z))
    if g(lo) > 0: return AX
    for _ in range(40):
        m = (lo + hi)/2
        if g(m) > 0: hi = m
        else: lo = m
    return hi


def end_x(y, south):
    """x of an end wall at y."""
    a, b = ((XL, float(front(XLs)) + .6), SB) if south else ((XR, float(front(XRs)) + .6), NB); t = (y - a[1])/(b[1] - a[1]); return a[0] + (b[0] - a[0])*t
SLOT = (-5.6, -3.6)                     # the ends are set back between these two y
