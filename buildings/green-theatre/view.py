"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
DUSK, NOON, GAME = ((.5, .8, 25.), 1.5, (1, .92, .88), -.4), ((.5, .55, 45.), 12., (1, .97, .92), -1.75), ((.60, .72, 33.), 12., (1, .97, .93), -1.75)
E = view.eye
V = {
    'concert': ((-8.0197, 23.1242, 7.3452, 2.8628, -0.0287, -0.0135, 1971.6335), (1920, 1440), (0, 0, 1920, 1440), DUSK),
    'stage': ((-8.3619, 23.5771, 7.1641, 2.8504, -0.0635, -0.0101, 2889.3263), (1920, 1440), (0, 0, 1920, 1440), DUSK),
    'terrace': E((1.5, 28.5, 13.5), (0., -14., 0.), 74., (1920, 1280), NOON),
    'rows': E((-6., -4., 2.4), (6., 26., 7.), 74., (1920, 1200), GAME),
    'gallery': E((8., 14., 5.4), (-24., 20., 10.), 62., (1920, 1300), GAME),
    'arches': E((-5., -8., 2.5), (3., -35., 5.), 62., (1600, 1200), GAME),
    'tower': E((-1., 3., 3.), (12., -9., 6.), 60., (1300, 1500), GAME),
    'seat': E((3.2, 13.4, 2.6), (1.2, 17., 1.8), 58., (1500, 1100), GAME),
    'street': E((-6., 62., 1.6), (2., 32., 8.), 66., (1920, 1200), GAME),
    'side': E((-56., -14., 2.), (-14., 0., 5.), 62., (1920, 1200), GAME),
    'above': E((-62., -58., 52.), (0., 2., 2.), 50., (1800, 1300), GAME),
    'above2': E((56., 66., 46.), (0., 0., 2.), 50., (1800, 1300), GAME)}

if __name__ == '__main__': view.main(V)
