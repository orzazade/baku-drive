"""Writes ground.json: what lies flat round the pyramid of İçərişəhər and what grows there. Outlines after OpenStreetMap, kinds after the photos in SOURCES.md. blender -b --factory-startup -P metro-pyramid/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import onmap, shape as s
F = s.X0 - s.XE          # front of the kerb
SLAB, SETT, LAWN = dict(paving='slab', rgb=[150, 153, 158]), dict(paving='setts', rgb=[128, 129, 131]), dict(rgb=[92, 108, 62])
areas = [('plaza', 'square before the doors, large pale grey slabs', [(-41., -17.), (-22., -34.), (14., -49.), (37., -14.), (34., -12.), (33.4, F), (-33.4, F)], SLAB),
         ('plaza', 'grey setts on the left side, behind and on the right side, up to the way along the old wall', [(-41., -17.), (-46., -15.), (-24., 9.), (-18., 21.), (-30., 26.), (-34., 25.), (-37., 24.), (-40., 27.), (-35., 38.), (-29., 43.), (-6., 44.), (5., 38.), (21., 34.), (53., 24.), (49., 10.), (37., -7.), (34., -12.), (33.4, F), (0., 15.9), (-33.4, F)], SETT),
         ('plaza', 'pavement on the right, towards the garden', [(37., -14.), (34., -12.), (37., -7.), (49., 10.), (72., 5.), (74., -23.)], SLAB),
         ('plaza', 'small square at the gate of the old town', [(10., 37.), (21., 35.), (53., 29.), (55., 35.), (45., 57.), (39., 55.), (35., 63.), (25., 63.)], SETT),
         ('lawn', 'bed with trees on the left, before the government building', [(-64., -7.), (-56., -14.), (-54., -12.), (-51., -11.), (-49., -12.), (-46., -15.), (-24., 9.), (-18., 21.), (-30., 26.), (-34., 25.), (-37., 24.), (-39., 22.)], LAWN),
         ('lawn', 'green strip between the square and the street', [(-50., -28.), (-30., -46.), (4., -64.), (14., -49.), (-22., -34.), (-41., -17.)], LAWN),
         ('lawn', 'corner of the Philharmonic garden', [(4., -64.), (14., -49.), (37., -14.), (74., -23.), (66., -44.), (34., -70.)], LAWN)]
trees = [*[('tree', *p) for p in ((-50, -5), (-42, 1), (-35, 7), (-29, 14), (-25, 21), (-45, 9), (-34, 18))], *[('tree', *p) for p in ((-38, -27), (-26, -38), (-12, -46), (1, -53))],
         ('palm', 24, -39), *[('tree', *p) for p in ((31, -32), (39, -24), (49, -26), (34, -42), (44, -37), (56, -33), (26, -50), (36, -56), (17, -55), (63, -30))]]
if __name__ == '__main__': onmap.write(here, s.AT, s.TURN, areas, trees)
