"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48] [trees=<Trees.glb of trees/>]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, surround
from ground import AT, TURN
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
EVE, NOON, LEFT, GAME = ((.75, -.60, 16.), 11.0, (1, .84, .62), -1.25), ((.62, -.62, 42.), 12., (1, .95, .87), -1.75), ((-.55, -.70, 40.), 12., (1, .95, .87), -1.75), ((-.62, -.70, 33.), 12., (1, .97, .93), -1.75)
E = view.eye
V = {
    'left': ((-36.036, -54.021, 14.860, 0.6755, 0.0485, -0.0066, 1551.9), (1984, 1246), (0, 0, 1920, 1246), EVE),
    'left2': ((-33.459, -53.699, 14.651, 0.6286, 0.0546, -0.0076, 1559.5), (1921, 1265), (0, 0, 1920, 1265), LEFT),
    'right': ((37.006, -48.534, 2.032, -0.7841, 0.3362, -0.0036, 1689.6), (1825, 1667), (0, 0, 1825, 1667), ((.8, .1, 28.), 11., (1, .86, .70), -1.2)),
    'street': E((-9., -68., 1.6), (-1., -28., 9.5), 62., (1920, 1200), GAME),
    'driver': E((-6., -43., 1.3), (4., -29., 7.5), 75., (1920, 1200), GAME), 'court': E((44., -40., 1.6), (24., -22., 5.), 60., (1920, 1200), GAME), 'rose': E((7., -47., 1.6), (3., -28., 17.5), 16., (1800, 1200), GAME),
    'door': E((.1, -40.6, 1.7), (.0, -28., 3.75), 48., (1600, 1400), GAME),
    'near': E((-15., -41., 1.6), (-19., -28., 5.2), 62., (1700, 1200), GAME),
    'ribbon': E((7., -47., 1.6), (1., -28., 16.), 42., (1800, 1200), GAME),
    'side': E((46., -22., 1.6), (21., -19., 13.5), 58., (1700, 1130), ((.8, -.45, 30.), 12., (1, .92, .80), -1.6)),
    'gallery': E((-50., 6., 2.), (-21., 3.5, 14.5), 52., (1700, 1000), ((-.9, .1, 35.), 12., (1, .95, .87), -1.75)),
    'back': E((-34., 66., 3.), (-14., 24., 11.), 48., (1500, 1200), ((-.8, .5, 33.), 12., (1, .95, .87), -1.75)),
    'above': E((-58., -78., 62.), (0., -2., 6.), 46., (1800, 1300), GAME)}
if __name__ == '__main__': view.main(V, None if 'road' in sys.argv else lambda plain: surround.show(plain, here, AT, TURN))
