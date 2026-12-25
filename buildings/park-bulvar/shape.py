"""Where things stand, solved from three photographs and the map (README.md, "Shape"). x runs along the building to the east-north-east, y to the avenue, z up, metres.
The house is nearly the same after half a turn: each long side has a short and a long roof shell, and each end a glass egg.
Everything on the sea side is written down as it looks after half a turn, as if it stood on the avenue side."""
import numpy as np

EGG = (67.1, 13.4)                       # the east one; the west one stands at (-67.1, -13.4)
_ez, _er = (-3., 0., 3.5, 8., 13., 15.5, 19.5, 22.5, 24.4, 25.2, 25.6), (11.6, 11.6, 11.3, 10.2, 9., 8.4, 6.8, 4.7, 2.9, 1.6, 0.)
def egg(z): return np.interp(z, _ez, _er)

# Sections of the roof shells: points (y, z) from the inner edge over the top and down the outside, at the big fin and at the free end; `end` has the x of the edge beside them,
# x0 is where the shell begins at that height (it is cut off aslant below).
FIN = np.array([(3, 25.2), (8, 25.3), (13, 25.3), (18, 25.1), (22, 24.8), (25, 24.3), (26.8, 23.8), (29.2, 22.3), (30.6, 20.4), (31.4, 18.5), (31.8, 16.5), (31.9, 13.7), (31.7, 10), (31.3, 6), (30.9, 2.2)], float)
LOW = np.concatenate([FIN[:11], [(31.9, 14.6), (31.8, 13.4), (31.6, 12.4), (31.4, 11.7)]])
_foot = [33.]*9 + [33.6, 36.5, 42.3, 46.8, 50.8, 54.]
def _long(a): return [a]*9 + [a - .6, a - 3., a - 6.5, a - 9., a - 11., a - 13.]
FIN1, FIN2 = 33., -9.7                   # big fins on the avenue side; on the sea side at -33 and -4
FIN2S = -4.
NE = dict(fin=FIN, a=33., bow=1., x0=_foot, end=np.array([(15.7, 21.0, 73.8), (16.6, 21.35, 73.), (18.5, 21.95, 71.1), (20.3, 22.35, 69.2), (22.4, 22.2, 67.4), (24.3, 20.9, 66.6), (26.4, 19.5, 66.3), (28.4, 17.9, 65.9), (29.9, 15.9, 64.9), (30.9, 13.6, 63.4), (31.6, 11.4, 62.), (31.9, 9, 60.4), (31.8, 6.6, 58.9), (31.4, 4.3, 57.6), (30.9, 2, 56.5)], float))
SW = dict(fin=FIN, a=33., bow=1., x0=_foot, end=np.array([(21.2, 21.3, 68.7), (21.6, 21.8, 67.9), (22.3, 22.1, 66.8), (23.2, 22, 66.2), (24.3, 21.6, 66.), (25.6, 20.9, 66.), (27.3, 19.9, 66.), (28.9, 18.9, 66.), (30.2, 17.6, 65.3), (31, 16, 64.1), (31.6, 14.2, 62.7), (31.9, 11.8, 61.2), (31.9, 9, 59.6), (31.5, 5.5, 58.), (30.9, 2, 56.5)], float))
NW = dict(fin=LOW, a=FIN2, bow=1.6, x0=_long(FIN2), end=np.array([(0, 22.4, -65.5), (3, 22.1, -67.), (5.3, 21.9, -69.), (7.5, 21.4, -75.), (9.5, 21, -78.8), (12.2, 20.25, -82.8), (14.9, 19.1, -85.2), (16.6, 18.1, -85.6), (17.8, 16.8, -84.9), (18.3, 15.6, -83.8), (18.5, 14.4, -82.4), (18.5, 13.3, -80.8), (18.4, 12.6, -79.4), (18.3, 12.1, -78.3), (18.2, 11.7, -77.)], float))
SE = dict(fin=LOW, a=-FIN2S, bow=1.6, x0=_long(-FIN2S), end=np.array([(-4, 21.7, -69.), (-1, 22, -70.), (2, 22, -70.3), (4.4, 21.7, -69.4), (6.2, 21.1, -68.4), (7.4, 20.1, -67.8), (8.2, 19, -67.3), (8.7, 17.8, -66.9), (9, 16.6, -66.5), (9.1, 15.6, -66.), (9.2, 14.8, -65.6), (9.2, 13.9, -65.1), (9.2, 13, -64.6), (9.2, 12.3, -64.2), (9.2, 11.7, -63.8)], float))
SEBODY = [(-56.5, 32.), (-63.5, 31.4), (-70.2, 29.4), (-75.3, 25.8), (-79.6, 19.6), (-81.6, 10.6), (-81.4, 2.6)]          # the round end of the south-east body, from the map
FOOT, COURSE = 2.6, 2.42                 # the white walls: foot of the lowest course, one course with its dark line
