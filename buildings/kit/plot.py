"""The ground of a building straight from first-outlines.json: write() looks up place and turn there and turns metres of the model into ground.json (ROUND2.md says what may be in it).
The numbers of the map come from place.py. The 80 m are counted from the box of the building here, not from its zero: a house of 120 m needs that."""
import json, os
import onmap
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = {'pine', 'olive', 'plane', 'mulberry', 'acacia', 'cypress', 'cone', 'palm', 'oleander', 'bush', 'tree'}


def write(name, folder, areas, trees, most=80.):
    """areas: (kind, name, extra as a dict, [(x, y), ...]); trees: (kind, x, y)."""
    k = json.load(open(os.path.join(here, 'first-outlines.json')))[name]; there = onmap.frame(k['at'], k['turn'])[1]; (x0, y0, _), (x1, y1, _) = k['box']
    far = max(max(x0 - x, x - x1, y0 - y, y - y1) for *_, line in areas for x, y in line); assert far <= most, f'an outline reaches {far:.0f} m from the building, {most:.0f} is the most'
    odd = {a for a, *_ in trees} - TREES; assert not odd, f'the game knows no tree called {odd}, only {sorted(TREES)}'
    out = {'areas': [{'kind': a, 'name': n, **more, 'outline': [there(*p) for p in line]} for a, n, more, line in areas], 'trees': [dict(zip(('kind', 'lat', 'lon'), (a, *there(x, y)))) for a, x, y in trees]}
    row = lambda q: '  ' + json.dumps(q, ensure_ascii=False); f = os.path.join(folder, 'ground.json')
    with open(f, 'w') as g: g.write('{"areas": [\n' + ',\n'.join(map(row, out['areas'])) + '],\n "trees": [\n' + ',\n'.join(map(row, out['trees'])) + ']}\n')
    print(f, len(areas), 'areas', len(trees), 'trees')
