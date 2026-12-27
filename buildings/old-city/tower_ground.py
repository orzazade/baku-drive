"""Writes ../maiden-tower/ground.json: what lies flat and what grows round the tower, for the map (ROUND2.md). In metres of the game (x east, y north), see land.py.
python3 tower_ground.py          The outlines follow OpenStreetMap (ODbL), the trees the photographs. Nothing lies over the sunken court of ../old-bazaar."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
def degrees(x, y): return [round(40.37 + y/111041.76, 7), round(49.8425 + x/84931.25, 7)]
SETT, DARK, SLAB, WAY = (150, 138, 122), (128, 124, 114), (196, 184, 164), (176, 166, 148)
AREAS = [
    ('plaza', 'square west of the tower', 'setts', SETT, [(-500.7, -454.2), (-494.5, -458), (-475.9, -447.7), (-469.7, -439.2), (-472, -436), (-480, -432), (-484, -434.3), (-493.6, -429.2), (-495.2, -426.9), (-501.9, -438.9), (-500.5, -441.3)]),
    ('plaza', 'pale rock and slabs before the door', 'slab', SLAB, [(-480, -432), (-472, -436), (-469.7, -439.2), (-458.2, -445.1), (-452.2, -438.7), (-441, -434.5), (-440, -430), (-449, -417.5), (-455.5, -414), (-462.8, -414), (-463.6, -427.4), (-474, -422)]),
    ('plaza', 'path beside the ruins', 'setts', DARK, [(-462.8, -414), (-466.5, -403.4), (-473, -392.5), (-467, -391.7), (-464.6, -393.6), (-456, -400.2), (-455.5, -414)]),
    ('plaza', 'street north of the small park', 'setts', DARK, [(-473, -392.5), (-449, -372.2), (-446.2, -375), (-445.6, -378.8), (-464.6, -393.6), (-467, -391.7)]),
    ('plaza', 'street east of the small park', 'setts', DARK, [(-446.2, -375), (-442.6, -372.3), (-419, -407), (-411, -418.5), (-414.5, -419.5), (-423.4, -411), (-445.6, -378.8)]),
    ('plaza', 'lane behind the old walls', 'setts', DARK, [(-432.1, -418.5), (-423.4, -411), (-414.5, -419.5), (-415.3, -424.5), (-414.5, -427.2), (-418.8, -431.9), (-431.3, -434.8), (-430, -430), (-440, -421), (-449, -417.5), (-455.5, -414), (-456, -400.2)]),
    ('plaza', 'way from the tower to the steps', 'slab', WAY, [(-452.2, -438.7), (-450.5, -437), (-436.8, -442.2), (-414.5, -455.3), (-391.7, -468.4), (-393.2, -474.6), (-420, -458), (-435.4, -449.3)]),
    ('plaza', 'yard beside the inn', 'slab', SETT, [(-494.5, -458), (-475.9, -447.7), (-457.9, -470.4), (-453.2, -477.9), (-471.7, -489.2), (-488.5, -466.8)]),
    ('lawn', 'lawn south-west of the way', None, None, [(-475.9, -447.7), (-469.7, -439.2), (-458.2, -445.1), (-452.2, -438.7), (-435.4, -449.3), (-434.3, -454.4), (-457.9, -470.4)]),
    ('lawn', 'lawn on the sea side', None, None, [(-431.3, -434.8), (-418.8, -431.9), (-414.5, -427.2), (-415.3, -422.7), (-413.6, -419.2), (-398.4, -422.5), (-400, -434), (-414.5, -455.3), (-436.8, -442.2), (-434.3, -438.5)]),
    ('lawn', 'small park above the lane', None, None, [(-464.6, -393.6), (-445.6, -378.8), (-423.4, -411), (-432.1, -418.5)]),
    ('lawn', 'lawn with the round flower bed by the avenue', None, None, [(-440.7, -480), (-421.6, -468.4), (-405.6, -485.1), (-422.3, -500.2), (-457.2, -519.1), (-466.8, -508.6)])]
TREES = {'olive': [(-461.5, -463.5), (-457.2, -466.4), (-452.6, -463.8), (-448, -460.6), (-443.6, -457.8), (-439.6, -454.6), (-456.4, -449.6), (-409.6, -426.6), (-404.6, -429.8)],
         'oleander': [(-424.5, -446.2), (-417.5, -450.4), (-446.4, -446.4)], 'bush': [(-440.6, -450.2), (-429.4, -439.2), (-433, -437.4), (-464.8, -446.6), (-411.6, -446.2)],
         'plane': [(-447.4, -386.6), (-438.6, -396.4), (-430.4, -408.4), (-452.8, -392.6)], 'cypress': [(-459.2, -397.6)], 'tree': [(-421.8, -437.6)]}
if __name__ == '__main__':
    d = dict(areas=[dict(kind=k, name=n, **(dict(paving=p, rgb=list(c)) if p else {}), outline=[degrees(*q) for q in o]) for k, n, p, c, o in AREAS], trees=[dict(kind=k, lat=degrees(*q)[0], lon=degrees(*q)[1]) for k, v in TREES.items() for q in v])
    json.dump(d, open(os.path.join(os.path.dirname(here), 'maiden-tower', 'ground.json'), 'w'), indent=1); print(len(d['areas']), 'areas', len(d['trees']), 'trees')
