"""Pictures from the spots where the photographers stood, and a few of our own. The street lies where the photographs have it, flat.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, NOON = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.75, -.55, 45.), 12., (1, .96, .9), -1.75), ((-.42, -.85, 47.), 12., (1, .97, .93), -1.75)
E = view.eye; LIFT, ROAD = 8.45, -5.90


def shot(at, turn, f, size, shift, light):
    """A photo: spot, yaw, pitch and roll, focal length and size in pixels, how far its middle lies from the middle of the picture."""
    (W, H), (a, b) = size, shift; return (*at, *turn, f), (W + 2*abs(a), H + 2*abs(b)), (abs(a) - a, abs(b) - b, W, H), light


V = {
    'photo': shot((64.24, -147.94, .02), (-.33, .27, .01), 2449.7, (1562, 1100), (167, -185), NOON),      # the photograph of the whole front, solved
    'cross': E((58., -84., ROAD + 1.5), (24., -13., 3.), 60., (1400, 1050), NOON),                         # from the crossing by the Philharmonic, as a driver
    'far': E((66., -118., ROAD + 1.5), (12., -13., 12.), 64., (1500, 1100), NOON),
    'corner': E((60., -70., ROAD + 1.6), (40., -14., -1.), 58., (1400, 900), NOON),
    'street': E((-34., -62., ROAD + 1.3), (6., -14., 8.), 74., (1500, 1200), GAME),
    'door': E((3., -44., ROAD + 1.7), (1., -13., 3.), 72., (1500, 1200), GAME),
    'near': E((14., -36., -4.95 + 1.7), (30., -13., 6.), 76., (1500, 1200), GAME),
    'side': E((56., -34., ROAD + 1.6), (46., 2., 6.), 84., (1100, 1400), SIDE),
    'fins': E((60., -30., ROAD + 1.6), (45., -2., 0.), 50., (1300, 1100), SIDE),
    'band': E((14., -40., -4.), (8., -14., 6.), 34., (1500, 900), NOON),
    'hill': E((-40., 90., 30.), (0., 4., 20.), 56., (1500, 1100), ((-.7, .5, 35.), 12, (1, .97, .93), -1.75)),
    'above': E((60., -105., 75.), (4., -8., 10.), 50., (1600, 1200), GAME)}


def ground(plain):
    """The ground.json of this folder on flat land at the height of the street; trees=<Trees.glb from trees/build.py> plants the trees."""
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['PresidentOffice']; surround.show(plain, here, k['at'], k['turn'], level=ROAD, under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
