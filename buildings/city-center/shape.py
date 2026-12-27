"""The sizes of the "Monolit" house (City Center) in metres. x to the right of the front (the front looks to Azerbaijan Avenue, so right is north), y to the back, z up. Where they come from: README.md."""
from math import hypot
AT, TURN = (-716.66, -80.50), -110.                # place in the game's map and turn, from OpenStreetMap
A, B, C, D, E, F, G, H = (-19.55, -40.), (28.5, -40.), (28.05, 37.6), (14.1, 37.8), (14.73, -27.5), (-8.4, -26.8), (-14.92, 39.95), (-28.55, 40.1)
LONG = hypot(H[0] - A[0], H[1] - A[1])   # side to Istiglaliyyat Street, walked from its back end to the front corner
on = lambda u, d=0.: (H[0] + (A[0] - H[0])*u/LONG + d*(A[1] - H[1])/LONG, H[1] + (A[1] - H[1])*u/LONG - d*(A[0] - H[0])/LONG)
NEAR, FAR = 67.1, 29.8                             # the taller front block begins here, the taller back block ends here
STEP = .45                                         # the low part between them lies back by this much
MID = (-9.8, 18.4, 1.1)                            # the middle of the front: from, to, how far it stands out
COL, PITCH = -3.6, 3.27                            # first of the six columns, from column to column
ROWS = ((5.6, 7.1), (8.7, 10.4), (11.8, 13.55), (15.0, 16.75), (18.2, 19.9))   # windows of the taller blocks
ARCHED = (21.0, 22.2, .53)                         # their top row: sill, foot of the arch, radius
MIDROWS = ((3.95, 5.45), (7.2, 8.9), (10.35, 12.1), (13.5, 15.15), (16.6, 18.35), (19.8, 21.45), (23.0, 24.5))
LOWROWS = ((8.5, 10.04), (11.5, 13.15), (14.55, 16.2))                        # the low part on Istiglaliyyat Street
AXES = [66.0 - 3.15*k for k in range(12)]; BALCONY = (0, 2, 4, 7, 9, 11)
BELT, WALL, EAVES = 20.65, 23.2, 24.0              # taller blocks
MIDWALL, MIDEAVES = 25.2, 26.0
LOWWALL, LOWTOP = 20.0, 20.74
land = lambda u: .45 + (LONG - u)*.0665            # Istiglaliyyat Street climbs towards the back
