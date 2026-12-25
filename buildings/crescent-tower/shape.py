"""The shape of the Crescent City tower as numbers read off seven photographs (README.md, "How the sizes were found"). Local axes as in first-outlines.json:
x to the right seen from Neftchilar Avenue, y to the back (towards the bay), z up, metres, zero on the pavement.
The plan is a leaf: two bulging glass faces that meet in two upright seams. The leaf swells and shrinks with the height like a barrel and is cut off slanting."""
import numpy as np

PLACE = (1308.8, 386.5, -22.6), 171.1
MIDDLE = np.array([-1.69, -1.571])          # the middle of the leaf at z = 0
D = np.array([-.8238, -.5669])              # from the seam in the south-west (t = 0) to the one in the north-east (t = 1)
N = np.array([.5669, -.8238])               # towards the avenue: the side of the fuller face
LEAN = np.array([.838, -.137])/100          # how far the middle wanders for each metre of height
HIGH = np.array([-3.5, 46.5, 96.5, 146.5, 196.5])
HALF = np.array([29.87, 31.65, 33.34, 31.82, 24.21])          # half the distance between the seams at these heights
FULL = np.array([18.14, 22.28, 25.45, 25.22, 16.05])          # how far the face to the avenue stands out from the line between the seams
FLAT = np.array([10.90, 12.87, 14.07, 13.33, 8.37])           # the same for the face to the bay
OFF = np.array([-.07, 1.22, .46, .35, -.98])
ROUND = {'avenue': 1., 'bay': .74}
FLOOR, STRIP, LINE = 4.235, 1.0, 11.71      # floor to floor, the closed strip in it, the foot of the lowest strip (above the hall)
PITCH = 1.67                                # width of a pane
LOW, TOP = 171.0, 190.7                     # the upper edge at the seam in the south-west and at the one in the north-east
FOOT = -3.2


def spline(x, k, y):
    h = np.diff(k); s = np.diff(y)/h; d = np.zeros(len(y)); d[1:-1] = (s[:-1]*h[1:] + s[1:]*h[:-1])/(h[1:] + h[:-1]); d[0] = 2*s[0] - d[1]; d[-1] = 2*s[-1] - d[-2]; x = np.asarray(x, float); i = np.clip(np.searchsorted(k, x, side='right') - 1, 0, len(k) - 2); t = (x - k[i])/h[i]; H = h[i]
    return (2*t**3 - 3*t*t + 1)*y[i] + (t**3 - 2*t*t + t)*H*d[i] + (-2*t**3 + 3*t*t)*y[i + 1] + (t**3 - t*t)*H*d[i + 1]


def middle(z): return MIDDLE + np.multiply.outer(np.asarray(z, float), LEAN) + np.multiply.outer(spline(z, HIGH, OFF), D)


def leaf(z, t, face):
    """Points of one face at one height: t from 0 (south-west seam) to 1 (north-east seam)."""
    t = np.asarray(t, float); a = spline(z, HIGH, HALF); out = spline(z, HIGH, FULL if face == 'avenue' else FLAT)*(4*t*(1 - t))**ROUND[face]; g = 1. if face == 'avenue' else -1.
    return np.column_stack([middle(z) + np.outer((2*t - 1)*a, D) + np.outer(g*out, N), np.full(len(t), float(z))])


def line(z, face, n=241): return leaf(z, .5 - .5*np.cos(np.linspace(0, np.pi, n)), face)
def along(P): P = np.asarray(P, float); z = P[..., 2]; return .5 + ((P[..., :2] - middle(z))@D)/(2*spline(z, HIGH, HALF))          # t of a point
def edge(t): return LOW + (TOP - LOW)*np.asarray(t) + 1.0*4*t*(1 - t)          # height of the slanting upper edge


def rim(face, n=161, inset=0.):
    """The upper edge of one face as points."""
    t = .5 - .5*np.cos(np.linspace(0, np.pi, n)); return np.stack([leaf(float(edge(u)), np.array([u]), face)[0] for u in t])


def ring(z, n=121):
    """The whole plan at one height, against the clock."""
    a, b = line(z, 'avenue', n), line(z, 'bay', n); p = np.concatenate([a, b[::-1][1:-1]])[:, :2]; return p if .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) > 0 else p[::-1]
