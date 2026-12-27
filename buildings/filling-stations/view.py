"""Pictures of one station. blender -b -t 5 --factory-startup -P view.py -- <dir>/FillingStation3.glb <out folder> [street left right close above] sky=<some .hdr>"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from places import P
a = sys.argv[sys.argv.index('--') + 1:]; name = os.path.basename(a[0])[:-4]; p = P[name]; a[1] = os.path.join(a[1], name); sys.argv[sys.argv.index('--') + 1:] = a
E = view.eye; X = [q[0] for q in p['yard']]; Y = [q[1] for q in p['yard']]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y); w = x1 - x0; m = (x0 + x1)/2; SUN = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75); S = (1500, 900)
ix, iy = p['isles'][0]
V = {'street': E((m, y0 - 16 - w*.35, 1.3), (m, y0 + 4, 3.0), 62., S, SUN), 'left': E((x0 - 14, y0 - 15, 1.3), (m, y0 + 7, 2.8), 66., S, SUN), 'right': E((x1 + 12, y0 - 13, 1.3), (m, y0 + 7, 2.8), 66., S, SUN),
     'close': E((ix - 4.6, iy - 5.2, 1.5), (ix + .8, iy, 1.7), 66., S, SUN), 'above': E((m - 24, y0 - 34, 30.), (m, (y0 + y1)/2, 1.), 52., S, SUN)}


def ground(plain):
    import json, surround
    k = P[name]; surround.show(plain, here, k['at'], k['turn'], level=0., under=(.10, .10, .10))


if __name__ == '__main__': view.main(V, ground)
