"""Outlines that both the model and the map need."""
from shape import CAFE as C
PATH_W = [(8.9, -9.3), (13.6, -9.3), (17., -2.6), (28., 1.), (28., 26.), (21.6, 26.), (21.6, 3.9), (14.3, 3.9), (11.2, -.2), (8.9, -.2)]      # paths and court at the foot of the terrace wall
PATH_E = [(-8.9, -9.3), (-13.6, -9.3), (-19., -2.), (-19.5, 2.6), (-11.2, 3.7), (-11.2, -.2), (-8.9, -.2)]
(_x0, _x1), (_y0, _y1), (_xw, _yw) = C['x'], C['y'], C['wing']
CAFE = [(_x0, _y0), (_xw, _y0 - .3), (_xw, _yw), (_x1, _yw), (_x1, 104.), (36.7, 108.2), (32.2, 118.6), (_x0, _y1)]
