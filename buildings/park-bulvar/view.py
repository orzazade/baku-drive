"""Pictures from the spots where the photographers stood, found by the solver (avenue, garden, far), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def solved(x, y, z, yaw, p, ro, f, size, cut, sun): return (x, y, z, yaw, p, ro, f), size, cut, sun
def mine(a, b, wide, size, sun): return eye(a, b, wide, size, sun)
GAME, BACKLIT, SOFT, WEST = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((.2, -.95, 45.), 5.2, (1, .95, .88), -.75), ((-.3, -.9, 60.), 1.6, (1, .98, .95), -.35), ((-.95, .1, 24.), 5.2, (1, .90, .76), -.75)
V = {
    'walk': mine((-66., -53., 1.4), (-20., -34., 6.), 70, (1900, 1100), GAME), 'park': mine((-40., -70., 1.4), (-14., -32., 9.), 74, (1900, 1150), GAME), 'lot': mine((60., 44., 1.3), (20., 30., 9.), 80, (1900, 1100), GAME), 'road': mine((-70., 88., 1.3), (-10., 30., 12.), 62, (1900, 1100), GAME),
    'avenue': solved(112.887, 80.021, 1.6, -2.18124, .21755, -.01611, 2802., (3456, 2304), (0, 0, 3456, 2304), GAME),
    'garden': solved(-97.674, -82.648, 1.7, .60867, .05568, .01008, 3679.7, (3840, 2560), (0, 0, 3840, 2560), GAME),
    'far': solved(-681.1, -167.1, -5.82, 1.36047, .037, -.008, 6301.4, (3840, 2551), (1200, 700, 1500, 700), WEST),
    'street': mine((40., 72., 1.6), (14., 30., 11.), 82, (1920, 1300), GAME),
    'driver': mine((-60., 62., 1.25), (-20., 30., 8.), 70, (1920, 1080), GAME),
    'door': mine((16., 58., 1.6), (15., 30., 8.), 74, (1600, 1300), GAME),
    'west': mine((-120., 34., 1.6), (-72., 4., 11.), 66, (1700, 1200), GAME),
    'sea': mine((-16., -78., 1.6), (-16., -30., 11.), 82, (1920, 1200), GAME),
    'east': mine((118., -30., 1.6), (66., 4., 11.), 66, (1700, 1200), GAME),
    'foot': mine((66., 48., 1.6), (54., 30., 6.), 66, (1500, 1300), GAME),
    'egg': mine((94., 24., 1.6), (74., 12., 6.), 74, (1500, 1300), GAME),
    'terrace': mine((-34., -56., 9.), (-14., -31., 13.), 60, (1700, 1200), GAME),
    'round': mine((60., -120., 50.), (62., -14., 14.), 40, (1700, 1200), GAME),
    'above': mine((-110., 130., 110.), (0., 0., 10.), 50, (1800, 1300), GAME),
    'top': mine((90., -120., 100.), (0., 0., 10.), 52, (1800, 1300), GAME)}


def ground(plain):
    """The ground.json of this folder."""
    if 'far' in sys.argv: return           # it stood lower, 700 m away
    import surround, ground as g; surround.show(plain, here, g.AT, g.TURN)


if __name__ == '__main__': view.main(V, ground)
