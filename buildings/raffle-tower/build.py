"""Makes RaffleTower.glb and beside it RaffleTowerHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/RaffleTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'huner-towers'), os.path.join(up, 'kit')]
import finish, place
if __name__ == '__main__': finish.main('RaffleTower', here, place.build, place.hull)
