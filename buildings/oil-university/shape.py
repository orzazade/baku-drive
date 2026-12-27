"""Measures of the State Oil and Industry University on Azadliq avenue, in metres. How they were found: README.md.
x to the right along the avenue (north-west to south-east), y to the back, z up. Zero is the pavement before the door on the station side; along the avenue the ground falls to -1.7 at the south corner."""
import numpy as np
NAME = 'ADNSU'
AT, TURN = (528.0, 961.2, None), -68.88

# --- the outline of the map ----------------------------------------------------------------------------------------------------------------------------------
A, K1, K2, K3, K4, K5 = (-59.92, -67.72), (-58.41, -1.10), (-44.42, 24.20), (-28.68, 35.20), (-9.80, 36.92), (-3.52, 37.10)      # station side, bending round to the square before the railway station
J1, J2, J3, J4 = (-3.90, 43.80), (11.00, 44.60), (11.10, 50.40), (45.60, 51.10)
E1, E2, E3, E4, E5 = (45.90, 60.20), (48.40, 67.20), (53.50, 67.70), (57.00, 65.50), (59.00, 58.80)      # the rounded corner to the side street
LEFT, RIGHT, FRONT, BEND = -50.30, 59.65, -67.70, -34.70            # the old stone house: ends, front, where its side on the street stops
_d = np.subtract(K1, A)/np.linalg.norm(np.subtract(K1, A))
def st(s): return tuple(np.array(A) + _d*s)                          # a spot on the station side, s metres from the avenue
C1, C2, C3, C4 = st(2.05), (-57.30, -68.02), (-53.82, -68.02), (LEFT, -65.45)      # the tower at the corner: slanted, straight, slanted
D1, D2 = (-48.90, -56.20), (-44.30, -56.20)                        # its back, over the roof of the old house

# --- station side, 1930s, new coat of 2021 ----------------------------------------------------------------------------------------------------------------------
TOP, SOFFIT, BELT = 23.50, 21.66, (13.97, 14.46)
R5, R4, R3, R2, R1 = (19.80, 21.62), (15.43, 17.27), (10.37, 12.73), (5.49, 8.02), (.94, 3.35)
HOOD = (9.25, 10.15); LINTEL = 13.30; PLINTH = .72; SILLS = PLINTH
W5, W3, PIL, OUT = 2.02, 1.94, .52, .30                             # widths of the windows above and below the belt, of a pilaster, how far it stands out
WIDE, DOOR, PITCH = 5.55, 11.00, 4.26                                # middles: the wide bay, the door, the distance from there on; 13 bays
HOODED = (0, 1, 4, 5, 6, 7, 8, 11, 12)                                # bays with a sloping hood under the third row
LETTERS = 'AZƏRBAYCAN DÖVLƏT NEFT VƏ SƏNAYE UNİVERSİTETİ'

# --- the old stone house, rows of windows from the ground ----------------------------------------------------------------------------------------------------------
O1, O2, O3, O4 = (.59, 2.86), (5.09, 7.70), (10.19, 12.58), (15.53, 17.74)
BASE, BELT12, FRIEZE, DENTIL, BELT34, CROWN = -.34, (3.42, 3.84), (8.12, 9.00), (9.00, 9.66), (13.78, 14.16), (18.55, 20.03)
WS, WT, WN = 1.27, 1.45, .67                                          # width of a single window, of the middle and the side ones of a triple window
TRIPLE = (-46.45, -11.65, 2.60, 56.10); GABLE = ((-29.35, 1.95, 3.20, 2.35), (29.00, 2.95, 3.84, 2.10))      # middles; gables: middle, width of the window, half width and rise of the round gable
SINGLE = (-40.35, -37.30, -34.25, -24.40, -21.30, -18.20, -6.10, -3.00, 8.25, 11.40, 14.60, 17.78, 20.96, 24.10, 33.95, 37.40, 40.80, 44.10, 47.40, 50.60)
PIERS = ((LEFT, -48.80), (-44.10, -42.60), (-32.45, -30.85), (-27.85, -26.25), (-15.90, -14.10), (-9.30, -7.60), (-1.55, .15), (5.00, 6.75), (25.16, 26.92), (31.08, 32.84), (51.95, 53.70), (58.50, RIGHT))
STREET = (1.68, 4.68, 7.74, 10.80, 14.35, 18.00, 21.34, 24.55, 27.95); STREETDOOR = 4       # windows on the side street, from the corner
RIDGE, DEPTH = 20.95, 11.30                                            # the roof over the avenue

# --- side street, 1960s: flat roof, bands of windows between white piers ------------------------------------------------------------------------------------------
FTOP, FROWS, FW, FP = 16.45, ((11.98, 14.38), (7.38, 9.78), (2.78, 5.18), (-.85, .75)), 2.20, 3.72


def ground(x, y):
    """Height of the pavement: 0 on the station side, down to -1.7 at the south corner, slowly up again along the side street."""
    if y < FRONT + 1: return -1.7*np.clip((x - LEFT)/(RIGHT - LEFT), 0, 1)
    return -1.7*(1 - .6*np.clip((y - FRONT)/126, 0, 1)) if x > 40 else 0.


# light sent back, linear; set against the photographs (README.md)
CREAM, GREY, PLINTHSTONE, CANOPY = np.array([.475, .438, .372]), np.array([.205, .213, .230]), np.array([.150, .152, .160]), np.array([.16, .165, .18])
YELLOW, STONE, BROWN = np.array([.635, .490, .325]), np.array([.545, .440, .315]), np.array([.026, .021, .019])      # tint of the brick picture, cut stone, window frames
BEIGE, WHITE, YARD, TIN, TAR = np.array([.490, .425, .325]), np.array([.56, .56, .55]), np.array([.575, .470, .285]), np.array([.330, .338, .335]), np.array([.060, .060, .062])
