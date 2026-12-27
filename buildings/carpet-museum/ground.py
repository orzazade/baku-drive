"""Paving, flat lawns and trees round the museum for the map: python3 ground.py writes ground.json. Metres in the axes of the model. From the solved photographs, the lawns at the avenue and behind
from OpenStreetMap (ODbL). The two lawns before the building climb, so the model brings their surface and kerbs; they stand here too, flat, because this file wins over the lawns of the map."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import plot
SLATE = {'paving': 'granite', 'rgb': [118, 128, 142]}          # slabs of dark blue-grey stone, 1.2 x 0.6 m, pale joints
areas = [
    ('plaza', 'before the entrance and along the lawns', SLATE, [(-124, 56), (72, 57), (76, 20), (76, -26), (58.3, -26), (58.3, 2.6), (63.6, 2.6), (65.7, 15), (64.6, 28), (63.8, 39.1), (16.4, 39.1), (16.4, 24.1), (11.2, 24.1), (11.2, 38.4), (-25.5, 38.4), (-24.7, 19), (-19.4, 13.1), (-19.4, 9), (-39, 9), (-39, 11.4), (-59, 12.2), (-58.3, 5), (-58.3, -24), (-68.5, -24), (-70.5, 3.4), (-116, -1.6), (-121, 6), (-124, 30)]),
    ('lawn', 'before the terrace (the model brings the climbing surface)', {}, [(-25.3, 38.2), (-24.5, 19), (-19.4, 13.2), (-19.4, 9), (11.2, 9), (11.2, 38.2)]),
    ('lawn', 'before the pavilion and round the flap (the model brings the climbing surface)', {}, [(16.4, 39), (16.4, 2.6), (63.4, 2.6), (65.5, 15), (64.4, 28), (63.6, 39)]),
    ('lawn', 'at the avenue, with the palm bed', {}, [(-121.5, 36.5), (-119.5, 31), (-112.5, 22.5), (-105.5, 14.5), (-90, 9), (-72.6, 11), (-72.4, 38.5)]),
    ('lawn', 'under the pines', {}, [(-116.3, -2), (-71.1, 3), (-69.3, -33), (-1.3, -31), (-.3, -61), (-79.3, -66), (-117.8, -15.5), (-121.3, -7.7)]),
    ('lawn', 'strip along the back wall', {}, [(-58, -23.5), (30, -23.5), (30, -26.3), (-58, -26.3)]),
    ('lawn', 'strip along the back wall, east', {}, [(39, -23.5), (57.8, -23.5), (57.8, -26.3), (39, -26.3)]),
    ('asphalt', 'way behind', {}, [(-60, -26.4), (76, -26.4), (76, -30.2), (-60, -30.2)]),
    ('lawn', 'behind the way', {}, [(16.7, -30.4), (18.3, -61), (73.2, -59.5), (71.4, -30.4)]),
]
pines = [(-73.5, -3.5), (-79, -2.8), (-67.1, -13.6), (-72.2, -13.4), (-76.5, -9), (-84, -8), (-89, -4.5), (-95, -11), (-101, -5), (-106.5, -12), (-81, -18.5), (-90, -20), (-74, -23), (-98, -23), (-86, -30), (-73.5, -31.5)]          # umbrella pines, crowns 5 to 7 m up, close together
trees = [('pine', *p) for p in pines] + [('palm', *p) for p in ((-90.6, 22.3), (-88.2, 20.2), (-86.2, 22.6), (-91.6, 19.9), (-85., 19.6))] + [('plane', 53.4, 33.2)] + [('olive', *p) for p in ((-79.5, -35.5), (-70.2, -27.5), (-104.5, -27.))]
trees += [('tree', *p) for p in ((27., 57.), (-9., 58.), (-48., 58.), (74.5, 34.), (75., 4.), (40., -34.), (24., -35.))] + [('pine', *p) for p in ((8., -35.), (-14., -37.), (-37., -36.), (62., -34.))]
if __name__ == '__main__': plot.write('CarpetMuseum', here, areas, trees)
