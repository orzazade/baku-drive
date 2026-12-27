"""Pictures of the old sooty stone house on Khatai avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-66., -40., 1.8), (-36., -14., 6.), 62., (1400, 900), SUN), 'street': E((-22., -36., 1.8), (6., -17., 6.5), 66., (1400, 900), SUN), 'near': E((-20., -28., 1.7), (-13., -17., 7.), 84., (1100, 1000), SUN), 'above': E((-80., -70., 44.), (-6., 0., 3.), 50., (1400, 900), SUN), 'side': E((-70., 2., 1.8), (-47., -2., 6.), 78., (1200, 900), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('SootyHouse') or dict(at=[924.9, 1646.2, -5.4], turn=-46.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
