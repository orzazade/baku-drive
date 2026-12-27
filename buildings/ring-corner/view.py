"""Pictures of the yellow flats at the ring road crossing. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((62., -75., 1.8), (-4., 2., 22.), 60., (1400, 1100), SUN), 'crossing': E((-66., -38., 1.8), (-34., 6., 15.), 70., (1200, 1100), SUN), 'near': E((-22., -30., 1.7), (-24., 1., 9.), 74., (1300, 1000), SUN), 'ring': E((-60., 90., 40.), (-4., 6., 22.), 50., (1400, 1000), ((-.35, .80, 45.), 11, (1, .98, .94), -1.7))}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('RingCorner') or dict(at=[-4748.4, 2186.4, 157.7], turn=-92.3); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
