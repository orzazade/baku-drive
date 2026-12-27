"""Is Genclik.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Gənclik.
nice blender -b --factory-startup --python-exit-code 1 -P metro-genclik/check.py -- <dir>/Metro.glb,<dir>/Genclik.glb [spoil=hole|twin|many|cut|light|door|name]     ends with 1 if anything is wrong"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
import shallow_check

shallow_check.main(HERE, 'Genclik', [('GenclikBay', 1, 'GenclikBay', 0), ('GenclikEnd', 1, 'GenclikBay', 0), ('GenclikWall', 1, 'GenclikWall', 0), ('GenclikPassage', 1, 'GenclikPassage', 0)], flat=('GenclikTrains', 'GenclikExit'), screens=('GenclikScreen', 'GenclikTrains', 'GenclikTrains2', 'GenclikExit'))
