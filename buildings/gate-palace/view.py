"""Pictures of the palace house with the gate arch on Heydar Aliyev avenue. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((58., -62., 1.8), (18., -20., 13.), 66., (1300, 1000), SUN), 'street': E((-6., -58., 1.8), (-8., -20., 14.), 78., (1300, 1000), SUN), 'near': E((36., -40., 1.7), (43., -18., 14.), 84., (1100, 1200), SUN), 'above': E((60., -90., 60.), (0., 0., 8.), 56., (1300, 1000), SUN), 'back': E((10., 60., 14.), (0., 0., 11.), 76., (1200, 900), GAME)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('GatePalace') or dict(at=[2812.8, 3171.9, 19.3], turn=141.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
