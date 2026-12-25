"""Sizes shared by the house and by the tile picture, metres. Measured in photographs (README.md)."""
SPAN, HIGH = 4.74, 4.60                       # the tile field over a tall window: width, height from its top down
ARCH = dict(w=4.50, spring=14.10, high=2.70)  # outside of the stone arch that cuts into the field
FIELD_TOP = 18.86
STRIP = (6.12, .71)                           # long tile strip under the roof cornice
DISC = .70                                    # radius of the tile in a star medallion
# where things lie in the tile picture, in parts of its side: x0, y0 (up), x1, y1
ATLAS = dict(field=(0., .20, .50, 1.), strip=(.0, .10, 1., .20), red=(.0, .0, 1., .10), disc=(.52, .52, .98, .98), top=(.52, .24, .74, .46), low=(.76, .24, .98, .46), end=(.52, .47, .74, .515))
