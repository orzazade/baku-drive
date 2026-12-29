"""Is Bakmil.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Bakmil.
nice blender -b --factory-startup --python-exit-code 1 -P metro-bakmil/check.py -- <dir>/Metro.glb,<dir>/Bakmil.glb [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from spots_check import main, grid

J = [(f'Bakmil{a}', 1, f'Bakmil{b}', 0) for a, b in (('Bay', 'Bay'), ('Gate', 'Bay'), ('Bay', 'Gate'), ('Edge', 'Edge'), ('Room', 'Room'), ('Room', 'RoomMid'), ('RoomMid', 'RoomFront'), ('RoomFront', 'RoomPath'), ('RoomPath', 'RoomGate'), ('RoomGate', 'Room'))]
OPEN = [((-20., -7.3, -2.), (122., -6.7, 5.)), ((-3., -7.3, -2.), (-.2, -2.4, 6.)), ((102.2, -7.3, -2.), (105., -2.4, 6.)), ((34., 13.2, -6.), (68., 13.6, 6.)), ((34., 10.5, -4.2), (68., 13.6, -3.4)), ((-20., -6.6, 4.6), (122., -2.7, 5.6)), *[((6*i + .5, 10.05, 0. if i == 8 else .35), (6*i + 5.5, 10.15, 3.7)) for i in range(17)]]          # through the clear roof and the windows to the street, under and over the panels, along the track, and from the outer stairs one looks out into the open
STAIRS = [(x, 11.7, z) for x, z in ((46.5, 1.65), (51., 1.65), (55.5, 1.65), (42., -.1), (60., -.1))]
main(HERE, 'BakmilBay', J, grid(np.arange(2., 102., 7.7), (-1.6, .4, 1.6)) + grid(np.arange(20., 83., 5.3), (3.7, 6.3, 8.9)) + [(63., 2.5, 1.65), (75., 2.5, 1.65), (51., 10.1, 1.65)] + STAIRS, flat=('BakmilName', 'BakmilExit'), screens=('BakmilName', 'BakmilExit'), extra=OPEN)
