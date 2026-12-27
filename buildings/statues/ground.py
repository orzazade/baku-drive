"""Paving, beds, lawns and trees right round the statues, as far as photos show them. python3 ground.py writes ground.json.
Written in metres round each statue: a to the right of somebody who faces its front, b away from its front."""
import json, os
from math import sin, cos, tau, radians
from places import P
AT = {n: (x, y, l) for n, x, y, l, *_ in P}


def spot(n, a, b):
    """b metres in front of the statue and a metres to the right of the viewer who looks at it."""
    x, y, l = AT[n]; l = radians(l); f = (sin(l), cos(l)); r = (-f[1], f[0]); X, Y = x + f[0]*b + r[0]*a, y + f[1]*b + r[1]*a; return [round(40.37 + Y/111041.76, 7), round(49.8425 + X/84931.25, 7)]


def box(n, a0, a1, b0, b1): return [spot(n, a, b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
def round_(n, r, k=20, a=0, b=0): return [spot(n, a + r*cos(i*tau/k), b + r*sin(i*tau/k)) for i in range(k)]


def area(kind, name, outline, paving=None, rgb=None): return dict(kind=kind, name=name, **({'paving': paving} if paving else {}), **({'rgb': rgb} if rgb else {}), outline=outline)


AREAS = [area('plaza', 'Nizami: reddish stones with light bands round the steps', round_('NizamiStatue', 15.5), 'setts', [150, 118, 108]),
         area('plaza', 'Sabir: light slabs round the steps', round_('SabirStatue', 11), 'slab', [178, 172, 164]),
         area('lawn', 'Natavan: round bed of low bushes in front of the drum', round_('NatavanStatue', 4.2)),
         area('plaza', 'Javid: large light slabs before the basins', box('JavidGroup', -9, 9, 7.3, 16), 'slab', [186, 178, 166]),
         area('plaza', 'Taghiyev: small grey setts of the pavement', box('TaghiyevStatue', -7, 7, -1.2, 5), 'setts', [138, 132, 126]), area('lawn', 'Taghiyev: bed with pansies behind him', box('TaghiyevStatue', -7, 7, -4.2, -1.3)),
         area('lawn', 'Magomayev: lawn round his slab', box('MagomayevStatue', -5, 5, -2.5, 4)),
         area('lawn', 'Nasimi: grey-green bed behind the rock', box('NasimiStatue', -4.5, 4.5, -5.5, -1.9)),
         area('plaza', 'Pushkin: yellowish setts round the drum and up the walk', box('PushkinStatue', -5, 5, -3, 16), 'setts', [168, 142, 116]), area('lawn', 'Pushkin: creeping juniper left of the drum', box('PushkinStatue', -3.6, -.95, -.6, 1.6)),
         area('plaza', 'Huseynzade: light slabs before the block', box('HuseynzadeStatue', -8, 8, 2.6, 12), 'slab', [196, 186, 176])]
T = [('cypress', 'NizamiStatue', 9, -9), ('plane', 'NizamiStatue', 14, -5), ('plane', 'NizamiStatue', 17, 2), ('olive', 'NizamiStatue', -16, -17), ('acacia', 'SabirStatue', 3.5, -6), ('bush', 'NiyaziStatue', -4.5, .5), ('bush', 'NiyaziStatue', 4.2, -.5), ('olive', 'NiyaziStatue', 7, -5), ('plane', 'NiyaziStatue', -7, -5),
     ('palm', 'TaghiyevStatue', 3.6, -2.6), ('cone', 'PushkinStatue', -6, -6), ('cone', 'PushkinStatue', 3, -7), ('pine', 'PushkinStatue', 8.5, -3), ('plane', 'NasimiStatue', -2, -8), ('pine', 'AlasgarStatue', -4, -5), ('plane', 'AlasgarStatue', 5, -7)]

if __name__ == '__main__':
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ground.json'), 'w') as f: json.dump(dict(areas=AREAS, trees=[dict(kind=k, lat=spot(n, a, b)[0], lon=spot(n, a, b)[1]) for k, n, a, b in T]), f, ensure_ascii=False, indent=1)
