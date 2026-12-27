"""The paving round the Muhammad Mosque, in the axes of the model (x right, y back, metres), read from the photographs in SOURCES.md. The line of the street and the house on the left
come from OpenStreetMap (ODbL). The lane is about 5 wide; the colour of the yard and how far it runs on are estimates. Writes ground.json: python3 ground.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import onmap
LANE, YARD = dict(paving='slab', rgb=[130, 125, 118]), dict(paving='slab', rgb=[150, 144, 134])
AREAS = [('plaza', 'Street of grey slabs', [(-30, -9), (16, -9), (30, -7), (30, -1), (14, 0), (9.4, 3), (7.6, 3), (4.3, 1), (1.65, -2.4), (-6.24, -4.2), (-10.4, -4.2), (-10.4, -4.9), (-30, -4.9)], LANE),
         ('plaza', 'Yard of pale slabs, 5 m lower', [(-10.5, 5.4), (.9, 5.4), (.9, 9.3), (9.4, 9.3), (9.4, 15), (-10.5, 15)], YARD)]
if __name__ == '__main__': onmap.write(here, (-665.0, -511.9), 148.5, AREAS, [])
