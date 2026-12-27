"""Writes ground.json: what lies flat round Port Baku and what grows there. python3 port-baku/ground.py
Plan metres of shape.py (x east, y north, from 40.3745 N, 49.861 E), for all three files together. Ways, lawns and the green strips by OpenStreetMap (ODbL, only read: ways 1184830566, 459045461,
458913494, 1320956569, 1414812838, 1415089869, 1550486464); hedges and small trees after the photographs of 2023 and 2024, their places to about 3 m."""
import os, sys
import math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [1571.0, 499.6], 0., (-173., 28., 262., 250.)
STONE, PALE = dict(paving='granite', rgb=[150, 146, 140]), dict(paving='granite', rgb=[168, 163, 155])
areas = [('plaza', 'paving at the drum and along the side street', STONE, [(-3., 38.), (9., 40.), (22., 50.), (23., 58.), (17.5, 66.), (12., 88.), (-27., 243.), (-34.4, 245.), (8., 79.9), (13.5, 59.9), (2.7, 50.2), (-6.9, 43.4)]),
         ('lawn', 'green strip in the side street', {}, [(-8., 187.), (5., 190.), (12., 168.), (24.5, 118.), (24.5, 96.), (16.2, 96.)]),
         ('plaza', 'paving before the shops', STONE, [(44., 51.), (50., 46.5), (60., 51.5), (75., 62.8), (166.5, 124.6), (163.8, 128.8), (66.5, 63.7), (59.5, 56.6), (53., 52.)]),
         ('lawn', 'strip with hedges between shops and parking bays', {}, [(75.8, 64.4), (152.5, 113.4), (155.2, 114.2), (153.3, 109.8), (77.8, 61.5)]),
         ('plaza', 'paving round tower 2 and its hall', PALE, [(182.4, 229.5), (182.6, 191.), (188., 184.5), (200., 181.), (218., 179.4), (236., 180.4), (246., 184.5), (257., 192.), (263., 200.), (266., 216.), (264., 252.), (197.5, 240.)]),
         ('lawn', 'lawn between the drop-off and the avenue', {}, [(223., 162.), (227., 160.), (240., 166.4), (252., 174.2), (264., 181.8), (276., 189.2), (283., 194.4), (284., 203.), (280.5, 205.5), (277., 202.4), (272., 195.6), (262., 186.2), (249.8, 177.2), (242., 174.2), (233.5, 171.8), (228., 169.4), (224.6, 166.4)])]
line = lambda a, b, step: [(a[0] + (b[0] - a[0])*i/n, a[1] + (b[1] - a[1])*i/n) for n in [max(1, round(math.dist(a, b)/step))] for i in range(n + 1)]
trees = [('bush', x, y) for x, y in line((-1., 39.6), (8.5, 41.2), 1.5) + line((79., 64.2), (151., 110.2), 3.4) + line((21., 98.), (3., 176.), 5.)]
trees += [('tree', x, y) for x, y in line((20., 104.), (0., 184.), 13.)] + [('acacia', x, y) for x, y in ((2., 42.2), (11., 44.), (15.5, 80.), (7.5, 111.), (-.5, 142.))]
trees += [('olive', x, y) for x, y in ((232., 167.), (244., 171.4), (256., 179.), (268., 187.4), (278., 198.))] + [('cypress', x, y) for x, y in ((228., 164.4), (280.6, 201.))]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
