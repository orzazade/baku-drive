"""Measures of the Central Library of Science, in metres. x to the right of the front (north), y to the back (west), z up. Zero is the paving at the foot of the terrace. How they were found: README.md."""
NAME = 'ScienceLibrary'
SOUTH, EAST, WEST, RECESS, COURT, HALL = -45.67, -32.55, .45, -37.70, -12.50, -9.10          # the south wing: its south wall, east wall, west end, the glass wall of the recess, its wall to the court, back wall of the court
MIRROR = -4.63                                                                               # the north wing is the south wing seen in a mirror at this x
FLOOR, SOFFIT, SILL = 1.25, 4.72, 11.58                                                       # terrace, underside of the wings, foot of the big glass
ROWS = (14.20, 15.27, 16.30, 18.87)                                                          # ledges in the big glass
OUT, OUTE, OUTW, FASCIA = .60, .84, 1.03, .88                                                 # how far the roof stands out to the south, east, west; how thick its edge is
KINK = -12.80; ROOF = ((20.93, 19.94, 22.20), (19.90, 19.20, 20.40))                          # top of the roof at its west end, kink and east end: along the outer edge, along the court
WINDOWS = [(1.46 + 3.16*i, 1.67) for i in range(10)]; WZ = (6.85, 8.46)                         # small windows: from the west corner, width; heights
COLUMNS = (.60, 6.80, 13.02, 19.22, 25.55, 31.60); POST = .66                                   # from the west corner
TOWER = (-34.0, -28.1, -34.0, 23.80)                                                          # x, x, front, top
BOX = (-47.63, 47.00, 12.50, 32.55); BOXTOP, BOXFOOT, BOXROWS, SIDE = 25.55, 4.72, 18, 7.05       # the tall bar behind with its two boxes of glass; how deep the glass goes round the corner
SLAB = (10.70, 11.70, 25.40); BACK = (32.60, 33.55, 26.30)                                    # the brown walls before and behind the bar: y, y, top
MID = 21.30; GROUNDW = .70
COURTN, RECESSN, SIDEN = 4.30, 29.84, 13.60                                                     # the same three measures in the north, from the map
VENT = (-56.3, -54.9, -9.4, -7.5, 3.45)                                                          # air shaft in the garden: x, x, y, y, height
# colours, light sent back, linear
CREAM, BROWN, METAL, FRAME, FIN, PAVE = (.60, .575, .515), (.475, .435, .392), (.40, .41, .41), (.022, .045, .115), (.014, .026, .038), (.40, .385, .36)
