"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48] [trees=<Trees.glb of trees/>]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, surround
from ground import AT, TURN
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
FRONT, SIDE, CORNER, GAME, SHADE = ((-.55, -.75, 40.), 6., (1, .97, .93), -1.3), ((.80, -.60, 42.), 12., (1, .97, .92), -1.75), ((.35, -.90, 45.), 12., (1, .97, .92), -1.75), ((.72, -.60, 33.), 12., (1, .97, .93), -1.75), ((.3, .9, 40.), 5., (1, .97, .94), -1.2)
E = view.eye
V = {
    'front': ((-7.1760, -96.7428, 1.8064, 0.0940, 0.0746, 0.0007, 5187.7472), (1920, 1440), (0, 0, 1920, 1440), FRONT),
    'side': ((41.6947, -20.1220, 1.5433, -1.1014, 0.2156, -0.0152, 1798.9235), (1920, 1440), (0, 0, 1920, 1440), SIDE),
    'corner': ((52.6582, -69.7433, 1.0746, -0.7020, 0.0739, -0.0242, 2129.0251), (1920, 1273), (0, 0, 1920, 1273), CORNER),
    'driver': E((9., -44.5, 1.3), (-2., -18., 5.), 62., (1920, 1200), GAME), 'fence': E((-5., -39., 1.3), (-1., -30., 1.6), 60., (1920, 1000), GAME),
    'street': E((14., -58., 1.6), (1., -18., 5.6), 50., (1920, 1200), GAME),
    'door': E((-2.6, -32.5, 1.6), (2.4, -19.5, 4.4), 50., (1500, 1300), GAME),
    'window': E((-7.4, -26.5, 1.6), (-6.4, -18.5, 5.0), 52., (1300, 1500), GAME),
    'head': E((10.2, -26., 1.7), (11.6, -18.5, 6.6), 36., (1500, 1200), GAME),
    'near': E((-17.4, -23.4, 1.6), (-7., -18.6, 4.8), 72., (1920, 1440), SHADE),
    'left': E((-40., -34., 1.6), (-10., -8., 5.), 52., (1920, 1200), GAME),
    'back': E((-24., 46., 1.6), (0., 10., 5.), 52., (1920, 1200), GAME),
    'above': E((42., -58., 40.), (0., -4., 5.), 42., (1800, 1300), GAME),
    'above2': E((-44., 48., 42.), (0., -2., 5.), 42., (1800, 1300), GAME)}

if __name__ == '__main__': view.main(V, None if 'road' in sys.argv else lambda plain: surround.show(plain, here, AT, TURN))
