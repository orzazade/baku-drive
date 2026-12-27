"""Writes ground.json: the pavement before the hall and the beds of the square towards the metro, as laid in autumn 2024. python3 station-hall/ground.py
Ways and outlines by OpenStreetMap (ODbL, only read); beds and trees after a Commons photograph of November 2024, places to about 3 m."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['StationHall']; AT, TURN = k['at'], k['turn']; (x0, y0, _), (x1, y1, _) = k['box']
STRIPES = dict(paving='slab', rgb=[140, 136, 133])
areas = [('plaza', 'pavement before the hall', STRIPES, [(-24., -26.), (-24., -33.), (22., -33.4), (43., -66.), (58., -66.), (81., -30.), (87., -9.), (87., 37.), (68.6, 37.), (68.6, -26.)]),
         ('lawn', 'bed left', {}, [(27., -35.2), (34.6, -40.8), (41.6, -44.), (40.4, -46.), (30.6, -58.6), (25.4, -50.6), (24., -38.)]), ('lawn', 'bed right', {}, [(45., -46.8), (55.6, -55.), (68.2, -34.4), (52., -34.4), (45., -40.6)]),
         ('lawn', 'bed at the end', {}, [(71.4, -10.), (76.4, -10.), (77.6, 18.), (72.4, 18.)])]
trees = [(a, x, y) for a, P in dict(acacia=((29., -47.), (31.4, -54.), (54.6, -47.4), (74.6, 2.)), olive=((35., -44.), (60., -37.4), (74., -6.4), (75., 11.)),
         bush=((25.8, -42.6), (26.6, -48.), (32., -41.), (37., -44.6), (47., -45.4), (52., -50.8), (55.4, -52.4), (60.6, -43.4), (65., -36.), (73.4, -2.4), (74.2, 6.6), (74.8, 15.6)), cone=((38., -42.6), (50.6, -38.2))).items() for x, y in P]
if __name__ == '__main__': surround.write(here, AT, TURN, (x0, y0, x1, y1), areas, trees)
