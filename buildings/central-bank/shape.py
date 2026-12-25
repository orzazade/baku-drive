"""The sizes, solved from five photographs (README.md, "How the sizes were found"). x to the right of the front, y to the back, z up, zero on the forecourt.
Every wall but the middle of the front stands at 45 degrees to it: u runs to the right and back, w to the left and back."""
import numpy as np

u, w = np.array([1., 1.])/2**.5, np.array([-1., 1.])/2**.5
FLOOR = 1.80                                                   # ground floor, foot of the glass
ROW = 1.91; FIRST = 2.30                                       # lines of the panes: FIRST + i ROW; two rows are one storey of 3.82 m
WING, MAIN, TOWER = 44.90, 48.80, 52.30                        # tops: folded front, main block, black towers
line = lambda a, b: FIRST + ROW*np.arange(a, b)
A = np.array([9.71, -24.15])                                   # sharp corner of the right wing
J, E = A + 7.0*w, A + 7.0*u                                    # where it meets the middle of the front; its outer end
SIDE = 9.31
F = np.array([16.02, -19.55]); O, N, B = F + SIDE*u, F + SIDE*w, F + SIDE*(u + w)          # tower: front, outer, inner, back corner
G = np.array([0., 8.13]); W = B - 1.07*u - .10*w; W = G - w*((G - W)@w)          # back walls: the sharp corner at the back, and where they leave the tower
K = np.array([7.98, -15.96]); L = K + 3.14*u                   # upper storey: front corner, end at the tower
HEAD, SOFFIT = 9.94, 7.80                                      # canopy
NOSE = np.array([0., A[1] - A[0]])
YARD = [(-34., -3.2), (-34., 26.), (34., 26.), (34., -3.2)]; DECK = 1.70          # the low terrace round the back
other = lambda p: np.array([-p[0], p[1]])
