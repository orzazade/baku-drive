"""The pieces of the station İçərişəhər: Icherisheher.glb, and pieces.json beside this file. Pieces that all stations share are in Metro.glb.
nice blender -b --factory-startup --python-exit-code 1 -P metro-icherisheher/build.py -- out=<dir>/Icherisheher.glb [only=Name,Name] [keep=<folder>] [table=<file>]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'metro'), os.path.join(HERE, '..', 'kit')]
import stations, icher_print, icher
try: import icher_top
except ImportError: icher_top = None

icher_print.PIECES = {}
if __name__ == '__main__': stations.build(HERE, 'Icherisheher', [m for m in (icher_print, icher, icher_top) if m], 'icherisheher')
