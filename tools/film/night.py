"""One night in Baku, shot by shot: the sun goes down behind the Flame Towers, a man walks to his car, the city by night, a quiet dawn, a loud morning. FILM=night for shots.py and cut.py."""
import math
import roads
from shots import shot, ride, along, bars, from_, pass_by, BAR
WIDE = 2.39
GLOW = {'r.BloomQuality': '5', 'r.DepthOfFieldQuality': '4', 'r.TextureStreaming': '1'}
CITY = ['-BakuTraffic', '-BakuPeople']
def stand(x, y, tx, ty): return '-BakuStart=%.1f %.1f %.1f %.1f %.1f' % (x, y, ground(x, y), tx, ty)
def ground(x, y): return min((p for s in roads.STREETS for p in s['line']), key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[2]
FRONT = dict(at=(-560, -770), toward=(-520, -700))          # Neftchilar avenue, from the Four Seasons to Port Baku, 2.7 km
NORTH = dict(at=(-92, -2697), toward=(-300, -2400), names={'Denizkenari Street'})
OUT = dict(at=(1898, 2408), toward=(2300, 2800), names={'Heydar Aliyev Avenue'})

# The towers show fire, the flag and water, 14 seconds each, counted from the start of the game: a shot begins about `warm` + 3 seconds after it. 12 (as given) shows the flag, 40 the fire.
FIRE = dict(warm=40)

PLACE = {l['name']: l['at'] for l in roads.CITY['landmarks']}
def seen(name, bearing, far, up):
    """A place `far` metres from a famous building, at the compass `bearing` as seen from it (0 north, 90 east), `up` metres over its foot."""
    x, y, z = PLACE[name]; b = math.radians(bearing); return [round(x + math.sin(b) * far, 1), round(y + math.cos(b) * far, 1), round(z + up, 1)]
def place(shot_name, n, name, a, b, high, wide, **more):
    """A flight past a famous building from `a` to `b`, both (bearing, metres, up); the eye rests `high` metres over its foot."""
    to = [PLACE[name][0], PLACE[name][1], round(PLACE[name][2] + high, 1)]; more.setdefault('shake', 0.15)
    shot(shot_name, bars(n), [[0, *seen(name, *a), *to, wide], [n * BAR + .35, *seen(name, *b), *to, wide]], **more)

# --- The sun goes down
shot('n01_sunset', bars(3), [[0, -40, -1745, -26.4, -1375, -1130, 66, 44], [5.6, -170, -1690, -24.8, -1375, -1115, 74, 37]], clock=[[0, 18.95], [5.6, 20.2]], speeds=[[0, 10], [6, 10]], steps=24, blur=1.0, warm=32)
shot('n02_over', bars(2), [[0, -1800, -1440, 318, -760, -560, -20, 46], [4, -1660, -1510, 352, -700, -520, -40, 46]], clock=19.79, shake=0.12, **FIRE)
shot('n03_center', bars(2), [[0, 2235, 2700, 34, 2113, 2905, 18, 64], [4, 2262, 2790, 26, 2113, 2905, 18, 64]], clock=19.79, speeds=[[0, 8], [6, 8]], steps=24, blur=1.0, args=CITY + ['-BakuCars=140', stand(2230, 2650, 2260, 2700)])
shot('n04_gov', bars(1.5), [[0, 893, 318, -13, 863, 421, 16, 66], [3.1, 896, 301, 0, 863, 421, 10, 66]], clock=19.79, shake=0.1)

# --- The man on the Boulevard
# The sea walk: from the tower of the parachutes to the south-west, the sea on the left, the Flame Towers ahead and a little to the right.
WALK = [(-70, -358.5), (-198.3, -479.8), (-289.5, -579.8)]
def man(name, n, keys, a, b, runs=False, mode='car', start=1.5, **more):
    # He is on his way already when the shot begins.
    far = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
    shot(name, bars(n), keys, mode, man=dict(goes=[[-9, *a, 0], [-start, a[0] + (b[0] - a[0]) * 60 / far, a[1] + (b[1] - a[1]) * 60 / far, runs]]), roll=start, steps=16, **more)
man('m1_walk', 2, [[0, -4.2, -1.6, 1.25, 8, 1.6, 2.3, 42], [4, -3.1, -1.75, 1.4, 8, 1.4, 2.5, 42]], WALK[0], WALK[1], clock=19.79, shake=0.25, stop=1.8, **FIRE, args=['-BakuPeople', stand(-120, -300, -80, -280)])
shot('m2_crescent', bars(1), [[0, 1010, 22, -26.2, 1353, 236, 34, 46], [2.2, 1034, 46, -25.8, 1353, 236, 36, 46]], clock=19.79, shake=0.1)
man('m3_run', 1, [[0, 4.2, -1.8, 1.1, 0, 0, 1.15, 46], [2.2, 3.6, -1.0, 1.0, 0, 0, 1.15, 46]], (-110, -396.3), WALK[1], runs=True, clock=19.79, shake=0.4, stop=2.2, args=['-BakuPeople', stand(-120, -300, -80, -280)])

# --- The car wakes up
PARK = dict(from_(FRONT, 900, side=1.7, speed=0, begin=0, roll=0.5, empty=True), metres=160)
ride('d1_light', bars(1), [[0, 4.6, 2.1, 0.62, 1.9, 0.35, 0.72, 34], [2.2, 4.8, 1.2, 0.66, 1.9, 0.05, 0.74, 34]], clock=19.79, shake=0.08, stop=2.0, **PARK)
ride('d2_burn', bars(1.1), [[0, -7.0, -2.0, 0.6, 2.0, 0.0, 0.95, 42], [2.4, -6.1, -1.5, 0.5, 2.0, 0.0, 0.95, 42]], clock=19.79, shake=0.2, stop=3.0, **dict(PARK, hands=[[-1, 0, 0, 0, 1], [0.3, 0, 1, 0, 1]]))
# He comes to his car and stops at its door; what follows is only heard.
road = roads.walk(PARK['at'], PARK['toward'], 60, 1.7)
def by(on, right, up):
    """A place seen from the parked car: metres ahead, to the right, up."""
    a, b = road[0], road[2]; u = roads.unit(a, b)
    return [round(a[0] + u[0] * on + u[1] * right, 2), round(a[1] + u[1] * on - u[0] * right, 2), round(a[2] + up, 2)]
shot('m4_car', bars(2), [[0, *by(-7.4, -3.7, 0.8), *by(3.0, -1.7, 1.0), 40], [4, *by(-6.2, -3.5, 0.95), *by(2.4, -1.5, 1.05), 40]], clock=19.79, shake=0.2, stop=2.0, steps=16, roll=1.0,
     man=dict(goes=[[-9, *by(9.5, -3.6, 0)[:2], 0], [-1.0, *by(0.7, -1.75, 0)[:2], 0]]), args=['-BakuEmpty', stand(*by(0, 0, 0)[:2], *by(9, 0, 0)[:2])])

# --- It goes
pass_by('e01_launch', 1, FRONT, 1000, 130, 1.25, 3.6, 0.45, 66, shake=0.5, clock=19.79)
ride('e02_chase', bars(1), [[0, -6.6, 0.5, 1.15, 6, 0, 1.1, 78], [2, -7.4, -0.3, 1.25, 6, 0, 1.1, 82]], shake=0.7, clock=19.79, **from_(FRONT, 1150, speed=150, roll=2.0))
ride('e03_wheel', bars(.5), [[0, -0.4, -2.7, 0.5, 1.3, -0.8, 0.45, 52], [1.3, 0.2, -2.6, 0.5, 1.4, -0.8, 0.45, 50]], shake=0.5, clock=19.79, **from_(FRONT, 1250, speed=120, roll=2.0))
ride('e04_front', bars(.5), [[0, 7.4, 1.6, 0.6, 0, 0, 0.95, 50], [1.3, 6.4, 1.0, 0.6, 0, 0, 0.95, 50]], shake=0.5, clock=19.79, **from_(FRONT, 1350, speed=120, roll=2.0))
ride('e05_top', bars(1), [[0, 4, 0.2, 42, 4.5, 0, 0, 52, 0], [2.2, 10, 0.2, 60, 10.5, 0, 0, 52, 16]], shake=0.2, lag=0.6, clock=19.79, **from_(FRONT, 1700, side=1.7, speed=110, roll=2.0))
ride('e06_smash', bars(1), [[0, 9.5, -4.2, 1.1, 0, 0.6, 1.2, 62], [2.2, 8.5, -3.4, 1.0, 0, 0.6, 1.2, 64]], shake=0.4, lag=0.25, side=7.4, clock=19.79, speeds=[[0, 1], [0.35, 1], [0.55, 0.3], [2.4, 0.3]], **from_(NORTH, 3330, speed=105, roll=1.2))
ride('e07_flames', bars(1), [[0, -6.4, 1.6, 0.75, 8, -0.6, 2.9, 66], [2.2, -5.6, 1.0, 0.6, 8, -0.4, 3.3, 64]], shake=0.5, side=1.2, speed=85, roll=1.6, at=(-1809, -846), toward=(-1749, -897), clock=19.79, **{})
ride('e08_heli', bars(1), [[0, -34, 20, 20, 14, -4, 0, 48], [2.2, -28, 16, 15, 16, -4, 0, 48]], shake=0.3, lag=0.5, clock=19.79, **from_(FRONT, 1900, speed=110, roll=2.0))
ride('e09_traffic', bars(1), [[0, -7.4, 0, 1.6, 8, 0, 1.0, 84], [2.2, -6.8, 0, 1.4, 8, 0, 1.0, 88]], shake=0.8, clock=19.79, with_=CITY + ['-BakuCars=110'], **from_(OUT, 1500, side=1.7, speed=140, roll=2.2))
ride('e10_drift', bars(1), [[0, 9, 7, 1.0, 0, 0, 0.7, 60], [2.2, 7, 8, 1.1, 0, 0, 0.7, 60]], shake=0.4, lag=0.5, clock=19.79, speeds=[[0, 1], [0.5, 1], [0.7, 0.4], [2.4, 0.4]], **from_(NORTH, 4080, side=1.7, speed=85, roll=2.0, hands=[[-0.5, 0.9, 1, 0, 1], [0.25, 0.6, 1, 0, 0], [1.2, -0.4, 1, 0, 0]]))
ride('e11_port', bars(1), [[0, -6.6, -2.6, 0.7, 6, 1.6, 3.4, 74], [2.2, -5.6, -3.4, 0.6, 6, 2.6, 4.4, 74]], shake=0.6, clock=19.79, **from_(FRONT, 2150, side=1.7, speed=110, roll=2.0))

# --- The famous places by night
BLUE = dict(clock=19.79)
place('p_deniz', 1, 'DenizMall', (76, 262, 5), (58, 218, 9), 17, 46, **BLUE, **FIRE)
place('p_phil', .5, 'Philharmonic', (122, 78, 5), (117, 62, 5), 10, 64, **BLUE)
place('p_shirvan', .5, 'ShirvanshahPalace', (136, 124, 42), (150, 104, 36), 6, 54, **BLUE)
place('p_crystal', 1, 'CrystalHall', (58, 330, 7), (44, 300, 13), 34, 62, **BLUE)
place('p_mosque', 1, 'HeydarMosque', (166, 205, 9), (152, 172, 18), 40, 58, **BLUE)
# Along the avenue of the Socar tower: ten times faster than life the lamps of the cars are lines of light.
ROAD = roads.walk(OUT['at'], OUT['toward'], 2600, 0, OUT['names'])
shot('p_trails', bars(1), [[0, *along(ROAD, 1640, 0, 13), *along(ROAD, 2330, -60, 40), 56], [2.2, *along(ROAD, 1670, 0, 18), *along(ROAD, 2330, -60, 40), 56]], speeds=[[0, 10], [6, 10]], steps=24, blur=1.0,
     args=CITY + ['-BakuCars=160', stand(*along(ROAD, 1740)[:2], *along(ROAD, 1780)[:2])], **BLUE)
shot('p_jumbo', bars(1), [[0, 6720, 5390, 150, 6010, 5700, 34, 52], [2.2, 6690, 5440, 138, 6010, 5700, 34, 52]], speeds=[[0, 10], [6, 10]], steps=24, blur=1.0, args=CITY + ['-BakuCars=160', stand(6340, 5556, 6376, 5573)], **BLUE)
ride('q_night', bars(1), [[0, 7.4, 3.6, 0.9, -4, -2.4, 3.0, 62], [2.2, 6.2, 4.2, 0.8, -4, -3.0, 3.4, 62]], shake=0.4, wears='ExecutiveSaloon', with_=CITY, **BLUE, **from_(FRONT, 1850, side=1.7, speed=70, roll=2.0))

# --- The morning
shot('g1_dawn', bars(2), [[0, 1022, 34, -26.0, 1353, 236, 30, 50], [4, 1050, 20, -24.6, 1353, 236, 34, 48]], clock=[[0, 5.2], [3.9, 6.75]], speeds=[[0, 10], [5, 10]], steps=24, blur=1.0)
ISTIG = dict(at=(-760, -139), toward=(-900, -220))        # past Ismailiyya and the City Hall
ride('g2_old', bars(1), [[0, 7.6, -2.6, 0.9, -5, 2.0, 2.6, 62], [2.2, 6.2, -3.4, 0.8, -5, 2.6, 3.0, 62]], shake=0.4, side=1.7, speed=60, roll=1.2, clock=7.6, **ISTIG)
ride('g3_drift', bars(1), [[0, 9, 7, 1.0, 0, 0, 0.7, 60], [2.2, 7, 8, 1.1, 0, 0, 0.7, 60]], shake=0.4, lag=0.5, clock=7.4, **from_(NORTH, 4080, side=1.7, speed=85, roll=2.0, hands=[[-0.5, 0.9, 1, 0, 1], [0.25, 0.6, 1, 0, 0], [1.2, -0.4, 1, 0, 0]]))
ride('g4_traffic', bars(1), [[0, -7.4, 0, 1.6, 8, 0, 1.0, 84], [2.2, -6.8, 0, 1.4, 8, 0, 1.0, 88]], shake=0.8, clock=7.6, with_=CITY, **from_(OUT, 1500, side=1.7, speed=150, roll=2.2))
ride('g5_coast', bars(1), [[0, -6.6, 3.2, 0.8, 6, -2.8, 2.7, 68], [2.2, -5.6, 3.8, 0.7, 6, -3.4, 3.0, 68]], shake=0.5, clock=7.2, **from_(NORTH, 1010, side=1.7, speed=110, roll=1.8))
man('g6_run', 1, [[0, 3.6, 1.6, 1.0, 0, 0, 1.15, 50], [2.2, 3.2, 0.9, 0.9, 0, 0, 1.15, 50]], WALK[1], WALK[0], runs=True, clock=6.9, shake=0.35, stop=2.8, args=['-BakuPeople', stand(-120, -300, -80, -280)])
# Quiet, before the city wakes up.
place('p_maiden', 1, 'MaidenTower', (153, 92, 31), (145, 82, 28), 14, 56, clock=6.35)
shot('p_bay', bars(1), [[0, -1186, -1258, 88, -780, -1030, -6, 60], [2.2, -1194, -1265, 104, -755, -1000, 2, 57]], clock=6.3, shake=0.12)
place('p_venice', 1, 'LittleVenice', (134, 92, 24), (120, 78, 20), 3, 58, clock=6.6)
shot('p_flag', bars(1), [[0, 392, -3004, 104, 249, -2808, 136, 50], [2.2, 380, -3010, 106, 249, -2808, 138, 47]], clock=8.4, shake=0.2)
man('m6_nizami', 1, [[0, -3.9, -1.3, 1.35, 8, 0.8, 1.9, 48], [2.2, -3.4, -1.5, 1.4, 8, 0.8, 2.0, 48]], (-726, 144.2), (-800, 122), clock=7.4, shake=0.25, stop=2.8, args=['-BakuPeople', stand(-700, 150, -740, 140)])
NPARK = dict(from_(NORTH, 3400, side=1.7, speed=0, begin=0, roll=0.5, empty=True), metres=160)
ride('d3_nose', bars(1), [[0, 7.8, -2.4, 0.40, 0.6, 0.5, 1.15, 44], [2.2, 7.0, -1.6, 0.38, 0.6, 0.4, 1.2, 44]], shake=0.1, clock=7.0, **NPARK)
# The loud morning.
DAY = dict(clock=7.4)
pass_by('h_launch', 1, NORTH, 3300, 130, 1.25, 3.6, 0.45, 62, shake=0.5, **DAY)
IST = dict(at=(-971, -605), toward=(-978, -503))
ride('q_lada', bars(1), [[0, 3.6, 4.0, 0.9, 0.2, 0, 0.8, 62], [2.2, 0.6, 4.3, 0.95, 0.4, 0, 0.8, 62]], shake=0.5, side=1.7, speed=62, roll=2.0, wears='SovietSaloon', **DAY, **IST)
HILL = dict(at=(-876, -1580), toward=(-883, -1432))
ride('g_hill', bars(1), [[0, -8.5, -2.4, 2.2, 8, 0.5, 1.2, 70], [2.2, -7.5, 2.2, 2.0, 8, -0.3, 1.2, 72]], shake=0.5, side=-1.0, empty=True, speed=70, roll=2.0, **DAY, **HILL)
shot('p_center', bars(.5), [[0, 1850, 2700, 74, 2113, 2900, 22, 52], [1.3, 1888, 2640, 64, 2120, 2895, 24, 52]], shake=0.2, **DAY)
shot('p_stadium', bars(.5), [[0, 6330, 6420, 20, 6542, 6661, 26, 62], [1.3, 6362, 6400, 26, 6542, 6661, 26, 60]], shake=0.3, **DAY)
ride('g_center', bars(1), [[0, 7.6, -2.6, 0.9, -5, 2.4, 1.9, 62], [2.2, 6.2, -3.4, 0.8, -5, 3.0, 2.2, 62]], shake=0.4, side=0, speed=95, roll=2.4, at=(2240, 2785), toward=(2182, 2736), names={'Heydar Aliyev Avenue'}, **DAY)
ride('q_offroad', bars(1), [[0, 8.4, -3.2, 1.0, 0, 0, 1.2, 56], [2.2, 7.0, -4.0, 0.9, 0, 0, 1.3, 56]], shake=0.5, wears='BigOffroader', with_=CITY, **DAY, **from_(NORTH, 1400, side=1.7, speed=110, roll=2.0))
place('p_towers', .5, 'BakuTower', (212, 430, 58), (207, 395, 66), 92, 60, **DAY)
place('p_tv', .5, 'TvTower', (72, 700, -20), (68, 660, -14), 150, 46, **DAY)
ride('g_flames', bars(1), [[0, -5.2, -4.0, 0.6, 6, 5.0, 4.6, 86], [2.2, -4.2, -4.8, 0.5, 6, 6.5, 5.4, 88]], shake=0.5, side=1.2, speed=62, roll=2.0, at=(-1290, -1238), toward=(-1300, -1250), **DAY)
# Through the full car park of the airport, four times slower than life.
LOT = 17825
shot('k_lot', bars(2), [[0, 8.0, -5.2, 2.6, 0.8, 0, 0.7, 62], [4, 5.4, -6.4, 2.1, 1.2, 0.4, 0.9, 58]], 'car', car=dict(way=[[LOT, y] for y in range(10318, 10480, 6)], speed=110, begin=110), roll=1.36, shake=0.4, lag=0.2,
     speeds=[[0, 1], [0.1, 1], [0.3, 0.24], [4, 0.24]], args=['-BakuEmpty', '-BakuStart=%d 10318 -3.4 %d 10340' % (LOT, LOT)], **DAY)
ride('q_slide', bars(1), [[0, 6.5, -7.5, 0.8, 0, 0, 0.7, 58], [2.2, 8.5, -5.5, 0.7, 0, 0, 0.7, 54]], shake=0.4, lag=0.9, side=-3.0, empty=True, **DAY,
     **from_(NORTH, 3960, speed=70, roll=1.4, hands=[[-1.4, 0, 1, 0, 0], [-0.3, -1, 1, 0, 1], [0.7, -0.8, 1, 0, 0], [1.6, 0.6, 1, 0, 0]]))
place('p_airport', .5, 'AirportTerminal', (196, 330, 46), (188, 290, 36), 12, 56, **DAY)
place('p_station', .5, 'RailwayStation', (152, 135, 21), (144, 118, 17), 12, 56, **DAY)
ride('g_heli', bars(1), [[0, -34, 20, 20, 14, -4, 0, 48], [2.2, -28, 16, 15, 16, -4, 0, 48]], shake=0.3, lag=0.5, **DAY, **from_(NORTH, 1150, speed=110, roll=2.0))
ride('z_end', bars(6), [[0, -8, 0.6, 1.3, 14, 0, 1.6, 66], [1.2, -11, 1.6, 3.2, 16, 0, 1.5, 64], [2.5, -44, 15, 22, 46, 0, 2, 61], [4.6, -140, 52, 68, 170, -10, 8, 58], [8, -250, 90, 120, 260, -20, 10, 56], [11.5, -330, 120, 150, 330, -30, 14, 55]], shake=0.2, lag=0.35, clock=7.0, with_=CITY + ['-BakuCars=120'], metres=900, **from_(NORTH, 2960, side=1.7, speed=80, roll=2.0))

# --- How it is cut together, for cut.py. Bars of the music.
# Night: deep blue dark, warm lamps, a red glow round what burns, thin streaks to both sides as a cinema lens makes them. Day: soft shoulder, warm light.
NIGHT = ("scale={w}:{h}:flags=lanczos,format=gbrp16le,"
         "curves=master='0/0 0.05/0.034 0.22/0.25 0.5/0.60 0.8/0.91 1/1',curves=r='0/0 0.25/0.24 0.6/0.63 1/1':g='0/0.002 0.25/0.25 0.6/0.6 1/0.985':b='0/0.012 0.25/0.268 0.6/0.58 1/0.94',"
         "split=3[a][b][c];"
         "[b]scale=iw/4:-2,curves=master='0/0 0.66/0 0.88/0.55 1/1',curves=g='0/0 1/0.62':b='0/0 1/0.42',gblur=sigma={g},scale={w}:{h},setsar=1[d];"
         "[c]scale=iw/4:-2,curves=master='0/0 0.90/0 0.98/0.7 1/1',curves=r='0/0 1/0.5':g='0/0 1/0.72',gblur=sigma={s}:sigmaV=0.8:steps=3,scale={w}:{h},setsar=1[e];"
         "[a]setsar=1[f];[f][d]blend=all_mode=screen:all_opacity=0.5[h];[h][e]blend=all_mode=screen:all_opacity=0.5,vignette=angle=PI/8:eval=init")
LOOKS = dict(night=NIGHT)
N = dict(look='night')
# Against a low sun the game's sky turns green near the ground; this leads it to gold.
GOLD = dict(fix='format=gbrp16le,selectivecolor=yellows=-0.02 0.06 -0.08 0')
# Sunlit limestone comes out lemon yellow; this brings back the warm beige of Baku's houses.
STONE = dict(fix='format=gbrp16le,selectivecolor=yellows=0 0.13 -0.12 0.02')
CUT = [
    ('n01_sunset', 3, 0, 0), ('n02_over', 2, 0, 0, N), ('n03_center', 1.5, 0, 0, N), ('n04_gov', 1.5, 0, 0, N),
    ('m1_walk', 2, 0, 0, N), ('m2_crescent', 1, 0, 0, N), ('m3_run', 1, 0, 0, N), ('m4_car', 2, 0, 0, N), ('d1_light', 1, 0, 0, N), ('d2_burn', 1, 0, 0.9, N),
    # The night, 16 bars.
    ('e01_launch', 1, 0, 0.7, dict(N, flash=.2, **{'pass': (130, 1.25, 3.6)})), ('e02_chase', 1, 0, 0.32, N), ('e03_wheel', .5, 0, 0.3, N), ('e04_front', .5, 0, 0.3, N), ('p_deniz', 1, 0, 0, N),
    ('e07_flames', 1, 0, 0.35, N), ('p_jumbo', 1, 0, 0, N), ('p_phil', .5, 0, 0, N), ('p_shirvan', .5, 0, 0, N), ('e05_top', 1, 0, 0.1, N),
    ('p_trails', 1, 0, 0, N), ('q_night', 1, 0, 0.3, N), ('e09_traffic', 1, 0, 0.35, N), ('p_crystal', 1, 0, 0, N), ('e06_smash', 1, 0, 0.4, N), ('e10_drift', 1, 0, 0.5, N), ('e11_port', 1, 0, 0.3, N), ('p_mosque', 1, 0, 0, N),
    # The dawn, 8 bars.
    ('g1_dawn', 2, 0, 0), ('p_maiden', 1, 0, 0, GOLD), ('p_bay', 1, 0, 0, GOLD), ('p_venice', 1, 0, 0, GOLD), ('p_flag', 1, 0, 0, dict(fix='format=gbrp16le,selectivecolor=greens=0.7 0.25 -0.25 0.25')), ('m6_nizami', 1, 0, 0), ('d3_nose', 1, 0, 0.5),
    # The morning, 24 bars.
    ('h_launch', 1, 0, 0.7, dict(flash=.2, **{'pass': (130, 1.25, 3.6)})), ('g5_coast', 1, 0, 0.3), ('g2_old', 1, 0, 0.3), ('q_lada', 1, 0, 0.3), ('p_center', .5, 0, 0), ('p_stadium', .5, 0, 0), ('g_hill', 1, 0, 0.3),
    ('g6_run', 1, 0, 0), ('g_center', 1, 0, 0.3), ('g4_traffic', 1, 0, 0.35), ('q_offroad', 1, 0, 0.3), ('p_towers', .5, 0, 0), ('p_tv', .5, 0, 0), ('g_flames', 1, 0, 0.35), ('k_lot', 2, 0, 0.4),
    ('g_heli', 1, 0, 0.12), ('p_airport', .5, 0, 0), ('p_station', .5, 0, 0), ('q_slide', 1, 0, 0.5), ('g3_drift', 1, 0, 0.5), ('z_end', 6, 0, 0.3, dict(dark=1.2)),
]
TITLE_BARS = 3
CUT = [c if n < [d[0] for d in CUT].index('m6_nizami') else (*c[:4], dict(STONE, **(c[4] if len(c) > 4 else {}))) for n, c in enumerate(CUT)]
DROP, DAWN, WAKE = 16, 32, 40       # where the night, the dawn and the loud morning begin
END = sum(c[1] for c in CUT)
TITLE_AT = END - 3.5
WHERE = {}
for one in CUT: WHERE[one[0]] = sum(c[1] for c in CUT[:len(WHERE)])
TEXTS = [('Baku, Azerbaijan', 0.7, 1.6, 'low', .05), ('In-engine footage', 3.3, 1.3, 'low', .036), ('One night', 8.4, 1.4, 'low', .05), ('The real streets of Baku', WHERE['e05_top'] + .05, 1.8, 'low', .05),
         ('One morning', DAWN + .5, 1.4, 'low', .05), ('Take any car', WHERE['q_lada'] + .05, 1.4, 'low', .05), ('On foot or behind the wheel', WHERE['g6_run'] + .05, 1.8, 'low', .05)]
def sound(BAR, at, END):
    """Music and hits for sound.py. `at` is where a bar of the song lies in its file. No sea, no steps and no whoosh: under the music noise sounds like water."""
    # One join in the whole film. Bars 12 to 27 of the song carry the evening; bar 26 has the chords of bar 86, so there the strings of bar 86 come in under it. From then on the song runs
    # without a cut to its own end: bar 88 is the night, bar 104 the dawn (its drums go out, the strings stay), bar 112 the loud morning, bar 136 the last bar of the cut.
    IN = DROP - 2; night = at(136 - (END - IN))
    music = [[0, at(12), DROP * BAR - 0.1, 1.15, 0.8, 1.6 * BAR],
             [IN * BAR, night, (END - IN) * BAR + 5.5, 0.95, 1.2 * BAR, 3.2, [[IN * BAR - 1, DROP * BAR, 0.01, 1.2 * BAR, 0.5], [DAWN * BAR, WAKE * BAR, 1.5 * BAR, 2 * BAR, 0.65]]]]
    hits = [['boom', 0.02, 0.25], ['boom', 8 * BAR, 0.3], ['boom', DROP * BAR, 0.8], ['boom', DAWN * BAR, 0.5], ['boom', WAKE * BAR, 0.8], ['boom', TITLE_AT * BAR, 0.8]]
    # Sounds of the game itself: the door of the car, the lamp post that falls, the cars he hits.
    S = 'unreal/Content/Sounds/'; when = lambda name: WHERE[name] * BAR
    extra = [[S + 'door_1.wav', when('d1_light') + 0.05, 0.9], [S + 'lamp_2.wav', when('e06_smash') + 0.42, 0.9], [S + 'crash_2.wav', when('k_lot') + 0.12, 0.9], [S + 'crash_4.wav', when('k_lot') + 1.9, 0.7], [S + 'glass_1.wav', when('k_lot') + 0.3, 0.6]]
    return music, hits, [], extra
