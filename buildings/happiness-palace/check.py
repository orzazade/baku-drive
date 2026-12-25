"""Is HappinessPalace.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <HappinessPalace.glb> [hit=<HappinessPalaceHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 5 m': (1., 5.), 'upper floor, 10 to 17 m': (10., 17.)}
FOOT_WAS = {'all heights': (-31.177, 29.617, -25.287, 21.036), 'foot, 1 to 5 m': (-30.766, 29.317, -23.483, 20.932), 'upper floor, 10 to 17 m': (-31.003, 29.438, -23.31, 20.932)}
EYES = check.ring(80, 1.6) + check.ring(52, 1.6, shift=.14) + check.ring(150, 60., 12, .2) + [(-11. + x, -27. - abs(x)*.0, 1.6) for x in (-8, -4, 0, 4, 8)] + [(-3.6 + t*.745 + 4., -19.5 + t*.60 - 5., 1.6) for t in range(0, 42, 6)] + [(-20. - t*.74 - 3., -19. + t*.68 - 5., 1.6) for t in range(0, 20, 5)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-32, -26, .3), (30, 20, 38.)), hull_slack=.40)
