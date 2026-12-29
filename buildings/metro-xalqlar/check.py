"""Is Xalq.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Xalqlar Dostluğu.
nice blender -b --factory-startup --python-exit-code 1 -P metro-xalqlar/check.py -- <dir>/Metro.glb,<dir>/Xalq.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Xalq' + a, 1, 'Xalq' + b, e) for a, b, e in q]
main(HERE, 'XalqBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('XalqEnd', 0, 'XalqBay', 1)], grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('XalqName', 'XalqLeaves', 'XalqTree', 'XalqRing', 'XalqTrains', 'XalqExit'), screens=('XalqScreen', 'XalqTrains', 'XalqTrains2', 'XalqExit', 'XalqExit2'))
