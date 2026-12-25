"""The National Library as numbers, solved from three photographs (README.md, "Sizes"). x to the right along the front on Khagani street, y to the back
(Nizami street), z up from the pavement before the steps, metres."""

DEEP = -3.0                                          # everything goes on below the ground
# --- the tall block in the middle ------------------------------------------------------------------------------------------------------------------
MX0, MX1, MY0, MY1 = 5.54, 39.12, -30.22, -12.40
PX0, PX1 = 9.97, 34.38                               # inner edges of its two corner piers
BACK = .62                                           # the wall with the arches stands so far behind them
UP = .11                                             # the storey over the string course stands so far back
STRING, CORN, LIP, ROOF = (18.56, 19.10), 23.21, 23.99, 24.55
PLINTH, FLOOR = 2.67, 2.10                           # top of the red-brown granite; floor of the porch
ARCHES = (14.86, 22.27, 29.63)
AW, ASPRING, APEX, ABAND, ATHICK = 5.70, 13.08, 17.05, .51, 1.40      # clear width, top of the capitals, tip, white ring, thickness of the wall
PORCH = (10.50, 33.85, -24.80, 17.35)                # side walls, back wall, ceiling
GALLERY = [12.40 + 1.79*i for i in range(12)]        # the row of twelve small windows
SINGLE = (7.55, 36.95)
STEPS, RISE, TREAD, FOOT_Y = 14, .15, .33, -35.10    # the outer stairs: lowest edge at FOOT_Y
STAIR = ((6.3, 9.97), (38.75, 34.38))                # left and right end, at the bottom and at the top

# --- wings and pavilions ---------------------------------------------------------------------------------------------------------------------------
WY = -29.08                                          # plane of the front wing
BASE, LEDGE, LEDGE0, RAIL = .88, 7.87, 7.52, 9.05     # foot moulding, ledge of the loggias, its lower edge, top of the balustrade
IMPOST, TIP, RING, THICK, CAPITAL = 13.28, 15.64, .36, .85, .78       # top of the capitals, tip of the arches, white ring, thickness, height of a capital
WCORN, WLIP, WROOF = 17.39, 18.54, 19.19
LOGGIA, CEILING = 2.95, 16.75                        # depth to the back wall, height of the ceiling
SHAFT = .85                                          # a pier of the loggia
LEFT = [3.40 - 4.02*i for i in range(7)]             # the seven arches on the left with their statues
END = (-28.40, -22.70, -30.20, -25.55)               # the pavilion at the left end: x0, x1, front, middle of its window
RX1, RY0, RY1 = 48.18, -15.43, 14.95                 # the two pavilions on Rashid Behbudov street reach out to RX1; the wall between them runs from RY0 to RY1
FRONT2, SIDE3 = (41.20, 45.30), (-26.25, -22.36, -18.38)
YBACK = 28.60                                        # the back pavilion mirrors the front one
SIDEWING = [-.24 + 3.30*(i - 3) for i in range(7)]   # seven blind arches between the pavilions
NICHE = 2.40                                         # their clear width

# --- the back, after OpenStreetMap; no photograph shows it ----------------------------------------------------------------------------------------
BX0, BY0, BY1 = -49.20, 14.70, 28.40                 # the back wing on Nizami street
OUT = (5.50, 37.60, 32.20)                           # its middle steps forward
COURT = (-28.40, -15.50)                             # the court between the wings: its left end is open, y of the back of the front wing
