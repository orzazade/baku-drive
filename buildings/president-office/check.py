"""Is PresidentOffice.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PresidentOffice.glb> [hit=<PresidentOfficeHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 2 to 5 m': (2., 5.), 'upper floors, 16 to 35 m': (16., 35.)}
FOOT_WAS = {'all heights': (-44.31, 44.31, -19.71, 13.61), 'foot, 2 to 5 m': (-44.25, 44.25, -13.27, 13.45), 'upper floors, 16 to 35 m': (-44.25, 44.25, -13.27, 13.45)}
EYES = check.ring(110, 1.7) + check.ring(70, 1.7, shift=.14) + check.ring(190, 90., 12, .2) + [(x, -28., 1.7) for x in range(-40, 44, 8)] + [(x, 26., 1.7) for x in range(-40, 44, 8)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-45, -20, 1.), (45, 14, 47.)), hull_slack=.60)
