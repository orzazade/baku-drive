"""Is Noyabr.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of 8 Noyabr.
nice blender -b --factory-startup --python-exit-code 1 -P metro-noyabr/check.py -- <dir>/Metro.glb,<dir>/Noyabr.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('Noyabr' + a, u, 'Noyabr' + b, v) for a, u, b, v in (('Bay', 1, 'Bay', 0), ('Bay', 1, 'Bay2', 0), ('Bay2', 1, 'Bay', 0), ('Way', 0, 'Bay', 1), ('Wall', 1, 'Wall', 0), ('Edge', 1, 'Edge', 0))]
EYES = grid(np.arange(3., 142., 11.3), (-4.6, 4.6)) + grid((3., 40., 55., 72., 88., 104., 141.), (.2,)) + grid(np.arange(2., 143., 10.1), (-7.4, 7.4)) + grid((115., 124., 133., 142., 149., 29., 20., 11., 2., -5.), (-6., 6.), 7.4) + [(x, y, 13.15) for x in (174., 184., -30., -40.) for y in (-3., 3.)]
main(HERE, 'NoyabrBay', J, EYES, flat=('NoyabrName', 'NoyabrTrains', 'NoyabrExit'), screens=('NoyabrScreen', 'NoyabrTrains', 'NoyabrTrains2', 'NoyabrExit', 'NoyabrExit2'))
