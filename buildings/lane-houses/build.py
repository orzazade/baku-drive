"""Lays one house of the lanes. The name of the file says which: nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/LaneRow05.glb
The houses carry no pictures: they share those of LaneKit.glb (materials of the same names), see README.md. `own` puts the pictures into the house itself. `list` prints the names, `table` writes their sizes into family.json for ../old-city/plan.py. For trials: quick, gpu=OPTIX"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'old-city')]
import lane, family
lane.COAT[0] = 'HeroCoat'
def kit():
    """One small slab of every material: the file that carries the pictures for all houses."""
    for i, k in enumerate(lane.LOOK):
        if k == 'HeroCarved': continue
        if k in ('HeroPane', 'HeroCarpet'): lane.m.put(k, [(i, 0, 0), (i + .8, 0, 0), (i + .8, 0, .8), (i, 0, .8)], [(0, -1, 0)]*4, [(0, 1, 2), (0, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 1, 1))
        else: lane.m.boxes([(i + .4, -.05, .4)], (.8, .1, .8), k, (.6, .6, .6), .01)
if __name__ == '__main__':
    out = [a[4:] for a in sys.argv if a.startswith('out=')]; name = os.path.splitext(os.path.basename(out[0]))[0] if out else ''
    if 'list' in sys.argv: print(' '.join(family.F)); sys.exit()
    if 'table' in sys.argv: import json; json.dump({k: [f['W'], f['D'], len(f['floors']), bool(f['free']), .15 + sum(f['floors']) + f['k'].get('parapet', .55), f['like']] for k, f in family.F.items()}, open(os.path.join(here, 'family.json'), 'w'), indent=0); sys.exit()
    if name == 'LaneKit': lane.finish(name, here, sys.argv, kit, lambda: family.shell(1., 1., 1.)); sys.exit()
    if name not in family.F: sys.exit(f'{name}? one of: ' + ', '.join(family.F))
    f = family.F[name]; lane.finish(name, here, [a for a in sys.argv if a != 'own'], lambda: family.lay(name), lambda: family.hull(name), wet=1.6, reach=1.4, bare='own' not in sys.argv, **f['how'])
