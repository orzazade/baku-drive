"""Writes ground.json: what lies flat round the Landmark and what grows there. python3 landmark/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'pavement on Nizami Street', [(-22., -19.2), (72., -19.2), (72., -10.2), (29., -10.2), (29., -9.), (21.4, -9.), (21.4, -11.5), (-22., -11.5)], dict(paving='slab', rgb=[150, 142, 130])),
         ('plaza', 'pavement on Rashid Behbudov Street', [(-25.6, -19.2), (-22., -19.2), (-22., 14.6), (-25.6, 14.6)], dict(paving='slab', rgb=[150, 142, 130])),
         ('plaza', 'court between the houses', [(28.6, -9.), (72.5, -9.), (72.5, 30.5), (28.6, 30.5)], dict(paving='slab', rgb=[146, 138, 126])),
         ('plaza', 'pavement on Khagani Street', [(18.2, 52.), (32.4, 52.), (32.4, 56.), (18.2, 56.)], dict(paving='slab', rgb=[150, 142, 130]))]
trees = [('bush', x, -14.2) for x in (55., 58.5, 62.)]
onmap.write(here, s.AT, s.TURN, areas, trees)
