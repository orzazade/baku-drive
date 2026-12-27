"""The sizes of ISR Plaza in metres. x to the right of the front (the front looks to Nizami Street and Fountain Square, so right is east), y to the back, z up. Where they come from: README.md."""
AT, TURN = (-442.05, 272.44), -15.                 # place in the game's map and turn, from OpenStreetMap
X, Y = 20.9, 12.85                                 # half the length and half the depth
F = 3.63                                           # a storey of the shaft
FOOT, HEAD, EDGE = 9.8, 46.1, 59.5                 # top of the granite foot, underside of the head, edge of its roof
FOLD = .55                                         # the broad piers at the corners of the shaft fold back by this much
DEEP = .8                                          # glass behind the face of the stone
PIER, SIDE = (4.43, 15.1), 7.15                    # glass bays of the front from the middle; half the bay of the side
POSTS, SIDEPOSTS = (7.95, 11.75), (-3.9, 0., 3.8)  # dark red round posts
SLOT = 2.65                                        # half the slot in the middle
ROWS = ((57.6, 55.3), (54.2, 51.8), (50.7, 48.3))  # windows of the head, front
SIDEROWS = ((56.8, 54.7), (53.6, 51.3), (50.3, 48.2))
ATTIC = (13.6, -11.9, 9.4, 62.8)                   # half length, front, back, top
BOX = (13.3, -6.1, 4.2, 65.3)
CROWN = (2.0, 7.9, -3.7, 5.0, 72.3)                # each of its two halves: x, x, front, back, top
NOTCH = 69.1
