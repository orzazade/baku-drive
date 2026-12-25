"""The Hyatt block as numbers, solved from five photographs (README.md, "Sizes"). x to the right of the front on the street, y to the back (garden and pool), z up from the
pavement under the entrance roof, metres. Three houses in one line: A the hotel in the south (x 30 to 83), B the long house in the middle, C the house in the north."""

GARDEN = -3.9                                        # the lawn behind A lies one storey lower than the street
FOOT = -3.2                                          # everything goes on below the ground
LOW = GARDEN - 3.2

# --- A, the hotel ----------------------------------------------------------------------------------------------------------------------------------
AX0, AX1, AY0, AY1 = 30.2, 82.6, -8.1, 13.95
A_IN = (34.6, 78.0)                                  # between these the storeys 1 to 6 stand .7 m back
A_DEEP = .70
AG0, AG1 = -7.35, 13.0                               # ground floor, street and terrace
A_FOOT, A_STEP, A_WALL, A_TOP = 4.02, 22.93, 30.65, 32.2          # under the upper walls; where the upper two storeys jut out; foot and top of the cornice
AZ = [6.35 + 3.18*i for i in range(7)] + [28.41]     # middles of the windows
AC = [80.35, 76.0, 71.9, 67.35, 62.95, 58.55, 53.95, 49.45, 45.05, 40.7, 36.45, 32.3]          # middles of the twelve columns
MID = 56.2
BAY = (52.95, 59.35, 24.35, 29.10)                   # the great window of the two top storeys
TOWER = (51.55, 60.85, 7.0, 13.95, 36.0, 37.2, 38.45)          # x0, x1, y0, y1, foot of its cornice, top, tip of the arch
SHAFT = (77.9, 83.2, 1.0, 4.3, 33.6, 34.7)
LOFT = (68.0, 80.1, .2, 8.6, 32.9, 33.8)

# --- B and C ---------------------------------------------------------------------------------------------------------------------------------------
BX0, BX1, BY0, BY1 = -38.4, 19.0, -8.4, 14.8
CX0, CX1, CY0, CY1 = -86.6, -50.7, -8.7, 14.8
BZ = [6.71 + 3.74*i for i in range(6)]
LINES = [4.9] + [8.93 + 3.74*i for i in range(5)] + [27.25]          # joints between the storeys
B_TOP = 28.75
BM = -9.68                                           # the axis of B; its garden columns: (distance from the axis, W window or D door)
BC = [(23.8, 'W'), (20.55, 'W'), (16.3, 'D'), (11.5, 'W'), (7.3, 'W'), (2.65, 'D')]
BSTEP = [None, 5.2, 9.45, 13.75, 18.65, 25.4]        # half width of the pale field in each storey
CM = -68.65
CC = [(14.8, 'W'), (11.4, 'W'), (8.0, 'W'), (4.6, 'W')]
CSTEP = [None, 2.8, 6.3, 9.7, 13.1, 16.4]
LINK = (CX1, BX0, -2.5, 10.7, 27.6)                  # the narrow house between B and C

# --- the low parts ---------------------------------------------------------------------------------------------------------------------------------
JOIN = (BX1, AX0, -6.9, 13.2, 4.6)                   # one storey between B and A
ANNEX = (-41.0, 19.8, 18.35, 4.5, 5.35)              # x0, x1, y of its front, eave, edge of its flat roof
TERRACE = (30.9, 82.9, 19.5, .15)                    # x0, x1, y of the edge, floor
GARDENWALL = 18.55
VERANDA = (34.3, 78.6, 19.15, 13.98, 3.0, 3.75)      # x0, x1, y front, y back, eave, top at the wall
ROUND = (76.3, 67.4, 45.2, 36.6)                     # middles of the four round balconies on the edge of the terrace
MIDC = 67.85                                         # the middle of the entrance: the round door and the tip of the roof before it
CANOPY = (57.7, 78.0, -18.2, 3.55, 4.56)             # x0, x1, y of the tip, underside, top; its two free sides run at 45 degrees
