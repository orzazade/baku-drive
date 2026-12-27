"""The viewing terrace of Highland Park (Dağüstü park) as numbers. Metres. Zero is the paving of the terrace at the head of the big stairs, middle of the top step.
-y runs down the stairs towards the city (compass 345.3), +y back over the terrace, +x to the west-south-west, z up.
Edge of the terrace, middle line of the stairs, side stairs and cafe: OpenStreetMap ways 626399388, 220886585, 626032963, 626033354, 626033791, 626033792, 1082409253. The rest from photographs (README.md)."""
from math import sin, cos, radians
PLACE, LOOKS, HEIGHT = (-1050., -1377.), 345.3, 66.                 # zero of the model in the map of the game (metres east and north of 49.8425, 40.37), compass way of the front, height over the sea
TURN = 180 - LOOKS                                                  # degrees against the clock from east to +x: -165.3
_c, _s = cos(radians(TURN)), sin(radians(TURN))
def world(x, y): return PLACE[0] + x*_c - y*_s, PLACE[1] + x*_s + y*_c
def local(e, n): e, n = e - PLACE[0], n - PLACE[1]; return e*_c + n*_s, -e*_s + n*_c
def deg(x, y): e, n = world(x, y); return [round(40.37 + n/111041.76, 7), round(49.8425 + e/84931.25, 7)]

RISE, GO = .15, .37
HALF, WALL = 4., .5                                                 # half the clear width of the big stairs, thickness of their side walls
EAST = [(-9.6, 113.), (-17.6, 110.), (-16.7, 66.4), (-16.4, 47.7), (-21.8, 42.9), (-16.1, 37.3), (-15.6, 31.), (-22.9, 30.8), (-22.3, 21.4), (-31.2, 11.3), (-23.3, 2.)]
WHITE_TO = 29.                                                      # marble in front of this line, grey slabs behind it
TERRACE = [(-4.5, 0), (4.5, 0), (11, 0), (14.2, 4.1), (14.2, 27.5), (10.8, 27.5), (10.8, 113.)] + EAST + [(-11, 4), (-11, 0)]
# railings, the outside always on the right hand: corners (x, y, z)
F = lambda P, z=0.: [(x, y, z) for x, y in P]
RAILS = [F([(4.5, 0), (11, 0), (14.2, 4.1)]), F([(10.9, 8.), (14.2, 8.), (14.2, 20.), (10.9, 20.)], .45), F([(14.2, 23.9), (14.2, 27.5), (10.8, 27.5), (10.8, 64.4)]), F([(-1.5, 113.)] + EAST + [(-11, 4), (-11, 0), (-4.5, 0)])]
MID, LOW = -13*RISE, -27*RISE                                       # half way down the curved side stairs, and the court at their foot
ARMS = [[(14.2, 4.1, 0), (18., 4.1, MID), (21.5, 4.1, MID), (21.5, 7.6, MID), (21.5, 12.6, LOW)], [(21.5, 15.4, LOW), (21.5, 20.4, MID), (21.5, 23.9, MID), (18., 23.9, MID), (14.2, 23.9, 0)]]
# lamps on their piers: x, y, floor
def big():
    """The big stairs: [(kind, y0, y1, z0, z1, steps)] from the top; a floor has z0 = z1."""
    out, y, z = [], 0., 0.
    def down(n): nonlocal y, z; out.append(('stairs', y, y - n*GO, z, z - n*RISE, n)); y -= n*GO; z -= n*RISE
    def level(d, wide=False): nonlocal y; out.append(('wide' if wide else 'floor', y, y - d, z, z, 0)); y -= d
    down(14); level(1.7); down(14); level(1.7); down(14); level(9.7, True)          # seen in photographs
    down(14); level(1.7); down(14); level(10.3, True)                              # seen from above, partly
    for i in range(6): down(10); level(6.4) if i < 5 else level(3.)                 # only on the map: length and height fit, the steps are guessed
    return out
BIG = big(); WIDE = [b for b in BIG if b[0] == 'wide']; SIDE = 14.5                 # the two wide landings reach this far to both sides
LAMPS = [(10.45, .55, 0), (-10.45, .55, 0), (13.65, 26.95, 0), (10.25, 61.5, 0), (-15.85, 47.4, 0), (-16.4, 79., 0), (-16.95, 108.8, 0)] + [(s*5.15, b[2] + .75, b[3]) for b in WIDE for s in (-1, 1)]
CAFE = dict(x=(10.9, 25.6), y=(65.2, 112.), wing=(32.7, 78.2), floor=.45, under=4.0, top=5.05, deck=4.85)
