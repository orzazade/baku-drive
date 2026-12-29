"""Is Acemi2.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Memar Əcəmi-2.
nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi2/check.py -- <dir>/Metro.glb,<dir>/Acemi2.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [('Acemi2' + a, u, 'Acemi2' + b, v) for a, u, b, v in (('Plain', 1, 'Plain', 0), ('Plain', 1, 'Middle', 0), ('Way', 0, 'Plain', 1), ('Wall', 1, 'Wall', 0), ('Edge', 1, 'Edge', 0))]
EYES = grid(np.arange(3., 142., 11.3), (-4.6, 4.6)) + grid((3., 20., 30., 66., 78., 88., 114., 124., 141.), (.2,)) + grid(np.arange(2., 143., 10.1), (-6.4, 6.4), 7.55) + grid((4., 14., 30., 41., 53., 91., 103., 115., 130., 140.), (.3,), 7.55) + [(x, y, 18.0) for x in (170., 174., -29.) for y in (-1.5, 1.5)]
main(HERE, 'Acemi2Plain', J, EYES, flat=('Acemi2Name', 'Acemi2Vent', 'Acemi2Trains', 'Acemi2Exit'), screens=('Acemi2Screen', 'Acemi2Trains', 'Acemi2Trains2', 'Acemi2Exit', 'Acemi2Exit2'))
