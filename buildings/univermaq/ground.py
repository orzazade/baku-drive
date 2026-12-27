"""Writes ground.json: what lies flat round the Univermaq and what grows there. python3 univermaq/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'broad pavement on Azerbaijan Avenue', [(-22., -44.), (24., -44.), (24., -32.7), (-22., -32.7)], dict(paving='slab', rgb=[150, 128, 112])),
         ('plaza', 'pavement on Nizami Street', [(-22., -32.7), (-18.1, -32.7), (-18.1, 31.2), (-22., 31.2)], dict(paving='slab', rgb=[146, 136, 122])),
         ('plaza', 'pavement on Nigar Rafibeyli Street', [(18.1, -32.7), (24., -32.7), (24., 31.2), (18.1, 31.2)], dict(paving='slab', rgb=[146, 136, 122])),
         ('asphalt', 'yard behind', [(-18., 31.4), (18., 31.4), (18., 38.), (-18., 38.)], dict(paving='tar', rgb=[72, 72, 74]))]
trees = [('oleander', x, -40.6) for x in (-18., -14.2, -10.4, 10.4, 14.2, 18.)]
onmap.write(here, s.AT, s.TURN, areas, trees)
