"""Is LutheranChurch.glb good enough for the game? The checks are in kit/check.py, the numbers of this church here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <LutheranChurch.glb> [hit=<LutheranChurchHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 2 m': (1., 2.), 'tower, 20 to 22 m': (20., 22.)}
FOOT_WAS = {'all heights': (-8.220, 8.220, -18.650, 20.690), 'foot, 1 to 2 m': (-8.190, 8.190, -18.540, 20.361), 'tower, 20 to 22 m': (-2.970, 2.970, -17.570, -11.630)}
EYES = check.ring(62, 1.7) + check.ring(36, 1.7, shift=.14) + check.ring(110, 60., 12, .2) + [(s*13., y, 1.7) for s in (-1, 1) for y in range(-18, 20, 4)] + [(x, -26., 1.7) for x in range(-8, 10, 4)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-9, -20, .3), (9, 21, 12.)), hull_slack=.60)
