"""The ground of a building, written and looked at. write() is plot.write for buildings that have no box (or no entry at all) in first-outlines.json: it takes place, turn and box itself,
and trees that stand on a raised court of the model carry their height ("up"). show() lays a finished ground.json under the model in the test pictures, with the trees of trees/ on it,
so that one sees what the driver will see. In a view.py: `ground = lambda plain: yard.show(plain, here, AT, TURN)`; trees=<Trees.glb from trees/build.py> on the command line plants them."""
import json, os, sys
import onmap

LOOKS = {'waves': (.30, .27, .22), 'setts': (.17, .165, .155), 'granite': (.24, .24, .24), 'hexagon': (.25, .24, .22), 'check': (.28, .26, .23), 'brick': (.26, .15, .10), 'slab': (.33, .31, .27), 'tar': (.07, .07, .072)}          # light sent back, linear, guessed
MESH = {'pine': ('EldarPineA', 'EldarPineC'), 'olive': ('OliveA', 'OliveB'), 'plane': ('PlaneA', 'PlaneB'), 'mulberry': ('MulberryA',), 'acacia': ('AcaciaA',), 'cypress': ('CypressA', 'CypressB'), 'cone': ('CypressB',), 'palm': ('PalmA', 'PalmB'), 'oleander': ('Oleander',), 'bush': ('BushRound', 'BushCloud'), 'tree': ('AcaciaA',)}


def write(folder, at, turn, box, areas, trees, most=80.):
    """at, turn: as in first-outlines.json. box: (x0, y0, x1, y1), the 80 m are counted from it. areas: (kind, name, extra as a dict, [(x, y), ...]); trees: (kind, x, y) or (kind, x, y, up)."""
    there = onmap.frame(at, turn)[1]; x0, y0, x1, y1 = box
    for _, n, _, line in areas: far = max(max(x0 - x, x - x1, y0 - y, y - y1) for x, y in line); assert far <= most, f'{n}: the outline reaches {far:.0f} m from the building, {most:.0f} is the most'
    A = [{'kind': a, 'name': n, **more, 'outline': [there(*p) for p in line]} for a, n, more, line in areas]; T = [dict(zip(('kind', 'lat', 'lon', 'up'), (a, *there(x, y), *up))) for a, x, y, *up in trees]
    row = lambda q: '  ' + json.dumps(q, ensure_ascii=False); f = os.path.join(folder, 'ground.json')
    with open(f, 'w') as g: g.write('{"areas": [\n' + ',\n'.join(map(row, A)) + '],\n "trees": [\n' + ',\n'.join(map(row, T)) + ']}\n')
    print(f, len(A), 'areas', len(T), 'trees')


def show(plain, folder, at, turn, level=-.05, under=(.12, .115, .10), hole=None):
    """Lays ground.json: every area a hair above the one before it. hole: an outline left out of the land, for a basin."""
    import bpy, random
    here = onmap.frame(at, turn)[0]; d = json.load(open(os.path.join(folder, 'ground.json'))); r = random.Random(4); lin = lambda v: (v/255/12.92 if v/255 <= .04045 else ((v/255 + .055)/1.055)**2.4)
    def flat(name, P, z, col, rough):
        me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in P], [], [tuple(range(len(P)))]); me.materials.append(plain(name, col, rough)); bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
    if hole:
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        R = [[(-900, -900), (900, -900), (900, 900), (-900, 900)], [tuple(p) for p in hole]]; me = bpy.data.meshes.new('land'); me.from_pydata([(*p, level - .02) for q in R for p in q], [], [tuple(f) for f in tessellate_polygon([[Vector((*p, 0.)) for p in q] for q in R])]); me.materials.append(plain('land', under, .9)); bpy.context.scene.collection.objects.link(bpy.data.objects.new('land', me))
    else: flat('land', [(-900, -900), (900, -900), (900, 900), (-900, 900)], level - .02, under, .9)
    for i, a in enumerate(d['areas']):
        col = {'lawn': (.055, .085, .022), 'asphalt': (.075, .075, .078)}.get(a['kind']) or (tuple(map(lin, a['rgb'])) if 'rgb' in a else LOOKS[a['paving']]); flat(a['name'], [here(*p) for p in a['outline']], level + .0004*i, col, .9 if a['kind'] == 'lawn' else .75)
    f = next((x[6:] for x in sys.argv if x.startswith('trees=')), None)
    if not f: return
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = {o.name.split('.')[0]: o for o in set(bpy.data.objects) - old}
    for t in d['trees']:
        o = new[r.choice(MESH[t['kind']])].copy(); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, r.uniform(0, 6.28)) if abs(new['PlaneA'].dimensions.z - 12.9) < 2 else (1.5708, 0, r.uniform(0, 6.28)); s = r.uniform(.85, 1.15); o.scale = (s, s, s); o.location = (*here(t['lat'], t['lon']), t.get('up', level)); bpy.context.scene.collection.objects.link(o)
    for o in new.values(): o.hide_render = True
