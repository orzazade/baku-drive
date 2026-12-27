"""Pavements, the square and the trees round 28 Mall for the map: python3 ground.py writes ground.json. Metres in the axes of the model. From the photographs of 2025, streets and paths from
OpenStreetMap (ODbL)."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot
PALE = {'paving': 'granite', 'rgb': [176, 172, 166]}
areas = [
    ('plaza', 'pavement round the house, it runs on under it', {'paving': 'slab', 'rgb': [158, 154, 148]}, [(-57.5, -55.5), (65.5, -56.5), (65.5, 53.8), (-46, 53.8), (-46, 35), (-37, 34.8), (-37, 23), (-57, -45.4)]),
    ('asphalt', 'Azadliq avenue', {}, [(65.7, -66), (82.5, -66), (82.5, 57), (65.7, 57)]),
    ('asphalt', 'street in the south', {}, [(-58, -57), (65.5, -57), (65.5, -66), (-58, -66)]),
    ('asphalt', 'Fuzuli street', {}, [(-58, 54), (65.6, 54), (65.6, 66.4), (-58, 66.4)]),
    ('plaza', 'station square', PALE, [(83, -14.5), (83, 37), (89.5, 29), (134, 28.5), (134, -14.5)]),
    ('lawn', 'bed with shrubs and grasses, north', {}, [(92, 10), (106, 10), (106, 20), (92, 20)]),
    ('lawn', 'bed with shrubs and grasses, south', {}, [(92, -11.5), (106, -11.5), (106, -1), (92, -1)]),
    ('lawn', 'yard of the bank', {}, [(-87, 25), (-73.5, 14), (-78.5, -18), (-86, -41), (-87.5, -41)]),
]
trees = [('cone', x, y) for y in (12.5, 17.5, -3.5, -9.) for x in (94., 98., 102., 105.)] + [('olive', *p) for p in ((112., 22.), (121., 14.), (110., -11.))] + [('tree', *p) for p in ((-20., -69.5), (-8., -69.5), (4., -69.5), (16., -69.5), (28., -69.5), (40., -69.5), (52., -69.5))]
if __name__ == '__main__': plot.write('MallTwentyEight', here, areas, trees)
