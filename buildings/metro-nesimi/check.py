"""Is Nesimi.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Nəsimi.
nice blender -b --factory-startup --python-exit-code 1 -P metro-nesimi/check.py -- <dir>/Metro.glb,<dir>/Nesimi.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Nesimi' + a, 1, 'Nesimi' + b, e) for a, b, e in q]
main(HERE, 'NesimiBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('NesimiEnd', 0, 'NesimiBay', 1), ('NesimiEnd2', 0, 'NesimiBay', 0)], grid(np.arange(2., 102., 9.1), (-6.2, -2.4, .1, 2.4, 6.2)), flat=('NesimiName', 'NesimiTrains', 'NesimiExit'), screens=('NesimiScreen', 'NesimiTrains', 'NesimiTrains2', 'NesimiExit', 'NesimiExit2'))
