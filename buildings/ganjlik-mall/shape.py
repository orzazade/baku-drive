"""All measures of the mall in metres: x right seen from the avenue, y to the back, z up; zero is the pavement at the right corner. How they were found: README.md."""
import numpy as np

STREET = -1.9          # the pavement at the left corner lies this much lower
FRONT = -63.2          # face of the long stone wall and of the glass box above it
RIGHT, LEFT, BACK = 95.8, -95.6, 62.6
OUTLINE = [(95.8, 62.6), (-10.6, 62.4), (-55.7, 33.8), (-95.6, 23.7)]          # the back, from OpenStreetMap
TERRACE = 12.1          # floor of the terraces over the shops and over both porches
TOP = 22.6          # upper edge of the glass box and of the walls behind the terrace

# the right corner: two walls that meet behind the porch
KX, KY, IY, KTOP = 78.5, -59.6, -40.6, 23.3
GLASS_Y = -57.          # the tall glass wall behind the free columns
BOX = (22.5, 43.5)          # the glass box on the stone wall, left and right end
STONE_L, STONE_M = -78.1, -21.5          # the left stone block reaches up from STONE_L to STONE_M
BLOCK_TOP, NTOP = 21.4, 22.4

# the left corner is the right one in a mirror, a little further back
JX, JY = -78.1, -42.6

COLS = np.concatenate([94.6 - 8.9*np.arange(11), -7.25 - 8.715*np.arange(11)]); COL_Y, COL_R = -62.2, .60
HEAD = np.array([28.1, 27.25, 26.65, 26.2, 25.8, 25.3, 24.85, 24.55, 24.5, 24.6, 24.75, 24.95, 25.15, 25.32, 25.45, 25.55, 25.68, 25.85, 26.02, 26.18, 26.32, 26.45])          # top of each column, from the photographs
REAR_Y = -42.; REAR = np.array([26.8, 26.2, 25.65, 25.3, 24.95, 24.55, 24.2, 24., 23.95, 24., 24.1, 24.25, 24.4, 24.55, 24.7, 24.85, 25., 25.15, 25.28, 25.4, 25.55, 25.73])
WING_OUT, WING_R, WING_L = -68.5, 100.7, -99.7          # outer edges of the wing over the avenue and over both corners


def rear_y(x): return np.interp(x, [-76., -60., 60., 77.], [-41.6, -41., -40.5, -39.65])          # the last beam stands on the walls behind the porches
def head(x): return np.interp(x, COLS[::-1], HEAD[::-1])
def rear(x): return np.interp(x, COLS[::-1], REAR[::-1])
def deck(x, y): f = np.clip((np.asarray(y) - COL_Y)/(REAR_Y - COL_Y), -.6, 1.2); return head(x)*(1 - f) + rear(x)*f          # height of the open beams, a slanting plane
def parapet(y): return np.interp(y, [-42., 7.], [22.2, 19.9])          # the side walls slope down to the back
