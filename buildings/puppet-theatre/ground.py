"""Writes ground.json: what lies flat round the theatre and what grows there. python3 puppet-theatre/ground.py
Lawns, ways and the kerb of the avenue by OpenStreetMap (ODbL, only read: ways 220915362, 360221019, 360221023, 360221024, 360221784, 1558855505); the colour of the paving and the strips of
lawn at the wall after photographs of 2013 and 2014, the trees behind the house after those of 2013 to 2015, their places to about 4 m."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [-282.4, -334.8, -20.8], 143.8, (-14.6, -33.4, 30.1, 20.)
PALE = dict(paving='setts', rgb=[186, 180, 168])
areas = [('plaza', 'paving of the park before and beside the theatre', PALE, [(-29., -34.3), (28., -33.5), (42., -32.3), (52., -27.6), (60., -22.6), (66., -17.), (76., -8.), (92., 8.), (92., 24.), (60., 30.), (30., 40.), (15., 38.), (2., 27.), (-6., 25.), (-13.6, 25.), (-29., 20.)]),
         ('lawn', 'lawn left of the theatre and behind it', {}, [(-14., -9.), (-24., -9.), (-25., 63.), (-14., 63.), (-14., 58.), (-7., 58.), (-6., 16.), (-3.4, 16.), (-3.4, 14.), (-8., 15.), (-8., 3.), (-14., 3.)]),
         ('lawn', 'lawn between the ways, right', {}, [(28., 31.), (25., 25.), (23., 18.), (25., 4.), (30., -4.), (38., -9.), (45., -11.), (54., -11.), (63., -7.), (90., 19.), (90., 55.), (33., 34.)]),
         ('lawn', 'lawn behind, right', {}, [(35., 62.), (35., 57.), (2., 56.), (2., 27.), (15., 26.), (17., 39.), (88., 65.5), (88., 79.)]),
         ('lawn', 'strip at the wall, front left', {}, [(-15.8, -21.8), (-3.6, -21.8), (-3.6, -19.), (-13.7, -18.4), (-13.7, -10.), (-15.8, -10.)]),
         ('lawn', 'strip at the wall, front right', {}, [(8.9, -21.8), (16.3, -21.8), (16.3, -10.6), (13.9, -10.6), (13.9, -18.4), (8.9, -19.)]),
         ('lawn', 'strip at the wall, right', {}, [(13.8, .2), (16.3, .2), (16.3, 5.2), (14., 5.2), (14., 16.), (11.9, 16.), (11.9, 5.1), (13.8, 5.)])]
trees = [('plane', x, y) for x, y in ((-20., -12.), (-22., 1.), (-19.5, 14.), (-11., 27.), (27.5, 12.), (34., -1.), (46., -5.))]
trees += [('pine', x, y) for x, y in ((-18., 32.), (-10., 44.), (8., 33.), (20., 48.), (38., 22.), (52., 6.), (60., 20.))] + [('cypress', x, y) for x, y in ((27.5, 3.), (31., 27.), (6., 45.))] + [('bush', x, y) for x, y in ((26., 7.5), (29., -1.5), (33.5, -5.), (39., -7.5), (47., -9.3), (55., -9.), (-23., -7.4), (-17.5, -7.4))]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
