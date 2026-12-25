"""Is Caravanserai.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Caravanserai.glb> [hit=<CaravanseraiHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres. First model (first-outlines.json, line at 1 m): -24.02 .. 24.18, -8.17 .. 8.03. The portal stands 1.53 m further out (README.md, "Where it leaves the first model")
HEIGHTS = {'all heights': (-1e9, 1e9), 'the four walls, 1 to 2 m': (.9, 2.1)}
FOOT_WAS = {'all heights': (-24.08, 24.24, -9.56, 8.09), 'the four walls, 1 to 2 m': (-24.02, 24.18, -9.50, 8.03)}
SOLID = ('HeroStone', 'HeroPave')
EYES = check.ring(60, 1.6, 20) + check.ring(34, 1.6, 20, .13) + check.ring(120, 40., 12, .2) + [(x, -14., 1.6) for x in range(-20, 25, 8)] + [(x, 4.2, 1.7) for x in (-11., -5., 1., 7., 13., 16.)] + [(3.6, y, 1.6) for y in (-8.6, -5., -1.)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-24., -9.4, .2), (24., 8., 4.6)), solid=SOLID)
