"""The ground round the Institute of Manuscripts, metres of the model. python3 plan.py writes ground.json."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
AREAS = [('plaza', 'pavement before the house', [(-28.5, -23.), (-7.6, -23.), (-7.6, -26.5), (8.1, -26.5), (8.1, -23.), (27.7, -23.), (44., -23.), (44., -36.), (-29., -36.)], dict(paving='slab', rgb=[188, 184, 176])),
         ('plaza', 'lane to the old wall', [(27.9, -23.), (44., -23.), (44., 27.), (27.9, 27.)], dict(paving='slab', rgb=[190, 180, 170]))]
TREES = [('acacia', 34., -30.)]
if __name__ == '__main__': onmap.write(here, (-789.9, -205.2), 148.1, AREAS, TREES)
