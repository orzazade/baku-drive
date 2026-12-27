"""Pictures of one house (views with the house's letter), or of the whole village from the spots where the photographers stood (views v...).
blender -b -t 5 --factory-startup -P view.py -- <VillageX.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
The village views take the three files that lie beside the given one."""
import sys, os
from math import radians
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from places import MAP, place
SIDE, SUN, GREY, BACK, HAZE = ((-.75, -.55, 42.), 5.2, (1, .97, .93), -.75), ((.45, -.9, 45.), 5.2, (1, .97, .93), -.75), ((.5, -.8, 50.), .5, (1, 1, 1), .1), ((.6, .8, 40.), 5.2, (1, .97, .93), -.75), ((.95, -.28, 35.), 4.6, (1, .92, .78), -.55)
E = view.eye; ZERO = (5996., 5640., 27.)          # middle of the village, metres of the map
# x, y, z, yaw, pitch, roll, focal length: found by the solver from corners of the houses in the photographs
SOLVED = {'v21': ((433.74, 108.37, 6.90, -2.1072, .0676, .0185, 1957.), (1340, 891), HAZE), 'v20': ((513.37, 95.72, 13.05, -1.6764, .1238, -.0183, 1564.1), (1340, 833), HAZE), 'v05': ((-116.23, -266.74, 3.29, -.1822, .2375, .0085, 390.9), (1024, 647), SUN)}
V = {k: ((*c[:7],), s, (0, 0, *s), sun) for k, (c, s, sun) in SOLVED.items()}
V |= {'vtop': E((330., -420., 260.), (0., 0., 10.), 52., (1800, 1200), SUN), 'vsq': E((-60., 60., 1.6), (60., 90., 22.), 90., (1500, 1000), SUN),
    'cfront': E((0., -92., 1.6), (0., 0., 25.), 74., (1500, 1200), SIDE), 'cstreet': E((-20., -40., 1.6), (4., 0., 9.), 80., (1800, 1100), SIDE), 'cdoor': E((6., -13., 1.6), (0., 0., 4.5), 74., (1500, 1200), SIDE), 'ccorner': E((62., -44., 1.6), (24., 6., 20.), 74., (1300, 1300), SUN), 'cback': E((8., 104., 1.6), (0., 30., 18.), 84., (1500, 1200), BACK), 'cabove': E((-90., -110., 95.), (0., 22., 22.), 46., (1600, 1300), SIDE), 'cbabove': E((80., 130., 95.), (0., 22., 22.), 46., (1600, 1300), BACK), 'cside': E((100., 10., 1.6), (38., 28., 20.), 74., (1500, 1200), SUN),
    'kfront': E((-8., -90., 1.6), (0., 0., 22.), 80., (1600, 1200), SUN), 'kstreet': E((26., -40., 1.6), (4., 0., 9.), 84., (1800, 1100), SUN), 'kdoor': E((5., -17., 1.6), (0., 0., 6.5), 76., (1500, 1300), SUN), 'kcorner': E((96., -34., 1.6), (42., 10., 20.), 66., (1300, 1300), SUN), 'kround': E((62., -14., 1.6), (46., 4., 9.), 74., (1300, 1300), SUN), 'kback': E((-14., 76., 1.6), (6., 21., 16.), 92., (1500, 1200), BACK), 'kabove': E((-90., -100., 90.), (0., 18., 20.), 52., (1600, 1300), SIDE), 'kbabove': E((80., 120., 90.), (0., 18., 20.), 52., (1600, 1300), BACK),
    'tfront': E((-10., -80., 1.6), (0., 0., 32.), 70., (1200, 1500), SUN), 'tcorner': E((-62., -36., 1.6), (-4., 6., 27.), 78., (1500, 1300), SIDE), 'tstreet': E((14., -30., 1.6), (0., 0., 9.), 84., (1700, 1100), SUN), 'tdoor': E((4., -12., 1.6), (0., 0., 4.), 74., (1500, 1200), SUN), 'tback': E((38., 72., 1.6), (0., 25., 30.), 70., (1200, 1500), BACK), 'tabove': E((-60., -80., 110.), (0., 12., 50.), 40., (1400, 1300), SIDE)}


def ground(plain):
    """A flat grey yard; for the village the other twelve blocks on their places."""
    import bpy
    from mathutils import Matrix
    names = [x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x]; glb, views = names[0], names[2:]
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.02)); floor = bpy.context.object; floor.data.materials.append(plain('paving', (.17, .17, .172), .8))
    if not any(k[0] == 'v' for k in views): return
    first = [o for o in bpy.data.objects if o.type == 'MESH' and o is not floor]; have = {os.path.basename(glb)[:-4]: first}; bases = {}
    for kind in {place(n)[0] for n in MAP} - set(have): old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(glb), kind + '.glb')); have[kind] = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']
    bpy.context.view_layer.update()
    for kind, obs in have.items(): bases[kind] = [(o, o.matrix_world.copy()) for o in obs]
    for n in MAP:
        kind, x, y, t, _ = place(n)
        for o, base in bases[kind]:
            c = o.copy(); c.parent = None; bpy.context.collection.objects.link(c); c.matrix_world = Matrix.Translation((x - ZERO[0], y - ZERO[1], 0.)) @ Matrix.Rotation(radians(t), 4, 'Z') @ base
    for obs in have.values():
        for o in obs: o.hide_render = True


if __name__ == '__main__': view.main(V, ground)
