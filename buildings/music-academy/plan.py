"""The ground round the Music Academy, metres of the model; streets after OpenStreetMap (ODbL). python3 plan.py writes ground.json.
The model brings the paved forecourt itself (x -14.9 to 16.9, y -46.1 to -30.7), the steps and the beds."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
AREAS = [('plaza', 'round the forecourt, left', [(-41., -55.), (-14.9, -55.), (-14.9, -30.6), (-33.4, -30.6), (-33.6, -22.3), (-34.2, 22.8), (-41., 22.8)], dict(paving='slab', rgb=[182, 172, 164])),
         ('plaza', 'before the steps', [(-14.9, -55.), (16.9, -55.), (16.9, -47.4), (-14.9, -47.4)], dict(paving='slab', rgb=[182, 172, 164])),
         ('plaza', 'round the forecourt, right', [(16.9, -55.), (39.5, -55.), (39.5, 22.8), (36.2, 22.8), (35.6, -22.3), (35.4, -30.6), (16.9, -30.6)], dict(paving='slab', rgb=[182, 172, 164]))]
FIRS = [(-31.5, -25.6), (-27.2, -26.), (-23., -26.), (-19.9, -24.9), (20.9, -25.), (22.9, -26.3), (26.5, -26.), (31., -25.7)]
TREES = [('cone', x, y) for x, y in FIRS] + [('plane', x, -53.8) for x in (-31., -20., 22., 33.)] + [('cone', -24.5, -44.), ('cone', 28.5, -41.6)]
if __name__ == '__main__': onmap.write(here, (173.9, 810.7), 164.8, AREAS, TREES)
