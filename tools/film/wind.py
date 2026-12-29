"""The teaser "Wrong again" (WIND.md). The wind of Baku saw every stone go up and knows every street. Then you come: three times it bets where you go, three times you do something else, and a red line goes
   through its words. The second thread: the hill of the Flame Towers is empty in every picture (BARE) until the end, when they come up and burn.
   FILM=wind NEWCARS=1 python3 tools/film/shots.py [name ...] ; CITY_ROOT=<the checkout with the map> FILM=wind python3 tools/film/wind.py tells where a flight comes too near to something."""
import math, sys
import seven
from seven import *
from shots import SHOTS
from shots import shot
SHOTS.clear()
CITY_LIFE = ['-BakuPeople', '-BakuTraffic', '-BakuCars=140']
FLIGHTS = []
def fly(name, seconds, clock, keys, life=(), stand=None, **more):
    """keys: [second, eye, looks at, degrees wide]. `stand`: where the red car waits, so that the city around it is filled with people and cars."""
    FLIGHTS.append(name); at = stand or (-1454, -1418, 95, -1678, -1456)
    shot(name, seconds, [[t, *eye, *to, wide] for t, eye, to, wide in keys], clock=clock, args=list(life) + ['-BakuStart=%.1f %.1f %.1f %.1f %.1f' % at], **dict(dict(shake=.25, steps=12, stop=11, warm=20), **more))
FLAMES = (-1365, -1115)

# --- 1. The city grows: one flight without a cut, 900 years in one morning. Second = beat; the song steps up on 5 and 17 (8 and 20 of the film).
ERAS = {1: 1.9, 2: 5.6, 3: 7.9, 4: 9.6, 'wall': (1.4, 3.0)}
# It begins right at the tower, for the avenue lies in the ground itself and the year 1100 had none. Over the filling Old City, low along the shore, to the Crescent as it comes out of the sea, then through its arch (57 m wide there)
# and up: the last houses run away before us to the hill of the Flame Towers, which stays bare.
GREAT = [
    (0, (-402, -470, -17), (-449, -428, -4.5), 60), (1.8, (-412, -494, -10), (-449, -428, 2), 62), (3.2, (-440, -560, 22), (-600, -430, -2), 64), (4.4, (-560, -640, 52), (-680, -330, 0), 62), (6.0, (-640, -560, 50), (-640, -250, 0), 64), (7.2, (-540, -330, 42), (-330, 0, -8), 66),
    (8.3, (-330, -130, 38), (120, 60, -8), 66), (9.3, (150, -90, 30), (700, 230, 0), 64), (10.4, (640, -150, 24), (1250, 180, 20), 64), (11.6, (1010, -260, 24), (1353, 215, 40), 62), (13.8, (1240, -190, 36), (1366, 270, 50), 62),
    (15.4, (1328, 120, 46), (1390, 520, 56), 64), (16.2, (1356, 250, 54), (1380, 640, 70), 66), (17.2, (1362, 440, 84), (1100, 950, 40), 66), (18.4, (1376, 680, 150), (740, 480, 20), 64), (20.0, (1385, 850, 205), (260, 80, 10), 62), (21.5, (1370, 895, 222), (80, -60, 10), 60)]
def grown(name, seconds, clock, keys, eras, near, set_=None, speeds=4, only=None, quick=1.0, **more):
    import grow
    k = [[t, *eye, *to, wide] for t, eye, to, wide in keys]; plan = grow.plan(k, eras, near, set_, quick=quick, late=seconds - 2.2) if only is None else dict(tiles=[], marks=[m for m in grow.plan(k, eras, near, set_)['marks'] if m[0].startswith(only)])
    shot(name, seconds, k, clock=clock, args=['-BakuEmpty', '-BakuStart=-1454.0 -1418.0 95.0 -1678.0 -1456.0'], speeds=[[0, speeds], [seconds, speeds]], story=dict(grow=plan), **dict(dict(shake=.25, steps=8, stop=11, warm=25), **more)); return plan
G = grown('g_all', 21.5, [[0, 6.38], [4, 6.7], [9, 7.0], [15, 7.25], [21.5, 7.45]], GREAT, ERAS, [[0, 500], [5, 650], [7.4, 1000], [9.6, 1600], [13.4, 1700], [16.0, 1900], [17.6, 3000], [19.3, 9000]],
    {'MaidenTower': (.1, 2.1), 'GovernmentHouse': (8.2, 1.7), 'CrescentHotel': (10.2, 2.8), 'CrescentTower': (10.9, 2.6), 'CrescentMall': (10.7, 2.0), 'PortBakuTower1': (11.8, 2.6), 'PortBakuTower2': (12.1, 2.6), 'Ismailiyya': (5.7, 1.5), 'HappinessPalace': (5.4, 1.5), 'TaghiyevPalace': (6.6, 1.5), 'MuseumCentre': (7.0, 1.5),
     **{n: (99, 1) for n in ('FlameSouth', 'FlameNorth', 'FlameWest', 'FlamePodium')}}, quick=.6)

# --- 2. The end. From behind the hill, over the whole bay with its lamps and the Crescent far away: the three towers come up as black shapes, and on the last blow of the song the same picture burns.
def fire(t): return ((-1836 + 5 * t, -1196 + 9 * t, 196 - .8 * t), (-1000, -1100, 118 + .6 * t), 60 - .2 * t)
grown('g_fire', 7, [[0, 19.55], [7, 19.66]], [(t, *fire(t)) for t in (0, 3.5, 7)], {1: -9, 2: -9, 3: -9, 4: -9, 'wall': (-9, -9)}, [[0, 9000], [7, 9000]],
      {'FlamePodium': (1.4, 2.2), 'FlameSouth': (.8, 5.6), 'FlameNorth': (1.2, 5.6), 'FlameWest': (.4, 5.6)}, speeds=1, only='Flame', warm=30)
SHOTS['g_fire']['grow']['dull'] = [n + '=/Game/City/M_Road' for n in ('FlameSouth', 'FlameNorth', 'FlameWest')]
NIGHT = dict(warm=42.5)
fly('f_fire', 4, 19.68, [(t, *fire(t + 6.5)) for t in (0, 2, 4)], **NIGHT)
# The name stands on the water under them. (The towers show their colours, their flag and the fire in turn: after 40 s they burn, in a quick try too.)
fly('f_sea', 8, 19.72, [(0, (300, -1900, -23), (-1130, -1090, 24), 42), (8, (270, -1885, -23), (-1130, -1090, 24), 40)], **NIGHT)
for _n in ('f_fire', 'f_sea'): SHOTS[_n]['warm'] = 42.5

# --- The film before the towers: they never stand in it.
BARE = dict(tiles=[], marks=[m for m in G['marks'] if m[0].startswith('Flame')])
def bare(*names):
    for n in names: SHOTS[n]['grow'] = BARE
def far(line, place):
    """How many metres along a way the nearest point to a place is."""
    k = min(range(len(line)), key=lambda i: math.dist(line[i][:2], place)); return sum(math.dist(a[:2], b[:2]) for a, b in zip(line[:k], line[1:k + 1]))
def lada(line, goes, **more): return dict(dict(wears='SovietSaloonOld', model=1, way=line, goes=goes), **more)
def cars(name, seconds, keys, cast, points, clock, mode='car', args=(), folk=(), **more):
    shot(name, seconds, keys, mode=mode, follows=0, clock=clock, args=hidden(points) + list(args), roll=2.0, story=dict(cast=cast, folk=list(folk)), **dict(dict(steps=32, stop=4.0, shake=.35), **more))

# 0. It starts in the middle of a slide: towards us along the avenue, the Maiden Tower beside it, the sun just over the sea.
DOWN = [(-58, -78), (-233, -233), (-365, -364), (-547, -629)]; _d = way(DOWN)
_k = 512
cars('w_cold', 4, [[0, *along(_d, _k, -9.5, .8), *along(_d, _k - 24, 0, 1.0), 60], [.8, *along(_d, _k, -9.5, .8), *along(_d, _k - 12, 1, 1.6), 63], [1.7, *along(_d, _k, -9.6, .8), *along(_d, _k - 3, 5, 3.0), 65], [4, *along(_d, _k, -9.8, .8), -449, -428, -7, 61]],
     [lada(_d, [[-3, _k - 108], [-1, _k - 52], [-.3, _k - 34, 0, -20], [.2, _k - 23, 0, -48], [.8, _k - 12, -.2, -76], [1.5, _k - 5, -.3, -88], [2.3, _k - 1.4, -.4, -92], [3.4, _k - .8, -.4, -92], [6, _k - .8, -.4, -92]])], DOWN, 7.2, mode='fly', args=['-BakuAlone'], shake=.5)
# 1. (the city; then its streets from close by, with those who live in them) 2. Silence: an old car stands there in the first sun, and goes.
_w = far(_d, (-368, -385))
ride('w_wait', 4, [[0, *along(_d, _w + 6.4, -2.0, .55), *along(_d, _w + 1.2, .3, .72), 34], [4, *along(_d, _w + 5.6, -1.7, .55), *along(_d, _w + 1.2, .2, .72), 32]], mode='fly', side=0, speed=0, begin=0, roll=1.0, metres=120, shake=.1, stop=2.0, clock=6.95, wears='SovietSaloonOld', model=1,
     with_=['-BakuAlone'], at=tuple(along(_d, _w)[:2]), toward=tuple(along(_d, _w + 12)[:2]), hands=[[-2, 0, 0, 0, 1], [2.1, 0, 0, 0, 1], [2.2, 0, .7, 0, 0]])
# 3. The first bet, in one picture: the bus goes straight on, the white car slides round the corner on the hit (3.0). Neftchilar avenue, Rashid Behbudov street.
TURN = [(-120, -160), (268, 25), (383, 430)]; _t = way(TURN); _c = far(_t, (505, 127)); STRAIGHT = [(-120, -160), (268, 25), (756, 232)]; _g = way(STRAIGHT); _b = far(_g, (505, 127))
FORK = lada(_t, [[-3, _c - 86], [0, _c - 45], [2.6, _c - 9], [3.2, _c, 0, -14], [3.9, _c + 9, .6, -46], [4.7, _c + 20, 1.0, -38], [5.6, _c + 34, .4, -10], [6.4, _c + 49, 0, 0], [9, _c + 100]])
cars('w_fork', 5, [[0, *along(_t, _c - 65, -1.0, 8.2), *along(_t, _c - 36, .4, 0), 52], [2.4, *along(_t, _c - 34, -1.0, 9.6), *along(_g, _b - 2, .4, 0), 54], [3.1, *along(_t, _c - 26, -1.5, 10.0), *along(_g, _b + 5, .4, .5), 55], [4.0, *along(_t, _c - 19, -2.0, 9.8), *along(_t, _c + 9, 0, .5), 54], [5, *along(_t, _c - 13, -2.0, 9.0), *along(_t, _c + 30, 0, .8), 50]],
     [FORK, dict(wears='CityBus', way=_g, goes=[[-3, _b - 46], [0, _b - 14], [6, _b + 52]])], TURN, 8.7, mode='fly', args=['-BakuPeople'], shake=.25)
# The player's own view of it, with what the player reads.
ride('w_chase', 5, [[0, -6.6, 0, 2.35, 8, 0, .9, 72], [5, -6.6, 0, 2.35, 8, 0, .9, 74]], at=(459, 258), toward=(433, 315), speed=74, begin=60, roll=1.0, metres=520, clock=9.0, wears='SovietSaloonOld', model=1, with_=['-BakuPeople', '-BakuTraffic', '-BakuCars=90'], stop=5.6, shake=.3, steps=24)
SHOTS['w_chase']['screen'] = True
# Between a bus and a van, both slower: 40 cm of air on each side.
_v = _b - 330
cars('x_weave', 3, [[0, 7.4, 1.6, .7, 0, -.2, .9, 52], [1.6, 6.6, .9, .75, 0, -.2, .9, 54], [3, 6.0, -1.2, .8, 0, 0, .9, 52]],
     [lada(_g, [[-3, _v - 60, -3.4], [0, _v, -3.4], [2.2, _v + 49, -3.4, 0], [2.9, _v + 65, -1.5, -6], [3.6, _v + 81, 0, 0], [5, _v + 112]]),
      dict(wears='CityBus', way=_g, goes=[[-3, _v - 9], [4, _v + 63]]), dict(wears='Van', model=1, way=_g, goes=[[-3, _v - 1, -6.6], [4, _v + 71, -6.6]]), dict(wears='SovietSaloon', model=0, way=_g, goes=[[-3, _v + 30, .3], [4, _v + 106, .3]])], STRAIGHT, 9.3, args=['-BakuPeople'], shake=.6)
# The corner of the bus once more, by night and from the kerb: a sports car comes round it sideways.
cars('x_hyper', 3, [[0, *along(_t, _c + 33, 4.6, .55), *along(_t, _c - 4, 0, .7), 40], [1.3, *along(_t, _c + 33, 4.6, .55), *along(_t, _c + 8, .6, .7), 42], [2.2, *along(_t, _c + 33.4, 4.6, .6), *along(_t, _c + 26, .6, .7), 50], [3, *along(_t, _c + 33.8, 4.6, .6), *along(_t, _c + 46, 0, .8), 54]],
     [lada(_t, [[-3, _c - 100], [0, _c - 24], [.7, _c - 7], [1.1, _c + 1, 0, -20], [1.6, _c + 10, .8, -50], [2.2, _c + 23, 1.1, -40], [2.8, _c + 38, .4, -12], [3.4, _c + 54, 0, 0], [6, _c + 120]], wears='MidWedge', model=7)], TURN, 20.3, mode='fly', args=['-BakuPeople'], shake=.5)
# 4. The second bet: a bus stands there with its doors to him, he runs past it and down into the metro.
_i = way([(-977, -546), (-982, -430), (-948, -315)]); _m2 = far(_i, (-980, -474)); BUS = dict(wears='CityBus', way=_i, parked=True, goes=[[-3, _m2 + 24, 1.6]])
cars('w_stop', 3, [[0, *along(_i, _m2 + 4, -9.5, .9), *along(_i, _m2 - 5, 6, 2.6), 58], [3, *along(_i, _m2 + 4.4, -9.0, .9), *along(_i, _m2 - .5, 6, 2.6), 56]],
     [lada(_i, [[-3, _m2 - 60], [0, _m2 - 24], [.8, _m2 - 12, .3, -10], [1.5, _m2 - 5, .8, -24], [2.1, _m2 - 2.6, 1.0, -26], [2.6, _m2 - 2.2, 1.0, -26], [6, _m2 - 2.2, 1.0, -26]]), BUS], [(-977, -546), (-982, -430), (-948, -315)], 11.5, mode='fly', args=['-BakuPeople'])
STAND = lada(_i, [[-3, _m2 - 2.2, 1.0]], parked=True)
shot('w_run', 5, [[0, -4.2, .9, 1.7, 5, .4, 1.3, 56], [3, -3.8, .9, 1.7, 5, .2, 1.2, 56], [5, -3.4, .6, 1.9, 5, 0, .3, 58]], mode='car', clock=11.5, roll=2.0, shake=.5, stop=4.0, warm=20, steps=24, args=away(along(_i, 6, 1.7), along(_i, 18, 1.7)[:2]) + ['-BakuPeople'],
     man=dict(goes=[[-3, *along(_i, _m2 - 8, 2.6)[:2], 1], [-.3, *along(_i, _m2 + 5, 3.4)[:2], 1], [1.6, -965, -463, 1], [2.6, -951, -459, 1], [3.6, -938, -455, 1], [5, -928, -452, 1]]), story=dict(cast=[STAND, BUS]))
def hall(name, station, to, keys, seconds=3, does='leaves', at=1.0, **more): metro(name, seconds, keys, 'station', below(at, does, start=station, to=to, room=3.0), **more)
metro('u_doors', 3, [[0, 49.9, 1.5, 1.45, 49.9, 9, 1.4, 50], [3, 49.9, 2.0, 1.45, 49.9, 9, 1.4, 46]], 'station', below(1.0, 'shuts', room=3.2, folk=[rider('Driver', [8.4, -.6, 0], [30, -.6, 0])]), args=['-BakuPeople', '-BakuAlone'])
metro('u_leaves', 3, [[0, 100, 6.4, 1.5, 60, 11.4, 1.7, 42], [3, 96, 6.4, 1.5, 58, 11.4, 1.7, 42]], 'station', below(-.4, 'leaves'))
metro('u_tunnel', 3, [[0, 9.72, -.42, 1.72, 40, -.2, .9, 60]], 'train', below(-20.0, 'leaves', wagon=0), shake=.4)
# 5. Where is he? The wind looks for him all over the city.
fly('h_old', 3, 17.4, [(0, (-622, -585, 50), (-789, -421, 14), 56), (3, (-650, -545, 40), (-789, -400, 12), 56)])
fly('h_center', 3, 17.6, [(0, (1950, 2625, 44), (2112, 2895, 20), 56), (3, (1990, 2665, 34), (2112, 2895, 22), 56)])
fly('h_crescent', 6, 18.45, [(0, (1020, -420, -22), (1353, 200, 42), 48), (6, (1130, -250, -23), (1353, 200, 46), 52)])
# ... and the hill, bare, in the very picture that ends the film.
fly('h_bare', 3, 18.3, [(0, (300, -1900, -23), (-1130, -1090, 24), 42), (3, (285, -1892, -23), (-1130, -1090, 24), 41)])
# The streets from close by: neighbours in a lane of the Old City with its carpets, the Fountain Square.
def folk(rows): return [who(n, at, sees, does) for n, at, sees, does in rows]
shot('l_lane', 3, [[0, *lane(40, .5, 1.5), *lane(10, -.3, 1.5), 42], [3, *lane(36, .4, 1.5), *lane(8, -.3, 1.5), 42]], clock=9.6, shake=.4, stop=4.0, warm=20, args=FAR + ['-BakuPeople', '-BakuAlone'],
     story=dict(folk=folk([('Rena', lane(29.0, 2.3), lane(28.0, 1.2), TELLS), ('Sevda', lane(27.9, 1.3), lane(29.0, 2.3), CHATS), ('Kamran', lane(24.5, -1.9), lane(33, -.5), CALLS), ('Murad', lane(19.5, .9), lane(18.4, 0), CHATS), ('Leyla', lane(18.3, .1), lane(19.5, .9), TELLS)])))
fly('l_square', 3, 10.4, [(0, (-468, 60, -13.3), (-496, 101, -12.4), 50), (3, (-470.4, 63.6, -13.3), (-497, 102, -12.4), 50)], life=['-BakuPeople'], stand=(-408, 41, -15, -400, 63), shake=.4, stop=4.0,
    story=dict(folk=folk([('Elnur', (-477.6, 68.5, -15), (-476, 70, -15), CHATS), ('Aysel', (-476.2, 69.8, -15), (-477.6, 68.5, -15), TELLS), ('Leyla', (-471.5, 77, -15), (-480, 90, -15), CALLS), ('Murad', (-486, 82, -15), (-485, 84, -15), CHATS), ('Sevda', (-485, 83.6, -15), (-486, 82, -15), TELLS)])))
# 6. The motorcycle along the sea, the last sun from over the hill.
# No street runs beside the water, so he takes the promenade itself: 7 m from the rail, where no bench stands. Behind him the Crescent, before him the bare hill.
def smooth(P, step=3.0):
    """A soft line through hand-made places (Catmull-Rom)."""
    out = []
    for a, b, c, d in zip([P[0]] + P, P, P[1:], P[2:] + [P[-1]]):
        n = max(1, round(math.dist(b[:2], c[:2]) / step))
        out += [tuple(round(.5 * (2 * q + (r - p) * (k / n) + (2 * p - 5 * q + 4 * r - s) * (k / n) ** 2 + (3 * q - p - 3 * r + s) * (k / n) ** 3), 2) for p, q, r, s in zip(a, b, c, d)) for k in range(n)]
    return out + [P[-1]]
QUAY = smooth([(84, -247, -25.1), (33, -280, -26.8), (-15, -316, -27.5), (-63, -353, -27.5), (-109, -392, -27.5), (-153, -433, -27.5), (-195, -475, -27.5), (-236, -520, -27.5), (-276, -565, -27.5), (-313, -613, -27.5), (-348, -661, -27.5), (-383, -711, -27.5), (-409, -754, -27.5)])
def voge(line, start, speed, seconds): return dict(wears='Voge', way=line, goes=[[t, round(start + t * speed / 3.6, 1)] for t in (-3, seconds + 1)])
cars('b_pass', 4, [[0, 9.0, 3.6, .8, 0, -.4, 1.0, 44], [2, 6.4, 4.6, .9, 0, -.2, 1.0, 46], [4, 1.5, 5.2, 1.1, .4, 0, 1.0, 50]], [voge(QUAY, 215, 88, 4)], DOWN, 18.6, shake=.5)
# In the last second he leans away from the water, up to 6 m/s2 to the right.
AWAY = [along(QUAY, m, 2.6 * max(0, (m - 396) / 24.4) ** 2.4) for m in range(0, 470, 3)]
for _ in range(6): AWAY = AWAY[:1] + [[(p[k] + 2 * q[k] + r[k]) / 4 for k in range(3)] for p, q, r in zip(AWAY, AWAY[1:], AWAY[2:])] + AWAY[-1:]
cars('b_sea', 5, [[0, -6.8, 2.2, 2.1, 14, -4.0, .8, 60], [5, -5.6, 1.6, 1.8, 14, -3.4, 1.0, 58]], [voge(AWAY, 330, 88, 5)], DOWN, 18.7, shake=.5)
# Then he is high over it all: he comes along the ridge of Bayil out of the sun, leans round the bend, and the eye that follows him finds the whole bay.
RIDGE2 = [(-1480, -2215), (-1335, -2265), (-1270, -2189)]; _r = way(RIDGE2); _q = far(_r, (-1276, -2249)); _y = ground(-1276, -2249); COMES = [[-3, _q - 78], [0, _q - 37], [2.8, _q], [7, _q + 42]]
def follows(eyes, line, goes, seconds, then, wide):
    """An eye that goes from eyes[0] to eyes[1] and turns with him, evenly, and after `then` = [second, bearing, up] stays on the view behind him. Every place it looks at is 60 m away, or the turn would jump."""
    def his(t):
        eye = at(t); a, b = next((a, b) for a, b in zip(goes, goes[1:]) if a[0] <= t <= b[0]); p = along(line, a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]), 0, .9); return math.atan2(p[1] - eye[1], p[0] - eye[0]) % (2 * math.pi), math.atan2(p[2] - eye[2], math.dist(p[:2], eye[:2]))
    at = lambda t: [round(p + (q - p) * t / seconds, 2) for p, q in zip(*eyes)]; keys = []
    for k in range(round(seconds * 2) + 1):
        t = k / 2; near = [his(max(0, min(seconds, t + d / 5))) for d in range(-3, 4)]; turn, up = (sum(v[i] for v in near) / 7 for i in (0, 1)); f = max(0, min(1, (t - then[0] + 1.5) / 1.5)); f = f * f * (3 - 2 * f)
        turn, up = turn + (math.radians(then[1]) - turn) * f, up + (math.radians(then[2]) - up) * f
        eye = at(t); keys.append([t, *eye, *[round(v, 2) for v in (eye[0] + 60 * math.cos(turn), eye[1] + 60 * math.sin(turn), eye[2] + 60 * math.tan(up))], round(wide[0] + (wide[1] - wide[0]) * t / seconds, 1)])
    return keys
cars('b_up', 6, follows([(-1279, -2262, _y + 1.5), (-1269, -2262, _y + 5.0)], _r, COMES, 6, [4.4, 57, -3.5], (56, 58)), [dict(wears='Voge', way=_r, goes=COMES)], RIDGE2, 18.75, mode='fly', shake=.3)
# 7. The end: the bay from the terrace in the last gold (t_dark) and at night with its lamps (t_lit), the same picture twice: the cut lets the night come along the shore, from the Crescent to us. Then the hill.
TERRACE = [(0, (-1026, -1451, 68.2), (46, -551, -42), 42), (6, (-1027, -1452, 70.2), (46, -551, -46), 42)]; HIM = who('Driver', (-1020.1, -1442.9, 66), (300, -400))
for _n, _a in (('t_dark', 19.2), ('t_lit', 19.64)): fly(_n, 6, _a, TERRACE, life=['-BakuPeople', '-BakuAlone'], warm=30, story=dict(folk=[HIM]))
SHORE = [(1500, 330), (1240, 437), (756, 232), (268, 25), (-120, -160), (-365, -364), (-547, -629), (-610, -830), (-700, -1300), (-723, -1446), (-760, -1700)]      # the lamps' way: from the Crescent along the boulevard to under the terrace
def runs_on(w, h):
    """How late the night comes to each place of the picture `TERRACE`: first down the sky, then from the Crescent (.3) along the shore to under us (1). The place on the ground that a pixel sees, and how far along the shore it lies. For cut.py (`run`)."""
    from PIL import Image
    _, eye, to, wide = TERRACE[0]; f = [b - a for a, b in zip(eye, to)]; n = math.hypot(*f); f = [v / n for v in f]; r = [f[1], -f[0], 0]; n = math.hypot(*r); r = [v / n for v in r]; u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    k = math.tan(math.radians(wide) / 2); sw, sh = 240, max(2, round(240 * h / w)); _rim = max(.05, .5 + f[2] / math.hypot(f[0], f[1]) / (2 * k) * sw / sh); im = Image.new('L', (sw, sh)); legs, L = [], 0
    for a, b in zip(SHORE, SHORE[1:]): d = math.dist(a, b); legs.append((a, b, d, L)); L += d
    for y in range(sh):
        for x in range(sw):
            a, b = (2 * (x + .5) / sw - 1) * k, -(2 * (y + .5) / sh - 1) * k * sh / sw; d = [f[i] + r[i] * a + u[i] * b for i in range(3)]; far_ = (-20 - eye[2]) / d[2] if d[2] < -1e-3 else 9e9; far_ = min(far_, 6000 / math.hypot(d[0], d[1])); p = (eye[0] + d[0] * far_, eye[1] + d[1] * far_)
            best = min((math.dist(p, (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)), at_ + D * t) for A, B, D, at_ in legs for t in (max(0, min(1, ((p[0] - A[0]) * (B[0] - A[0]) + (p[1] - A[1]) * (B[1] - A[1])) / D ** 2)),))
            im.putpixel((x, y), round(255 * (.32 + .68 * best[1] / L if d[2] < 0 else .32 * min(1, y / (sh * _rim)))))
    return im.resize((w, h), Image.BICUBIC)
bare('w_cold', 'w_wait', 'w_fork', 'w_chase', 'x_weave', 'x_hyper', 'w_stop', 'w_run', 'h_old', 'h_center', 'h_crescent', 'h_bare', 'l_lane', 'l_square', 'b_pass', 'b_sea', 'b_up', 't_dark', 't_lit')

# =============================== The cut: a beat is a second. The hit of the song falls on second 30; from 51 on it leaves 24 beats out (the music there and 24 beats later is alike), so its loud part ends on 75.
SONG, JOIN, SKIP = 14.95 + 82, 51, 24
# Its own colours. Day: clear, without the yellow of the usual look, for its mornings and evenings are golden already. Night: deeper dark and a glow round what burns.
from night import NIGHT as GLOWS
LOOKS = dict(day=("scale={w}:{h}:flags=lanczos,format=gbrp16le,curves=master='0/0 0.10/0.07 0.28/0.265 0.55/0.59 0.82/0.89 1/0.995',curves=b='0/0.012 0.3/0.315 0.6/0.625 1/1':r='0/0 0.5/0.495 1/0.985',"
                  "split[a][b];[b]scale=iw/4:-2,curves=master='0/0 0.74/0 0.92/0.5 1/1',gblur=sigma={g},scale={w}:{h}[c];[a][c]blend=all_mode=screen:all_opacity=0.18,vignette=angle=PI/10:eval=init"), night=GLOWS)
N, GOLD = dict(look='night'), dict(fix='colorbalance=rm=-.05:bm=.09:rh=-.03:bh=.06:gm=-.01')
CUT = [
    ('w_cold', 3, .9, .9), ('g_all', 19, 0, 0, GOLD), ('l_lane', 2, .5, .4), ('w_wait', 3, .2, .8), ('w_fork', 4.5, 0, .6), ('w_chase', 2.5, 0, .7), ('x_weave', 2, .9, .7), ('w_stop', 1.5, .9, .6), ('w_run', 4.5, .5, .3), ('u_doors', 1.5, .5, .3), ('u_leaves', 1.5, 1, .3),
    ('h_old', 1, .5, 0), ('h_center', 1, .5, 0), ('h_crescent', 1, 1.5, 0), ('h_bare', 1, .5, 0), ('x_hyper', 2, .95, .7, dict(N, crop=.8, fix='eq=gamma=1.45:saturation=1.12')), ('b_pass', 3, 0, .5, dict(fix=GOLD['fix'] + ",curves=master='0/0 .55/.52 1/.86'")), ('b_sea', 4, 0, .5, GOLD), ('b_up', 4, 1.0, .5),
    ('t_lit', 6, 0, 0, dict(under='t_dark', run=[3.0, 5.6], soft=4, over="curves=master='0/0 .10/.08 .30/.37 .6/.80 1/1'")), ('g_fire', 6, .6, 0, N), ('f_fire', 2, 0, .4, N), ('f_sea', 5, 0, .8, N),
]
TITLE_BARS = 1; END = sum(c[1] for c in CUT); TITLE_AT, LINE_AT, TITLE_Y, LINE_SIZE = 76.1, 76.3, .55, .062
WHERE, _at = {}, 0
for one in CUT: WHERE[one[0]] = _at; _at += one[1]
low = lambda text, at, long, size=.066: (text, at, long, 'low', size)
TEXTS = [low('I am Khazri, the wind of Baku.', 4.0, 3.2), low('An open-world game in the real Baku.', 7.6, 3.6), low('I know every street.', 19.8, 3.9), low('Then you came.', 24.2, 2.4), low('Gameplay', 31.8, 2.1, .045), low('Where are you?', 45.2, 3.6, .09), low('I give up. Go where you want.', 62.6, 3.6), low('Where would you go first?', 69.4, 4.2, .09)]
BETS = [["You'll go straight.", 27.4, 30.4, 31.5, .2], ["You'll take the bus.", 36.3, 39.9, 41.2, .2], ["You'll follow the sea.", 54, 58.0, 59.2, .2]]
COUNT = [[3.4, 1100], [4.8, 1140], [6, 1300], [8.8, 1500], [9, 1885], [10.4, 1914], [11.2, 1936], [12.8, 1952]]      # it ends before the towers of today, for the Flame Towers are not there yet
LINE = 'The real streets of Baku. Free to play.'; CREDIT = 'Music: "Uprising" by Scott Buckley, shortened, CC BY 4.0    Map data: OpenStreetMap contributors, ODbL    Made with Unreal Engine'
DOTS, NODOTS = [], []
def sound(BAR, at, END):
    x = .04
    return [[2.98, SONG + 2.98, JOIN - 2.98 + x, 1.0, .02, .08], [JOIN - x, SONG + JOIN + SKIP - x, END + TITLE_BARS - JOIN, 1.0, .08, 3.0]], [['boom', t, loud] for t, loud in ((3.6, .5), (30.0, .7), (68.4, .5), (74.0, .6))] + [['rise', 30.0, .5]] + [['strike', b[2], .55] for b in BETS], [], []

if __name__ == '__main__':
    import clear
    print('%g beats in %d shots, the towers burn on beat %d' % (END, len(CUT), WHERE['f_fire']))
    for name in ['g_all', 'g_fire'] + FLIGHTS:
        for line in clear.path(SHOTS[name]['camera']['keys'])[:6]: print(name, line)
