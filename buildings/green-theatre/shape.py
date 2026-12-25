"""Where everything stands in the Green Theatre. x to the right, y to the back, z = 0 the paving before the stage; middle and turn of the first model.
README.md, "How the sizes were found", says which numbers were measured and which are guesses."""
import numpy as np
from math import pi, sin, cos, atan2, hypot, radians, sqrt

DEEP = -3.; STAGE = .75                                                        # foot of everything in the ground; floor of the stage
rad = np.radians
# --- the edge of the plot on the street map (way 280424602) ---------------------------------------------------------------------------------
EDGE_L, EDGE_R = np.array([(-34.37, 18.36), (-9.81, -34.97)]), np.array([(32.57, 22.28), (13.63, -34.97)])
_arc = np.array([(32.57, 22.28), (27.65, 25.68), (20.07, 28.72), (11.33, 31.75), (1.03, 31.99), (-8.83, 29.85), (-20.65, 26.49), (-27.34, 23.63), (-34.37, 18.36)])
_a = np.linalg.lstsq(np.column_stack([2*_arc, np.ones(9)]), (_arc**2).sum(1), rcond=None)[0]; GC = _a[:2]; GR = sqrt(_a[2] + GC@GC)      # circle of the gallery's back
GA = [atan2(*(p - GC)) for p in (_arc[-1], _arc[0])]                            # its ends, as angles from +y towards +x

# --- rows ------------------------------------------------------------------------------------------------------------------------------------
SC, AXIS = np.array([1.5, -7.]), rad(-6.); PHI = (rad(-50.), rad(52.))           # middle of the rows, their axis, where they end
R0, PITCH, RISE, LOWER, UPPER, WALK = 17.2, .85, .306, 14, 5, 1.8               # first row, depth and height of a row, rows below and above the cross aisle, its width
RM = R0 + LOWER*PITCH; ZM = LOWER*RISE; RU = RM + WALK; RL = RU + UPPER*PITCH; LAND = ZM + UPPER*RISE   # cross aisle, upper rows, landing below the gallery
pt = lambda r, f, z=0.: np.stack(np.broadcast_arrays(SC[0] + r*np.sin(np.asarray(f) + AXIS), SC[1] + r*np.cos(np.asarray(f) + AXIS), z), -1).astype(float)
AISLES = [(rad(-31.), .60), (rad(-11.), .75), (rad(11.), .75), (rad(33.), .60)]  # their middle and half their width in metres
SIDE = 1.35                                                                    # stairs along both ends of the rows
def tier(k):
    """(radius, height) of the floor of row k, counted from the stage."""
    return (R0 + k*PITCH, k*RISE) if k < LOWER else (RU + (k - LOWER)*PITCH, (k + 0)*RISE)
def back(f):
    """Distance from SC to the back of the gallery in the direction f."""
    d = np.stack([np.sin(np.asarray(f) + AXIS), np.cos(np.asarray(f) + AXIS)], -1); w = SC - GC; b = d@w; return -b + np.sqrt(b*b - w@w + GR*GR)
def edge(f):
    """Distance from SC to the edge of the plot on the sides and behind the stage, direction f."""
    d = np.stack([np.sin(np.asarray(f) + AXIS), np.cos(np.asarray(f) + AXIS)], -1); r = np.full(d.shape[:-1], 1e9)
    for a, b in ((EDGE_L[0], EDGE_L[1]), (EDGE_L[1], EDGE_R[1]), (EDGE_R[1], EDGE_R[0])):
        e = b - a; k = d[..., 0]*e[1] - d[..., 1]*e[0]; w = a - SC; t = (w[0]*e[1] - w[1]*e[0])/np.where(np.abs(k) < 1e-9, 1e-9, k); s = (w[0]*d[..., 1] - w[1]*d[..., 0])/np.where(np.abs(k) < 1e-9, 1e-9, k); r = np.where((t > 0) & (s > -1e-6) & (s < 1 + 1e-6), np.minimum(r, t), r)
    return r

# --- the wall with the arches behind the stage; x is counted from its middle -----------------------------------------------------------------
XC, YW, THICK = 2.05, -35., .85
ARCH = [(0., 1.0, 6.73), (3.28, .46, 5.66), (5.92, .42, 4.60), (8.60, .465, 4.55)]   # middle, half the width, top above the stage floor; the same on both sides
TIER = [(5.20, 7.97), (7.95, 7.32), (9.40, 6.33), (10.90, 5.10)]                # end and top of each step
WING_R = np.array([(-8.85, -35., 4.95), (-10.2, -33.9, 4.75), (-11.1, -31.8, 4.65), (-11.75, -29., 4.55), (-12.3, -25.8, 4.5), (-12.8, -22.5, 4.45), (-13.4, -19.2, 4.4), (-14.2, -16., 4.35)])  # foot of the ribbed wall towards the pylon, and its top
WING_L = np.array([(12.95, -35., 4.95), (14.3, -33.9, 4.6), (15.1, -31.8, 4.2), (15.6, -29., 3.8), (16.0, -25.8, 3.5), (16.4, -22.5, 3.25), (16.9, -19.2, 3.05), (17.5, -16., 2.85), (18.6, -12.5, 2.6), (20.4, -8.5, 2.35), (23.2, -4.6, 2.1)])

# --- tower, beam, pylon ----------------------------------------------------------------------------------------------------------------------
TOWER = (9.64, 16.10, -13.70, -6.80, 9.50 + STAGE)                              # x, x, y, y, top
FRAMES = -6.30 - 2.32*np.arange(5)                                             # y of the five frames
CHORD, TOP = 9.60 + STAGE, 11.75 + STAGE; LEFT, LEFT_TOP, LEG, FOOT, RIGHT, CORNER = 15.25, 16.72, -10.93, -11.30, -12.60, -12.52
PLINTH = (-12.15, -10.55, -16.6, -5.55, .72)
FRONT = (1.0, -10.3, 13.0)                                                     # circle of the front edge of the stage
STAGE_R, STAGE_L = -9.02, 13.6
