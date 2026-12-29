"""Is Elmler.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Elmlər Akademiyası.
nice blender -b --factory-startup --python-exit-code 1 -P metro-elmler/check.py -- <dir>/Metro.glb,<dir>/Elmler.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys, json
from math import cos, sin, radians
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid
import deep_check as deep

J = lambda *q: [('Elmler' + a, 1, 'Elmler' + b, 0) for a, b in q]; st = json.load(open(os.path.join(HERE, 'station.json'))); D = {d['name']: d for d in st['doors']}; T = D['escalators top']; out = []
for k in ('street', 'street 2', 'street 3'): d = D[k]; a = radians(d['turn']); out += [(d['x'] + cos(a)*q, d['y'] + sin(a)*q, d['z'] + 1.65 + (.8 if q > 1.9 else 0)) for q in (.5, 2.6)]


def places(files, M, T, st, mats):
    """The three doors of the old hall on their places of the map."""
    return [q for q in deep.way_in(dict(st, rise=60.4, escalators=st['escalators'][:3], doors=[dict(d, z=60.4) if d['name'].startswith('street') else d for d in st['doors']]), {'street': 14120427905, 'street 2': 14120427906, 'street 3': 5161326967})]


main(HERE, 'ElmlerBay', J(('Bay', 'Bay'), ('End', 'Bay'), ('Bay', 'End2'), ('Side', 'Side'), ('Wall', 'Wall'), ('Edge', 'Edge'), ('SlopeFoot', 'Slope'), ('Slope', 'Slope'), ('Slope', 'Arrive'), ('Arrive', 'SlopeOpen'), ('Slope', 'SlopeHead')),
     grid(np.arange(24.8, 73., 4.4), (-1.6, 1.9)) + grid((18., 22., 76., 79.5), (-1., 1.6)) + [(26.7, 5.1, 1.5), (39.9, -5.1, 1.5)] + out, flat=('ElmlerName', 'ElmlerTrains', 'ElmlerExit', 'ElmlerLamp'), screens=('ElmlerTrains2', 'ElmlerExit2', 'ElmlerSign', 'ElmlerScreen'), more=places, off=1.,
     top=((2., 0.), (5., 5.), (6., -5.), (8.5, .2), (3., 6.), (1.4, -6.2)))
