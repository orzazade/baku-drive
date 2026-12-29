"""Is Insaat.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of İnşaatçılar.
nice blender -b --factory-startup --python-exit-code 1 -P metro-insaat/check.py -- <dir>/Metro.glb,<dir>/Insaat.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Insaat' + a, 1, 'Insaat' + b, e) for a, b, e in q]
main(HERE, 'InsaatBay', J(('Bay', 'Bay', 0), ('Wall', 'Wall', 0), ('Edge', 'Edge', 0)) + [('InsaatEnd', 0, 'InsaatBay', 1), ('InsaatEnd2', 0, 'InsaatBay', 0)], grid(np.arange(2., 102., 9.1), (-3.3, .1, 3.3)), flat=('InsaatName', 'InsaatTrains', 'InsaatExit', 'InsaatBall'), screens=('InsaatScreen', 'InsaatTrains', 'InsaatTrains2', 'InsaatExit', 'InsaatExit2'))
