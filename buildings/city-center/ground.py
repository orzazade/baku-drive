"""Writes ground.json: what lies flat round the "Monolit" house and what grows there. python3 city-center/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'pavement on Azerbaijan Avenue', [(-24., -47.2), (32., -47.2), (32., -41.3), (-24., -41.3)], dict(paving='slab', rgb=[152, 146, 136])),
         ('plaza', 'pavement on Istiglaliyyat Street', [s.on(0., .3), s.on(0., 4.6), s.on(s.LONG, 4.6), s.on(s.LONG, .3)], dict(paving='slab', rgb=[150, 144, 134])),
         ('plaza', 'pavement on Ahmed Javad Street', [(28.8, -40.), (32., -40.), (31.6, 37.), (28.4, 37.)], dict(paving='slab', rgb=[150, 144, 134])),
         ('asphalt', 'court', [(-8., -26.3), (14.4, -26.9), (13.8, 37.), (-14.6, 39.)], dict(paving='tar', rgb=[78, 78, 78]))]
trees = [('plane', x, -46.) for x in (-20.5, -14.5, -4., 11., 17.5, 25.)] + [('acacia', *s.on(u, 4.2)) for u in (76., 69., 61., 55., 47., 39., 32., 22., 12.)]
onmap.write(here, s.AT, s.TURN, areas, trees)
