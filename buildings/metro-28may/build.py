"""The pieces of the station 28 May: May28.glb, and pieces.json beside this file. Pieces that all stations share are in Metro.glb.
nice blender -b --factory-startup --python-exit-code 1 -P metro-28may/build.py -- out=<dir>/May28.glb [only=Name,Name] [keep=<folder>] [table=<file>]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'metro'), os.path.join(HERE, '..', 'kit')]
import stations, may28_print, may28, may28_top

if __name__ == '__main__': stations.build(HERE, 'May28', [m for m in (may28_print, may28, may28_top) if hasattr(m, 'PIECES')], 'may28')
