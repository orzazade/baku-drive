"""Is Ismailiyya.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Ismailiyya.glb> [hit=<IsmailiyyaHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. All heights count the beds at the kerb and the round steps, second round. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 5 to 7 m': (5., 7.), 'upper floor, 10 to 19 m': (10., 19.)}
FOOT_WAS = {'all heights': (-22.017, 35.795, -34.30, 28.773), 'foot, 5 to 7 m': (-21.69, 21.695, -29.205, 28.42), 'upper floor, 10 to 19 m': (-21.53, 21.699, -29.259, 28.443)}
EYES = check.ring(90, 1.6) + check.ring(48, 1.6, shift=.13) + check.ring(150, 60., 12, .2) + [(x, y, 1.6) for y in (-34., 36.) for x in range(-24, 25, 8)] + [(x, y, 1.6) for x in (-27., 27.) for y in range(-28, 29, 8)] + [(-5., 40., 1.6), (-9., 30., 1.6)]
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-22, -30, .5), (22, 29, 29.)), hull_slack=.15)      # the hull leaves out the gutter boxes and the end of the ledge at the back corner
