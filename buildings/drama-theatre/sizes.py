"""Sizes of the Academic National Drama Theatre, read off seven photographs with solved cameras (README.md, SOURCES.md).
x to the right of the front, Y to the back from the front wall, z up from the floor before the doors, all in metres."""
FRONT = -33.1                   # y of the front wall in the model
F = 1.5                         # the floor before the doors lies this high above the foot of the stairs
W, B = 19.15, 65.2              # half the width, how far back the house goes
BAY = (-11.7, 12.9, 4.9)        # the part that stands out at the back: from, to (x), how far
WALL, TOP = 18.02, 20.17        # under the cornice, its upper edge
OPEN, HEAD = 13.72, 16.38       # half the width of the open hall in front, its upper edge
LEDGE = 4.02                    # its floor
DEEP = 5.14                     # how deep it is
P = 4.12                        # from column to column
NICHE = (15.21, 17.78, 4.16)    # tall niches with star screens: from, to, foot
SCREEN = .65                    # how deep the screens stand
COL = .72                       # the middle of the columns behind the front wall
Q = 4.15                        # from window to window behind the columns
DOOR = (.97, 3.05)              # half the width of a door, its height
PIER = .765                     # half the width of the piers under the columns
GROOVES = (1.0, 1.6, 2.68, 3.24)
GROUPS = [8.8 + 7.92*i for i in range(6)]       # twin windows of the long sides (Y)
SINGLE = [53.0, 55.3, 57.6, 59.9, 62.2]         # single windows after them
CHEEK, LANDING = -3.1, 2.9      # front wall of the side stairs (Y), floor they lead to
SIDE = 29.5                     # how far out the terraces reach (x)
BACK = 10.                      # and how far back (Y)
# outside corner steps of the two parapets: (from x, to x, top)
UPPER = [(19.15, 21.0, 4.85), (21.0, 21.88, 4.47), (21.88, 22.76, 4.05), (22.76, 23.64, 3.63)]
LOWER = [(16.4 + .93*i, 17.33 + .93*i, .64 + .46*i) for i in range(6)] + [(21.98, SIDE, 3.40)]
STEPS, TREAD, RISE = 10, .33, .15               # front stairs
EDGE, WING = -6.1, 19.3                         # front edge of the floor before the doors (Y), its half width
CORNICE = [(0, 18.02), (.06, 18.02), (.09, 18.13), (.17, 18.16), (.20, 18.23), (.30, 18.25), (.30, 18.61), (.40, 18.63), (.49, 18.67), (.49, 18.73), (.455, 18.75), (.455, 19.21), (.50, 19.23), (.53, 19.33), (.61, 19.47), (.66, 19.52), (.68, 19.57), (.68, 19.90), (.74, 19.92), (.81, 19.96), (.81, 20.17)]
TOWER = (-11.7, 12.5, 35.3, 59.3, 27.1)         # stage tower: x, x, Y, Y, top
RIDGE = (14., 24.2)                             # the ridge begins here (Y), its height
