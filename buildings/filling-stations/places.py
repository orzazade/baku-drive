"""Where the ten filling stations stand and how each one is laid out. Metres in the axes of the model: x to the right of the front, y to the back, z up from the forecourt.
at: metres east and north of the zero of the game's map and height; turn: with the clock, 0 has x to the east (as in first-outlines.json).
roofs: (x0, x1, y0, y1, underside, height of the edge); isles: (middle x, middle y); shop, wash: (x0, x1, y0, y1, height); board: (x, y) of the price board; yard: the outline of the open ground.
night: glass, lamps and price board get the names the game lights at night (Glass, Lamp).
lanes: roads of the map that run through the station, (from, to), kept free from the ground to the roof."""


def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


P = {
    'FillingStation1': dict(way=455981953, ll=(40.399434, 49.848368), at=(498.4, 3268.4, 34.0), turn=-96.3, brand='green', posts='grey',
        roofs=[(-9.6, 7.9, -12.3, 1.2, 5.0, 1.0)], isles=[(-5.2, -2.3), (3.4, -2.3), (-5.2, -11.2), (3.4, -11.2)], shop=(-11.6, 10.4, 1.5, 9.5, 4.2), board=(9.7, -.6), lanes=[((-17.5, -6.7), (7.8, -6.3))],
        yard=[(-12.1, -1.5), (-9.6, -1.5), (-9.6, -12.4), (7.9, -12.4), (7.9, -1.5), (10.9, -1.5), (10.9, 17.8), (-12.1, 17.8)]),
    'FillingStation2': dict(way=439567238, ll=(40.411264, 49.834332), at=(-693.7, 4582.0, 43.3), turn=-10., brand='deep', posts='chrome',
        roofs=[(-10.5, 9.1, -16.6, 5.4, 5.3, 1.25), (-33.6, -20.8, -8.8, -.4, 4.9, .8)], isles=[(-5.6, -7.9), (4.2, -7.9), (-5.6, -.9), (4.2, -.9), (-27.2, -4.6)], shop=(-13.6, 12.8, 9.0, 19.5, 4.6), wash=(14.2, 22.8, -1.2, 11.6, 4.0),
        board=(-13.0, -8.0), lanes=[((-10.6, -14.1), (9.1, -13.0))],
        yard=[(-10.6, -19.), (9.1, -19.), (9.1, -6.6), (13.6, -6.6), (13.5, -1.6), (23.2, -1.6), (23.2, 12.2), (20.4, 12.2), (20.4, 14.5), (13.2, 14.5), (13.2, 22.7), (-14., 22.7), (-14., 9.6), (-28.4, 9.6), (-28.4, .5), (-34.7, .5), (-34.7, -9.4), (-10.6, -9.4)]),
    'FillingStation3': dict(way=307497243, ll=(40.416571, 49.835578), at=(-587.9, 5171.3, 43.5), turn=8.6, brand='red', posts='white',
        roofs=[(-19.4, 9.8, -8.8, .8, 5.0, 1.2), (12.8, 22.7, -13.0, -4.6, 4.7, .9)], isles=[(-14.2, -4.0), (-5.0, -4.0), (4.4, -4.0), (17.7, -8.8)], shop=(-2.3, 13.6, 7.2, 14.1, 4.3), wash=(14.6, 22.5, 5.6, 14.1, 4.0), board=(11.3, -12.2), lanes=[],
        yard=[(-19.5, -9.), (10.6, -9.), (10.6, -13.2), (22.8, -13.2), (22.8, 14.3), (-2.5, 14.3), (-2.5, 7.), (-11.3, 7.), (-11.3, .7), (-19.5, .7)]),
    'FillingStation4': dict(way=307500239, ll=(40.415932, 49.836632), at=(-498.4, 5100.3, 43.8), turn=98.8, brand='red', posts='white',
        roofs=[(-11.4, 6.3, -7.6, 9.0, 5.0, 1.2)], isles=[(-7.3, -2.6), (2.0, -2.6)], shop=(-10.6, 5.5, 9.3, 13.5, 4.3), board=(7.4, -6.8), lanes=[((8.1, 6.2), (-11.4, 4.6))], yard=box(-11.5, 8.1, -7.7, 13.6)),
    'FillingStation5': dict(way=219869539, ll=(40.395351, 49.816317), at=(-2223.7, 2815.0, 76.1), turn=-56., brand='navy', posts='white',
        roofs=[(-11., 17., -12.8, -.4, 5.0, 1.1)], isles=[(-6.2, -9.6), (3., -9.6), (12.2, -9.6), (-6.2, -3.6), (3., -3.6), (12.2, -3.6)], shop=(-6., 12.6, 3.9, 9.5, 4.2), wash=(16.6, 25., 2.4, 9.5, 4.0), board=(-16.6, -13.8), lanes=[], yard=box(-17.9, 25.2, -15.1, 9.7)),
    'FillingStation6': dict(way=439375305, ll=(40.417618, 49.845520), at=(256.5, 5287.6, 40.5), turn=-14.4, brand='orange', posts='grey',
        roofs=[(-11.9, 15.2, -13.5, -1.2, 5.0, 1.0)], isles=[(-7.3, -10.3), (1.6, -10.3), (10.5, -10.3), (-7.3, -4.4), (1.6, -4.4), (10.5, -4.4)], shop=(-13.8, -1.6, 3.0, 8.7, 4.1), board=(-13.2, -12.6), lanes=[],
        yard=[(-13.9, -13.6), (15.4, -13.6), (15.4, 4.8), (-1.3, 4.8), (-1.3, 8.9), (-13.9, 8.9)]),
    'FillingStation7': dict(way=423715664, ll=(40.377621, 49.871768), at=(2485.7, 846.2, -23.4), turn=-8.8, brand='blue', posts='grey',
        roofs=[(-11.9, 13.9, -8.0, 1.7, 5.1, 1.3)], isles=[(-7.4, -1.0), (1., -1.0), (9.4, -1.0)], shop=(-9.2, 9.7, 2.2, 12.4, 5.0), board=(-13.3, -1.1), lanes=[((-14.2, -4.9), (13.9, -4.8))], yard=[(-14., -8.), (13.9, -8.), (13.9, -1.2), (9.7, -1.2), (9.7, 12.4), (-9.2, 12.4), (-9.2, -1.2), (-14., -1.2)]),
    'FillingStation8': dict(way=201865712, ll=(40.378948, 49.882714), at=(3415.4, 993.6, -21.9), turn=172.3, brand='green', posts='grey',
        roofs=[(-7.6, 7.8, -4.0, 10.2, 4.5, 1.1)], isles=[(-3.8, -.7), (4.0, -.7)], shop=(-8.4, 7., 10.6, 17., 3.9), board=(-8.7, -3.2), lanes=[((7.9, 4.5), (-9.3, 6.0))], yard=box(-9.3, 7.9, -4., 18.7)),
    'FillingStation9': dict(way=-117440, ll=(40.417667, 49.863298), at=(1766.4, 5293.0, 24.7), turn=159.2, brand='green', posts='grey',
        roofs=[(-7.15, 7.15, -2.5, 2.5, 4.8, 1.0)], isles=[(-3.6, 0.), (3.6, 0.)], shop=None, board=None, lanes=[], yard=box(-7.2, 7.2, -2.5, 2.5)),
    'FillingStation10': dict(way=1185592990, ll=(40.413859, 49.951791), at=(9282.1, 4870.1, 58.1), turn=30.2, brand='green', posts='grey', night=True,
        roofs=[(-10.3, 7.7, -10.15, .1, 5.0, 1.0)], isles=[(-5.9, -7.7), (3.3, -7.7), (-5.9, -2.9), (3.3, -2.9)], shop=(-13.6, 12.2, .5, 6.7, 4.2), board=(10.3, -4.6), lanes=[],
        yard=box(-13.7, 12.3, -10.3, 6.8))}
