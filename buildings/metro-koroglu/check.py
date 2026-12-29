"""Is Koroglu.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Koroğlu.
nice blender -b --factory-startup --python-exit-code 1 -P metro-koroglu/check.py -- <dir>/Metro.glb,<dir>/Koroglu.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
import shallow_check

shallow_check.main(HERE, 'Koroglu', [('KorogluBay', 1, 'KorogluBay', 0), ('KorogluEnd', 0, 'KorogluBay', 1), ('KorogluWall', 1, 'KorogluWall', 0), ('KorogluEdge', 1, 'KorogluEdge', 0)], flat=('KorogluTrains', 'KorogluExit', 'KorogluName'), screens=('KorogluScreen', 'KorogluTrains', 'KorogluTrains2', 'KorogluExit', 'KorogluExit2'))
