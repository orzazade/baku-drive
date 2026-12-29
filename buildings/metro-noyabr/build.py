"""The pieces of the station 8 Noyabr: Noyabr.glb, and pieces.json beside this file. Pieces that all stations share are in Metro.glb.
nice blender -b --factory-startup --python-exit-code 1 -P metro-noyabr/build.py -- out=<dir>/Noyabr.glb [only=Name,Name] [keep=<folder>] [table=<file>]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'metro'), os.path.join(HERE, '..', 'kit')]
import stations, noyabr

if __name__ == '__main__': stations.build(HERE, 'Noyabr', [noyabr], 'noyabr')
