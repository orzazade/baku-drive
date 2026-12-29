"""Is Azadliq.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Azadlıq prospekti.
nice blender -b --factory-startup --python-exit-code 1 -P metro-azadliq/check.py -- <dir>/Metro.glb,<dir>/Azadliq.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('Azadliq' + a, 1, 'Azadliq' + a, 0) for a in ('Bay', 'Wall', 'Edge')]
main(HERE, 'AzadliqBay', J, grid(np.arange(2., 102., 9.1), (-4.4, .6, 4.4)), flat=('AzadliqName', 'AzadliqTrains', 'AzadliqExit', 'AzadliqStar', 'AzadliqLamp'), screens=('AzadliqPost', 'AzadliqTrains', 'AzadliqTrains2', 'AzadliqExit', 'AzadliqExit2'))
