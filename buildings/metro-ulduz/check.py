"""Is Ulduz.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Ulduz.
nice blender -b --factory-startup --python-exit-code 1 -P metro-ulduz/check.py -- <dir>/Metro.glb,<dir>/Ulduz.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Ulduz' + a, 1, 'Ulduz' + b, e) for a, b, e in q]
main(HERE, 'UlduzBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('UlduzEnd', 0, 'UlduzBay', 1)], grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('UlduzName', 'UlduzTrains', 'UlduzExit'), screens=('UlduzScreen', 'UlduzTrains', 'UlduzTrains2', 'UlduzExit', 'UlduzExit2'))
