"""The sizes of the Merkezi Univermaq in metres. x to the right of the front (the front looks to Azerbaijan Avenue, so right is south), y to the back, z up. Where they come from: README.md."""
AT, TURN = (-679.41, 127.39), 71.                  # place in the game's map and turn, from OpenStreetMap
W, D = 16.9, 30.8                                  # half the front and half the depth of the upper floors
P, HALF, RECESS = 6.44, 2.14, 2.42                 # from bay to bay on the front, half a window, half the recess it lies in
FIRST, PITCH, BAYS = 4.6, 6.64, 7                  # north and south side: middle of the first bay from the front corner, from bay to bay, how many
ROWS = ((6.16, 8.22, 9.0, 9.8), (11.24, 13.35, 14.14, 14.99), (16.38, 18.40, 19.29))    # feet, bars and heads of the three rows of windows
ATTIC = (20.44, 22.0)
BELT, FRIEZE, TOP = 5.9, 22.25, 24.6
SHOP = (17.9, 32.6, 31.2, 5.2)                     # outline of the ground floor: half width, front, back; head of its glass
FLOOR = .68                                        # the shop floor over the pavement on the avenue
LOW = -1.3                                         # the land at the back end of the north side
PORTAL = (3.06, 2.08, -34.3, 4.93, 5.72, 7.53)     # half width, half the opening, face, head of the opening, edge, top of the arch
