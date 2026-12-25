"""The measures of Little Venice. Everything here is laid out on a grid of its own, (p, q), which stands 8.58 degrees askew to the map: p along the canals across, q along the long canal to the north.
Metres; z up from the paving of the islands, which is the level of the park. How they were found: README.md."""
import numpy as np
from math import radians, cos, sin
ASKEW = 8.58
def world(p, q): c, s = cos(radians(ASKEW)), sin(radians(ASKEW)); return p*c + q*s, -p*s + q*c
KERB, WIDE, WATER, FLOOR, FOOT = .24, .42, -.15, -1.0, -3.2
# the basin, against the clock
POOL = [(-19.9, -82.7), (29., -82.7), (29., 87.6), (-.3, 86.8), (-2.5, 85.3), (-4.1, 81.9), (-5.3, 80.), (-22.2, 77.2), (-40.8, 43.9), (-47.1, 32.6), (-32.3, 25.2), (-31.7, 27.), (-32.2, 30.9), (-19.9, 30.9)]
box = lambda p0, p1, q0, q1: [(p0, q0), (p1, q0), (p1, q1), (p0, q1)]
PAVED = dict(north=box(-14.5, 10.35, 36.1, 72.2), middle=box(-14.3, 10.5, -4.75, 30.75), south=box(-14.2, 10.75, -44.6, -10.15))          # islands with houses and terraces
LAWN = dict(end=box(-14.2, 10.8, -75.7, -50.25), west=[(-19.9, 37.9), (-20., 63.9), (-20.6, 65.3), (-22., 65.), (-26.7, 59.7), (-29.9, 51.8), (-31.7, 44.5), (-32.3, 39.6), (-32., 37.2), (-30.9, 36.1), (-24.6, 36.), (-20.7, 36.1)][::-1])
BEDS = [box(16.4, 23.3, -51.5, -18.05), box(16.3, 23.2, -12.9, -1.45), box(16.1, 23.15, 4.4, 22.), box(15.8, 22.95, 33., 41.), box(15.35, 22.6, 53.95, 72.), box(16.5, 23.4, -71.9, -55.85)]
# bridges: height of the deck, length and width of a flight of stairs (with its two sides), foot of the arch above zero
DECK, RUN, FLIGHT, SPRING = 3.2, 6.8, 2.6, .45
NORTH = [(-11.8, 43.1), (2.7, 43.3), (7., 68.9), (-11.8, 68.6)]                                                 # the restaurant with the seven rings
MIDDLE = [(-10.8, 3.2), (6.5, 3.2), (6.5, 11.5), (.6, 11.5), (.7, 26.5), (-10.8, 26.5)]                         # the restaurant with the white gate
FIRST, EAVE, TOP = 4.35, 8.9, 10.0                                                                              # middle of the band between the floors, underside and top of the roofs
# colours, light sent back, linear
STONE, SLAB, WHITE, STEEL, BLACK = np.array((.565, .485, .365)), np.array((.165, .161, .152)), np.array((.52, .515, .49)), np.array((.42, .43, .44)), np.array((.018, .018, .020))
GLASS, POOLBLUE, GRASS, SOIL = np.array((.50, .66, .60)), np.array((.105, .33, .285)), np.array((.060, .095, .022)), np.array((.070, .062, .034))
FASCIA = np.array((.36, .355, .33))                          # the grey edge of the roofs
WOOD, RED, GOLD = np.array((.20, .115, .06)), np.array((.42, .018, .020)), np.array((.62, .40, .03))
