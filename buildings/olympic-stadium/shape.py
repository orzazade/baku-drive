"""Sizes of the Baku Olympic Stadium, in metres. How they were found is in README.md under "Shape"."""
import numpy as np

ROUND, PHASE = 60, 5.352                    # cushions in a row; degrees at which a slit of the top row stands (half way up)
STEP = 360/ROUND
R_TOP, R_FOOT = 150.6, 145.47               # the skin leans outwards
Z_TOP, Z_FOOT = 51.5, 13.95
ROWS, HIGH = 10, 3.1                        # rows of cushions, height of one
PITCH = (Z_TOP - Z_FOOT - HIGH)/(ROWS - 1)
SLIT, SLANT = 1.15, 2.0                     # width of a slit, and how far its top stands to the right of its foot
DECK = 7.3                                  # the round terrace
R_DECK, R_WALL = 168.55, 134.3              # its edge; the wall with the doors
RIM = 60.4, 98.5                            # inner edge of the roof: height, radius
ROOF = (143.4, 51.75), (102.6, 60.2)        # the ribs run from here to here (radius, height)
SEAMS = 41.352, 95.352, 137.352, 221.352, 263.352, 317.352     # dark joints of the roof
LOUVRE = (-42.648, 41.352), (137.352, 221.352)                 # sun blades inside the opening, east and west
HIGH_STAND = LOUVRE                                            # there the upper stand goes up to the roof
RAMPS = 89.352, -.648, -120.648             # north, east, south-west: each in the middle of a slit
ENDS, WIDE, SPLAY = (331., 331., 380.), (17.2, 17.2, 15.), (.055, .055, 0.)      # foot of each ramp from the middle of the stadium, half its width, how it widens towards the foot


def skin(z): return R_FOOT + (R_TOP - R_FOOT)*(np.asarray(z, float) - Z_FOOT)/(Z_TOP - Z_FOOT)
def slit(row): return PHASE + STEP/3*row     # angle of a slit in this row (0 is the top one)
def row_foot(row): return Z_TOP - HIGH - PITCH*row
POSTS = slit(ROWS - 1) + STEP/2 + STEP*np.arange(ROUND)        # the leaning white posts, the trusses and the concrete columns


# the ramps, number k: s runs out from the middle of the stadium, t across
NECK = 41.                                   # half width where a ramp leaves the terrace
S0 = float(np.sqrt((R_DECK - .45)**2 - NECK**2))
def ramp_wide(s, k): q = np.clip(np.asarray(s, float) - S0, 0, None); return WIDE[k] + 15*np.exp(-q/38) + (NECK - 15 - WIDE[k])*np.exp(-q/5) + SPLAY[k]*np.clip(q - 107, 0, None)
def ramp_high(s, k): return np.interp(s, [182., ENDS[k]], [DECK, .05])
def ramp_at(k, s, t, z):
    s, t, z = np.broadcast_arrays(*[np.asarray(x, float) for x in (s, t, z)]); c, d = np.cos(np.radians(RAMPS[k])), np.sin(np.radians(RAMPS[k])); return np.stack([s*c - t*d, s*d + t*c, z], -1)
GAP = float(np.degrees(np.arcsin(NECK/R_DECK)))      # the wall of the terrace is open this far to both sides of a ramp
