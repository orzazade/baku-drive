"""Is Ehmed.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Əhmədli.
nice blender -b --factory-startup --python-exit-code 1 -P metro-ehmedli/check.py -- <dir>/Metro.glb,<dir>/Ehmed.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Ehmed' + a, 1, 'Ehmed' + b, e) for a, b, e in q]
main(HERE, 'EhmedBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('EhmedEnd', 0, 'EhmedBay', 1)], grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('EhmedName', 'EhmedTrains', 'EhmedExit'), screens=('EhmedScreen', 'EhmedTrains', 'EhmedTrains2', 'EhmedExit', 'EhmedExit2'))
