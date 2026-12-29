"""Is Yanvar.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of 20 Yanvar.
nice blender -b --factory-startup --python-exit-code 1 -P metro-yanvar/check.py -- <dir>/Metro.glb,<dir>/Yanvar.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Yanvar' + a, 1, 'Yanvar' + b, e) for a, b, e in q]
main(HERE, 'YanvarBay', J(('Bay', 'Bay', 0), ('End', 'Bay', 1), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)), grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('YanvarName', 'YanvarTrains', 'YanvarExit', 'YanvarPlates', 'YanvarField'), screens=('YanvarScreen', 'YanvarTrains', 'YanvarTrains2', 'YanvarExit', 'YanvarExit2'))
