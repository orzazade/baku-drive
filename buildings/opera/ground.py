"""Writes ground.json: what lies flat round the theatre and what grows there. python3 opera/ground.py
Houses and the street for walkers by OpenStreetMap (ODbL, only read: ways 25403734, 177428532, 179120732, 179120748, 1502241317); slabs and trees after Commons photographs 008, 011, 052 (places to about 3 m)."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
AT, TURN, BOX = [241.2, 530.8, -10.8], -24., (-26.4, -34.4, 26.4, 26.6)
STREET, LANE = dict(paving='slab', rgb=[165, 152, 146]), dict(paving='slab', rgb=[128, 124, 118])
areas = [('plaza', 'Nizami street before the theatre', STREET, [(-73., -26.2), (-73., -52.8), (-42., -52.8), (-29.6, -55.), (68., -51.), (68., -27.), (35., -27.), (35., -22.6), (-26.6, -22.6), (-26.9, -27.6)]),
         ('plaza', 'lane behind the left gate', LANE, [(-26., -22.6), (-17.4, -22.6), (-17.4, 23.5), (-23., 23.5), (-23.6, 7.), (-27.6, 7.), (-28., -7.8), (-26., -8.)]),
         ('plaza', 'lane behind the right gate', LANE, [(17.4, -22.6), (35., -22.6), (35., -11.), (57., -11.), (57., 30.), (17.4, 30.)])]
trees = [('mulberry', -20.4, -19.5), ('mulberry', -21., -11.), ('palm', -22.6, -3.),                                                    # behind the left gate, as high as the brick
         ('cypress', 27., -44.), ('cypress', 46., -34.), ('cone', 38., -40.)] + [('plane', x, -46.5) for x in (34., 41., 48., 55., 62.)] + [('plane', x, -31.) for x in (54., 62.)] + [('plane', x, -47.5) for x in (-66., -58., -50.)]
if __name__ == '__main__': surround.write(here, AT, TURN, BOX, areas, trees)
