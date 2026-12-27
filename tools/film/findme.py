"""The film "Find Me", 124 s: the story of the game (STORY.md). FILM=findme python3 tools/film/shots.py [names]. A place is only seen because he drives through it: seven dots below fill as he passes
the seven marks of his father's map. The song and its bars are those of "One night in Baku" (night.py), whose helpers and a few shots are used here."""
import json, math
import roads, night
from night import BLUE, CITY, FIRE, FRONT, NORTH, OUT, PARK, PLACE, WIDE, GLOW, LOOKS, N, STONE, by, seen, stand
from shots import BAR, along, bars, from_, ride, shot

LAP = json.load(open(roads.ROOT + '/art/film/lap.json'))['way']
FAR = [0.0]
for a, b in zip(LAP, LAP[1:]): FAR.append(FAR[-1] + math.dist(a[:2], b[:2]))
def lap(metres):
    """The place so many metres on along the lap, and the next one."""
    k = max(0, min(len(LAP) - 4, sum(f < metres for f in FAR))); return LAP[k], LAP[k + 3]
def on_lap(metres, **more):
    a, b = lap(metres); return dict(at=tuple(a[:2]), toward=tuple(b[:2]), **more)

# --- The other one: a big black offroader. Its place is told by the red car: metres ahead of it, to the right, degrees across.
BLACK = dict(wears='BigOffroader', model=0)
def line(route, start, metres=1400, back=160, side=1.7):
    """The way of the other car: the same street, and a piece of it before the red car's start."""
    r = from_(route, max(0, start - back)); return [[round(v, 2) for v in p] for p in roads.walk(r['at'], r['toward'], metres, side)]      # without the name of the street, as `ride` does it
def duo(name, n, keys, route, start, speed, goes, side=1.7, roll=2.0, story=None, hurts=None, fling=None, **more):
    """Both cars on one street; `goes` as in BakuFilm.h: [second, metres ahead of the red one, metres to its right, degrees across]."""
    black = dict(BLACK, by='car', way=line(route, start, side=side), goes=goes)
    if hurts: black['hurts'] = hurts
    if fling: black['fling'] = [fling]
    ride(name, bars(n), keys, side=side, speed=speed, roll=roll, story=dict(story or {}, cast=[black]), **from_(route, start), **more)

# What the crash of the night did to the red car: metres ahead, right, up; the way in (180 from the front, -90 from the right); cm; how wide.
HURT = [[2.3, .35, .45, 188, 40, 1], [2.2, -.8, .5, 165, 22, 0], [-.4, 1.0, .5, -90, 13, 0]]
WORN = {}                                                 # once the ready crash is in: dict(hurts=HURT)

# =============================== 1. The car (evening, 14 bars)
P0 = [-68.10, -124.61, -15.80]
AT_CAR = ['-BakuEmpty', '-BakuStart=-68.1 -124.6 -15.8 -60.3 -120.2']
def spot(on, right): return by(on, right, 0)[:2]
# He comes along the pavement and stops: there it stands, dark. Then its lamps go on.
shot('a_back', bars(2), [[0, *by(6.4, 3.0, .62), *by(-3, .9, .95), 40], [4, *by(5.7, 2.8, .68), *by(-3, 1.0, .98), 40]], clock=19.79, shake=.15, stop=2.0, focus=5.0, roll=1.5, steps=16, args=AT_CAR,
     man=dict(goes=[[-9, *spot(-14.5, 3.4), 0], [-1.5, *spot(-3.4, 2.5), 0]]), story=dict(lamps=[[0, 0], [9, 0]]))
ride('a_lamp', bars(1), [[0, 4.4, 2.0, 0.60, 1.9, 0.45, 0.70, 32], [2.2, 4.2, 1.6, 0.64, 1.9, 0.40, 0.72, 32]], clock=19.79, shake=.08, stop=2.0, story=dict(lamps=[[0, 0], [.42, 0], [.46, .9], [.55, .1], [.70, .15], [.74, 1], [9, 1]]), **PARK)
# His father's map, under the wiper.
MAP = dict(mesh='/Game/Night/Paper.Paper', at=[1.30, .02, .86], turn=[0, -90, 9], size=1)
def paper(u, v):
    """A spot of the map (0 to 1 from its left upper corner) in the frame of the car: the sheet lies on the hood, its upper edge at the glass."""
    x, y = (u - .5) * .42, (.5 - v) * .297                               # on the sheet: right, up
    return [MAP['at'][0] - y, MAP['at'][1] - x, MAP['at'][2] + .03 - y * .16]
def over(u, v, high, back, wide, side=0.0):
    p = paper(u, v); return [round(p[0] + back, 3), round(p[1] + side, 3), round(p[2] + high, 3), *[round(c, 3) for c in p], wide]
HOOD = dict(story=dict(props=[MAP], lamps=[[0, 1], [9, 1]]))
ride('a_paper', bars(2.5), [[0, 2.55, .55, 1.62, 1.28, .02, .88, 34], [4.9, 2.05, .22, 1.42, 1.30, .03, .88, 30]], clock=19.79, shake=.12, stop=2.8, **HOOD, **PARK)
ride('a_words', bars(1.5), [[0, *over(.45, 1.00, .16, .10, 40, -.02)], [3.1, *over(.56, 1.00, .16, .09, 40, .02)]], clock=19.79, shake=.05, stop=5.6, **HOOD, **PARK)

# =============================== 2. The lap (night, 16 bars)
def rush(name, n, keys, route, start, speed, **more): ride(name, bars(n), keys, side=1.7, speed=speed, roll=2.0, **from_(route, start), **dict(BLUE, shake=.45, **more))
rush('b1_maiden', 1, [[0, 8.2, 3.4, .75, -4, -2.6, 2.6, 58], [2.2, 6.4, 4.2, .65, -4, -3.2, 3.0, 58]], FRONT, 408, 100, with_=CITY)
rush('b2_gov', 1, [[0, -7.2, 3.4, .8, 9, -4.0, 3.4, 66], [2.2, -5.8, 3.9, .7, 9, -6.5, 4.6, 66]], FRONT, 1870, 115, with_=CITY)
# The first who knows something: she has a tea house below the Maiden Tower.
CITYFOLK = ['-BakuPeople']                                 # without -BakuEmpty: that one takes the people away too
def meet(name, n, keys, a, b, who, at, sees, near, does=0, **more):
    """He walks from a to b, where somebody waits for him. `near`: a street where his car may stand meanwhile."""
    shot(name, bars(n), keys, man=dict(goes=[[-9, *a, 0], [-1.5, *b, 0]]), roll=1.5, steps=16, args=CITYFOLK + [stand(*near)], story=dict(folk=[dict(name=who, at=[*at], sees=[*sees], does=does)]), **more)
meet('b1_rena', 2, [[0, -509.5, -471.5, -14.6, -470, -444.8, -11.9, 48], [4, -507.6, -470.2, -14.6, -470, -444.8, -12.4, 44]], (-507.6, -469.0), (-501.6, -466.0), 'Rena', (-499.4, -466.6, -16.2), (-506, -469), (-515, -478, -530, -470), clock=19.79, shake=.2, stop=2.8, focus=9)
meet('b5_aysel', 1, [[0, 2173.4, 2801.9, 14.3, 2150, 2836, 18.4, 50], [2.2, 2172.8, 2802.8, 14.3, 2150, 2836, 18.6, 48]], (2171.0, 2803.3), (2169.9, 2806.5), 'Aysel', (2170.4, 2808.0, 13.4), (2171, 2803), (2240, 2785, 2182, 2736), does=4, clock=19.79, shake=.2, stop=2.8, focus=6.5)
# Not always in his own car.
rush('b4_taxi', 1, [[0, 7.6, -3.4, .95, -3, .4, 1.3, 54], [2.2, 6.4, -4.2, .9, -3, .8, 1.5, 54]], FRONT, 2760, 70, wears='SovietSaloonOld', model=1, with_=CITY)
# Two lamps in the dark: he waits beside the road and goes after him.
w0 = roads.walk(*[from_(FRONT, 2030)[k] for k in ('at', 'toward')], 900, 1.7)
ride('b3_wait', bars(1), [[0, *along(w0, 60.5, 9.2, 1.15), *along(w0, 86, 1.6, 1.0), 46], [2.2, *along(w0, 61.0, 9.0, 1.2), *along(w0, 92, 1.0, 1.0), 46]], mode='fly', side=1.7, speed=118, roll=1.6, clock=19.79, shake=.25, stop=2.8,
     story=dict(cast=[dict(BLACK, way=[[round(v, 2) for v in p] for p in roads.walk(*[from_(FRONT, 2030)[k] for k in ('at', 'toward')], 900, 1.7)], goes=[[-3, 68, 5.4, 0], [.85, 68, 5.4, 0], [1.3, 69.6, 5.2, -4], [1.8, 75, 3.6, -9], [2.6, 92, .4, 0]])]), **from_(FRONT, 2030))
duo('b4_behind', 1, [[0, 6.2, -1.3, 1.05, -6, .3, 1.0, 54], [2.2, 5.6, -1.6, 1.0, -6, .5, 1.0, 52]], FRONT, 2750, 105, [[-3, -30, 1.0], [0, -23, .9], [1.0, -14, .4], [2.4, -7.6, .2]], clock=19.79, shake=.5)
duo('b5_center', 1, [[0, 8.6, -3.0, .8, -5, .2, 1.5, 58], [2.2, 7.0, -3.7, .75, -5, .8, 1.7, 58]], OUT, 330, 88, [[-3, -17, -.4], [0, -15, -.6], [2.4, -10, -.9]], clock=19.79, shake=.45)
duo('b6_top', 1, [[0, -6, 0, 44, 1, 0, 0, 52, 0], [2.2, 2, 0, 56, 6, 0, 0, 52, 12]], OUT, 1700, 120, [[-3, -14, 3.4], [0, -11, 3.4], [1.1, -8, 1.4], [2.4, -7, -3.2]], clock=19.79, shake=.2, lag=.6, with_=CITY + ['-BakuCars=90'])
duo('b7_side', 1, [[0, 7.6, -3.6, .75, 0, 1.6, .85, 56], [2.2, 6.6, -4.4, .7, 0, 1.7, .85, 56]], OUT, 2500, 125, [[-3, -9, 3.4], [0, -4.5, 3.3], [.8, -1.2, 3.1, -1], [1.3, -.4, 2.35, -4], [1.7, -.3, 3.0, 1], [2.4, -.2, 3.3]], clock=19.79, shake=.6, lag=.25)
duo('b8_stadium', 1, [[0, -30, 14, 9, 12, -9, 5, 52], [2.2, -24, 11, 7, 14, -10, 6, 52]], OUT, 5775, 135, [[-3, -14, .8], [0, -11, 1.2], [2.4, -8.5, 2.4]], clock=19.79, shake=.35, lag=.4)
duo('b10_ram', 1, [[0, -13.5, -3.2, 1.5, 0, .4, .8, 58], [2.2, -11.5, -4.2, 1.2, 1, .2, .8, 58]], NORTH, 3080, 112, [[-3, -13, .6], [0, -10, .5], [.7, -5.6, .3], [.95, -4.75, .2], [1.3, -6.0, .3], [2.4, -8.5, .8]], clock=19.79, shake=.7, lag=.2, empty=True)
# A shove from behind, and he spins. No broken metal is seen in this film: the crash comes ready-made from Epic or not at all (STATUS.md).
ride('b11_spin', bars(2), [[0, 13.0, -6.5, 1.2, 0, 0, .8, 52], [1.6, 11.0, -6.0, 1.0, 0, 0, .8, 48], [4.2, 8.6, -5.0, .8, 0, 0, .8, 42]], shake=.4, lag=.9, side=1.7, clock=19.79, empty=True, speeds=[[0, 1], [.5, .9], [.9, .5], [4.2, .5]],
     story=dict(lamps=[[0, 1], [1.7, 1], [1.75, .2], [1.95, .9], [2.3, .1], [2.4, .6], [2.9, 0], [9, 0]]), **from_(NORTH, 3330, speed=95, roll=1.6, hands=[[-1.3, 0, 1, 0, 0], [0, .75, 0, 0, 1], [1.4, .9, 0, .4, 1], [2.6, 0, 0, 1, 1]]))

# =============================== 3. The stop (dawn, 8 bars)
STOOD = dict(from_(NORTH, 3420, side=3.2, speed=0, begin=0, roll=1.5, empty=True), metres=160)
STEAM = [[-2, .55], [9, .5]]
ride('c1_far', bars(2), [[0, -21, 5.2, 5.2, 1, 0, 1.0, 40], [4.0, -18, 4.6, 4.4, 1, 0, 1.0, 40]], clock=5.75, shake=.10, story=dict(steam=STEAM, lamps=[[0, .6], [.6, .6], [.65, 0], [.8, .4], [.9, 0], [1.9, 0], [1.95, .35], [2.05, 0], [9, 0]]), **STOOD)
S1 = roads.walk(STOOD['at'], STOOD['toward'], 80, 3.2)
def stood(on, right, up=0.0):
    a, b = S1[0], S1[2]; u = roads.unit(a, b); return [round(a[0] + u[0] * on + u[1] * right, 2), round(a[1] + u[1] * on - u[0] * right, 2), round(a[2] + up, 2)]
shot('c2_man', bars(1.5), [[0, *stood(-6.2, 2.9, 1.5), *stood(6, -.6, 1.2), 42], [3.1, *stood(-5.6, 2.7, 1.5), *stood(6, -.6, 1.2), 42]], clock=5.95, shake=.15, stop=2.8, focus=5, roll=1.0, steps=16, args=['-BakuEmpty', '-BakuStart=%.2f %.2f %.2f %.2f %.2f' % (*S1[0], *S1[2][:2])],
     man=dict(goes=[[-9, *stood(-4.4, 1.9)[:2], 0], [-.6, *stood(-1.0, 1.75)[:2], 0]]), story=dict(steam=STEAM, lamps=[[0, 0], [9, 0]]))
ride('c3_three', bars(1), [[0, *over(.32, .50, .25, .14, 42, .02)], [2.2, *over(.32, 1.0, .25, .14, 42, .02)]], clock=6.6, shake=.05, stop=5.6, story=dict(props=[MAP], lamps=[[0, 0], [9, 0]]), **STOOD)
ride('c4_start', bars(1), [[0, -4.9, 1.7, .55, -1.6, -.1, .72, 38], [2.2, -5.1, 1.5, .55, -1.6, -.1, .72, 38]], clock=6.2, shake=.10, stop=2.8, story=dict(lamps=[[0, 0], [.5, 0], [.55, .8], [.62, .1], [.8, .1], [.84, 1], [9, 1]]), **STOOD)
ride('c5_go', bars(1), [[0, *stood(-9, 3.6, 1.1), *stood(8, .4, 1.0), 44], [2.2, *stood(-8.2, 3.4, 1.2), *stood(16, .4, 1.4), 42]], mode='fly', clock=6.4, shake=.2, stop=4.0, story=dict(lamps=[[0, 1], [9, 1]]),
     **dict(STOOD, roll=.4, hands=[[-1, 0, 0, 0, 1], [0, 0, .55, 0, 0], [1.2, 0, .9, 0, 0]]))

# =============================== 4. The last run (morning, 20 bars)
DAY = dict(clock=7.4)
def day(name, n, keys, start, speed, goes=None, **more):
    """On the lap itself, `start` metres from its first mark on; with the black one when it has somewhere to be."""
    route = on_lap(start); more = dict(dict(DAY, shake=.45), **more)
    if goes: duo(name, n, keys, route, 0, speed, goes, story=WORN, **more)
    else: ride(name, bars(n), keys, side=more.pop('side', 1.7), speed=speed, roll=more.pop('roll', 2.0), story=WORN, **route, **more)
day('f2_mosque', 1, [[0, 9.6, -3.6, .7, -5, 1.6, 3.0, 64], [2.2, 8.0, -4.6, .6, -5, 2.4, 3.4, 66]], 22945, 80)
day('f4_chase', 1, [[0, 6.6, -1.6, 1.0, -7, .4, 1.1, 54], [2.2, 5.8, -1.9, .95, -7, .5, 1.1, 54]], 24400, 100, [[-3, -22, -3.0], [0, -15, -3.1], [2.4, -5.5, -3.2]])
day('f5_traffic', 1, [[0, -7.4, 0, 1.6, 8, 0, 1.0, 84], [2.2, -6.8, 0, 1.4, 8, 0, 1.0, 88]], 26500, 120, with_=CITY, shake=.8)
day('f7_flames', 1, [[0, 8.6, -3.0, .7, -6, 1.0, 5.4, 70], [2.2, 7.0, -4.2, .6, -6, 1.6, 6.6, 70]], 31965, 85, [[-3, -14, .8], [0, -12, .6], [2.4, -8, 1.2]])
# A bent car still flies: the wheel close by, then the road.
day('f1_launch', 1, [[0, 6.2, 2.6, .5, .6, .2, .7, 50], [2.2, 4.6, 3.0, .45, .6, .2, .7, 54]], 23650, 70, shake=.6, begin=25)
day('f3_low', 1, [[0, 2.6, -1.75, .42, 9, -.4, 1.2, 70], [2.2, 2.3, -1.85, .40, 9, -.2, 1.3, 72]], 27800, 120, with_=CITY, shake=.7)

# --- By the sea, under the hill: the road is wide and he pushes for the last time.
SEA = dict(clock=7.4)
def sea(name, n, keys, start, speed, goes, **more): duo(name, n, keys, NORTH, start, speed, goes, story=WORN, **dict(SEA, shake=.5, **more))
sea('f8_beside', 1, [[0, 8.6, -4.6, .8, 0, 1.4, .9, 54], [2.2, 7.2, -5.2, .7, 0, 1.5, .9, 54]], 620, 120, [[-3, -11, 3.2], [0, -5, 3.2], [1.0, -1.4, 3.1], [2.4, -.2, 3.2]])
sea('f9_push', 1, [[0, -9.0, 1.4, 1.5, 3, 1.4, .9, 52], [2.2, -8.0, 1.6, 1.3, 3, 1.5, .9, 52]], 860, 125, [[-3, -.6, 3.4], [0, -.2, 3.3], [.5, 0, 2.3, -5], [.9, 0, 3.2, 1], [1.4, -.2, 3.6, 0], [1.8, 0, 2.25, -6], [2.4, -.4, 3.3, 4]], lag=.25)
# One push too many: he goes across, over the kerb, and rolls.
sea('f11_fly', 2, [[0, 3.4, -2.3, 1.5, -9, 1.6, .9, 58], [1.4, 3.2, -2.4, 1.6, -14, 2.4, 1.0, 54], [4.2, 2.9, -2.5, 1.8, -34, 4, 1.0, 46]], 1060, 120, [[-3, -3.5, 3.3], [0, -3.8, 3.2], [.35, -4.2, 2.5, -8], [.7, -5.2, 3.0, 22], [1.0, -6.6, 4.2, 48], [4.2, -9, 5, 60]],
    fling=[.85, 25, 7, 3.2, 210, 18, 120], speeds=[[0, 1], [.6, .8], [.9, .33], [4.2, .33]], lag=.2)
# The road is free. He looks back, and brakes.
ride('f12_free', bars(1), [[0, 7.4, 1.7, 1.0, -3, -.4, .95, 44], [2.2, 6.6, 1.3, .95, -3, -.3, .95, 42]], side=1.7, speed=100, roll=2.0, story=WORN, shake=.4, **SEA, **from_(NORTH, 1130))
ride('f13_brake', bars(1), [[0, 6.4, -2.2, .6, -.6, .2, .75, 48], [2.2, 5.0, -2.5, .55, -.6, .1, .75, 46]], shake=.4, lag=.35, side=1.7, empty=True, story=WORN, **SEA,
     **from_(NORTH, 1180, speed=95, roll=1.6, hands=[[-1.0, 0, 1, 0, 0], [.35, 0, 0, .8, 0], [1.2, .15, 0, 1, 0]]))
# He runs back to him.
FAR_ON = 1420                                             # metres on the road by the sea where the red car stands, and 46 m behind it the black one on its side
RED = from_(NORTH, FAR_ON); s0 = roads.walk(RED['at'], RED['toward'], 80, 1.7); BACK = line(NORTH, FAR_ON, back=120)
def near_red(on, right, up=0.0):
    r = from_(NORTH, FAR_ON - 120); w = roads.walk(r['at'], r['toward'], 400, 0); return along(w, 120 + on, right, up)
LYING = dict(BLACK, by='way', way=line(NORTH, FAR_ON - 46, back=60, side=5.0), goes=[[-3, 60, 0, 64]], lean=96, smokes=1.0, parked=True)
STAND = ['-BakuPeople', '-BakuStart=%.2f %.2f %.2f %.2f %.2f' % (*s0[0], s0[3][0], s0[3][1])]
shot('f14_out', bars(2), [[0, *near_red(6.5, -2.6, .9), *near_red(-20, 2.6, 1.0), 44], [4, *near_red(5.6, -2.4, 1.0), *near_red(-24, 2.8, 1.0), 42]], roll=1.0, steps=16, shake=.3, stop=4.0, args=STAND, **SEA,
     man=dict(goes=[[-9, *near_red(-.4, -.6)[:2], 1], [-.8, *near_red(-44, 3.0)[:2], 1]]), story=dict(WORN, cast=[LYING]))
shot('f15_him', bars(2), [[0, *near_red(-52, -3.4, .8), *near_red(-42, 3.4, 1.1), 48], [4, *near_red(-51.2, -2.6, .85), *near_red(-42, 3.4, 1.1), 46]], roll=1.0, steps=16, shake=.25, stop=2.8, args=STAND, **SEA,
     man=dict(goes=[[-9, *near_red(-26, 1.2)[:2], 1], [-.8, *near_red(-43.4, 1.9)[:2], 1]]), story=dict(WORN, cast=[LYING], folk=[dict(name='Kamran', at=near_red(-43.8, 3.3), sees=near_red(-41, 0), does=0)]))
# Up the hill, slowly now.
HILL = dict(at=(-876, -1580), toward=(-883, -1432))
ride('f16_hill', bars(2), [[0, -9, 3.0, 1.7, 10, -.6, 1.4, 52], [4, -8.4, 2.6, 1.6, 10, -.6, 1.5, 50]], shake=.25, side=1.0, speed=42, roll=2.0, story=WORN, **SEA, **HILL)

# =============================== 5. The seventh mark (6 bars): Gulustan Street, high over the bay
DOWN = dict(at=(-990, -1316), toward=(-930, -1373))
D0 = roads.walk(DOWN['at'], DOWN['toward'], 220, 1.7); D3 = roads.walk(DOWN['at'], DOWN['toward'], 220, 0)
def down(on, right, up=0.0): return along(D3, on, right, up)
LADA = dict(wears='SovietSaloonOld', model=1, parked=True, by='way', way=[[round(v, 2) for v in p] for p in D0], goes=[[-3, 88, -4.1, 0]])
FATHER = dict(name='Vagif', at=down(91.5, -6.0), sees=down(100, -40), does=0)        # at the rail, over the bay
LAST = dict(clock=7.1, args=None)
ride('z1_lada', bars(3), [[0, *down(70, -.8, 1.25), *down(94, -3.2, 1.0), 48], [5.9, *down(72, -1.0, 1.4), *down(94, -3.0, 1.0), 46]], mode='fly', side=1.7, speed=30, roll=2.0, metres=200, shake=.15, stop=5.6, clock=7.1, with_=['-BakuPeople'], story=dict(WORN, cast=[LADA], folk=[FATHER]),
     hands=[[-2, 0, .35, 0, 0], [1.6, 0, 0, .25, 0], [4.2, 0, 0, 1, 0]], begin=30, **DOWN)
ride('z2_up', bars(4), [[0, *down(68, -.4, 2.0), *down(100, -2.4, .8), 50], [2.4, *down(60, 0, 8), *down(130, -6, -4), 54], [7.8, *down(20, 10, 62), -560, -1420, -20, 58]], mode='fly', side=1.7, speed=0, begin=0, roll=1.0, metres=200, shake=.15, clock=7.1, with_=['-BakuPeople'],
     story=dict(WORN, cast=[LADA], folk=[FATHER]), at=tuple(down(80, 0)[:2]), toward=tuple(down(98, 0)[:2]))

# Somebody below the towers, by day: the street runs away from them, so they stand right over it for who looks back.
T0 = roads.walk((-1290, -1238), (-1300, -1250), 200, 0)
def towers(on, right, up=0.0): return along(T0, on, right, up)
meet('f6_elnur', 2, [[0, *towers(124, .6, .9), -1348, -1090, 122, 66], [4, *towers(122.6, .3, .9), -1348, -1090, 126, 64]], towers(118.5, .9)[:2], towers(114.2, .3)[:2], 'Elnur', towers(112.4, -1.1), towers(118, .6), (*towers(100, 0)[:2], *towers(90, 0)[:2]), clock=7.4, shake=.2, stop=4.0, focus=9)

# =============================== The cut. Bars of the music: 16 of evening, 16 of night, 8 of dawn, 18 of morning, 6 at the end.
S = lambda **k: dict(STONE, **k)
CUT = [
    ('n01_sunset', 3, 0, 0), ('m1_walk', 2, 0, 0, N), ('m2_crescent', 1, 0, 0, N), ('a_back', 2, 0, 0, N), ('a_lamp', 1, 0, 0, N), ('m4_car', 2, 0, 0, N), ('a_paper', 2.5, 0, 0, N), ('a_words', 1.5, 0, 0, N), ('d2_burn', 1, 0, .9, N),
    ('e01_launch', 1, 0, .7, dict(N, flash=.2, **{'pass': (130, 1.25, 3.6)})), ('b1_rena', 2, 0, 0, N), ('b2_gov', 1, 0, .4, N), ('b3_wait', 1, 0, .5, N), ('b5_center', 1, 0, .35, N), ('b5_aysel', 1, 0, 0, N), ('b4_taxi', 1, 0, .3, N), ('e09_traffic', 1, 0, .35, N),
    ('b4_behind', 1, 0, .4, N), ('b6_top', 1, 0, .15, N), ('b8_stadium', 1, 0, .2, N), ('b7_side', 1, 0, .4, N), ('b10_ram', 1, 0, .5, N), ('b11_spin', 2, 0, .6, dict(N, dark=1.3)),
    ('c1_far', 2, 0, 0), ('c2_man', 1.5, 0, 0), ('g1_dawn', 1.5, 0, 0), ('c3_three', 1, 0, 0), ('c4_start', 1, 0, .5), ('c5_go', 1, 0, .4),
    ('f1_launch', 1, 0, .7, S(flash=.2)), ('f2_mosque', 1, 0, .3, S()), ('f5_traffic', 1, 0, .35, S()), ('f4_chase', 1, 0, .35, S()), ('f6_elnur', 2, 0, 0, S()), ('f8_beside', 1, 0, .4, S()), ('f9_push', 1, 0, .4, S()),
    ('f11_fly', 2, 0, .4, S()), ('f12_free', 1, 0, .4, S()), ('f13_brake', 1, 0, .5, S()), ('f14_out', 2, 0, 0, S()), ('f15_him', 2, 0, 0, S()), ('f16_hill', 2, 0, .2, S()),
    ('z1_lada', 3, 0, .15, S()), ('z2_up', 3, 0, 0, S(dark=1.2)),
]
TITLE_BARS = 3
END = sum(c[1] for c in CUT); TITLE_AT = END - 1.6
WHERE = {}
for one in CUT: WHERE[one[0]] = sum(c[1] for c in CUT[:len(WHERE)])
low = lambda text, shot_name, after, long, size=.05: (text, WHERE[shot_name] + after, long, 'low', size)
TEXTS = [low('Ten years ago, my father drove into the night.', 'n01_sunset', .55, 2.2), low('He never came home.', 'm1_walk', .3, 1.5), low('Tonight, his car did.', 'a_back', .75, 1.2), low('In-engine footage', 'm4_car', .3, 1.3, .034),
         low('Find me.', 'a_words', .25, 1.2), low('Somebody else is looking for him.', 'b3_wait', .05, 1.8), low('Three places left.', 'c3_three', .05, .95), low('I could drive on.', 'f12_free', .1, .95), low('He would have stopped.', 'f14_out', .5, 1.6)]
# Seven dots below, one for each mark on the map: [from this bar on, how many are full].
DOTS = [(WHERE['e01_launch'] + .1, 0), (WHERE['b1_rena'] + .5, 1), (WHERE['b2_gov'] + .5, 2), (WHERE['b5_aysel'] + .3, 3), (WHERE['b8_stadium'] + .5, 4), (WHERE['f2_mosque'] + .5, 5), (WHERE['f6_elnur'] + .4, 6), (WHERE['z1_lada'] + 1.9, 7), (END - 2.2, None)]
NODOTS = [(WHERE['b11_spin'] + .9, WHERE['c3_three'])]      # none while everything is dark and still
def sound(BAR, at, END):
    music, hits, sea, _ = night.sound(BAR, at, END)
    S = 'unreal/Content/Sounds/'; when = lambda name: WHERE[name] * BAR
    return music, hits, sea, [[S + 'door_1.wav', when('m4_car') + 3.3, .8], [S + 'crash_2.wav', when('b10_ram') + .95, .7], [S + 'crash_4.wav', when('b11_spin') + .05, .8], [S + 'crash_2.wav', when('f9_push') + .5, .6], [S + 'crash_4.wav', when('f9_push') + 1.8, .6],
                              [S + 'crash_2.wav', when('f11_fly') + 1.6, .8], [S + 'glass_1.wav', when('f11_fly') + 1.9, .5]]
