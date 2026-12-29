"""Is Avto.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Avtovağzal.
nice blender -b --factory-startup --python-exit-code 1 -P metro-avtovagzal/check.py -- <dir>/Metro.glb,<dir>/Avto.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('AvtoBay', 1, 'AvtoBay2', 0), ('AvtoBay2', 1, 'AvtoBay', 0), ('AvtoWall', 1, 'AvtoWall', 0), ('AvtoEdge', 1, 'AvtoEdge', 0)]
main(HERE, 'AvtoBay', J, grid(np.arange(2., 143., 10.1), (-7.4, -4.4, .6, 4.4, 7.4)), flat=('AvtoName', 'AvtoTrains', 'AvtoExit', 'AvtoOut', 'AvtoEnd'), screens=('AvtoStand', 'AvtoTrains', 'AvtoTrains2', 'AvtoExit', 'AvtoExit2', 'AvtoOut', 'AvtoOut2'))
