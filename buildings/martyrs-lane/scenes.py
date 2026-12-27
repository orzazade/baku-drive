"""Scenes and eyes for view.py. The sun: (from x, from y, height), strength, colour, exposure."""
from math import sin, cos, radians
TERRACE = [(-60, -120, 60, 60, 0, (.50, .38, .24), .8)]
at = lambda deg, far, z=1.6: (far*sin(radians(deg)), -far*cos(radians(deg)), z)
fire = [('EternalFlame', 0, 0), ('EternalFlameFire', 0, 0)]
SCENES = {'flame': dict(pieces=fire, ground=TERRACE)}
VIEWS = {'towerwalk': ('flame', at(-3, 95), (0, 0, 10.6), 9.6, (829, 1245), ((-.6, -.5, 45), 3.4, (1, .95, .87), -.2)),
         'tower34': ('flame', at(59, 33), (.2, 0, 9.6), 31, (1000, 1400), ((-.5, -1.2, 38), 3.4, (1, .93, .84), -.1)),
         'towerclose': ('flame', at(1, 14, 1.7), (0, 0, 6.6), 52, (1000, 1380), ((-.35, -1, 40), 3.4, (1, .93, .84), -.1)),
         'foot': ('flame', (2.2, -7.5, 1.2), (1.8, -3.6, .3), 30, (1000, 600), ((-.35, -1, 40), 3.4, (1, .93, .84), -.1)),
         'burner': ('flame', (.2, -4.6, 1.55), (0, 0, .75), 60, (1280, 852), ((1, 1, 45), 3.4, (1, .95, .87), .6))}
row = [({'S': 'LaneWall', 'C': 'LaneWallClose', 'G': 'LaneWallGrass'}[s], i*8 + 4, 0) for i, s in enumerate('SSGCCSGCC')]; bench = [('BenchWall', i*4 + 2, -8.2, 180) for i in range(18)]; lamps = [('LaneLamp', i*12 + 5, -8.8, 90) for i in range(6)]
SCENES['lane'] = dict(pieces=row + bench + lamps + [('LaneWallEnd', 0, 0), ('LaneWallEnd', 72, 0), ('EternalFlame', -30, -4.5, 90), ('EternalFlameFire', -30, -4.5, 90), ('TerraceWall', 82, 8), ('TerracePier', 84, 8), ('LaneSteps', 92, 12)], ground=[(-4, -8, 76, -1.4, 0, (.24, .235, .225), .7), (-60, -60, -4, 60, 0, (.50, .38, .24), .8), (76, -40, 130, 60, 0, (.50, .38, .24), .8), (-4, -60, 76, -8.4, -.02, (.10, .13, .05), .9), (-4, 1.4, 76, 60, 1.8, (.10, .13, .05), .9)])
VIEWS['lanelong'] = ('lane', (70, -4.3, 1.6), (30, -3.6, 1.45), 53, (1280, 960), ((-.2, -1, 33), 3.6, (1, .95, .87), -.1))
VIEWS['lanewall'] = ('lane', (16.5, -3.2, 1.6), (22.5, 1., 1.35), 60, (1280, 960), ((.2, -1, 50), 2.6, (1, .97, .93), .1))
VIEWS['laneslabs'] = ('lane', (10.2, -1.25, 1.65), (10.2, 1., 1.2), 72, (1280, 960), ((.2, -1, 50), 2.2, (1, .97, .93), .2))
VIEWS['laneend'] = ('lane', (80, -3, 1.6), (90, 11, 1.4), 55, (1280, 800), ((-.6, -1, 40), 3.4, (1, .95, .87), -.1))
VIEWS['bench'] = ('lane', (22, -1.8, 1.6), (12, -9, .9), 50, (1280, 800), ((.2, -1, 40), 3.4, (1, .95, .87), -.1))
SCENES['turk'] = dict(pieces=[('TurkishMemorial', 0, 0)] + [(('FlagAzerbaijan', 'FlagTurkey')[i % 2], (i - 4.5)*1.55, 4.6 - .03*(i - 4.5)**2) for i in range(10)] + [('TurkishWall', x, 5.8, 0) for x in (-6, -2, 2, 6)] + [('TurkishWall', -9.6, y, 90) for y in (3, -1, -5, -9, -13)] + [('TurkishWall', 9.6, y, -90) for y in (3, -1, -5, -9, -13)], ground=[(-40, -60, 40, 60, 0, (.42, .33, .24), .8), (-3.2, -60, 3.2, -2.6, .004, (.30, .20, .165), .8)])
VIEWS['turk'] = ('turk', (.5, -13.5, 1.6), (.35, 0, 3.2), 56, (1280, 960), ((-.6, -1, 35), 2.4, (1, .97, .93), 0))
VIEWS['turkclose'] = ('turk', (.7, -10.2, 1.6), (.4, 0, 2.9), 58, (1280, 882), ((.9, -.6, 45), 3.6, (1, .95, .87), -.1))
SCENES['brit'] = dict(pieces=[('BritishMemorial', 0, 0)], ground=[(-40, -60, 40, 60, 0, (.42, .39, .34), .8)])
VIEWS['brit'] = ('brit', (.45, -4.6, 1.5), (0, 0, 1.12), 50, (1280, 960), ((-.6, -1, 60), 1.6, (1, .97, .93), .1))
SCENES['sign'] = dict(pieces=[('AlleySign', 0, 0), ('TorchColumn', -9, 4), ('TorchFire', -9, 4), ('FlagAzerbaijan', -5, 3)], ground=[(-40, -60, 40, 60, 0, (.60, .54, .44), .8)])
VIEWS['sign'] = ('sign', (.2, -8.5, 1.6), (0, 0, 1.55), 46, (1280, 700), ((-.2, -1, 55), 2.6, (1, .97, .9), -.1))
CITY = [(-60, -120, 60, 60, 0, (.36, .34, .31), .8)]
SCENES['khojaly'] = dict(pieces=[('KhojalyMother', 0, 0)], ground=CITY); SCENES['jan'] = dict(pieces=[('JanuaryGroup', 0, 0), ('JanuaryWall', -3, 2.2), ('JanuaryWall', 3, 2.2)], ground=CITY); SCENES['tesla'] = dict(pieces=[('TeslaMonument', 0, 0)], ground=CITY)
VIEWS['khojaly'] = ('khojaly', (-6.4, -6.9, 1.6), (.2, 0, 5.6), 40, (1280, 1707), ((-1, -.25, 48), 3.6, (1, .95, .87), -.1))
VIEWS['khofront'] = ('khojaly', (1.5, -11, 1.6), (0, 0, 4.3), 48, (1000, 1200), ((-.4, -1, 48), 3.6, (1, .95, .87), -.1))
VIEWS['jan'] = ('jan', (-.1, -10.5, 1.6), (.1, 0, 3.75), 28, (1280, 1707), ((-.7, -1, 35), 3.4, (1, .95, .87), -.1))
VIEWS['tesla'] = ('tesla', (-.4, -14.7, 1.9), (-.35, 0, 2.4), 41, (1280, 782), ((-.2, -1, 70), 1.4, (1, .97, .93), .2))
SCENES['gorgud'] = dict(pieces=[('GorgudBook', 0, 0)], ground=CITY); VIEWS['gorgud'] = ('gorgud', (.2, -16.6, 1.35), (.0, 0, 3.75), 52, (1400, 880), ((-.5, -1, 60), 1.2, (1, .97, .94), .25))
