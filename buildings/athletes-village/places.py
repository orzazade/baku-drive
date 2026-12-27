"""Where the thirteen blocks stand: name -> (model, x, y, turn in degrees against the clock, way on the street map).
x, y and turn belong to the zero of the model: middle of the front wall, at the pavement. Found by laying the outlines on the street map: README.md."""
from math import sin, cos, radians
import json, os
MAP = {  # middle of the front of the outline on the map
    'VillageCorner1': ('VillageCorner', 6136.97, 5742.71, -150.70, 356876931), 'VillageCorner2': ('VillageCorner', 5846.68, 5438.33, 30.78, 356876926), 'VillageCorner3': ('VillageCorner', 6196.09, 5646.00, 29.69, 356876929), 'VillageCorner4': ('VillageCorner', 5786.50, 5535.86, -150.69, 356876934),
    'VillageCourt1': ('VillageCourt', 5828.16, 5703.72, -150.90, 356876949), 'VillageCourt2': ('VillageCourt', 5996.40, 5803.47, -150.90, 356876951), 'VillageCourt3': ('VillageCourt', 5954.39, 5512.01, 31.06, 356876954), 'VillageCourt4': ('VillageCourt', 5963.50, 5632.23, 31.05, 356876956), 'VillageCourt5': ('VillageCourt', 6076.93, 5587.76, 31.05, 356876959),
    'VillageTower1': ('VillageTower', 6117.74, 5810.57, 29.79, 356876940), 'VillageTower2': ('VillageTower', 5866.75, 5610.65, -150.22, 356876942), 'VillageTower3': ('VillageTower', 6049.80, 5691.62, 29.78, 356876944), 'VillageTower4': ('VillageTower', 5928.11, 5729.90, 29.78, 356876947)}
TURNED = ('VillageTower1', 'VillageTower2', 'VillageTower4')          # the map says nothing about which long side is the front: these look the other way
LEDGE, DEEP = .40, 25.84             # the map draws the ledges, the zero of the model is on the wall; depth of a tower on the map


def place(name):
    kind, x, y, t, way = MAP[name]; back = LEDGE
    if name in TURNED: back, t = DEEP - LEDGE, t + 180.
    c, s = cos(radians(MAP[name][3])), sin(radians(MAP[name][3])); t = (t + 180.) % 360. - 180.; return kind, round(x - s*back, 2), round(y + c*back, 2), round(t, 2), way


if __name__ == '__main__':
    for n in MAP: print('| %s | %s | %.2f | %.2f | %.2f | %d |' % (n, *place(n)))
