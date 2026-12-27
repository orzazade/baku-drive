"""The ground round the Sabunchu station for the map: python3 ground.py writes ground.json. Metres in the axes of the model. Paving after the photographs of 2016, January 2022 and
December 2023; beds, footpaths and the crossing after OpenStreetMap (ODbL) of December 2026: the road that ran along the south side in 2019 is a walkers' square now."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot
BRICK, SETTS, KERB = {'paving': 'brick', 'rgb': [134, 131, 129]}, {'paving': 'setts', 'rgb': [112, 113, 116]}, {'paving': 'slab', 'rgb': [158, 153, 145]}
BEDS = [[(-41.1, -25.8), (-41.1, -30.0), (-5.5, -30.6), (-5.5, -26.4)], [(-1.9, -26.8), (-2.1, -30.8), (21.3, -31.8), (21.5, -27.9)], [(-41.6, -34.0), (-41.7, -38.1), (-6.1, -38.8), (-6.0, -34.6)], [(-1.9, -34.1), (-2.1, -38.1), (21.3, -39.1), (21.4, -35.2)]]
areas = [
    ('plaza', 'pavement before the house, small grey pavers', BRICK, [(-60.5, -23.4), (38, -24.4), (38, -6), (24, -6), (24, 8), (-22, 8), (-22, 12), (-41, 12), (-41, 42), (-60.5, 42)]),
    ('plaza', 'strip of pale slabs, one step down', KERB, [(-60.5, -23.4), (38, -24.4), (38, -25.4), (-60.5, -24.4)]),
    ('plaza', 'the square, setts', SETTS, [(-60.5, -24.4), (38, -25.4), (38, -42.6), (-24, -42.2), (-60.5, -41.6)]),
] + [('lawn', f'bed {i + 1} with clipped bushes', {}, b) for i, b in enumerate(BEDS)] + [('lawn', 'round the statue of Cabbarli', {}, [(-24.4, -42.6), (-24.4, -46.3), (-21.2, -46.4), (-21.3, -52.7), (-24.5, -52.6), (-24.6, -56.4), (-11.7, -56.6), (-11.5, -42.8)])]
hedge = lambda a, b, step=1.25: [('bush', a[0] + (b[0] - a[0])*t/n, a[1] + (b[1] - a[1])*t/n) for n in [max(1, round(abs(b[0] - a[0])/step))] for t in range(n + 1)]
trees = [('plane', -58.0, y) for y in (8., 14., 25., 32., 39.)] + [('acacia', 26.5, -10.0)] + hedge((-40.2, -26.6), (-6.4, -27.2)) + hedge((-1.2, -27.6), (20.6, -28.7)) + hedge((-40.6, -34.8), (-7.0, -35.4)) + hedge((-1.2, -34.9), (20.4, -36.0))
if __name__ == '__main__': plot.write('SabunchuStation', here, areas, trees)
