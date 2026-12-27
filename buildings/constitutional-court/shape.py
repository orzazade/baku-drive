"""The sizes of the Constitutional Court in metres. x to the right of the front (the front looks west, compass 253, so right is south), y to the back, z up. Where they come from: README.md."""
AT, TURN = (-503.98, -100.77), 73.                              # place in the game's map and turn, from OpenStreetMap
# corners: front from left to right, south side to the bend, second piece of the side, then the walls to the neighbours
P = [(-16., -17.), (16.55, -17.), (22.61, 7.65), (30.24, 15.29), (18.68, 26.8), (13.96, 26.41), (6.78, 18.23), (-6.08, 17.19), (-16.72, 16.44), (-16., -1.35)]
FOOT, SILL0, HEAD0 = .75, 1.13, 3.9                   # base, windows of the ground floor
BELT, BAND = 4.55, 5.45                               # moulding over the ground floor with its carved band
SILL, HEAD = 6.45, 8.87                               # second floor
LEDGE = 11.25                                         # the broad ledge
SILL3, SPRING, RAD = 12.4, 15.35, 1.05                # arched windows
SILL4, HEAD4 = 18.3, 19.8                             # small windows below the roof
WALL, EAVES = 20.75, 21.75
WIDE0 = ((2.77, 2.85), (7.02, 2.85), (25.6, 2.85), (29.83, 2.85))      # ground floor of the front: middle, width
DOORS = (11.3, 16.27, 21.25)
SECOND = (1.64, 3.59, 5.95, 7.89, 10.16, 12.29, 16.27, 20.32, 22.31, 24.7, 26.64, 29.03, 30.97)
ARCHES = (2.71, 7.03, 11.43, 16.27, 20.93, 25.68, 30.01)
PILASTERS = (.60, 4.75, 27.95, 31.98)
PORCH = (8.6, 23.95, 1.15)                            # from, to, how far it stands out
HOUSE = (-15.2, -5.2, -12.8, -4., 26.2)               # the house on the roof
