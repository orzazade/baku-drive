"""The trailer, shot by shot. One bar of the music is 1.846 s; every shot is filmed a little longer than it is needed."""
from shots import shot, ride, along, bars, from_, pass_by, RISE, SET
COAST = dict(names={'Denizkenari Street'})
NORTH = dict(at=(-92, -2697), toward=(-300, -2400), **COAST)
OUT = dict(at=(1898, 2408), toward=(2300, 2800), names={'Heydar Aliyev Avenue'})

# --- First light
shot('a1_sea', bars(2), [[0, -60, -1735, -26.6, -1360, -1090, 70, 40], [4, -190, -1660, -25.2, -1360, -1090, 86, 38]], shake=0.12)
shot('a2_crescent', bars(2), [[0, 1022, 34, -25.5, 1353, 236, 36, 50], [4, 1062, 74, -24.5, 1353, 236, 36, 50]], sun=dict(RISE, yaw=154.5, pitch=-9.6), shake=0.12)
shot('a3_center', bars(2), [[0, 1850, 2700, 74, 2113, 2900, 22, 52], [4, 1905, 2610, 60, 2120, 2895, 24, 52]], shake=0.12)
shot('a4_bay', bars(2), [[0, -1186, -1258, 88, -780, -1030, -6, 60], [4, -1200, -1270, 114, -740, -980, 8, 56]], shake=0.12)
# --- The wind, the city wakes up
# The sun stands behind the eye: from the side every fold throws a dark spot on the cloth.
shot('b1_flag', bars(1), [[0, 392, -3004, 104, 249, -2808, 131, 39], [2.2, 380, -3010, 106, 249, -2808, 132, 37]], shake=0.2, sun=dict(pitch=-20, yaw=-138, power=10, sky=1.5))
shot('b2_mosque', bars(1), [[0, -1470, 6450, 70, -1540, 6582, 107, 64], [2.2, -1482, 6466, 72, -1540, 6582, 106, 64]], shake=0.15)
shot('b3_maiden', bars(1), [[0, -384, -502, -7, -449, -430, -1, 58], [2.2, -392, -496, 5, -449, -430, 0, 58]], shake=0.12)
PARK = dict(from_(NORTH, 3400, side=1.7, speed=0, begin=0, roll=0.5, empty=True), metres=160)
ride('b4_light', bars(1), [[0, 4.6, 2.1, 0.62, 1.9, 0.35, 0.72, 30], [2.2, 4.8, 1.2, 0.66, 1.9, 0.05, 0.74, 30]], shake=0.08, stop=2.0, **PARK)
ride('b5_nose', bars(1), [[0, 7.8, -2.4, 0.40, 0.6, 0.5, 1.15, 44], [2.2, 7.0, -1.6, 0.38, 0.6, 0.4, 1.2, 44]], shake=0.1, **PARK)
ride('b6_back', bars(2.1), [[0, -7.6, -2.0, 0.75, 2.0, 0.0, 0.95, 42], [4.2, -6.3, -1.5, 0.6, 2.0, 0.0, 0.95, 42]], shake=0.12, stop=4.0,
     **dict(PARK, clear=True, hands=[[-1, 0, 0, 0, 1], [1.95, 0, 1, 0, 1], [3.45, 0, 1, 0, 0]]))
SQUARE_AT = dict(at=(800, 254), toward=(858, 274), names={'Neftchilar Avenue'})
# --- It goes
import roads
N1 = roads.walk(NORTH['at'], NORTH['toward'], 3400, 1.7, COAST['names'])
pass_by('c01_launch', 1, NORTH, 3300, 130, 1.25, 3.6, 0.45, 62, shake=0.5)
ride('c02_chase', bars(1), [[0, -6.6, 0.5, 1.15, 6, 0, 1.1, 78], [2, -7.4, -0.3, 1.25, 6, 0, 1.1, 82]], shake=0.7, **from_(NORTH, 3380, speed=150, roll=2.0))
ride('c03_wheel', bars(.5), [[0, -0.4, -2.7, 0.5, 1.3, -0.8, 0.45, 52], [1.3, 0.2, -2.6, 0.5, 1.4, -0.8, 0.45, 50]], shake=0.5, **from_(NORTH, 3480, speed=120, roll=2.0))
ride('c04_front', bars(.5), [[0, 7.4, 1.6, 0.6, 0, 0, 0.95, 50], [1.3, 6.4, 1.0, 0.6, 0, 0, 0.95, 50]], shake=0.5, **from_(NORTH, 3420, speed=120, roll=2.0))
ride('c05_crescent', bars(1), [[0, -6.6, -2.6, 0.7, 6, 1.6, 2.6, 70], [2.2, -5.6, -3.4, 0.6, 6, 2.6, 3.0, 70]], shake=0.6, **from_(NORTH, 4330, side=1.7, speed=110, roll=2.0))
ride('c06_heli', bars(1), [[0, -34, 20, 20, 14, -4, 0, 48], [2.2, -28, 16, 15, 16, -4, 0, 48]], shake=0.3, lag=0.5, **from_(NORTH, 3000, speed=110, roll=2.0))
SQUARE = from_(NORTH, 4080, side=1.7, speed=85, roll=2.0)
ride('c07_drift', bars(1), [[0, 9, 7, 1.0, 0, 0, 0.7, 60], [2.2, 7, 8, 1.1, 0, 0, 0.7, 60]], shake=0.5, lag=0.5, **dict(SQUARE, hands=[[-0.5, 0.9, 1, 0, 1], [0.25, 0.6, 1, 0, 0], [1.2, -0.4, 1, 0, 0]]), sun=dict(pitch=-22, yaw=-60, power=10, sky=1.5))
# Into the town, the white waves behind the car.
ride('c10_center', bars(1), [[0, 7.6, -2.6, 0.9, -5, 2.4, 1.9, 62], [2.2, 6.2, -3.4, 0.8, -5, 3.0, 2.2, 62]], shake=0.4, side=0, speed=95, roll=2.4, at=(2240, 2785), toward=(2182, 2736), names={'Heydar Aliyev Avenue'})
ride('c11_traffic', bars(1), [[0, -7.4, 0, 1.6, 8, 0, 1.0, 84], [2.2, -6.8, 0, 1.4, 8, 0, 1.0, 88]], shake=0.8, **from_(OUT, 1500, side=1.7, speed=160, roll=2.2))
pass_by('c12_socar', .5, OUT, 1890, 150, 0.7, -4.0, 0.5, 74, to=(0, 0, 3.0), shake=0.5)
shot('c13_stadium', bars(.5), [[0, 6330, 6420, 20, 6542, 6661, 26, 62], [1.3, 6362, 6400, 26, 6542, 6661, 26, 60]], shake=0.3)
HILL = dict(at=(-876, -1580), toward=(-883, -1432))
ride('c14_hill', bars(1), [[0, -8.5, -2.4, 2.2, 8, 0.5, 1.2, 70], [2.2, -7.5, 2.2, 2.0, 8, -0.3, 1.2, 72]], shake=0.5, side=-1.0, empty=True, speed=70, roll=2.0, **HILL)
ride('c15_flames', bars(1), [[0, -5.2, -4.0, 0.6, 6, 5.0, 4.6, 86], [2.2, -4.2, -4.8, 0.5, 6, 6.5, 5.4, 88]], shake=0.5, side=1.2, speed=62, roll=2.0, at=(-1290, -1238), toward=(-1300, -1250))
IST = dict(at=(-971, -605), toward=(-978, -503))
ride('c16_old', bars(1), [[0, 3.4, 4.2, 0.8, 0.4, 0, 0.8, 66], [2.2, 0.0, 4.4, 0.9, 0.6, 0, 0.8, 66]], shake=0.5, side=1.7, speed=80, roll=2.0, **IST)
ride('c18_top', bars(1), [[0, 4, 0.2, 42, 4.5, 0, 0, 52, 0], [2.2, 10, 0.2, 58, 10.5, 0, 0, 52, 14]], shake=0.2, lag=0.6, **from_(NORTH, 3560, side=1.7, speed=100, roll=2.0))
# Along the line of the lamps, 7 m right of the middle of the road.
ride('c08_smash', bars(1), [[0, 9.5, -4.2, 1.1, 0, 0.6, 1.2, 62], [2.2, 8.5, -3.4, 1.0, 0, 0.6, 1.2, 64]], shake=0.6, lag=0.25, side=7.4, **from_(NORTH, 3330, speed=105, roll=1.2))
ride('c09_slide', bars(1), [[0, 6.5, -7.5, 0.8, 0, 0, 0.7, 58], [2.2, 8.5, -5.5, 0.7, 0, 0, 0.7, 54]], shake=0.4, lag=0.9, side=-3.0, empty=True,
     **from_(NORTH, 3960, speed=70, roll=1.4, hands=[[-1.4, 0, 1, 0, 0], [-0.3, -1, 1, 0, 1], [0.7, -0.8, 1, 0, 0], [1.6, 0.6, 1, 0, 0]]))
ride('c17_coast', bars(1), [[0, -6.6, 3.2, 0.8, 6, -2.8, 2.7, 68], [2.2, -5.6, 3.8, 0.7, 6, -3.4, 3.0, 68]], shake=0.5, **from_(NORTH, 1010, side=1.7, speed=100, roll=1.8))
ride('c20_end', bars(2.2), [[0, -8, 0.6, 1.3, 14, 0, 1.6, 66], [1.2, -11, 1.6, 3.2, 16, 0, 1.5, 64], [2.5, -44, 15, 22, 46, 0, 2, 61], [4.6, -140, 52, 68, 170, -10, 8, 58]], shake=0.25, lag=0.35, **from_(NORTH, 2960, side=1.7, speed=80, roll=2.0))

# --- How it is cut together, for cut.py
# Against a low sun the game's sky turns green near the ground; this leads it to gold.
GOLD = dict(fix='format=gbrp16le,selectivecolor=yellows=-0.05 0.16 -0.18 0:whites=0 0.03 -0.03 0')
# take, bars, where in the take it starts (s), how loud the car is, extras
CUT = [
    ('a2_crescent', 2, 0, 0, dict(crop=.86)), ('a1_sea', 2, 0, 0, dict(crop=.86)), ('a3_center', 2, 0, 0, GOLD), ('a4_bay', 2, 0, 0, GOLD),
    ('b1_flag', 1, 0, 0, dict(fix='format=gbrp16le,selectivecolor=yellows=0.05 0.05 -0.1 0:greens=0.9 0.3 -0.3 0.25')), ('b2_mosque', 1, 0), ('b3_maiden', 1, 0), ('b4_light', 1, 0), ('b5_nose', 1, 0), ('b6_back', 2, 0, 0.9),
    ('c01_launch', 1, 0, 0.7, dict(**{'pass': (130, 1.25, 3.6)})), ('c02_chase', 1, 0, 0.32), ('c03_wheel', .5, 0, 0.3), ('c04_front', .5, 0, 0.3),
    ('c05_crescent', 1, 0, 0.3), ('c06_heli', 1, 0, 0.12), ('c07_drift', 1, 0, 0.5), ('c10_center', 1, 0, 0.3), ('c16_old', 1, 0, 0.3), ('c12_socar', .5, 0, 0.5), ('c13_stadium', .5, 0),
    ('c14_hill', 1, 0, 0.3), ('c15_flames', 1, 0, 0.35), ('c08_smash', 1, 0, 0.5), ('c18_top', 1, 0, 0.1), ('c11_traffic', 1, 0, 0.35), ('c09_slide', 1, 0, 0.5), ('c17_coast', 1, 0, 0.3), ('c20_end', 2, 0, 0.3, GOLD),
]
TITLE_BARS = 5
# text, from bar, for how many bars, where, size as a share of the height
TEXTS = [('Baku, Azerbaijan', 0.6, 1.3, 'low', .046), ('In-engine footage', 2.6, 1.3, 'low', .028), ('The city of winds', 6.2, 1.6, 'low', .046),
         ('Built from the real map', 18.1, 1.8, 'low', .046), ('and from real photos', 21.1, 1.8, 'low', .046), ('15 by 12 km of city', 27.1, 1.7, 'low', .046)]
def sound(BAR, at, END):
    """Music, hits and sea for sound.py. `at` is where a bar of the song lies in its file."""
    STOP, DROP = 14, 15
    # The first piece ends just before its next beat, the second begins just before its own: else one hears two beats.
    music = [[0, at(4), 8 * BAR - 0.015, 0.95, 0.6, 0.03], [8 * BAR - 0.012, at(20) - 0.012, 6 * BAR + 0.03, 1.0, 0.004, 0.02], [DROP * BAR, at(136 - (END - DROP)), (END - DROP) * BAR + 9.4, 0.92, 0.004, 1.8]]
    hits = [['rise', STOP * BAR, 0.16], ['down', STOP * BAR, 0.10], ['boom', 0.02, 0.25], ['boom', 8 * BAR, 0.45], ['boom', DROP * BAR, 0.8], ['boom', END * BAR, 0.95], ['rise', END * BAR, 0.18]]
    b = 0.0
    for one in CUT:
        if b > DROP and one[1] >= 1: hits.append(['whoosh', b * BAR, 0.16])
        b += one[1]
    return music, hits, [[0, 9 * BAR, 0.20]]
