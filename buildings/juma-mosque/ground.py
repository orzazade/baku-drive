"""The paving round the Juma Mosque, in the axes of the model (x right, y back, metres). Kinds and colours are read from the photographs in SOURCES.md, the lines of the houses across the street
come from OpenStreetMap (ODbL). The lane on the right is about 4 wide (from two cameras). Writes ground.json: python3 ground.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
SETTS, SLABS = dict(paving='setts', rgb=[139, 138, 138]), dict(paving='slab', rgb=[157, 153, 147])
WALL = [(-22, -3.5), (-13.4, -3.2), (-13.6, 3), (-12.9, 9.2), (-10.6, 14.6), (0, 15.7), (9.6, 12.4), (11.6, 9.2), (14.9, 6), (21.5, 6)]          # along the left and the back of the terrace
AREAS = [('plaza', 'Cobbled street before the gate, from the houses to the terrace wall', [(-28, -10.5), (-13, -21.7), (-11.7, -22.8), (.2, -33.8), (9, -33), (12, -29), (10.7, -18), (3.97, -19.64), (2, -21.3), (-2, -21.3), (-3.12, -19.56),
          (-6.36, -15.85), (-9.3, -12.4), (-12.3, -8.9), (-13.4, -3.2), (-22, -3.5)], SETTS),
         ('plaza', 'Lane with pale slabs between the terrace wall and the house on the right', [(3.97, -19.64), (10.7, -18), (13.6, -14), (17.3, -8.8), (19, -5), (21.5, -2), (21.5, 6), (14.9, 6), (14.9, -4.6), (13.1, -7.5), (10.15, -11.36), (7.26, -15.16)], SLABS),
         ('plaza', 'Cobbled lanes on the left and behind', WALL + [(27, 8), (24.3, 10), (0, 27.3), (-7, 27.3)], SETTS)]
if __name__ == '__main__': onmap.write(here, (-582.1, -511.1), -76., AREAS, [])
