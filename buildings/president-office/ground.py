"""Writes ground.json: what lies flat before the house and what grows there. The model brings the terraces, steps, walls, posts, bushes and flag poles. python3 president-office/ground.py"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot, surround, json
GREY, RED = dict(paving='slab', rgb=[158, 152, 144]), dict(paving='granite', rgb=[128, 98, 94])
areas = [('plaza', 'pavement along İstiqlaliyyət Street', GREY, [(-47., -46.6), (-47., -43.2), (-28.9, -44.8), (27.4, -47.2), (27.4, -44.6), (44.9, -44.6), (45.6, -47.4), (42., -49.6), (34., -51.6)]),
         ('plaza', 'red granite at the foot of the steps', RED, [(-12.4, -45.9), (-12.4, -31.), (8.8, -31.), (8.8, -46.2)]),
         ('lawn', 'bed left of the steps', {}, [(-28.9, -44.6), (-28.9, -35.), (-12.4, -35.), (-12.4, -45.7)]),
         ('lawn', 'bed right of the steps', {}, [(8.8, -46.), (8.8, -35.), (27.4, -35.), (27.4, -47.)])]
# The street climbs to the left: there the lower terraces lie in the slope (photograph of 2016 from the Philharmonic) and the trees stand on the land.
trees = [('pine', -25.5, -40.6), ('pine', -20.2, -42.6), ('cone', -15.2, -39.8), ('cone', 11.6, -40.6), ('cone', 14.9, -43.2), ('cone', 18.6, -39.6), ('cone', 22.4, -43.4), ('cone', -39.5, -31.6), ('pine', -33.4, -31.9), ('cone', -26.4, -31.4), ('cone', -20.6, -31.8), ('cone', -36., -38.4)]
k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['PresidentOffice']; (x0, y0, _), (x1, y1, _) = k['box']
surround.write(here, k['at'], k['turn'], (x0, y0, x1, y1), areas, trees)

# The land under the terraces and the steps, for the map maker (mapdata/heroes/president-office-floors.json). ZERO: where the game puts the zero of this model.
# Only what shows is laid free: the upper terrace, and right of the steps the two lower ones. `down_to`: the steps go down until they meet the land there.
ZERO, LIFT = 10.305, 8.45; there = surround.onmap.frame(k['at'], k['turn'])[1]
floors = [('upper terrace', dict(up=-8.9 + LIFT), (-43., -24.5, 46.8, -13.5)), ('third terrace, right', dict(up=-11.95 + LIFT), (7.2, -34.9, 45.6, -24.5)),
          ('lowest terrace, right', dict(up=-13.5 + LIFT), (27.5, -44.4, 44.8, -34.9)), ('steps', dict(up=-8.9 + LIFT, down_to=-3.1), (-10.6, -31.2, 7., -24.5))]
json.dump(dict(z=ZERO, floors=[dict(name=n, **{a: round(b, 2) for a, b in how.items()}, foot=9., outline=[there(*p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]) for n, how, (x0, y0, x1, y1) in floors]), open(os.path.join(here, 'floors.json'), 'w'), indent=1)
