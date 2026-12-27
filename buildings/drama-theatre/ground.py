"""The ground round the theatre, in the axes of the model (x right, y back, metres), read from the photographs in SOURCES.md; roads and lawns beside it from OpenStreetMap (ODbL).
Writes ground.json: python3 ground.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
box = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
SLABS, SIDE = dict(paving='granite', rgb=[154, 152, 146]), dict(paving='slab', rgb=[150, 146, 138])
AREAS = [('plaza', 'Square before the stairs, over the whole width', [(-36, -60), (26.5, -60), (28, -34), (-34, -34)], SLABS),          # runs on under the stairs
         ('lawn', 'Bed with the palms', box(-5.84, 3.44, -45.04, -43.26), {}), ('lawn', 'Long lawn', box(-5.44, 17.84, -56.44, -51.76), {}),          # the kerbs stand in the model
         ('plaza', 'Path along the left side', [(-34, -34), (-19, -34), (-19, 38), (-35, 38)], SIDE), ('plaza', 'Path along the right side', [(19, -34), (28, -34), (31, 5), (34, 40), (19, 38)], SIDE),
         ('lawn', 'Lawn beside the right terrace', [(30.2, -27), (31.8, -27), (33.4, -4), (30.2, -4)], {}), ('asphalt', 'Yard behind', [(-19, 37.5), (19, 37.5), (19, 48), (-19, 48)], {})]
TREES = [('palm', -1.9, -44.2), ('palm', -.4, -43.9), ('palm', -.3, -53.4), ('palm', 13.4, -54.2), ('tree', -10., -51.4), ('tree', 6.6, -54.), ('cypress', -33, -22), ('cypress', -33, -14), ('cypress', -33, -5), ('pine', -32.6, 6), ('tree', 31.6, -20), ('tree', 32.2, -10), ('tree', 32.6, 14), ('tree', -32.6, 20)]
if __name__ == '__main__': onmap.write(here, (-980.6, 579.4), -108., AREAS, TREES)
