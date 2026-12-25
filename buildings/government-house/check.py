"""Is GovernmentHouse.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <GovernmentHouse.glb> [hit=<GovernmentHouseHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the model of commit 8818eb3 between two heights; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 5 m': (1., 5.), 'arcade, 12 to 21 m': (12., 21.), 'towers, 35 to 46 m': (35., 46.)}
FOOT_WAS = {'all heights': (-59.0, 59.0, -43.55, 46.4), 'foot, 1 to 5 m': (-58.0, 58.0, -42.543, 44.44), 'arcade, 12 to 21 m': (-50.29, 50.29, -33.845, 34.39), 'towers, 35 to 46 m': (-48.96, 48.96, -30.36, 33.06)}
EYES = check.ring(150, 1.6) + check.ring(75, 1.6, shift=.13) + check.ring(260, 85., 12, .2) + [(x, y, 1.6) for y in (-50., 52.) for x in range(-50, 51, 20)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-58, -40, .5), (58, 45, 50.)))
