"""The Baku Yacht Club as numbers. x east, y north, z up, in metres: zero is the axis of the round house, on the deck. The water of the game lies at WATER.
Outlines from the street map, heights and the newer parts from photographs of 2005, 2010, 2014 (README.md)."""
import numpy as np
WATER, Z0 = -4.4, -8.6                                                   # the water of the game; how far the piles go down
PIER_N = [(-228.1, 44.4), (-22.5, 12.5)]                                 # north edge of the pier, from the quay to the house
PIER_S = [(-228.5, 25.5), (-25.7, -4.5)]                                 # south edge
HEAD = [(-25.7, -4.5), (-2.7, -20.4), (3.5, -35.6), (4.3, -64.0), (15.2, -65.9), (16.0, -60.9), (38.6, -55.2), (57.1, -35.1), (42.6, -26.3), (46.8, -16.9), (48.5, -10.0), (49.0, 3.8), (46.1, 18.4), (42.3, 32.8), (34.0, 41.4), (23.8, 49.5), (7.0, 26.1), (-22.5, 12.5)]
MOLE = [((1.6, -48.0), (-13.15, -164.7)), ((-13.15, -164.7), (-53.45, -213.75)), ((-53.45, -213.75), (-102.1, -206.9))]          # middle line of the arm that shelters the boats, 5.4 m wide
MOLE_W = 5.4
FINGERS = [((-212.7, 24.0), (-212.7, -20.7), 4.2), ((-193.4, 21.0), (-193.4, -11.9), 2.7), ((-172.0, 18.0), (-177.2, -14.9), 3.1), ((-155.6, 15.6), (-161.0, -19.4), 3.1), ((-132.3, 12.2), (-139.0, -33.2), 5.1), ((-96.2, 6.9), (-101.5, -28.0), 4.7), ((-62.3, 2.0), (-83.7, -132.0), 5.2), ((-81.3, -134.6), (-157.6, -123.9), 5.1)]
LANDING = -2.0                                                           # top of the landing stages for the boats
SLAB = .45
R, TOP, FRONT, CHORD = 13.3, 16.2, 173.5, 7.1                            # round house: radius, top, way its flat front looks (from east, against the clock), half the front
FLOORS = [0., 4.5, 6.75, 9.0, 11.55]                                     # landing heights of the stair in the front: ground, landing, door, landing, door
WING = 6.9
NORTH = [(6.9, 12.5), (22.2, 36.9), (32.9, 27.2), (24.5, 20.4)]          # the two wings and the low ring behind the round house that joins them
SOUTH = [(18.5, -24.0), (27.3, -34.9), (11.8, -42.8), (.2, -14.3)]
RING = [(24.5, 20.4), (27.4, 15.4), (29.3, 10.2), (30.4, 2.9), (30.2, -2.4), (29.2, -7.6), (26.3, -14.8), (24.3, -18.3), (21.8, -21.4), (18.5, -24.0)]
HALL, HALL_TOP = [(8.8, -43.6), (8.5, -51.6), (6.4, -51.7), (5.6, -64.2), (14.0, -65.0), (15.0, -59.8), (36.6, -54.2), (41.5, -48.6), (28.4, -36.2)], 3.75          # the newer low hall at the south end
MAST = (-1.5, .6, 25.4)
n_ = np.array([np.cos(np.radians(FRONT)), np.sin(np.radians(FRONT))]); s_ = np.array([-n_[1], n_[0]])          # out of the front; along it (to the south)
at = lambda s, n: np.multiply.outer(np.asarray(s, float), s_) + np.multiply.outer(np.asarray(n, float), n_)
FLAT = float(np.sqrt(R**2 - CHORD**2))


def drum(k=64, rad=R):
    """The round line without its flat front, from the south corner of the front round by the sea to the north corner."""
    h = np.arcsin(CHORD/R); a = np.radians(FRONT) + np.linspace(h, 2*np.pi - h, k + 1); return np.column_stack([rad*np.cos(a), rad*np.sin(a)])
