"""Writes ground.json: what lies flat round the palace and what grows there. python3 taghiyev-palace/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
areas = [('plaza', 'pavement on Taghiyev Street', [(-46., -21.3), (45., -21.3), (45., -18.0), (-46., -17.8)], dict(paving='slab', rgb=[132, 126, 116])),
         ('plaza', 'pavement on Zarifa Aliyeva Street', [(42.4, -18.0), (46.4, -18.0), (47.2, 22.), (42.8, 22.)], dict(paving='slab', rgb=[132, 126, 116])),
         ('plaza', 'pavement on Mammadaliyev Street', [(-45., 23.6), (44., 19.), (44.2, 22.), (-45., 26.8)], dict(paving='slab', rgb=[132, 126, 116])),
         ('plaza', 'pavement on Abdulkarim Alizade Street', [(-47.2, -17.8), (-43.9, -17.8), (-43.4, 23.6), (-46.4, 23.6)], dict(paving='slab', rgb=[132, 126, 116]))]
onmap.write(here, s.AT, s.TURN, areas, [])
