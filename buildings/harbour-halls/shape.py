"""The yacht harbour buildings of Bayil as numbers, in metres. x to the right of the sea front, y to the back (land), z up; zero is the paving before the west hall's sea front.
Halls: outline from the street map, everything else measured in photographs of 2015 and 2019 (README.md). House: measured in the same two photographs."""
W, L = 10.76, 24.165                       # half width and half length of a hall
FOOT = -3.                                 # everything goes down to here
END = [-8.70, -5.25, -1.75, 1.75, 5.25, 8.70]                  # middles of the six bays of an end; doors in the second and fifth
SIDE = [-21., -15., -9., -3., 3., 9., 15., 21.]                # the eight bays of a long side
PIPES = [-18., -6., 6., 18.]
LOW, MID, UP = (1.08, 3.57), (4.57, 5.55), (7.75, 11.30)       # the three windows of a bay
PLINTH, PANEL = .42, 12.20                                     # top of the plinth, top of the pale panel round the windows
FRIEZE, CORNICE, OUT = (13.66, 14.88), 15.19, .54
STEPS = [(9.40, 16.79), (7.07, 18.31), (4.87, 19.78)]          # stepped gable: half width of the wall, top
RIDGE = 20.30
THICK = .45                                                    # of the gable
# the house between the halls; its zero in plan is the middle of the main body
HX, HY = 9.4, 16.3                         # half width, half length
EAVE, FASCIA = 10.50, 10.98                # under the eave, top of its edge
HIP, MON = 13.35, (3.4, -10.2, 10.25, 14.35, 15.40)            # top of the hipped roof; raised part: half width, from y, to y, eave, ridge
BLOCK = (-11.7, 4.7, 16.3, 24.9)           # the bronze block behind it: x, x, y, y
BRONZE, BAND = 7.65, 9.85                  # top of the bronze, top of the white band
BOX = (9.4, 12.6, 3.8, 11.86, 10.2)        # glass porch at the east side: x, x, y, y, top
