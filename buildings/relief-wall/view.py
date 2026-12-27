"""Pictures of the relief wall. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]; sys.path.append(here)
import view
E = view.eye; GAME = ((-.45, -.75, 40.), 9, (1, .98, .95), -1.6)
V = {'street': E((-27., -15., 1.0), (0., 0., 2.6), 62., (1500, 800), GAME), 'near': E((-12.5, -6.5, 1.2), (-7.5, 0., 2.8), 80., (1500, 900), GAME), 'front': E((-8., -14., 1.6), (-8., 0., 2.4), 70., (1500, 700), GAME), 'back': E((-20., 14., 2.), (0., 0., 2.4), 66., (1500, 800), GAME)}


def ground(plain):
    import surround
    from places import P
    k = P[os.path.basename(sys.argv[sys.argv.index('--') + 1])[:-4]]; surround.show(plain, here, k['at'], k['turn'], level=-.8, under=(.10, .10, .10))


if __name__ == '__main__': view.main(V, ground)
