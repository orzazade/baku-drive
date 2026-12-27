"""Lays the stones and writes OldBazaar.glb, and OldBazaarHit.glb beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<file.glb>          for trials: quick, gpu=OPTIX"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'old-city')]
import lane, bazaar
lane.finish('OldBazaar', here, sys.argv, bazaar.build, bazaar.hull, tint=(.97, .985, 1.07), wet=1.)
