"""The Music Academy as numbers, solved from five photographs (README.md, "Sizes"). x to the right along the front, y to the back, z up from the
paving of the forecourt at the foot of the stairs, metres. Most lengths are given from the middle of the front, AX."""

DEEP, AX = -3., 1.0
WY, BY, HW = -22.30, 22.80, 34.60                    # plane of the wings' front, back wall, half the length of the front
# --- the middle block --------------------------------------------------------------------------------------------------------------------------
HB, YB = 13.30, -25.40                               # half its width, its front
MID, YM = 8.27, -25.80                               # the beam over the columns stands forward
PORCH = 7.75                                         # half the width of the porch between its side walls; its back wall lies in the plane WY
PITCH, YCOL, SHAFT = 3.14, -25.74, .378              # columns: from one to the next, their middle, half their width
FLOOR, STEPS, RISE, TREAD, EDGE = 1.73, 13, .1331, .34, -26.72       # porch floor and outer stairs; EDGE: front of the top step
SPREAD = ((9, 9.35), (5, 11.10), (0, 13.20))         # from this step on the stairs are so wide (half)
BEAM, BRACKET, SOFFIT, LIP, TOP = 12.63, (13.56, 13.88), 13.92, 14.12, 14.31           # entablature of the whole house
CEIL = 13.14
# storey over the columns
HA, YA, YA2, YT = 13.10, -25.10, -25.62, -12.0       # half width, front of its ends, front of its middle, back
SILL, NICHE, GLASS, FRIEZE, ALIP, ATOP, PARA = 14.84, 16.90, 16.60, 17.06, 18.02, 18.21, 18.62
LOWER = .20                                          # its ends are so much lower
WIN, LAT = .59, .72                                  # its windows left and right of the middle of a bay; width of a trellis panel
# porch: three storeys of the back wall
PL = (9.27, 9.47, 10.30, 10.47)                      # two ledges with the woven band between them
# --- wings -------------------------------------------------------------------------------------------------------------------------------------
WL = (9.20, 9.39, 10.18, 10.36)
WNICHE, WGLASS, STEP = 12.40, 12.20, 1.31
FIRST = 14.67                                        # first pointed window from the middle; eleven of them
FRAMES = [15.44 + 3.88*i for i in range(4)]          # tall window frames
PIPE, PIL, END = 28.86, (29.40, 29.78), 33.88        # rain pipe, pilaster, inner edge of the corner pilaster
PLINTH = 1.0
# --- sides: seen on the left as far as the second column -----------------------------------------------------------------------------------------
YS, OUT, SPAN, BAYS = -19.08, .60, 3.28, 11          # start of the part that stands forward, how far, from column to column, number (guessed)
YE = YS + .85 + SPAN*BAYS
# --- behind, after the map --------------------------------------------------------------------------------------------------------------------------
NOTCH, COURT = (-23.30, -11.40, 4.0), (12.90, 26.50, -2.70, 13.0)
HALL = 15.9                                          # eaves of the hall behind the middle block (guessed)
MONUMENT = (1.10, -37.2)
