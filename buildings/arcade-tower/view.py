"""Pictures of the long sand coloured house on a tall arcade. blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import view
E = view.eye; SUN = ((.35, -.80, 45.), 11, (1, .98, .94), -1.7); GAME = ((-.55, -.70, 38.), 11, (1, .98, .94), -1.7)
V = {'street': E((-58., -50., 1.8), (-6., -8., 24.), 70., (1300, 1300), GAME), 'walk': E((-27., -17.5, 1.7), (2., -12.6, 6.), 86., (1400, 1000), GAME), 'near': E((-17., -24., 1.7), (-12., -12., 6.2), 84., (1200, 1200), GAME), 'above': E((66., -92., 84.), (0., 0., 26.), 52., (1300, 1200), GAME), 'back': E((-52., 66., 1.8), (0., 4., 25.), 70., (1200, 1200), SUN)}


def ground(plain):
    import json, surround
    k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json'))).get('ArcadeTower') or dict(at=[1427.7, 763.6, -25.9], turn=-17.7); surround.show(plain, here, k['at'], k['turn'], level=0., under=(.085, .085, .088))


if __name__ == '__main__': view.main(V, ground)
