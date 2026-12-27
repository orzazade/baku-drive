"""Stills of the Old City by day, from the height of a person: the same eyes before and after its houses change. FILM=oldcity for shots.py; no film is cut from it."""
import json, math
import roads
from shots import *

STREETS = json.load(open(roads.ROOT + '/target/city/city.json'))['streets']
DAY = dict(clock=9.5, args=['-BakuEmpty', '-BakuStart=-508 -470 -15 -470 -445'], shake=0)
def height(x, y):
    """The ground there: the height of the nearest point of a street."""
    return min((math.dist(p[:2], (x, y)), p[2]) for s in STREETS for p in s['line'] if abs(p[0] - x) < 60 and abs(p[1] - y) < 60)[1]
def eye(name, a, b, up=0.0, wide=70):
    """Stands at a, 1.7 m over the street, and looks at b; `up`: how far over the eye."""
    z = height(*a) + 1.7; key = [*a, z, *b, z + up, wide]
    shot(name, .4, [[0, *key], [1, *key]], **DAY)

eye('o1_tower', (-509.5, -471.5), (-449, -428), 9)            # the tower from the square, where the tourists stand
eye('o2_sea', (-425, -497), (-449, -428), 11)                 # from the garden on the side of the sea
eye('o3_back', (-458, -372), (-449, -428), 9)                 # down Gulle Street
eye('o4_zeynalli', (-566, -518), (-530, -486), 1)             # Asaf Zeynalli Street, the way everybody comes in
eye('o5_gala', (-560, -500), (-575, -440), 2)                 # into the middle
eye('o6_efendi', (-640, -421), (-690, -436), 2)               # a lane by the palace
eye('o7_sabir', (-571, -230), (-572, -300), 2)                # the lane at the north wall
