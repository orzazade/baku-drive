"""Writes ground.json: what lies flat round the Constitutional Court and what grows there. python3 constitutional-court/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'pavement before the front', [(-16., -22.5), (20., -22.5), (20., -17.0), (-16., -17.0)], dict(paving='slab', rgb=[168, 158, 138])),
         ('grass', 'flower bed, left of the door', [(-15.5, -24.6), (-6., -24.6), (-6., -22.6), (-15.5, -22.6)], dict(rgb=[74, 96, 52])),
         ('grass', 'flower bed, right of the door', [(6., -24.6), (15.5, -24.6), (15.5, -22.6), (6., -22.6)], dict(rgb=[74, 96, 52])),
         ('plaza', 'ramp along the old wall', [(16.7, -17.), (20.5, -17.), (26.0, 5.6), (33.5, 13.0), (30.4, 15.2), (22.8, 7.6)], dict(paving='slab', rgb=[150, 144, 132]))]
onmap.write(here, s.AT, s.TURN, areas, [])
