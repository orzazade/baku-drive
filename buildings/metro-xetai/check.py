"""Is Xetai.glb good enough for the game, and does the station close? The tests are those of metro/check.py, the numbers those of Şah İsmayıl Xətai.
nice blender -b --factory-startup --python-exit-code 1 -P metro-xetai/check.py -- <dir>/Metro.glb,<dir>/Xetai.glb [spoil=hole|twin|many|cut|light|door|name|end|spot|swap|round]     ends with 1 if anything is wrong"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
import pylon_check

J = lambda *q: [('Xetai' + a, 1, 'Xetai' + b, 0) for a, b in q]
pylon_check.main(HERE, 'Xetai', 'XetaiBay', J(('Bay', 'Bay'), ('Bay', 'Middle'), ('Middle', 'Bay'), ('EndEscalators', 'Bay'), ('Bay', 'EndArt'), ('Side', 'Side'), ('Wall', 'Wall'), ('Edge', 'Edge'), ('SlopeFoot', 'Slope'), ('Slope', 'Slope'), ('Slope', 'Arrive'), ('Arrive', 'SlopeHead')),
                 (14.625, 58.125), {'street': 5335900355, 'street 2': 11944792880}, flat=('XetaiName', 'XetaiMap'), screens=('XetaiScreen', 'XetaiScreen2'))
