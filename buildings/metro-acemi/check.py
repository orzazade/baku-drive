"""Is Acemi.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Memar Əcəmi.
nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi/check.py -- <dir>/Metro.glb,<dir>/Acemi.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Acemi' + a, 1, 'Acemi' + b, e) for a, b, e in q]
main(HERE, 'AcemiBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('AcemiEnd', 0, 'AcemiBay', 0), ('AcemiEnd', 0, 'AcemiBay', 1)], grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('AcemiName', 'AcemiTrains', 'AcemiExit', 'AcemiStar', 'AcemiLamp'), screens=('AcemiScreen', 'AcemiTrains', 'AcemiTrains2', 'AcemiExit', 'AcemiExit2'))
