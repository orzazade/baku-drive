"""The measures of the Institute of Manuscripts. Metres; x to the right of the front, y to the back, z up from the threshold of the door. How they were found: README.md."""
import numpy as np
FOOT = -5.5
FRONT, WING = -26.6, -23.11                                  # the middle part, the wings
XL, XR, XA, XB, BACK, BACKL = -7.49, 8.03, -27.83, 27.80, 27.25, 16.0
END = -16.3                                                  # so far the striped stone runs round the corners
# the walls, against the clock; kind of the wall that begins at each point
LINE = [(XA, BACKL, 'end'), (XA, 10.2, 'step'), (XA + .15, 10.2, 'plainl'), (XA + .15, END, 'step'), (XA, END, 'bay'), (XA, WING, 'wingl'), (XL, WING, 'cheekl'), (XL, FRONT, 'mid'), (XR, FRONT, 'cheekr'), (XR, WING, 'wingr'),
        (XB, WING, 'bay'), (XB, END, 'step'), (XB - .15, END, 'plainr'), (XB - .15, 21., 'step'), (XB, 21., 'end'), (XB, BACK, 'court'),
        (15.99, BACK, 'court'), (15.97, 18.54, 'court'), (3.86, 18.61, 'court'), (3.85, 11.59, 'court'), (12.00, 11.54, 'court'), (11.98, 2.29, 'court'), (15.45, 2.27, 'court'), (15.43, -7.75, 'court'), (5.11, -7.70, 'court'), (5.12, -2.15, 'court'),
        (-5.40, -2.09, 'court'), (-5.40, -4.90, 'court'), (-10.44, -4.86, 'court'), (-10.45, -11.19, 'court'), (-16.46, -11.15, 'court'), (-16.42, 6.51, 'court'), (-13.27, 6.50, 'court'), (-13.25, BACKL, 'court')]
# heights: plinth ledge, windows of the ground floor, sill and top of the upper windows, ledge under the small niches, niches, underside of the carved band, its top, top of the cornice
MID = dict(led=1.76, low=(2.67, 4.56), sill=6.93, nl=10.60, n0=10.76, n1=11.02, cb0=12.32, cb1=12.80, top=13.0)
SIDE = dict(led=1.45, low=(2.22, 4.21), sill=6.72, apex=9.02, hood=8.60, nl=9.40, n0=9.55, n1=9.81, cb0=10.12, cb1=10.58, top=10.80)
STALK, TEETH = (11.28, 11.95), (13.28, 13.74)                # the row of small vaults, the teeth of the parapet
DOOR, PAIR, HALF = .27, 3.94, .775                           # x of the door; the pairs of windows stand PAIR apart, the two of a pair HALF from their middle
PITCH, FIRST = 3.05, 1.13                                    # windows of the wings, from the middle part outwards
ROW, DARK = .468, .20                                        # a light and an ochre course together, the ochre one alone
ZERO = 9.05                                                  # the foot of one ochre course
ATTIC = (16.1, -18.4, 25.9, 23.5, 14.0)                      # the later floor over the right wing: x, y to x, y, top
# colours, light sent back, linear; measured in the photographs (README.md)
LIGHT, OCHRE, PLAIN, PLINTH = np.array((.462, .422, .344)), np.array((.440, .356, .264)), np.array((.460, .405, .315)), np.array((.405, .368, .296))
WOOD, IRON, DOORWOOD, ZINC = np.array((.60, .61, .60)), np.array((.028, .030, .036)), np.array((.028, .016, .012)), np.array((.20, .205, .21))
