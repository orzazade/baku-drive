"""The ground round the Nizami Museum for the map: python3 ground.py writes ground.json. Metres in the axes of the model. Paving after the photographs of 2015, 2019 and 2024; the garden, its rows of
trees and the streets after OpenStreetMap (ODbL). Later areas lie on earlier ones: a frame is a red outline with the paving laid on its middle again."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot
GRANITE, RED, DARK = {'paving': 'granite', 'rgb': [150, 145, 139]}, {'paving': 'slab', 'rgb': [118, 78, 70]}, {'paving': 'slab', 'rgb': [74, 71, 70]}
STREET, PALE = {'paving': 'brick', 'rgb': [130, 127, 122]}, {'paving': 'slab', 'rgb': [160, 152, 140]}


def eight(x0, x1, y0, y1, cut): return [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut)]
def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def frame(name, x0, x1, y0, y1):
    out = []
    for i, (o, more) in enumerate(((0., RED), (.34, GRANITE), (.95, DARK), (1.13, GRANITE))): out.append(('plaza', f'{name}, {("red band", "paving", "dark line", "paving")[i]}', more, eight(x0 + o, x1 - o, y0 + o, y1 - o, 1.7 - o*.5)))
    return out


areas = [
    ('plaza', 'the square before the museum', GRANITE, box(-24.9, 24.9, -34.7, -24.6)),
    ('plaza', 'red band along the wall', RED, box(-24.9, 24.9, -25.35, -25.0)),
    *frame('frame left', -22.4, -9.0, -32.0, -26.0), *frame('frame middle', -7.6, 7.6, -32.0, -26.0), *frame('frame right', 9.0, 22.4, -32.0, -26.0),
    ('plaza', 'west side, waves', {'paving': 'waves', 'rgb': [168, 162, 154]}, box(-48.0, -24.9, -34.7, 31.0)),
    ('plaza', 'east side, wide paved street', STREET, box(24.9, 39.2, -47.0, 24.0)),
    ('plaza', 'narrow street behind', STREET, box(-24.9, 39.2, 24.0, 35.0)),
    ('plaza', 'Nizami garden, middle way', PALE, box(-13.7, 5.4, -76.0, -36.5)),
    ('lawn', 'Nizami garden, left', {}, box(-26.0, -14.1, -76.0, -34.9)),
    ('lawn', 'Nizami garden, right', {}, box(5.9, 19.4, -76.0, -34.9)),
    ('plaza', 'walk east of the garden', STREET, box(19.4, 24.9, -76.0, -34.7)),
]
trees = [('plane', -13.3 - .9, y) for y in (-39.9, -46.2, -52.5, -59.3, -65.9)] + [('plane', 4.6 + 1.4, y) for y in (-40.7, -46.3, -52.4, -58.9, -65.7)] + [('plane', 17.6, -41.1), ('plane', 17.6, -59.1)]
trees += [('plane', -29.5, y) for y in (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0)] + [('tree', -27.6, 26.5), ('tree', -17.4, 27.2), ('tree', 29.1, 31.1)]
trees += [('bush', x + .4, -36.0) for x in range(-25, -14)] + [('bush', x + .5, -36.0) for x in range(6, 19)] + [('bush', x + .4, -50.0) for x in range(-25, -15, 2)] + [('bush', x + .5, -50.0) for x in range(7, 17, 2)]
if __name__ == '__main__': plot.write('NizamiMuseum', here, areas, trees)
