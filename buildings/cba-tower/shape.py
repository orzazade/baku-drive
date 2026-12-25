"""The form of the Central Bank tower and its place. Axes here are those of the architects' site plan: x along the avenue to the north-east, y away from it, zero in the
middle of the tower, metres; z up from the paving. `to_model` turns them into the axes of first-outlines.json (x along the front with the portal).
Eight corners of the roof stand above a heart of ten corners on the ground; each goes its way with the same curve. README.md says how the numbers were found."""
import numpy as np

AT, TURN = (5173.0, 5067.8, 21.4), 19.0               # as in first-outlines.json
SITE, SITE_TURN = (5173.9, 5064.6), -31.0             # where zero of the plan lies in the city, and its turn
SPIN = TURN - SITE_TURN                               # the plan is turned by this much against the model
a = np.radians(-TURN); _o = np.array([SITE[0] - AT[0], SITE[1] - AT[1]]); SHIFT = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])@_o
_b = np.radians(SPIN); SPUN = np.array([[np.cos(_b), -np.sin(_b)], [np.sin(_b), np.cos(_b)]]); FRAME_AT = tuple(-(SPUN.T@SHIFT)) + (0.,)

FLOOR, BASE, HIGH, LOW, FLAT = 4.28, .68, 163.7, 150.7, 119.6      # floor to floor and the lowest line; top of the roof at the back and at the front; height from which the walls stand upright
BACK, STEP, FRONT = 7.87, -11.9, -18.13
ROOF = dict(R1=(-23.71, BACK), R2=(22.45, BACK), R3=(22.45, STEP), R4=(19.4, STEP), R5=(19.4, FRONT), R6=(-14.13, FRONT), R7=(-14.13, STEP), R8=(-23.71, STEP), N=(-.2, BACK), W=(-.2, BACK))
FOOT = dict(R1=(-20.63, 20.73), R2=(34.75, 1.62), R3=(9.36, -23.62), R4=(8.38, -22.64), R5=(-2.16, -32.79), R6=(-27.79, -6.96), R7=(-26.66, -5.98), R8=(-34.5, 1.62), N=(-.2, BACK), W=(20.63, 20.73))
# the walls, against the clock: from, to, panes. W is the corner of the back wing: at the top it has come home to N.
WALLS = dict(front=('R6', 'R5', 22), nose=('R5', 'R4', 4), nook=('R4', 'R3', 2), east=('R3', 'R2', 13), back_east=('R2', 'W', 15), back_west=('N', 'R1', 15), west=('R1', 'R8', 13), recess=('R8', 'R7', 6), step=('R7', 'R6', 4))
SLOT = (-9.3, 11.7, -6.8, -.55)                        # the opening in the roof: x from, to, y from, to


def roof(y): return HIGH + (np.asarray(y, float) - BACK)*(HIGH - LOW)/(BACK - FRONT)
def way(z): return np.clip(1 - np.maximum(np.asarray(z, float), 0)/FLAT, 0, 1)**2.61


def corner(k):
    """z -> where the corner k is at that height."""
    r, f = np.array(ROOF[k]), np.array(FOOT[k])
    def at(z): z = np.asarray(z, float); return np.concatenate([r + (f - r)*way(z)[..., None], z[..., None]], -1)
    return at


def to_model(p): p = np.asarray(p, float); q = p.copy(); q[..., :2] = p[..., :2]@SPUN.T + SHIFT; return q
def to_plan(p): p = np.asarray(p, float); q = p.copy(); q[..., :2] = (p[..., :2] - SHIFT)@SPUN; return q
