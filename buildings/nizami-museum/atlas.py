"""Where each tile pattern lies on tile_*.jpg (2048 dots a side, from the top) and how large it is in the wall."""
SIZE = 2048
# name: (left, top, wide, high in dots), (wide, high in metres), what `flip` means there
PLACES = {
    'spandrel': ((0, 0, 1024, 1180), (1.66, 1.913)),      # left half of the wall over one arch; the right half is turned over
    'frieze': ((0, 1190, 1024, 296), (1.66, .48)),        # left half of the band above it
    'stars': ((1034, 0, 400, 692), (.40, .692)),          # back wall of the loggia, repeats both ways
    'soffit': ((1444, 0, 580, 580), (.90, .90)),          # underside of the arches, repeats along the arch (upwards here)
    'tympanum': ((1034, 702, 560, 560), (1.0, 1.0)),      # left half, over the door in the portal
    'sky': ((1604, 590, 420, 420), (1.55, 1.55)),         # left half of the wall over the arch of the portal
    'border': ((1604, 1020, 420, 94), (.90, .20)),        # repeats sideways
    'palms': ((0, 1496, 384, 269), (.60, .42)),           # band under the upper windows, repeats sideways
    'impost': ((394, 1496, 256, 256), (.50, .50)),
    'upper': ((660, 1496, 360, 266), (.62, .458)),        # left half of one small arch of the upper loggia
    'lace': ((1034, 1272, 220, 440), (.22, .44)),         # frame of the windows to the west, repeats upwards
    'rosette': ((1264, 1272, 300, 440), (.50, .733)),
    'crest': ((1574, 1272, 440, 300), (.60, .41)),        # top piece of those frames
    **{f'name{i}': ((8 + (i % 3)*532, 1776 + (i//3)*136, 524, 128), (1.72, .42)) for i in range(6)}}
NAMES = ['FÜZULİ', 'VAQİF', 'MİRZƏ FƏTƏLİ', 'NATƏVAN', 'MİRZƏ CƏLİL', 'CƏFƏR CABBARLI']


def uv(name, a, b, flip=False):
    """Place on the picture for a (0..1 to the right) and b (0..1 upwards) inside a pattern; stays one dot away from its edge."""
    import numpy as np
    (x, y, w, h), _ = PLACES[name]; a, b = np.clip(a, 0, 1), np.clip(b, 0, 1); a = 1 - a if flip else a; e = 1.5
    return np.stack([(x + e + a*(w - 2*e))/SIZE, 1 - (y + h - e - b*(h - 2*e))/SIZE], -1)


def rosette():
    """The outline of the small tile medals over the windows, inside its place on the picture (metres)."""
    from math import sin, cos, tau, copysign
    return [(.25 + (.215 + .030*cos(8*w))*cos(w), .3665 + (.215 + .030*cos(8*w))*sin(w) + .14*copysign(abs(sin(w))**9, sin(w))) for w in (tau*i/72 for i in range(72))]
