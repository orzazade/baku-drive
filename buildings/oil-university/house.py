"""The whole university, part by part."""
import blockhouse as b, station, old_house, yards
from shape import *
RAIN = ((SOFFIT, 1.6), (BELT[0], 1.3), (DENTIL[0], 1.2), (BELT12[0], 1.0), (CROWN[0], 1.2), (BELT34[0], .9))
PARTS = {'station': station.front, 'avenue': old_house.front, 'street': yards.street, 'yards': yards.yards, 'roofs': yards.roofs, 'cores': yards.cores}


def build(parts=None):
    b.dress(CREAM, ((1., .40), (.97, .24), (1.03, .22), (.94, .07), (1.05, .07)), .012, 1935, .72)
    for k, f in PARTS.items():
        if not parts or k in parts: f()


def hull(): [q.hull() for q in (station, old_house, yards)]
