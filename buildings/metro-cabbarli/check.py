"""Is Cabbarli.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Cəfər Cabbarlı.
nice blender -b --factory-startup --python-exit-code 1 -P metro-cabbarli/check.py -- <dir>/Metro.glb,<dir>/Cabbarli.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = lambda *q: [('Cabbarli' + a, 1, 'Cabbarli' + b, 0) for a, b in q]
main(HERE, 'CabbarliBay', J(('Bay', 'Bay'), ('End', 'Bay'), ('Bay', 'EndSteps'), ('Side', 'Side'), ('Wall', 'Wall'), ('Edge', 'Edge'), ('Tunnel', 'Tunnel')),
     grid(np.arange(11.6, 60., 4.7), (-1.4, 1.5)) + grid((2.5, 6.), (-2., .5)) + [(12.8, 3.8, 1.5), (61.2, 1., 1.7), (63., -1.5, 2.6)] + grid((66.5, 71., 75.), (-1.8, 1.), 3.1), flat=('CabbarliName', 'CabbarliTrains', 'CabbarliExit'), screens=('CabbarliTrains2', 'CabbarliExit2'), open_=('may28',), extra=[((77.4, -3.5, 1.4), (78.2, 3.5, 5.1))])
