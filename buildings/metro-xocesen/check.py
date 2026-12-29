"""Is Xocesen.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Xocəsən.
nice blender -b --factory-startup --python-exit-code 1 -P metro-xocesen/check.py -- <dir>/Metro.glb,<dir>/Xocesen.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('XocesenBay', 1, 'XocesenBay', 0), ('XocesenGate', 1, 'XocesenBay', 0), ('XocesenGate', 0, 'XocesenBay', 1), ('XocesenEdge', 1, 'XocesenEdge', 0), ('XocesenPassage', 1, 'XocesenPassage2', 0), ('XocesenPassage2', 1, 'XocesenPassage', 0)]
OPEN = [((-19., -7.3, -2.), (163., -6.9, 4.02)), ((-3., -7.3, -2.), (-.2, -2.7, 6.)), ((144.2, -7.3, -2.), (147., -2.7, 6.)), ((0., 3.2, 2.4), (144., 3.6, 3.6)), ((62., 94.9, .3), (82., 100., 3.4))]          # over the track and through the windows one looks out into the open
main(HERE, 'XocesenBay', J, grid(np.arange(2., 143., 10.1), (-2.2, .6, 2.4)) + grid((68., 72., 76.), (5., 8.)) + grid((70., 74.), np.arange(26., 60., 6.), -2.85) + grid((66., 72., 78.), (78., 82., 90., 93.)), flat=('XocesenName', 'XocesenTrains', 'XocesenExit'), screens=('XocesenLed', 'XocesenName', 'XocesenTrains', 'XocesenTrains2', 'XocesenExit', 'XocesenExit2'), top=((2., 0.), (5., 5.5), (6., -6.), (12.8, .2), (16., -7.), (16.5, 5.), (18.5, .4)), extra=OPEN)
