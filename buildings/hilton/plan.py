"""The ground round the Hilton, metres of the file (the front looks to +y, the avenue is at +x). Lines after OpenStreetMap (ODbL). python3 plan.py writes ground.json."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
AREAS = [('plaza', 'pavement round the hotel', [(-45.1, 14.6), (-45.1, 20.6), (-25.1, 21.6), (-13.2, 20.6), (-7.2, 25.1), (8.8, 25.1), (15.8, 21.1), (53.4, 21.6), (54.4, -39.4), (48.4, -39.4), (47.8, 14.6)], dict(paving='granite', rgb=[176, 170, 160])),
         ('asphalt', 'drive under the round roof', [(-51.1, 22.1), (-51.1, 28.6), (-13.2, 28.6), (0.8, 28.1), (15.8, 28.6), (46.9, 27.6), (46.9, 21.8), (15.8, 21.3), (8.8, 25.2), (-7.2, 25.2), (-13.2, 20.8), (-25.1, 21.8)], dict()),
         ('lawn', 'round the fountain', [(13.3, 44.4), (13.3, 55.4), (-11.7, 54.2), (-11.3, 42.7), (-7, 45.7), (-1, 47.1), (6.8, 45.4)], dict()),
         ('lawn', 'square, left', [(-18.1, 35.6), (-29, 35.3), (-29.6, 48.9), (-13.2, 43.1)], dict()),
         ('lawn', 'square, right', [(17.2, 39.2), (19.2, 34.7), (23.2, 32.8), (43.4, 32.8), (43.5, 46.6), (17.1, 44.4)], dict()),
         ('lawn', 'edge of the square, left', [(-45.9, 33.), (-48.4, 32.9), (-49.8, 34.2), (-50.3, 49.8), (-49.3, 51.7), (-46.5, 51.8)], {})]
TREES = [('plane', 49.7, y) for y in (-10.8, -5.2, .3, 5.8, 11.4)] + [('plane', x, 38.6) for x in (23.3, 29.8, 36.3)] + [('cone', x, 40.6) for x in (-26.2, -21.2)]
if __name__ == '__main__': onmap.write(here, (598.9, 235.1), 69., AREAS, TREES)
