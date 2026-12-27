"""Is Philharmonic.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Philharmonic.glb> [hit=<PhilharmonicHit.glb>] [list=30]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, land
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot, 1 to 5 m': (1., 5.), 'upper floor, 8 to 11 m': (8., 11.), 'towers, 20 to 24 m': (20., 24.)}
FOOT_WAS = {'all heights': (-32.184, 32.142, -43.252, 50.307), 'foot, 1 to 5 m': (-31.997, 31.843, -41.306, 44.01), 'upper floor, 8 to 11 m': (-30.971, 31.867, -38.388, 36.046), 'towers, 20 to 24 m': (-15.6, 19.8, -15.72, -9.46)}
# round the house on the street, higher up, at the walls, in the summer garden, on the upper terrace
at = lambda x, y, up=1.6: (x, y, float(land.land(x, y)) + up)
EYES = [at(x, y) for r, n, s in ((62., 40, 0.), (52., 30, .1)) for x, y, _ in check.ring(r, 0., n, s)] + check.ring(140, 55., 14, .2) + [at(x, y) for y in (-34., -48., 56.) for x in range(-14, 36, 8)] + [(x, 47.5, -4.4) for x in (-24., -12., -3., 8., 18., 27.)] + [at(x, y) for x in (-35., 35.) for y in range(-34, 46, 8)] + [(x, y, 2.6) for x in (-10., 2., 14., 26.) for y in (21., 30., 40.)] + [(x, 5., 8.4) for x in (-14., -6., 2., 10., 18.)] + [(x, 13., 4.3) for x in (-12., 1., 14.)] + [(-17., -26., 1.6), (-19., -30., 1.6), (-22., -46., 1.6), (-30., -44., 1.6)]
EYES = [e for e in EYES if not (-29.5 < e[0] < 31. and 42. < e[1] < 51. and e[2] < -5.)]          # not under the terrace behind
if __name__ == '__main__': check.main(FOOT_WAS, HEIGHTS, EYES, ((-31, -42, -3.), (31, 43, 35.)), hull_slack=.15, ground=land.sheet(300.))
