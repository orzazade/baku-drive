"""Pictures of the hospital tower at the corner of Hasan Aliyev avenue and Khan Shushinski street. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'crossing': E((-48., -40., 1.8), (-6., -6., 16.), 62., (1200, 1000), SUN), 'avenue': E((-30., -60., 1.8), (0., -8., 18.), 56., (1200, 1000), SUN), 'near': E((-14., -32., 1.7), (-3., -12., 5.), 70., (1200, 1000), SUN), 'above': E((-60., -60., 62.), (0., 0., 16.), 50., (1300, 1000), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('HospitalTower') or dict(at=[-597.9, 3222.0, 39.6], turn=163.9); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
