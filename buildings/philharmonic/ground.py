"""The ground round the hall, in the axes of the model (x right, y back, metres), read from the photographs; roads and paths from OpenStreetMap (ODbL).
Writes ground.json: python3 ground.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
GREY, BEIGE, COBBLE = dict(paving='slab', rgb=[142, 140, 138]), dict(paving='slab', rgb=[168, 160, 148]), dict(paving='setts', rgb=[84, 82, 80])
BED = [(-10.8, -20.3), (-11.45, -25.), (-13.2, -31.5), (-12.5, -32.7), (-1.4, -30.5), (.7, -28.6), (-.8, -27.4), (-1.6, -26.0), (-3.6, -26.0), (-3.6, -24.6), (-6.2, -24.0), (-9.1, -21.6)]          # its kerb stands in the model
AREAS = [('plaza', 'Entrance yard and pavement of Istiqlaliyyat street', [(-38, -49.5), (-20, -46), (0, -37), (20, -27.5), (31, -21.5), (36, -17), (36, -10), (17, -12), (0, -24), (-12, -18), (-20.3, -18), (-20.3, -36), (-32, -36), (-36, -40)], GREY),
         ('lawn', 'Bed with low hedges before the round hall', BED, {}),
         ('lawn', 'Strip under the chestnuts', [(-14.5, -40.6), (2.5, -32.4), (3.4, -34.2), (-13.6, -42.4)], {}),
         ('plaza', 'Pavement of Niyazi street, up to the wall', [(30.5, -12), (35.6, -14), (35.4, 55), (29.6, 55)], BEIGE),
         ('asphalt', 'Niyazi street, lower part: dark cobbles', [(35.6, -14), (43, -14), (43, 60), (35.4, 60)], COBBLE),
         ('plaza', 'Drive behind, black and white waves', [(-29, 49.6), (35, 49.6), (35, 60), (-29, 60)], dict(paving='waves')),
         ('plaza', 'Path along the park wall', [(-36.6, -36), (-31, -36), (-28.6, 14), (-27.6, 50), (-32.6, 50), (-34.8, 14)], BEIGE)]
TREES = [('bush', -4.6, -28.6), ('bush', -8.2, -23.6), ('cone', -10., -24.4), ('bush', -10.9, -31.), ('bush', -7.6, -31.), ('bush', -4.4, -30.4), ('bush', -11.6, -28.4),          # clipped bushes, a small fir
         ('tree', -9.6, -39.4), ('tree', -3.8, -36.6), ('tree', 1.4, -34.0),                                             # horse chestnuts, 6 to 9 m
         ('palm', 21.6, 52.6), ('cone', 17.8, 52.8), ('palm', 15.2, 52.6), ('bush', 11.6, 52.4), ('bush', 25.6, 52.2), ('bush', -14., 52.), ('bush', -20., 52.),
         ('tree', -39.6, -20), ('tree', -40.4, -8), ('acacia', -38.8, 4), ('tree', -40., 16), ('acacia', -38., 28), ('tree', -37., 41)] + [('bush', -33.6 + .06*y, y) for y in range(-12, 40, 4)]
if __name__ == '__main__': onmap.write(here, (-930.8, -652.2), 117.5, AREAS, TREES)
