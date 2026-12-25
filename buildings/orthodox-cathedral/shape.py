"""Sizes of the cathedral, in metres. How they were found is in README.md under "Shape". x to the right of the front, y from the front wall of the main hall backwards,
z up from the paving. The model itself has its zero in the middle of the main hall: y here less FRONT."""
FRONT = 15.7                                        # from the front wall to the zero of the model
HALF, LONG, STEP = 8.7, 31.4, .10                   # half the width of the hall, its length, how far the piers stand out
PLINTH, SILL, STRING, FRIEZE, CORNICE = 1.55, 3.56, 4.54, 8.44, 10.50
# front: piers and windows by x
PIERS = (-8.8, -7.75), (-3.25, 3.25), (7.75, 8.8)
WINDOWS = -5.43, 5.43
# both flanks alike, by y: piers, windows, the narrow gables over a blind niche, the porch with the large gable
FLANK = (0., 1.0), (4.8, 6.2), (14.75, 15.45), (21.75, 22.45), (30.15, 31.5)
LIGHTS, NICHES, PORCH = (2.9, 7.95, 13.05, 24.0, 28.6), (10.55, 26.3), 18.6
CHIMNEYS = .75, 5.5, 30.8                           # one over each of these spots on both flanks
ATTIC = 6.4                                         # as far back as the raised roof over the first bays goes
EAVE, RIDGE = 10.55, 14.0
# bell tower
TOWER_Y, TOWER, TOWER_TOP, BELFRY = 3.1, 3.2, 14.5, 3.19
# dome
DOME_Y, BLOCK, TIER, DRUM = 34.3, 3.95, 3.62, 3.55  # half widths: lower square, upper square; drum: from the axis to a face
DOME = (3.72, 19.45), (4.15, 20.1), (4.50, 20.85), (4.66, 21.6), (4.50, 22.35), (3.95, 23.0), (3.15, 23.5), (2.2, 23.9), (1.35, 24.18), (.86, 24.38)       # over the corners
SACRISTY = 7.75, 31.4, 36.6, 6.75                   # outer side, from, to, eaves
APSE = (3.6, 38.2), (3.6, 39.3), (1.5, 41.2), (-1.5, 41.2), (-3.6, 39.3), (-3.6, 38.2)
# stairs before the front: the landing, and how much wider each of the steps below it is
LAND, RISE, TREAD, STEPS = [(2.86, 0.), (2.86, -3.7), (1.70, -4.85), (-1.70, -4.85), (-2.86, -3.7), (-2.86, 0.)], .169, .35, 8


def roof(x): return RIDGE - (RIDGE - EAVE)*abs(x)/9.25


def outline(o=0., rear=True):
    """The line round the hall with every pier, against the clock from the front left corner, o further out."""
    h, s = HALF + o, STEP; p = []
    for a, b in PIERS:
        a_, b_ = (a - o if a > -8 else -h - s), (b + o if b < 8 else h + s)
        p += [(b_, -o), (b_, -o - s)][:0] + ([(a_, -o)] if a > -8 else []) + [(a_, -o - s), (b_, -o - s)] + ([(b_, -o)] if b < 8 else [])
    right = []
    for a, b in FLANK:
        a_, b_ = a - o, (b + o if b < 31 else LONG + s + o); right += ([(h, a_), (h + s, a_)] if a > 0 else []) + [(h + s, b_)] + ([(h, b_)] if b < 31 else [])
    p += right
    if rear: p += [(h - 1.25 - 2*o, LONG + s + o)]
    left = [(-x, y) for x, y in reversed(right)]
    return p, left


def ring(o=0.):
    a, b = outline(o, False); return a + b
