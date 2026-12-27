"""Is Nerimanov.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Nəriman Nərimanov.
nice blender -b --factory-startup --python-exit-code 1 -P metro-nerimanov/check.py -- <dir>/Metro.glb,<dir>/Nerimanov.glb [spoil=hole|twin|many|cut|light|door|name]     ends with 1 if anything is wrong"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
import shallow_check

shallow_check.main(HERE, 'Nerimanov', [('NerimanovBay', 1, 'NerimanovBay', 0), ('NerimanovEnd', 1, 'NerimanovBay', 0), ('NerimanovWall', 1, 'NerimanovWall', 0), ('NerimanovPassage', 1, 'NerimanovPassage', 0)], flat=('NerimanovTrains', 'NerimanovExit', 'NerimanovName'), screens=('NerimanovScreen', 'NerimanovTrains', 'NerimanovTrains2', 'NerimanovExit'))
