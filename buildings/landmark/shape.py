"""The sizes of the Landmark in metres. x to the right of the front (the front looks to Nizami Street, so right is west), y to the back, z up. Where they come from: README.md."""
AT, TURN = (722.86, 667.17), 158.1                 # place in the game's map and turn, from OpenStreetMap
F = 3.9                                            # a storey, low block and tower alike
LOW = 7.3                                          # underside of the low block's first white band: two glass storeys stand back under it
# III: the low block and the tower on it
X0, X1, Y0, Y1 = -20.5, 21.3, -14.7, 14.65
TOP = LOW + 6*F + .25                              # edge of the low block's roof
STEP = 2.6                                         # the tower stands back from Nizami Street by this much
BAND, GRID = 34.5, 42.0                            # white band under the dark glass; first white band over it
ROWS = 8
SCREEN = GRID + ROWS*F + .6                        # foot of the glass screen round the top
PEAK = 82.3
# II: the yellow house between tower and old mill
U0, U1, V0, V1 = 18.2, 28.1, -10.3, 51.5
EAVES, BALLS = 31.6, 33.5
WING = (28.1, 32.35, 31.05, 51.5, 22.0)            # its lower part behind the mill: x, x, y, y, height
# I and the round hall
ONE = (74.2, 94.45, -10.1, 29.15, 7.6)
HALL = (51.8, 4.0, 16.4, 9.7, 8.5)                 # middle, radius, height of its plastered and of its stone half
