"""Is Aslan.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Həzi Aslanov.
nice blender -b --factory-startup --python-exit-code 1 -P metro-aslanov/check.py -- <dir>/Metro.glb,<dir>/Aslan.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('Aslan' + a, u, 'Aslan' + b, v) for a, u, b, v in (('Wall', 1, 'Wall', 0), ('Edge', 1, 'Edge', 0))]
main(HERE, 'AslanBay', J, grid(np.arange(2., 114., 9.1), (-3.3, .1, 3.3)), flat=('AslanName', 'AslanTrains', 'AslanExit'), screens=('AslanScreen', 'AslanTrains', 'AslanTrains2', 'AslanExit', 'AslanExit2'))
