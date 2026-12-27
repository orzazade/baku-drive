"""Writes ground.json: what lies flat round ISR Plaza and what grows there. python3 isr-plaza/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'pavement before the front door', [(-26., -19.5), (26., -19.5), (26., -13.1), (-26., -13.1)], dict(paving='slab', rgb=[152, 142, 128])),
         ('plaza', 'pavement on the west side', [(-26., -13.1), (-21.3, -13.1), (-21.3, 13.1), (-26., 13.1)], dict(paving='slab', rgb=[152, 142, 128])),
         ('plaza', 'pavement on the east side', [(21.3, -13.1), (26., -13.1), (26., 13.1), (21.3, 13.1)], dict(paving='slab', rgb=[152, 142, 128])),
         ('asphalt', 'yard behind, cars stand there', [(-26., 13.1), (26., 13.1), (26., 36.), (-26., 36.)], dict(paving='tar', rgb=[70, 70, 72]))]
trees = [('plane', -24., -17.6), ('plane', 24., -17.6)]
onmap.write(here, s.AT, s.TURN, areas, trees)
