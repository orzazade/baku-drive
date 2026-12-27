"""Writes ground.json: the station square as it was laid anew in autumn 2024. python3 railway-station/ground.py
The beds are those of OpenStreetMap (ODbL, only read), the trees in them stand as on Commons photographs of November 2024 and July 2026, places to about 2 m."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [672.1, 1134.5, -13.8], -47.1, (-43.6, -16.1, 50., 14.)          # not in first-outlines.json, see README.md
GREY, STRIPES = dict(paving='granite', rgb=[146, 140, 134]), dict(paving='slab', rgb=[134, 129, 126])
beds = [[(-31.6, -44.7), (-31.1, -31.3), (-17.3, -32.), (-17.9, -45.3)], [(-39.4, -45.), (-38.9, -31.), (-34.6, -31.2), (-35., -45.2)], [(-6.7, -46.5), (-6.1, -32.4), (1.2, -32.8), (.6, -46.8)], [(4.6, -46.7), (5.2, -32.6), (12.5, -33.), (12., -47.)],
        [(-7.3, -68.5), (-6.8, -54.4), (.6, -54.8), (0., -68.8)], [(5.3, -68.7), (5.9, -54.7), (13.2, -55.), (12.6, -69.)], [(18.2, -71.6), (19.2, -53.), (17.3, -50.2), (15.2, -47.2), (16.1, -32.4), (21.6, -41.8), (23.5, -47.4), (23., -71.8)]]
areas = [('plaza', 'pavement at the wall', GREY, [(-43.6, -11.), (-43.6, -18.6), (41., -18.6), (47.4, -11.)]), ('plaza', 'station square', STRIPES, [(-45.4, -18.6), (-46., -48.), (-14.6, -62.), (3.4, -70.6), (14.6, -78.), (17.4, -76.), (17., -31.), (19., -18.6)])]
areas += [('lawn', f'bed {i + 1}', {}, q) for i, q in enumerate(beds)]
trees = [(k, x, y) for k, P in dict(acacia=((-24.6, -43.6), (-37., -43.4), (9.4, -58.), (9., -66.), (-3., -65.4), (20.8, -51.), (20.6, -60.), (20.8, -68.6)),
         bush=((-37., -34.), (-37.1, -38.6), (-28.4, -34.), (-20., -34.6), (-3.6, -35.), (8.6, -35.4), (-30., -39.4), (-19.4, -39.4), (-5., -39.), (-.6, -39.6), (6.4, -40.), (10.8, -40.2), (-5.4, -61.6), (6.8, -62.), (11.4, -61.8), (21.8, -46.), (21.4, -56.), (21.6, -64.6)), olive=((-24.4, -38.), (-2.8, -44.), (8., -44.6))).items() for x, y in P]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
