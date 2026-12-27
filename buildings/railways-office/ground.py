"""Writes ground.json: pavement, beds with pines, lawns. With `list` also the entry in ../first-outlines.json. python3 ground.py [list]"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [os.path.join(up, 'kit')]
AT, TURN, NAME = [1089.9, 1040.5, -18.4], 70.3, 'RailwaysOffice'; f = os.path.join(up, 'first-outlines.json')
if 'list' in sys.argv:
    import onmap
    old = open(f).read(); d = json.loads(old); here_, _ = onmap.frame(AT, TURN); way = [(-39.0, 40.5), (-32.5, 22.2), (-27.7, 23.9), (-18.6, -2.1), (-8.2, -31.7), (-12.6, -33.2), (-11.7, -35.8), (-6.7, -48.4), (69.1, -25.9), (51.5, 23.8), (36.5, 66.8)]
    from math import cos, sin, radians
    c, s = cos(radians(TURN)), sin(radians(TURN)); line = [[round(e*c - n*s, 2), round(e*s + n*c, 2)] for e, n in way]
    d[NAME] = dict(at=AT, turn=TURN, height='19.8', levels=None, ways=[2585316], note='No first model: OpenStreetMap outline in metres of the model (x right of the front, y to the back). The height in `at` is estimated from the land, see railways-office/README.md', lines={'0': [line]}, box=[[-51.7, -23.3, -4.0], [48.21, 57.41, 35.6]])
    open(f, 'w').write(json.dumps(d) + ('\n' if old.endswith('\n') else '')); print(len(d), 'entries')
import plot
areas = [('plaza', 'pavement before the steps', dict(paving='slab', rgb=[150, 146, 140]), [(-19.4, -30.), (13.5, -30.), (13.5, -22.6), (-19.4, -22.6)]),
         ('plaza', 'pavement along the front, left', dict(paving='slab', rgb=[150, 146, 140]), [(-54., -33.5), (-19.4, -33.5), (-19.4, -30.), (-54., -30.)]), ('plaza', 'pavement along the front, right', dict(paving='slab', rgb=[150, 146, 140]), [(13.5, -33.5), (47.5, -33.5), (47.5, -30.), (13.5, -30.)]),
         ('plaza', 'pavement along the right side', dict(paving='slab', rgb=[150, 146, 140]), [(44.3, -30.), (47.5, -30.), (51., 57.), (47.8, 57.)]), ('plaza', 'pavement along the left side', dict(paving='slab', rgb=[150, 146, 140]), [(-54.4, -30.), (-51.3, -30.), (-50.7, 57.), (-53.8, 57.)]),
         ('lawn', 'bed before the left wing', {}, [(-51.3, -30.), (-19.4, -30.), (-19.4, -23.), (-31.9, -23.), (-31.9, -19.5), (-32., -22.9), (-51.3, -22.9)]), ('lawn', 'bed before the right wing', {}, [(13.5, -30.), (44.3, -30.), (44.3, -22.9), (27.1, -22.9), (27., -19.6), (26.9, -23.), (13.5, -23.)]),
         ('asphalt', 'yard inside', {}, [(-35.3, 7.4), (31.4, 7.4), (31.4, 39.2), (-35.3, 39.2)])]
trees = [('pine', x, y) for x, y in ((29.5, -26.4), (31.5, -25.6), (34.4, -26.8), (36.5, -25.4), (39.2, -26.6), (-36.2, -26.2), (-33.2, -26.8), (-29.6, -25.8), (-24.8, -26.6))] + [('cone', -46.2, -26.), ('tree', -41.6, -26.2), ('bush', 41.7, -26.), ('bush', 24.2, -25.6), ('palm', 21., -26.2), ('palm', -26.6, -28.), ('bush', -22., -25.4), ('bush', 17.2, -25.8)]
plot.write(NAME, here, areas, trees)
