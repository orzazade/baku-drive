"""Every size of the palace, read off photographs with eight solved cameras (README.md, SOURCES.md).
x to the right of the front, Y to the back from the plane of the front frame, z up from the square at the foot of the stairs. metres."""
import numpy as np
from finestone import smooth

BACK_Y = 32.7                       # the front frame stands this far before the middle of the plan
W, SLOPE, WALL = 28.55, .1266, 1.12        # half the front, how much each side draws in per metre, thickness of the side walls
TOP, TOP_SLOPE = 19.42, .0855              # upper edge at the front, and how it climbs to the back
YK, ZK = 61.75, 24.70                      # upper edge of the back
LEAN = np.radians(50.9); DOWN = (np.cos(LEAN), -np.sin(LEAN)); OUT = (np.sin(LEAN), np.cos(LEAN))      # the back leans: along it (Y, z), and out of it
FASCIA, SOFFIT, PIER = 16.69, 16.85, 11.96
FLOOR, TERRACE = 1.91, 1.55
PITCH, FIN = 3.65, .96                     # fourteen fins on an arc
ROWS = [1.91, 3.58, 5.35, 7.06, 8.83, 10.56]        # bars of the glass wall
CORNER_X = 26.95                           # where the glass turns the corner
UNDER_END = 31.5                           # where the lower edge of the side walls meets the floor

half = lambda Y: W - SLOPE*Y
arc = lambda x: 2.07*(np.asarray(x)/23.7)**2
top = lambda Y: TOP + TOP_SLOPE*Y
under = lambda Y: PIER - (PIER - FLOOR)/UNDER_END*Y
fin_x = lambda i: PITCH*(i - 7.5)          # i from 1 to 14

fin_front = smooth([(1.91, 1.38), (2.42, 1.43), (2.95, 1.83), (3.55, 2.25), (4.25, 2.60), (5.0, 2.84), (5.7, 2.97), (6.4, 3.04), (7.1, 3.05), (7.9, 3.00), (8.8, 2.88), (9.6, 2.74), (10.66, 2.53), (11.87, 2.28), (12.96, 2.03), (14.4, 1.65), (15.8, 1.22), (16.9, .92)])
PANEL = [(16.95, 1.44), (16.34, 1.52), (15.0, 1.96), (13.6, 2.38), (12.43, 2.74), (11.6, 2.98), (11.1, 3.22), (10.80, 3.52), (10.63, 3.80), (10.56, 4.10)]      # (z, Y) of the red fields, from the top; the foot curls in
GLASS = 4.35                               # the glass wall stands here, on the arc
panel_z = lambda t: np.interp(t, np.linspace(0, 1, len(PANEL)), [p[0] for p in PANEL]); panel_y = lambda z: np.interp(z, [p[0] for p in PANEL[::-1]], [p[1] for p in PANEL[::-1]])
behind = lambda z: np.where(np.asarray(z) >= 10.56, panel_y(z), GLASS)          # where the side of a fin ends

BANDS = [(24.2, 20.6), (18.75, 16.95), (15.9, 14.2), (13.15, 11.45), (10.4, 8.85), (7.6, 6.07)]        # slatted windows of the back, upper and lower z
RIB, RIB_X, RIB_END = .95, (2.71, 8.13, 13.55), 4.63
FLANK_END = 3.67                           # how far down the ends of the back reach
FOLDS = [13.7, 18.6, 27.1, 35.9, 44.3, 52.7]
VENTS = [(s*11.9, Y, 2.3 if Y in (22., 32.2, 55.5) else 1.2) for Y in (22., 32.2, 38.5, 55.5) for s in (-1, 1)] + [(21.6, 9.7, 1.0)]
STAIR_X, TREADS, RISE = 29.5, 13, 1.91/13
STAIR_TOP, STAIR_FOOT = -6.1, -10.25       # on the arc, in the middle
