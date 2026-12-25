"""Is ScienceAcademy.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <ScienceAcademy.glb> [hit=<ScienceAcademyHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 3 to 7 m': (3., 7.), 'long walls, 26 to 32 m': (26., 32.)}
FOOT_WAS = {'all heights': (-46.386, 46.386, -38.79, 35.65), 'foot, 3 to 7 m': (-46.386, 46.386, -35.47, 35.486), 'long walls, 26 to 32 m': (-28.24, 32.24, -35.14, 33.146)}
EYES = check.ring(110, 1.7) + check.ring(75, 1.7, shift=.14) + check.ring(190, 90., 12, .2) + [(x, -45., 1.7) for x in range(-22, 28, 6)] + [(x, 42., 1.7) for x in range(-22, 28, 6)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-48, -38, 1.), (48, 37, 47.)), hull_slack=.60)
