"""Is OperaTheatre.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <OperaTheatre.glb> [hit=<OperaTheatreHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# All heights: with the two gates beside the house (gates.py). (low x, high x, low y, high y) in metres. Walls: the first model (first-outlines.json, line at 1 m: -17.41 .. 17.39, .. 26.58). Porch and towers: photographs (README.md, "Not like the first model")
HEIGHTS = {'all heights': (-1e9, 1e9), 'walls, 9.6 to 14 m': (9.6, 14.), 'towers, 19.4 to 20 m': (19.4, 20.)}
FOOT_WAS = {'all heights': (-26.52, 26.52, -34.34, 26.56), 'walls, 9.6 to 14 m': (-17.65, 17.65, -26.84, 26.54), 'towers, 19.4 to 20 m': (-12.07, 12.07, -26.16, 18.32)}
SOLID = ('HeroStone', 'HeroBrick', 'HeroGranite', 'HeroStep', 'HeroRoof')
EYES = check.ring(62, 1.6, 20) + check.ring(38, 1.6, 20, .13) + check.ring(140, 60., 12, .2) + [(x, -38., 1.6) for x in range(-20, 25, 8)] + [(x, -29.5, 2.2) for x in (-6., -1.5, 1.2, 4., 8.)] + [(-14., -30., 1.6), (16., -30., 1.6)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-26.5, -34., .3), (26.5, 26.5, 27.)), solid=SOLID)
