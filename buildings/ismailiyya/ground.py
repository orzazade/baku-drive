"""Writes ground.json: what lies flat round the palace and what grows there. python3 ismailiyya/ground.py
Lawns of the park and its single trees by OpenStreetMap (ODbL, only read: ways 1414726932, 1414726933, 1414726936, 299424032, 25406086); pavement, court and the small trees in the
beds after photographs of 2015 to 2024. The hedges with their kerbs and the round steps are in the model (court.py)."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [-738., -175., 5.4], 154.8, (-21.6, -34.3, 35.8, 28.6)
SLAB = dict(paving='slab', rgb=[178, 171, 160])
areas = [('plaza', 'pavement along the street', SLAB, [(-26., -35.2), (48., -35.2), (48., -28.5), (-26., -28.5)]),
         ('plaza', 'pavement on the side of the park', SLAB, [(-26., -28.5), (-21.2, -28.5), (-19.8, 28.4), (-26., 28.4)]),
         ('plaza', 'court between the palace and the Institute of Manuscripts', SLAB, [(21.2, -28.5), (46., -28.5), (46., -9.), (44., -4.), (40., 9.), (30., 17.), (18.8, 17.), (21.2, -10.)]),
         ('lawn', 'Sabir park, lawn at the street', {}, [(-37., -22.), (-37., -8.), (-51., -8.), (-52., -14.), (-55., -16.), (-55., -21.)]),
         ('lawn', 'Sabir park, middle lawn', {}, [(-56., 6.), (-57., 10.), (-54., 13.), (-38., 13.), (-38., -3.), (-51., -3.), (-52., 2.), (-55., 4.)]),
         ('lawn', 'Sabir park, lawn at the old wall', {}, [(-34., 19.), (-34., 28.), (-95., 29.), (-94., 24.), (-83., 20.), (-71., 18.), (-66., 15.), (-59., 15.), (-53., 18.)])]
trees = [('plane', x, y) for x, y in ((-41., -13.), (-49., 23.), (-40., 23.), (-46., -16.), (-48., 6.), (-40.5, 9.), (-39.5, -20.))] + [('olive', x, y) for x, y in ((-16.4, -33.2), (-11.4, -33.3), (9.8, -33.2), (16.8, -33.3))] + [('mulberry', x, y) for x, y in ((27.4, -9.), (39., -17.), (36.5, -8.))]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
