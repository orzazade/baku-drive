"""The ground round the City Hall for the map: python3 ground.py writes ground.json. Metres in the axes of the model. Beds and trees after the photographs of 2024 and the one from above
(BBMM_Baku_P1090270), the park at the metro, streets and footpaths after OpenStreetMap (ODbL)."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot
GREY, RED = {'paving': 'brick', 'rgb': [128, 126, 124]}, {'paving': 'brick', 'rgb': [134, 104, 94]}
areas = [
    ('lawn', 'bed before the right wing', {}, [(8.2, -38.9), (39.75, -38.9), (39.75, -28.4), (12.6, -28.4), (12.6, -32.6), (8.2, -32.6)]),
    ('lawn', 'bed before the left wing', {}, [(-6.4, -38.9), (-39.75, -38.9), (-39.75, -28.4), (-10.8, -28.4), (-10.8, -32.6), (-6.4, -32.6)]),
    ('plaza', 'under the porch and beside it', {'paving': 'slab', 'rgb': [150, 145, 136]}, [(-6.4, -32.6), (-6.4, -38.9), (-7.5, -40.4), (9.3, -40.4), (8.2, -38.9), (8.2, -32.6)]),
    ('plaza', 'kerb before the right bed', RED, [(9.3, -40.4), (8.2, -38.9), (39.75, -38.9), (39.75, -40.4)]),
    ('plaza', 'kerb before the left bed', RED, [(-7.5, -40.4), (-6.4, -38.9), (-39.75, -38.9), (-39.75, -40.4)]),
    ('plaza', 'pavement on the right side', RED, [(39.75, -40.4), (43.0, -40.4), (42.0, 26.0), (39.75, 26.0)]),
    ('plaza', 'pavement across the street, behind the black railing', GREY, [(-19.0, -58.0), (47.0, -58.0), (59.0, -58.2), (59.0, -63.2), (-19.0, -62.4)]),
    ('lawn', 'park at the metro', {}, [(52.0, -32.9), (62.8, -33.0), (62.9, -29.1), (64.8, -27.1), (67.2, -26.2), (70.5, -26.6), (71.7, 6.0), (68.0, 19.1), (55.5, 14.3), (53.0, 11.7), (51.3, 6.0)]),
    ('asphalt', 'yard between the wings', {}, [(-19.0, 10.5), (-7.5, 6.0), (13.5, 6.0), (17.4, 3.0), (17.4, 25.5), (-19.0, 30.5)]),
]
trees = [('cone', 21.8, -32.0), ('tree', 28.0, -34.6), ('cone', 33.4, -31.6), ('olive', 17.6, -34.6), ('cone', -20.4, -32.0), ('tree', -27.0, -34.4), ('cone', -33.6, -31.6), ('olive', -15.2, -34.4)]
trees += [('plane', x, -59.7) for x in (-14.5, -6.0, 3.5, 12.0, 21.5, 30.0, 39.5)]          # the old plane trees across the street
trees += [('palm', 55.5, -27.0), ('palm', 58.5, -23.5), ('plane', 65.5, -20.0), ('tree', 57.0, -14.0), ('plane', 64.0, -8.0), ('tree', 56.0, -3.0), ('acacia', 66.0, 3.0), ('tree', 58.5, 7.0), ('acacia', 65.0, 13.0)] + [('bush', x, -31.8) for x in (53.5, 55.2, 56.9, 58.6, 60.3)]
if __name__ == '__main__': plot.write('CityHall', here, areas, trees)
