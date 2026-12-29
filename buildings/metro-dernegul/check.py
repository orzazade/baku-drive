"""Is Dernegul.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Dərnəgül.
nice blender -b --factory-startup --python-exit-code 1 -P metro-dernegul/check.py -- <dir>/Metro.glb,<dir>/Dernegul.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('Dernegul' + a, 1, 'Dernegul' + a, 0) for a in ('Bay', 'Wall', 'Edge')]
main(HERE, 'DernegulBay', J, grid(np.arange(2., 102., 9.1), (-4.4, 1.6, 4.4)), flat=('DernegulName', 'DernegulTrains', 'DernegulExit'), screens=('DernegulBench', 'DernegulTrains', 'DernegulTrains2', 'DernegulExit', 'DernegulExit2'))
