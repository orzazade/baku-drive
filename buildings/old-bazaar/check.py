"""Is OldBazaar.glb good enough for the game? The checks are in kit/check.py, the numbers of the place here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <OldBazaar.glb> hit=<OldBazaarHit.glb>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
HEIGHTS = {'all heights': (-1e9, 1e9), 'over the roofs, above 4.6 m': (4.6, 40.)}
LINES = {'all heights': (-27.559, 28.029, -33.779, 23.327), 'over the roofs, above 4.6 m': (-18.649, 15.319, -30.62, 23.327)}
EYES = [(.8, -14., .3), (2., -11.5, .3), (1., 5., .5), (-4., 7., .5), (4., 0., .5), (12., -12., .4), (18., -6., .6), (10., -29.5, 3.), (1., -33., 3.6), (20., -14., 2.5), (-9., 17.5, 6.2), (34., -20., 29.), (-10., 55., 32.), (-60., 5., 34.)]
if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-26, -26, -1.3), (26, 22, 6.)), solid=('HeroStone', 'HeroRough', 'HeroPave', 'HeroCarved'), hull_slack=.9)
