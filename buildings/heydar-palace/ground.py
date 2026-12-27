"""Writes ground.json: what lies flat round the palace and what grows there. python3 heydar-palace/ground.py
Outlines and streets by OpenStreetMap (ODbL, only read: ways 1069376155, 299464083, 299464085); bands, trees and the bed after Commons photographs of 2014 and 2020, places to about 2 m."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [-83.4, 863.6, -8.9], -105.8, (-31.7, -43., 31.7, 55.1)          # README.md: not those of first-outlines.json
PALE, DARK = dict(paving='slab', rgb=[178, 171, 156]), dict(paving='slab', rgb=[124, 117, 107])
areas = [('plaza', 'square before and beside the palace', PALE, [(-40.7, -57.), (2.8, -57.6), (46.6, -56.), (45.2, -20.), (42., 57.6), (38., 61.), (33.8, 61.), (33.7, 67.4), (18.8, 67.4), (18.9, 59.6), (-23.3, 58.5), (-23.4, 64.), (-36.7, 63.6), (-39.9, 59.9), (-40.2, 45.8), (-40.9, -31.7)])]
# dark bands two slabs wide that run from the stairs to the street and fan out a little
areas += [('plaza', 'dark band', DARK, [(x*.98 - .32, -43.6), (x*.98 + .32, -43.6), (x*1.13 + .32, -56.6), (x*1.13 - .32, -56.6)]) for x in range(-32, 33, 4)]
areas += [('asphalt', 'parking on the left', {}, [(-46.2, -31.5), (-40.9, -31.7), (-40.2, 45.8), (-45.4, 45.9)]), ('asphalt', 'parking behind', {}, [(18.9, 59.6), (18.7, 67.4), (-23.4, 66.2), (-23.3, 58.5)]),
          ('lawn', 'raised bed at the right corner', {}, [(38.6, -46.4), (43.6, -46.2), (43.4, -39.6), (38.6, -39.8)])]
trees = [('plane', 43.6 - .035*y, y) for y in (-33., -24., -15., -6., 4., 13., 22., 31., 40., 49.)] + [('plane', -48.6, y) for y in (-44., -35., -26., -17., -8., 1., 22., 31., 40.)] + [('plane', 41., -43.), ('bush', 39.6, -45.), ('bush', 42.4, -41.)]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
