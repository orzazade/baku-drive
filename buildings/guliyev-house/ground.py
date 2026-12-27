"""Writes ground.json: the narrow pavements round the house. python3 guliyev-house/ground.py
No tree and no lawn stands at this house. Width and paving after photographs of 2023 and 2024; the streets by OpenStreetMap (ODbL, only read: ways 183158725, 319502484, 25451738)."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [-983.5, 200.2, 7.9], -15.2, (-7.7, -12.05, 6.55, 10.9)
SMALL = dict(paving='check', rgb=[164, 160, 152])
areas = [('plaza', 'pavement of Murtuza Muxtarov street', SMALL, [(-9.1, -13.1), (-7.5, -13.1), (-7.5, -11.4), (-5.6, 10.9), (-5.6, 12.2), (-7., 12.2)]),
         ('plaza', 'pavement of Tolstoy street', SMALL, [(-7.5, -13.1), (4.8, -13.5), (4.8, -11.8), (-7.5, -11.4)])]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, [])
