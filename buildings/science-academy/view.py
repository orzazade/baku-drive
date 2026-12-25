"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
def stood(x, y, z, yaw, p, r, f): return (x - .25, y + .3, z + 2.1, yaw, p, r, f)      # the solver had its zero at the floor
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SHADE, DUSK = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.5, .8, 45.), 12., (1, .96, .9), -1.2), ((.95, .35, 22.), 9., (1, .93, .84), -1.4)
E = view.eye
V = {
    'fountain': (stood(-35.7123, -142.3142, -.8267, .5354, .1772, -.0143, 1290.2), (1280, 591), (0, 0, 1280, 591), SHADE),
    'front': (stood(2.0227, -89.5541, 10.8794, .074, .1457, -.0223, 994.85), (1280, 720), (0, 0, 1280, 720), SHADE),
    'back': (stood(110.6632, 105.6316, -4.6499, -2.3826, .1664, -.0068, 1357.26), (1280, 1145), (300, 200, 1000, 700), DUSK),
    'university': (stood(138.8003, 159.6922, 16.5783, -2.2796, .0611, -.0003, 2470.5), (1280, 853), (0, 0, 1280, 853), DUSK),
    'street': E((-34., -80., 1.7), (4., -30., 17.), 66., (1700, 1300), GAME),
    'door': E((-3., -47., 1.7), (2., -30., 7.6), 72., (1500, 1400), GAME),
    'corner': E((56., -62., 1.7), (18., -30., 18.), 66., (1300, 1600), GAME),
    'side': E((-95., 10., 1.7), (-20., 0., 19.), 60., (1700, 1200), GAME),
    'tower': E((-34., -56., 34.), (-17., -26., 40.), 42., (1500, 1400), GAME),
    'above': E((-85., -110., 105.), (2., 0., 12.), 44., (1700, 1300), GAME)}
if __name__ == '__main__': view.main(V)
