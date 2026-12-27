"""Test pictures from the spots of the photographs, each found from towers whose place is known.
flock /tmp/baku-heavy.lock nice blender -b --factory-startup -P highland-park/view.py -- <HighlandPark.glb> <out folder> <view ...> sky=/tmp/baku-ref/day.hdr [samples=48]"""
import sys, os, json
import numpy as np
from math import radians, sin, cos, tan, atan2, atan, hypot
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import bpy, view, shape as H
SOUTH = lambda way, high, strong=4.0, ev=-.25: ((*np.array(H.local(H.PLACE[0] + sin(radians(way)), H.PLACE[1] + cos(radians(way)))), high), strong, (1, .96, .9), ev)          # sun from a compass way


def photo(x, y, z, way, horizon, f, size, sun):
    """An eye that looks to the compass `way`; horizon: its row in the picture; f in pixels."""
    a = np.array(H.local(H.PLACE[0] + sin(radians(way)), H.PLACE[1] + cos(radians(way)))); return ((x, y, z, atan2(a[0], a[1]), atan((horizon - size[1]/2)/f), 0., f), size, (0, 0, *size), sun)


MORNING, NOON = SOUTH(120, 50), SOUTH(200, 60)
V = {'grey': photo(1.1, 33.6, 1.71, 202.8, 603, 1600, (2360, 1196), SOUTH(140, 55)), 'white': photo(-2., 33.5, 1.76, 312.6, 488, 840, (1340, 910), SOUTH(130, 50)), 'south': photo(-9.5, 1.5, 1.7, 193.6, 613, 1320, (1340, 865), MORNING),
     'stairs': photo(-2.8, -21.9, -4.7, 189.9, 573, 1000, (1340, 819), SOUTH(130, 45)), 'edge': photo(-22.2, 5.6, 1.75, 331.6, 520, 840, (1340, 892), SOUTH(130, 50)),
     'down': view.eye((-11.9, .3, 1.9), (3.5, -21., -4.6), 74, (1900, 700), SOUTH(200, 60, 2.2)), 'roof': view.eye((11.3, 74., 6.6), (-15., 44.5, 1.6), 38, (1800, 893), SOUTH(200, 60)), 'side': view.eye((66., -28., 1.4), (-4., 2., .6), 27, (1900, 841), SOUTH(190, 65)),
     'above': view.eye((-95., -120., 85.), (0., 15., -6.), 58, (1800, 1200), SOUTH(200, 50)), 'west': view.eye((60., -30., 34.), (10., 18., -2.), 60, (1800, 1100), SOUTH(230, 45)), 'foot': view.eye((-3., -112., -18.2), (0., -60., -8.), 62, (1600, 1000), SOUTH(150, 45)), 'plan': view.eye((.01, 30., 130.), (0., 30.2, 0.), 80, (1800, 1300), NOON), 'lamp': view.eye((-9., 43., 1.6), (-16., 47.6, 2.9), 62, (1000, 1100), SOUTH(150, 45)), 'cafe': view.eye((-6., 76., 1.7), (14., 84., 2.6), 75, (1600, 900), SOUTH(130, 45))}


def ground(plain):
    """The hill as it lies in the height map, a little under the pavings; simple trees stand where ground.json puts them."""
    X, Y = np.meshgrid(np.linspace(-120, 120, 121), np.linspace(-150, 170, 161)); Z = H_under(X, Y); v = np.stack([X, Y, Z], 2).reshape(-1, 3); i, j = np.meshgrid(np.arange(160), np.arange(120), indexing='ij'); q = (i*121 + j).ravel(); me = bpy.data.meshes.new('hill'); me.from_pydata(v.tolist(), [], np.stack([q, q + 1, q + 122, q + 121], 1).tolist()); o = bpy.data.objects.new('hill', me); bpy.context.scene.collection.objects.link(o); me.materials.append(plain('hill', (.085, .10, .045), .95))
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -66)); bpy.context.object.data.materials.append(plain('sea', (.10, .15, .19), .5)); g = os.path.join(here, 'ground.json')
    if not os.path.exists(g): return
    r = np.random.default_rng(3); leaf = {}
    for t in json.load(open(g))['trees']:
        x, y = H.local((t['lon'] - 49.8425)*84931.25, (t['lat'] - 40.37)*111041.76); z = t['up'] if 'up' in t else float(H_under(np.array(x), np.array(y))); w, h, c = dict(cypress=(1.1, 9., (.03, .055, .022)), pine=(3.2, 6.5, (.045, .075, .025)), bush=(.62, 1.0, (.09, .15, .03)), olive=(2.2, 4., (.10, .13, .07)), plane=(3., 7., (.09, .15, .035)), cone=(1.4, 5., (.04, .07, .03))).get(t['kind'], (2., 4., (.06, .1, .03)))
        k = r.uniform(.8, 1.2); m = leaf.setdefault(t['kind'], plain('leaf ' + t['kind'], c, .9)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y, z + h*k*(.5 if t['kind'] in ('bush', 'cypress', 'cone') else .72))); o = bpy.context.object; o.scale = (w*k, w*k, h*k*(.52 if t['kind'] in ('bush', 'cypress', 'cone') else .34)); o.data.materials.append(m); a = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); a *= r.uniform(.80, 1.12, (len(a), 1)); o.data.vertices.foreach_set('co', a.ravel())
        if t['kind'] in ('pine', 'plane', 'olive'): bpy.ops.mesh.primitive_cylinder_add(radius=.14*k, depth=h*k*.7, location=(x, y, z + h*k*.33)); bpy.context.object.data.materials.append(leaf.setdefault('bark', plain('bark', (.12, .08, .055), .9)))


def H_under(x, y):
    """Rough hill: level behind the terrace, falling along the stairs and to both sides."""
    ys = np.array([-150, -108, -51, -29, -19, 0, 30, 60, 170]); zs = np.array([-26, -19.8, -10.8, -6.7, -6.6, -5., -4.4, -3.4, -.6]); z = np.interp(y, ys, zs); east = np.clip((-x - 18)/60, 0, 1.4)*16; west = np.clip((x - 30)/60, 0, 1.2)*5; court = (x > 8) & (x < 30) & (y > -10) & (y < 27); z = np.where(court, np.minimum(z, -4.4), z); z = np.where((x > -9.5) & (x < 40) & (y > 63), -.25, z); z = z - east + west*(y > -60); return np.where((np.abs(x) < 17) & (y < 1), np.minimum(z, z - 1.6), z)


if __name__ == '__main__': view.main(V, ground)
