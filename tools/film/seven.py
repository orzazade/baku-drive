"""The film "Seven" (SEVEN.md). FILM=seven QUICK=1 python3 tools/film/shots.py [names]"""
import json, math, os
import roads
from shots import along, ride
from shots import shot as plain

# Everybody keeps the paint of their car through the film: which of its kind it is in the map's list (`paint_lada`, `paint_sport`, `paint_black` show the first eight). A new load can change the order: look again.
PAINT = {'SovietSaloonOld': 1, 'SportSaloon': 0, 'BigOffroader': 0}      # white, blue, black
def shot(name, *what, story=None, **more):
    for one in (story or {}).get('cast', ()):
        one.setdefault('model', PAINT.get(one.get('wears'), 0))
        # Zaur's men drive without lamps until the hunt begins.
        if name in ('s2_black', 's2_wheel') and one['wears'] == 'BigOffroader': one['dark'] = True
    plain(name, *what, story=story, **more)

def way(points): return roads.route(points)
# Until the new cars are in the city another one stands in for them; NEWCARS=1 once they are.
STANDS_IN = {} if os.environ.get('NEWCARS') == '1' else {'SportSaloon': 'ExecutiveSaloon', 'CityBus': 'BigOffroader'}
def rides(points, goes, **more): return dict(wears='Voge', way=way(points), goes=goes, **more)
def away(at, toward): return ['-BakuStart=%.1f %.1f %.1f %.1f %.1f' % (*at, *toward)]      # the red car stands where nobody looks

# Murad on the blue Voge: down the ridge of Bayıl, the sea ahead.
RIDGE = [(-1158, -2403), (-981, -2520), (-837, -2673)]
HIDDEN = away((-1355, -2299, 140), (-1517, -2195))
shot('murad_side', 4, [[0, .6, -4.6, .75, .1, 0, .95, 46], [4, 1.6, -4.2, .70, .2, 0, .98, 44]], mode='car', follows=0, clock=18.6, roll=2.0, shake=.5, stop=2.8, steps=32, args=HIDDEN,
     story=dict(cast=[rides(RIDGE, [[-3, 10], [5, 170]])]))
shot('murad_front', 4, [[0, 6.5, 1.2, .55, 0, 0, .95, 34], [4, 5.2, 1.0, .60, 0, 0, 1.05, 34]], mode='car', follows=0, clock=18.6, roll=2.0, shake=.5, stop=2.8, steps=32, args=HIDDEN,
     story=dict(cast=[rides(RIDGE, [[-3, 10], [5, 170]])]))

def hidden(points, far=130):
    """The red car stands behind the first houses beside the way: the city comes for it, and no picture shows it."""
    (ax, ay), (bx, by) = points[0], points[1]; d = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5; ux, uy = (bx - ax) / d, (by - ay) / d
    z = roads.walk(points[0], points[1], 12.0, 0)[0][2]
    return away((ax - ux * 40 - uy * far, ay - uy * 40 + ux * far, z + 1), (ax - uy * far, ay + ux * far))
def goer(name, who, points, start, speed, seconds, keys, clock, mode='car', others=(), args=(), behind=(), **more):
    """One of the six on their way: `who` rides along `points`, at `start` (metres, or a place beside the way) when the shot begins, `speed` km/h. `behind`: more of the same kind, so many metres after them. The camera is in their frame (car) or stands and looks at them (watch)."""
    v = speed / 3.6; line = way(points)
    if not isinstance(start, (int, float)):
        k = min(range(len(line)), key=lambda i: math.dist(line[i][:2], start)); start = sum(math.dist(a[:2], b[:2]) for a, b in zip(line[:k], line[1:k + 1]))
    goes = lambda back: [[-3, round(start - back - 3 * v, 1)], [seconds + 1, round(start - back + (seconds + 1) * v, 1)]]
    who = STANDS_IN.get(who, who); one = dict(wears=who, way=line, goes=goes(0)); others = list(others) + [dict(wears=who, way=line, goes=goes(b)) for b in behind]
    shot(name, seconds, keys, mode=mode, follows=0, clock=clock, steps=more.pop('steps', 32), args=hidden(points) + list(args), roll=2.0, story=dict(cast=[one, *others]), **more)

CROWD = ['-BakuPeople', '-BakuTraffic']
# Elnur in the new sports car: Heydər Əliyev avenue, from the towers of the banks past the Center into the city.
AVENUE = [(5435, 5507), (4960, 4900), (3560, 3900), (1950, 2150)]
# He comes up out of the tunnel: the camera is over the ramp, not under it.
goer('elnur_towers', 'SportSaloon', AVENUE, (3300, 3630), 90, 4, [[0, 17, -3.0, 2.7, 0, .4, 1.7, 24], [4, 14, -2.8, 2.3, 0, .4, 1.6, 24]], 20.3, stop=4.0, shake=.4)
goer('elnur_side', 'SportSaloon', AVENUE, (4560, 4615), 90, 4, [[0, .2, -7.0, .8, .4, 0, 1.0, 40], [4, 1.8, -6.4, .8, .8, 0, 1.0, 38]], 20.3, stop=2.8, shake=.4)
goer('elnur_center', 'SportSaloon', AVENUE, (2480, 2960), 80, 4, [[0, -11, -3.0, 1.5, 12, 6, 4.5, 50], [4, -9, -2.8, 1.4, 12, 8, 5.0, 50]], 20.5, stop=5.6, shake=.4)
# Leyla in the old Soviet car: by the green bazaar, then under the Flame Towers.
goer('leyla_bazaar', 'SovietSaloonOld', [(850, 1500), (1000, 1800), (1200, 2000)], (1015, 1750), 35, 4, [[0, 6.0, -3.6, 1.0, .3, 0, .9, 40], [4, 5.2, -3.4, 1.0, .3, 0, .9, 40]], 20.6, stop=2.8, shake=.4, args=CROWD)
goer('leyla_flames', 'SovietSaloonOld', [(-1286, -770), (-1500, -1000), (-1332, -1267)], (-1375, -960), 45, 4, [[0, 7.5, 2.4, .6, -2, 0, 2.6, 58], [4, 6.6, 2.0, .6, -2, 0, 2.8, 58]], 21.0, stop=4.0, shake=.5)
# Aysel on the city bus, people behind lit windows.
goer('aysel_bus', 'CityBus', [(1313, 1054), (700, 850), (66, 559)], (785, 867), 32, 4, [[0, 5.0, -9.5, 1.5, 0, 0, 1.9, 52], [4, 7.5, -8.8, 1.5, .5, 0, 1.9, 50]], 20.7, stop=2.8, shake=.4, args=CROWD)
# Murad at Government House.
goer('murad_house', 'Voge', [(490, 120), (800, 255), (1121, 390)], 330, 55, 4, [[0, 7.5, 1.6, .8, 0, 0, 1.0, 34], [4, 6.2, 1.2, .8, 0, 0, 1.05, 34]], 20.4, stop=2.0, shake=.5)
# The two black ones roll out under the Flame Towers.
HUNT = [(-1500, -1000), (-1332, -1267), (-1100, -1330)]
goer('hunters', 'BigOffroader', HUNT, (-1425, -1180), 30, 4, [[0, 11, 1.8, .7, -6, .4, 3.2, 46], [4, 9, 1.4, .7, -6, .4, 3.4, 46]], 21.2, stop=2.8, shake=.3, behind=[9])
# The one great view, kept for the end: from the ridge over the city, the sun comes up out of the bay behind the Flame Towers.
shot('all_baku', 8, [[0, -1960, -1560, 205, -1350, -1090, 150, 50], [8, -1945, -1548, 207, -1350, -1090, 150, 48]], clock=7.35, shake=.1, steps=12, args=['-BakuEmpty', '-BakuStart=-1454.0 -1418.0 95.0 -1678.0 -1456.0'])


# --- What the parts below need.
_STREETS = json.load(open(roads.ROOT + '/target/city/city.json'))['streets']
def ground(x, y):
    """The ground there: the height of the nearest point of a street."""
    return min((math.dist(p[:2], (x, y)), p[2]) for s in _STREETS for p in s['line'] if abs(p[0] - x) < 90 and abs(p[1] - y) < 90)[1]
def on(p, up=0.0): return (p[0], p[1], ground(*p[:2]) + up)
def who(name, at, sees, does=0, **more): return dict(name=name, at=list(at), sees=list(sees), does=does, **more)
STANDS, WAITS, CHATS, TELLS, CALLS, SIPS = 0, 3, 5, 6, 7, 8
FAR = away((-1454, -1418, 95), (-1678, -1456))           # the red car on the hill, where nobody looks
def still(name, seconds, eye, look, wide, clock, to=None, turns=None, **more):
    """The camera stands (or glides from `eye` to `to`) and looks at one place."""
    shot(name, seconds, [[0, *eye, *look, wide], [seconds, *(to or eye), *(turns or look), more.pop('ends', wide)]], clock=clock, **dict(dict(args=FAR, shake=.12, steps=16, stop=2.8), **more))

# --- 1. He passes (32 beats). Somebody stands at the kerb, sharp; behind them the red car goes by, out of focus, and we know it is him by the light.
def passes(name, who_, points, metres, clock, out=5.2, back=4.6, before=1.9, speed=36, seconds=4, wide=26, does=0, level=1.7, args=(), **more):
    """`who_` stands `metres` on along the way and `out` metres right of the red car's line, the camera `back` metres behind them and `before` metres short of them. The car is level with them at `level` seconds."""
    line = way(points); v = speed / 3.6; roll = 2.0
    man = along(line, metres, out); eye = along(line, metres - before, out + back, 1.55); look = along(line, metres + .3, out - 1.0, 1.42)
    first = metres - v * (roll + level); a = along(line, first); b = along(line, first + 8)
    ride(name, seconds, [[0, *eye, *look, wide], [seconds, *along(line, metres - before + .3, out + back, 1.55), *look, wide]], at=tuple(a[:2]), toward=tuple(b[:2]), speed=speed, mode='fly', side=0, metres=240, roll=roll,
         clock=clock, stop=1.2, focus=math.dist(eye, [man[0], man[1], man[2] + 1.5]), shake=.12, with_=['-BakuPeople', *args], story=dict(folk=[who(who_, man, along(line, metres + 3, 0), does)]), **more)
FRONT = [(-581, -679), (-445, -537), (-362, -351), (-115, -142)]                 # Neftçilər avenue under the wall of the Old City
def nar(name, seconds, points, metres, speed, keys, clock, **more):
    """The red car, nobody in it, `metres` along a way when the shot begins."""
    line = way(points); v = speed / 3.6; roll = 2.0; a = along(line, metres - v * roll); b = along(line, metres - v * roll + 8)
    ride(name, seconds, keys, at=tuple(a[:2]), toward=tuple(b[:2]), speed=speed, roll=roll, metres=320, clock=clock, **dict(dict(side=1.7, shake=.35, stop=2.0), **more))
nar('s1_lamp', 4, FRONT, 60, 45, [[0, -4.2, 1.9, .55, -1.6, .75, .72, 26], [4, -3.4, 2.1, .60, -.6, .75, .72, 26]], 19.2, stop=1.4)
passes('s1_rena', 'Rena', FRONT, 203, 19.3, does=SIPS, args=['-BakuAlone'])
passes('s1_murad', 'Murad', [(490, 120), (800, 255), (1121, 390)], 390, 19.4)
passes('s1_leyla', 'Leyla', [(850, 1500), (1000, 1800), (1200, 2000)], 300, 19.55, does=WAITS, args=['-BakuAlone'])
passes('s1_elnur', 'Elnur', AVENUE, 4680, 19.6, does=CALLS)
passes('s1_aysel', 'Aysel', [(366, 706), (680, 828), (1191, 1013)], 330, 19.65, args=['-BakuAlone'])
# Sevda before the glass pyramid of her station: seen from over the street, he goes by between her and us.
ICH = way([(-977, -546), (-982, -430), (-948, -315)]); _k = min(range(len(ICH)), key=lambda i: math.dist(ICH[i][:2], (-978, -462))); _m = sum(math.dist(a[:2], b[:2]) for a, b in zip(ICH[:_k], ICH[1:_k + 1]))
nar('s1_sevda', 4, [(-977, -546), (-982, -430), (-948, -315)], max(_m - 25, 32), 50, [[0, *along(ICH, _m, -7.5, 1.45), -955, -461, ground(-955, -461) + 1.5, 26], [4, *along(ICH, _m + .4, -7.5, 1.45), -955, -461, ground(-955, -461) + 1.5, 26]], 19.5, mode='fly', stop=1.4,
    focus=math.dist(along(ICH, _m, -7.5)[:2], (-955, -461)), with_=['-BakuPeople'], story=dict(folk=[who('Sevda', on((-955, -461)), (-985, -455))]))
nar('s1_front', 4, FRONT, 330, 50, [[0, 9.5, 2.0, .62, 0, 0, .85, 26], [4, 6.6, 1.1, .60, 0, 0, .95, 26]], 19.7)
# He is home: the car rolls up to the boy and stands.
HOME = way([(-1158, -2403), (-981, -2520), (-837, -2673)])
nar('s1_home', 4, [(-1158, -2403), (-981, -2520), (-837, -2673)], 120, 26, [[0, *along(HOME, 145, 5.2, 1.5), *along(HOME, 122, .8, .8), 32], [4, *along(HOME, 145.4, 5.2, 1.5), *along(HOME, 133, .8, .8), 32]], 19.8, mode='fly',
    begin=26, hands=[[-2, 0, .3, 0, 0], [.6, 0, .1, 0, 0], [1.4, 0, 0, .5, 0], [3.2, 0, 0, 1, 0]], man=dict(goes=[[-9, *along(HOME, 141.6, 3.9)[:2], 0], [9, *along(HOME, 141.5, 3.8)[:2], 0]]))

# --- 2. They go (24 beats): hands and machines, cut on the beat.
goer('s2_voge', 'Voge', [(490, 120), (800, 255), (1121, 390)], 300, 38, 3, [[0, 3.1, .9, .85, .6, 0, .98, 30], [3, 2.6, .7, .85, .6, 0, .98, 30]], 20.2, stop=1.8, shake=.3)
goer('s2_lada', 'SovietSaloonOld', [(850, 1500), (1000, 1800), (1200, 2000)], 40, 24, 3, [[0, 5.2, 1.9, .55, 1.8, 0, .72, 30], [3, 4.3, 1.5, .55, 1.8, 0, .72, 30]], 20.25, stop=1.8, shake=.3)
goer('s2_sport', 'SportSaloon', AVENUE, 300, 60, 3, [[0, 5.4, 2.1, .5, 1.7, 0, .62, 28], [3, 4.0, 1.7, .5, 1.7, 0, .62, 28]], 20.3, stop=1.8, shake=.3)
goer('s2_bus', 'CityBus', [(366, 706), (680, 828), (1191, 1013)], 330, 18, 3, [[0, 9.5, 5.2, 1.3, 3.0, 0, 1.7, 40], [3, 8.4, 5.6, 1.3, 3.0, 0, 1.7, 40]], 20.35, stop=2.0, shake=.2, args=CROWD)
goer('s2_black', 'BigOffroader', HUNT, (-1425, -1180), 22, 4, [[0, 13, -1.6, .55, -6, .4, 3.4, 44], [4, 10, -1.2, .55, -6, .4, 3.6, 44]], 20.4, stop=2.4, shake=.2, behind=[9])
goer('s2_wheel', 'BigOffroader', HUNT, (-1410, -1200), 34, 2, [[0, 3.2, -2.3, .42, .8, -.6, .5, 40], [2, 2.7, -2.2, .42, .8, -.6, .5, 40]], 20.4, stop=2.0, shake=.5, behind=[9])

# --- 3. The ways (44 beats). Friends go from left to right, hunters from right to left.
# Rena in a lane of the Old City: too narrow for the car behind her, its lamps make her an outline.
LANE = roads.walk((-619.6, -478.2), (-543.1, -407.8), 100, 0)          # Böyük Qala street, 104 m straight between stone walls
def lane(metres, right=0.0, up=0.0): return along(LANE, metres, right, up)
shot('s3_lane', 4, [[0, *lane(38, .7, 1.15), *lane(12, -.3, 1.25), 34], [4, *lane(39.4, .7, 1.2), *lane(12, -.3, 1.25), 34]], clock=22.0, shake=.2, stop=2.0, focus=9, args=FAR + ['-BakuPeople', '-BakuAlone'],
     story=dict(cast=[dict(wears='BigOffroader', way=[[round(v, 2) for v in p] for p in LANE], goes=[[-3, 3], [.2, 6], [1.2, 8.5], [6, 8.5]])], folk=[who('Rena', lane(26, -.1), lane(60, -.1), 1, walks=1.5)]))
GULLE = [(-478, -345), (-458, -372), (-449, -400)]
still('s3_maiden', 3, on((-460.6, -372.5), 1.35), (-450, -428, 1.6), 58, 21.1, to=on((-459.8, -375.5), 1.35), turns=(-450, -428, 2.6), story=dict(folk=[who('Rena', on((-457.6, -380.5)), on((-451.5, -404)), 1, walks=1.4)]), args=FAR + ['-BakuPeople'])
# Murad: down the ridge to the sea, along the front.
goer('s3_ridge', 'Voge', RIDGE, 100, 72, 4, [[0, -4.4, -2.2, 1.5, 12, 1.0, .6, 52], [4, -3.9, -1.5, 1.45, 12, 1.0, .6, 52]], 21.2, stop=2.8, shake=.5)
# The bus puts itself between him and the black one: seen over his shoulder, looking back.
QUAY = [(490, 120), (800, 255), (1121, 390)]
_q = way(QUAY); _v = 50 / 3.6
shot('s3_between', 4, [[0, 6.0, 1.5, 1.1, -14, -1.6, 1.3, 38], [4, 5.4, 1.2, 1.1, -14, -1.6, 1.4, 38]], mode='car', follows=0, clock=21.3, roll=2.0, shake=.5, stop=4.0, steps=32, args=hidden(QUAY) + ['-BakuPeople'],
     story=dict(cast=[dict(wears='Voge', way=_q, goes=[[-3, 200 - 3 * _v], [5, 200 + 5 * _v]]), dict(wears=STANDS_IN.get('CityBus', 'CityBus'), way=_q, goes=[[-3, 182 - 3 * _v, -3.6], [.6, 182 + .6 * _v, -3.6], [2.2, 183 + 2.2 * _v, 0], [5, 183 + 5 * _v, 0]]),
                      dict(wears='BigOffroader', way=_q, goes=[[-3, 176 - 3 * _v], [.8, 178 + .8 * _v], [2.2, 171 + 2.2 * _v], [5, 164 + 5 * _v]])]))
# Leyla puts out her lamps and is one of five old cars at the kerb; the black ones roll past.
YARD = way([(-2070, -634), (-1835, -823), (-1597, -1023)])
LONG = sum(math.dist(a[:2], b[:2]) for a, b in zip(YARD, YARD[1:]))
def row(metres, paint): return dict(wears='SovietSaloonOld', model=paint, way=YARD, parked=True, goes=[[-3, metres, 5.0]])
shot('s3_hides', 5, [[0, *along(YARD, 118, 2.2, 1.2), *along(YARD, 146, 4.3, .9), 38], [5, *along(YARD, 118.6, 2.2, 1.2), *along(YARD, 146, 3.9, .9), 38]], clock=21.5, shake=.15, stop=3.2, focus=9, args=FAR,
     story=dict(cast=[row(126, 1), row(132.5, 4), row(139, 0), row(145.5, 2), row(152, 3), *[dict(wears='BigOffroader', way=YARD[::-1], goes=[[-3, LONG - 188 - b, 3.0], [6, LONG - 134 - b, 3.0]]) for b in (0, 9)]]))
goer('s3_hunt', 'BigOffroader', AVENUE, (3238, 3562), 110, 3, [[0, 15, 2.6, .9, 0, -.4, 1.4, 24], [3, 12, 2.2, .8, 0, -.4, 1.4, 24]], 21.7, stop=3.4, shake=.5, behind=[11])
# Murad under the lamps and the wall of the Old City.
goer('s3_murad', 'Voge', FRONT, 150, 60, 4, [[0, .6, 4.8, .75, .1, 0, .95, 46], [4, 1.6, 4.4, .70, .2, 0, .98, 44]], 20.8, stop=2.8, shake=.5)
goer('s3_sport', 'SportSaloon', AVENUE, (4460, 4515), 150, 3, [[0, 3.6, -5.4, .6, .2, 0, .8, 44], [3, -1.4, -5.8, .6, .4, 0, .8, 44]], 21.8, stop=2.8, shake=.6)
goer('s3_port', 'Voge', [(1241, 437), (1578, 522), (1817, 649)], 160, 80, 3, [[0, 9, -3.4, .8, 0, 0, 1.3, 32], [3, 7.4, -3.0, .8, 0, 0, 1.3, 32]], 21.9, stop=2.8, shake=.5)
goer('s3_climb', 'SovietSaloonOld', [(-1286, -770), (-1500, -1000), (-1332, -1267)], (-1440, -920), 52, 3, [[0, -8.2, -1.8, 1.0, 10, .4, 3.4, 48], [3, -7.0, -1.6, 1.0, 10, .4, 3.8, 48]], 22.0, stop=4.0, shake=.5)

# Sevda's train, below. In İçərişəhər it stands on the right of the platform's line (y above 0), its doors open on its left. Metres along the platform or from the middle of the wagon (metro.py).
def below(at, does, start='İçərişəhər', to='Sahil', folk=(), **more): return dict(metro=dict({'from': start, 'to': to, 'at': at, 'does': does}, **more), folk=list(folk))
def rider(name, at, sees, does=0, where='train'): return who(name, at, sees, does, on=where)
def metro(name, seconds, keys, follows, story, **more): shot(name, seconds, keys, mode='car', follows=follows, story=story, warm=20, **dict(dict(shake=.2, clock=21.0, args=['-BakuPeople']), **more))
metro('s2_doors', 3, [[0, 49.9, 1.5, 1.45, 49.9, 9, 1.4, 48], [3, 49.9, 2.0, 1.45, 49.9, 9, 1.4, 46]], 'station', below(1.0, 'shuts', room=3.2, folk=[rider('Sevda', [8.4, -.6, 0], [30, -.6, 0])]))
metro('s2_leaves', 3, [[0, 100, 6.4, 1.5, 60, 11.4, 1.7, 40], [3, 100, 6.4, 1.5, 60, 11.4, 1.7, 40]], 'station', below(.2, 'leaves'))
metro('s3_beside', 3, [[0, 1.0, -.55, 1.6, 3.2, .55, 1.45, 40], [3, 1.3, -.5, 1.6, 3.2, .55, 1.47, 38]], 'train', below(-20.0, 'leaves', room=2.9, folk=[rider('Sevda', [3.2, .62, 0], [4.4, 3, 0])]), shake=.4)
metro('s3_late', 3, [[0, 56.6, 6.2, 1.5, 51, 7.5, 1.45, 42], [3, 56.2, 6.2, 1.5, 51, 7.4, 1.45, 42]], 'station', below(.6, 'leaves', room=5.0, folk=[rider('Kamran', [51.4, 6.7, 0], [48, 9.4, 0], where='station')]))
metro('s3_ahead', 3, [[0, 9.72, -.42, 1.72, 40, -.2, .9, 58]], 'train', below(-20.0, 'leaves', wagon=0), shake=.4)
metro('s3_inside', 3, [[0, -8.5, .1, 1.5, 6, 0, 1.25, 56], [3, -7.5, .1, 1.5, 6, 0, 1.25, 56]], 'train', below(-18.0, 'leaves', room=3.2), shake=.4)
metro('s4_dark', 3, [[0, -8.5, .1, 1.5, 6, 0, 1.25, 56], [3, -8.2, .1, 1.5, 6, 0, 1.25, 56]], 'train', below(-18.0, 'leaves', room=3.2, dark=[[0, 1], [.6, .4], [.7, .9], [.95, .2], [1.0, .03], [9, .03]]), shake=.2)
metro('s5_light', 2, [[0, -8.2, .1, 1.5, 6, 0, 1.25, 54], [2, -7.0, .1, 1.5, 6, 0, 1.25, 54]], 'train', below(-18.0, 'leaves', room=3.2, dark=[[0, 1], [9, 1]]), shake=.5)

# --- 4. The dark (12 beats): six empty streets, one beat each; then one lamp.
def empty(name, a, b, up=0.0, wide=48, high=1.5):
    z = ground(*a) + high; still(name, 1, (*a, z), (*b, z + up), wide, 3.6, shake=0, steps=8)
still('s4_lane', 1, lane(58, -.6, 1.3), lane(8, .3, 2.6), 40, 3.6, shake=0, steps=8)
empty('s4_front', (604, 168), (800, 255), 6)
def empty_on(name, points, metres, right=-1.5, high=1.3, up=2.0, wide=44, ahead=60):
    line = way(points); still(name, 1, along(line, metres, right, high), along(line, metres + ahead, right, high + up), wide, 3.6, shake=0, steps=8)
empty_on('s4_avenue', AVENUE, 2150, up=5, wide=34, ahead=120)
empty_on('s4_bazaar', [(850, 1500), (1000, 1800), (1200, 2000)], 260, up=3)
empty_on('s4_flames', [(-2070, -634), (-1835, -823), (-1597, -1023), (-1409, -1203)], 540, up=16, wide=52, ahead=90)
empty_on('s4_nizami', [(366, 706), (680, 828), (1191, 1013)], 200, up=4)
goer('s4_one', 'Voge', [(-876, -1580), (-883, -1432), (-950, -1354)], 8, 26, 4, [[0, *along(way([(-876, -1580), (-883, -1432), (-950, -1354)]), 72, -.6, .7), 0, 0, 2.1, 13], [4, *along(way([(-876, -1580), (-883, -1432), (-950, -1354)]), 72, -.6, .7), 0, 0, 2.1, 13]], 4.6, mode='watch', stop=2.0, shake=.1)

# --- 5. They come (48 beats). First light, all of them on the way up.
goer('s5_murad', 'Voge', [(-301, -2899), (-420, -2300), (-560, -1900), (-617, -821)], 374, 85, 4, [[0, 8.4, 3.2, .8, 0, 0, 1.05, 30], [4, 6.6, 2.6, .8, 0, 0, 1.05, 30]], 6.2, stop=2.4, shake=.5)
goer('s5_elnur', 'SportSaloon', [(1241, 437), (800, 255), (490, 120)], 330, 110, 4, [[0, 13, 3.6, .8, -2, 0, 1.6, 30], [4, 9, 3.2, .7, -2, 0, 1.6, 30]], 6.3, stop=3.4, shake=.5)
goer('s5_leyla', 'SovietSaloonOld', [(-617, -821), (-685, -806), (-967, -679)], 170, 48, 4, [[0, 8.0, 2.8, .8, -1, 0, 1.4, 38], [4, 6.6, 2.4, .8, -1, 0, 1.4, 38]], 6.4, stop=2.8, shake=.4)
goer('s5_aysel', 'CityBus', [(-581, -679), (-445, -537), (-362, -351), (-115, -142)], 300, 40, 4, [[0, 16, -4.4, 1.5, 0, 0, 2.2, 32], [4, 13, -4.0, 1.5, 0, 0, 2.2, 32]], 6.45, stop=3.4, shake=.4)
# Sevda comes up from below into the first light.
still('s5_sevda', 4, on((-967, -466), 1.35), on((-934, -454), 2.6), 40, 6.35, to=on((-966, -465.6), 1.35), story=dict(folk=[who('Sevda', on((-946, -458.5)), on((-985, -470)), 1, walks=1.4)]), args=FAR + ['-BakuPeople'], focus=20)
still('s5_rena', 4, (-1024.5, -1449, 67.5), (-820, -1100, 40), 44, 6.4, to=(-1024.1, -1448.2, 67.5), story=dict(folk=[who('Rena', (-1020.2, -1441.5, 66), (-820, -1100))]), args=FAR + ['-BakuPeople', '-BakuAlone'], stop=2.8, focus=8.7)
UP = [(-890, -1715), (-874, -1469), (-950, -1354), (-1054, -1267)]
nar('s5_nar', 5, UP, 150, 40, [[0, -8.6, -2.8, 1.2, 8, .4, 1.2, 40], [5, -7.6, -2.0, 1.2, 8, .4, 1.3, 40]], 6.9)
def convoy(name, seconds, points, first, speed, keys, clock, gaps=(0, 17, 34, 58), **more):
    """All of them one behind the other: the motorcycle, the old car, the fast one, the bus."""
    line = way(points); v = speed / 3.6
    cast = [dict(wears=STANDS_IN.get(w, w), way=line, goes=[[-3, first - g - 3 * v], [seconds + 1, first - g + (seconds + 1) * v]]) for w, g in zip(('Voge', 'SovietSaloonOld', 'SportSaloon', 'CityBus'), gaps)]
    shot(name, seconds, keys, mode=more.pop('mode', 'car'), follows=0, clock=clock, roll=2.0, steps=32, args=hidden(points), story=dict(cast=cast), **more)
convoy('s5_all', 5, [(-890, -1715), (-874, -1469), (-950, -1354)], 190, 34, [[0, 12, .6, 1.5, -14, 0, 1.4, 28], [5, 10, .2, 1.6, -14, 0, 1.4, 28]], 6.7, stop=5.6, shake=.3)
convoy('s5_above', 5, [(-890, -1715), (-874, -1469), (-950, -1354)], 170, 34, [[0, -92, 14, 30, -6, -2, 0, 36], [5, -84, 11, 27, 4, -2, 0, 36]], 6.45, stop=8, shake=.15)

# --- 6. The seventh (22 beats): Gülüstan street, over the bay.
D0 = roads.walk((-990, -1316), (-930, -1373), 220, 1.7); D3 = roads.walk((-990, -1316), (-930, -1373), 220, 0)
def down(metres, right, up=0.0): return along(D3, metres, right, up)
WAY0 = [[round(v, 2) for v in p] for p in D0]
def parks(w, metres, side=1.9): return dict(wears=STANDS_IN.get(w, w), way=WAY0, parked=True, goes=[[-3, metres, side]])
THEIRS = [parks('Voge', 101), parks('SovietSaloonOld', 107), parks('SportSaloon', 113.5), parks('CityBus', 125)]
SIX = [who(n, down(m, r), down(m + a, -60), d) for n, m, r, a, d in (('Rena', 92.0, -5.9, 0, 0), ('Murad', 93.3, -5.6, 1, 0), ('Sevda', 94.8, -6.0, -1, 0), ('Leyla', 96.1, -5.7, 1, 0), ('Elnur', 97.6, -5.9, 2, 0), ('Aysel', 98.9, -5.6, 0, 0))]
ALONE = ['-BakuPeople', '-BakuAlone']                      # six came: nobody else is in the picture
GUL = dict(clock=7.2, with_=ALONE, story=dict(cast=THEIRS, folk=SIX))
ride('s6_six', 6, [[0, *down(88.5, -.4, 1.35), *down(97, -7.2, 1.35), 46], [6, *down(89.6, -.2, 1.45), *down(97, -7.0, 1.4), 44]], mode='fly', side=1.7, speed=0, begin=0, roll=1.0, metres=200, shake=.15, stop=2.8, at=tuple(down(40, 0)[:2]), toward=tuple(down(58, 0)[:2]), **GUL)
ride('s6_red', 5, [[0, *down(99.4, -3.4, 1.5), *down(70, .6, .8), 40], [5, *down(98.8, -3.3, 1.5), *down(78, .8, .8), 38]], mode='fly', side=1.7, speed=30, roll=2.0, metres=200, shake=.15, stop=2.8, begin=30, hands=[[-2, 0, .35, 0, 0], [1.2, 0, 0, .25, 0], [3.4, 0, 0, 1, 0]],
     at=(-990, -1316), toward=(-930, -1373), **GUL)
shot('s6_tural', 5, [[0, *down(75.0, .2, 1.45), *down(92, -3.4, 1.3), 46], [5, *down(81.5, -1.2, 1.55), *down(96, -4.6, 1.35), 42]], clock=7.2, roll=1.0, steps=16, shake=.2, stop=2.8, args=ALONE + ['-BakuStart=%.2f %.2f %.2f %.2f %.2f' % (*down(80, 1.7), *down(98, 1.7)[:2])],
     man=dict(goes=[[-9, *down(80.6, -.2)[:2], 0], [-.6, *down(92.4, -4.4)[:2], 0]]), story=dict(cast=THEIRS, folk=SIX))
# Behind him an old white Lada rolls down the street and stops. We do not see who sits in it.
ride('s6_lada', 7, [[0, *down(66, -1.4, 1.0), *down(38, .8, .75), 26], [7, *down(65, -1.1, .9), *down(52, .9, .75), 24]], mode='fly', side=1.7, speed=16, begin=16, roll=1.0, metres=200, shake=.12, stop=2.0, clock=7.2, wears='SovietSaloonOld', model=1, with_=ALONE,
     hands=[[-1, 0, .1, 0, 0], [2.4, 0, 0, .2, 0], [4.0, 0, 0, .6, 0], [5.0, 0, 0, 1, 0]], at=tuple(down(26, 0)[:2]), toward=tuple(down(44, 0)[:2]))

# Which copy has which paint: eight of a kind in one picture (not in the film). The number is `model`.
def paints(name, kind):
    line = way(QUAY); shot('paint_' + name, .4, [[0, *along(line, 96, -9, 6), *along(line, 124, 3, .3), 62], [1, *along(line, 96, -9, 6), *along(line, 124, 3, .3), 62]], clock=10.5, shake=0, args=FAR,
                           story=dict(cast=[dict(wears=kind, model=k, parked=True, way=line, goes=[[-3, 104 + 6.4 * k, 3.2]]) for k in range(8)]))
for _n, _k in (('lada', 'SovietSaloonOld'), ('sport', 'SportSaloon'), ('black', 'BigOffroader')): paints(_n, _k)

# =============================== The cut. One is a beat of the song: a second. The song runs from its 14.95 s to its end, its big part begins on beat 112.
BAR, SONG, WIDE = 1.0, 14.95, 2.39
CUT = [
    ('s1_lamp', 4, 0, .5), ('s1_rena', 4, 0, .35), ('s1_murad', 4, 0, .35), ('s1_sevda', 4, 0, .35), ('s1_leyla', 3, .4, .35), ('s1_elnur', 3, .4, .35), ('s1_aysel', 3, .4, .35), ('s1_front', 3, 0, .4), ('s1_home', 4, 0, .4),
    ('s2_voge', 3, 0, 0), ('s2_doors', 3, 0, .3), ('s2_lada', 3, 0, 0), ('s2_sport', 3, 0, 0), ('s2_bus', 3, 0, 0), ('s2_black', 4, 0, 0), ('s2_wheel', 2, 0, 0), ('s2_leaves', 3, 0, .3),
    ('s3_lane', 4, 0, 0), ('s3_murad', 3, 0, 0), ('s3_beside', 3, 0, .3), ('leyla_bazaar', 2, 0, 0), ('elnur_towers', 2, 0, 0), ('elnur_center', 2, 0, 0), ('aysel_bus', 3, 1.0, 0),
    ('s3_hunt', 2, 0, 0), ('s3_maiden', 3, 0, 0), ('s3_between', 4, 0, 0), ('s3_late', 3, 0, .3), ('s3_hides', 5, 0, 0),
    ('s3_sport', 2, 0, 0), ('s3_ahead', 2, 0, .3), ('s3_port', 2, 0, 0), ('s3_climb', 2, 0, 0),
    ('s4_dark', 3, 0, .4), ('s4_lane', 1, 0, 0), ('s4_front', 1, 0, 0), ('s4_avenue', 1, 0, 0), ('s4_bazaar', 1, 0, 0), ('s4_flames', 1, 0, 0), ('s4_nizami', 1, 0, 0), ('s4_one', 3, 0, 0),
    ('s5_light', 2, 0, .3, dict(flash=.15)), ('s5_murad', 4, 0, 0), ('s5_leyla', 4, 0, 0), ('s5_elnur', 4, 0, 0), ('s5_aysel', 4, 0, 0), ('s5_sevda', 4, 0, 0), ('s5_rena', 4, 0, 0), ('s5_above', 5, 0, 0), ('s5_all', 5, 0, 0), ('s5_nar', 4, 0, .3), ('all_baku', 8, 0, 0),
    ('s6_six', 5, 0, 0), ('s6_red', 5, 0, .4), ('s6_tural', 5, 0, 0), ('s6_lada', 7, 0, 0, dict(dark=1.0)),
]
TITLE_BARS = 9
END = sum(c[1] for c in CUT); TITLE_AT = END + 2.6
WHERE = {}
for one in CUT: WHERE[one[0]] = sum(c[1] for c in CUT[:len(WHERE)])
low = lambda text, shot_name, after, long, size=.05: (text, WHERE[shot_name] + after, long, 'low', size)
TEXTS = [low('Ten years ago my father gave a secret to seven people.', 's1_lamp', 1.0, 4.4), low('Tonight his car came home.', 's1_murad', .8, 3.0), low('Without him.', 's1_front', .8, 1.9), low('Seven people know what that means.', 's1_home', .8, 3.0),
         low('So do the men who hunted him.', 's2_black', .6, 3.0), low('Six came.', 's6_six', 1.2, 2.4), low('The seventh was me.', 's6_tural', 1.4, 2.8), ('FIND ME', END + .3, 2.2, 'mid', .11)]
DOTS = [(WHERE['s2_voge'], 0), (WHERE['s5_murad'] + 1, 1), (WHERE['s5_leyla'] + 1, 2), (WHERE['s5_elnur'] + 1, 3), (WHERE['s5_aysel'] + 1, 4), (WHERE['s5_sevda'] + 1, 5), (WHERE['s5_rena'] + 1, 6), (WHERE['s6_tural'] + 2, 7), (END, None)]
NODOTS = [(WHERE['s4_dark'], WHERE['s5_murad'])]
LINE = "Free to play. Its code is open to read."
CREDIT = "Music: 'Uprising' by Scott Buckley, CC BY 4.0    Map data: OpenStreetMap contributors, ODbL    Made with Unreal Engine"
def sound(BAR, at, END):
    return [[0, SONG, END * BAR + TITLE_BARS, 1.0, 1.0, 3.0]], [], [], []
