"""Is GuliyevHouse.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GuliyevHouse.glb> [hit=<GuliyevHouseHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 2 m': (1., 2.), 'upper floor, 7 to 9 m': (7., 9.)}
FOOT_WAS = {'all heights': (-8.102, 6.976, -12.876, 11.319), 'foot, 1 to 2 m': (-7.680, 6.526, -12.036, 10.887), 'upper floor, 7 to 9 m': (-7.912, 6.526, -11.946, 10.887)}
EYES = check.ring(60, 1.7) + check.ring(34, 1.7, shift=.14) + check.ring(110, 60., 12, .2) + [(-13., y, 1.7) for y in range(-12, 14, 4)] + [(x, -17., 1.7) for x in range(-8, 10, 4)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-9, -13, .3), (9, 13, 12.)), hull_slack=.60)
