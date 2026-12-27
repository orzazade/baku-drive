"""Writes ground.json: the pavements along both wings and the small square before the palace. python3 happiness-palace/ground.py
Streets by OpenStreetMap (ODbL, only read: ways 183158733, 899891745, 25450357, building 380450179); paving, beds and trees after photographs of 2012 to 2026, the trees to about 4 m."""
import os, sys
from math import sin, cos, radians
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [-917.3, -148.6, 11.5], 119.6, (-31.2, -25.3, 29.6, 21.)
def root(x, y): a = radians(-4.2); return -11.7 + x*cos(a) - y*sin(a), -22.5 + x*sin(a) + y*cos(a)
def wing(x, y, turn): a = radians(turn); return lambda u, d: root(x + u*cos(a) + d*sin(a), y + u*sin(a) - d*cos(a))      # u along the wing, d out of its wall
R, L = wing(7.5, 3.38, 41.4), wing(-7.5, 3.2, -38.1); SLAB, SQUARE = dict(paving='slab', rgb=[172, 168, 160]), dict(paving='slab', rgb=[184, 178, 166])
walk = [L(-17.6, -.3), L(-17.6, 1.7), L(-3., 1.7), root(-7.2, -3.4), root(-3.2, -4.6), root(3., -4.4), root(4.6, -3.), root(6.2, -.6), R(2., .8), R(41.9, .8), R(41.9, -.3), R(-2., -.6), root(4., .4), root(-4., .4), L(2., -.6)]
areas = [('plaza', 'pavement along the palace', SLAB, walk),
         ('plaza', 'small square before the palace', SQUARE, [(-25.5, -34.), (-43., -18.2), (-49., -20.5), (-44.5, -27.), (-50.5, -34.5), (-60., -42.), (-50., -55.3)]),
         ('lawn', 'bed on the square, right', {}, [(-30.2, -33.2), (-38.6, -25.5), (-41., -28.4), (-33.6, -36.)]),
         ('lawn', 'bed on the square, left', {}, [(-37., -39.4), (-44., -33.6), (-48.6, -38.), (-42.6, -45.)])]
trees = [('plane', x, y) for x, y in ((-31.6, -32.9), (-36., -29.2), (-39.4, -27.), (-39.4, -39.2), (-44.6, -37.2))] + [('bush', x, y) for x, y in ((-33.8, -33.6), (-38.4, -28.8), (-42.2, -41.8), (-42., -36.2))]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
