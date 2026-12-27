"""Where the known fountains stand: metres of the game's grid (OpenStreetMap, ODbL), turned into places.json; and the ground round some of them."""
from math import cos, sin, tau
W = 'https://commons.wikimedia.org/wiki/File:'
lat = lambda y: round(40.37 + y/111041.76, 7)
lon = lambda x: round(49.8425 + x/84931.25, 7)
#      piece, x, y, looks, sure, photo
_P = [('MushroomFountain', -510, 89, 49, 'photo', 'Fountains_Square,_Baku,_1.jpg'), ('SquareColonnade', -510, 89, 49, 'photo', 'Fountains_Square,_Baku,_1.jpg'),
      ('StepFountain', -482, 113, 49, 'photo', 'Fountains_Square,_Baku_01.jpg'), ('BallsFountain', -432, 74, 162, 'likely', 'Fountains_Square,_Baku_1.JPG'),
      ('WhiteBowlsFountain', -597, -114, 162, 'likely', 'IFountain_IMG_3296.jpg'),
      *[('SunkBasinWide', x, y, 162, 'photo', 'Fountains_in_Baku_(1).jpg') for x, y in ((-554.2, -4.9), (-565.0, -8.8), (-577.5, -13.0), (-544.8, -34.7), (-555.2, -38.2), (-567.6, -42.3))],
      *[('SunkBasinNarrow', x, y, 162, 'photo', 'Fountains_in_Baku_(1).jpg') for x, y in ((-583.2, -14.8), (-559.4, -6.9), (-571.0, -10.9), (-549.8, -36.3), (-561.4, -40.2), (-573.4, -44.4))],
      ('PhilharmonicFountain', -889, -606, 180, 'photo', "Baku_Governor's_Garden_-_panoramio.jpg"), ('PalacePool', -818.5, -434.2, 180, 'photo', 'Fountain_in_Palace_of_the_Shirvanshahs.jpg'),
      ('OldCityWell', -457, -347, 180, 'photo', 'Baku_IcheriSheher_Fountain_004_2262.jpg'), ('GateFountain', -724, -741, 180, 'likely', 'Fuente_en_Baku,_Azerbaiyán,_2016-09-26,_DD_230-232_HDR.jpg'),
      ('GarlandFountain', -372, 261, 162, 'photo', 'Baku_15_13_31_627000.jpeg'), ('GarlandFountain', -919, -582, 180, 'likely', 'Fuente_en_Baku,_Azerbaiyán,_2016-09-26,_DD_45.jpg'),
      ('DandelionFountain', -180, -328, 129, 'photo', 'Baku_Bulvar8.JPG'), ('SwansFountain', -513, -843, 180, 'likely', 'Swans_fountain_Baku.jpg'),
      ('MusicFountain', 60, -123.7, 241, 'likely', 'Fountains_in_Baku_(5).jpg'), ('SevenBeautiesFountain', 276.8, 349.1, 180, 'likely', 'Fountains_in_Baku_(2).jpg'),
      ('KhaganiFountain', -176.5, 175.7, 188, 'photo', 'Khagani_Garden_Winter.jpg'),
      *[('PagodaFountain', x, y, 163, 'photo', 'Azərbaycan_Respublikasının_Mərkəzi_Bankı_-_panoramio.jpg') for x, y in ((33, 897), (62, 907), (91, 914))],
      ('TierFountain', -2105.3, -590.5, 180, 'photo', 'Akademiya_parkı.jpg'), ('TierFountain', -2068.9, 395.8, 180, 'photo', 'Water_-_panoramio_(4).jpg'), ('TierFountain', -2315.9, 370.0, 180, 'likely', 'Water_-_panoramio_(4).jpg'),
      ('MarblePool', -2133.1, 387.0, 176, 'photo', 'Water_-_panoramio_(4).jpg'), ('GlobeFountain', 2162.9, 2210.4, 180, 'photo', 'Lalələr_parkı.jpg'),
      ('ParkLake', 1489.5, 318.8, 180, 'likely', 'none'), ('Round15Crown', 1985.2, 1023.2, 180, 'likely', 'none'), ('Round15Ring', -279.6, 2212.9, 180, 'likely', 'none')]
# the pool of 22.9 x 7 m at -432 2179, its long side 17 degrees from east to north
_c, _s = cos(17/360*tau), sin(17/360*tau)
_P += [(n, round(-432.5 + d*_c, 1), round(2179 + d*_s, 1), looks, 'likely', 'none') for n, d, looks in (('LongWideEnd', -10, 343), *[('LongWideMid', d, 163) for d in (-8, -4, 0, 4, 8)], ('LongWideEnd', 10, 163))]
PLACES = [dict(piece=p, lat=lat(y), lon=lon(x), looks=l, sure=s, photo=(W + f if f != 'none' else 'none, outline of the map only')) for p, x, y, l, s, f in _P]
ring = lambda x, y, r, n=32: [[lat(y + r*sin(i/n*tau)), lon(x + r*cos(i/n*tau))] for i in range(n)]


def turned(x, y, w, d, deg):
    c, s = cos(deg/360*tau), sin(deg/360*tau); return [[lat(y + a*s + b*c), lon(x + a*c - b*s)] for a, b in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2))]


GROUND = {'areas': [
    dict(kind='plaza', name='StepFountain, pink ring', paving='brick', rgb=[196, 128, 124], outline=ring(-482, 113, 12.5)), dict(kind='plaza', name='StepFountain, blue ring', paving='brick', rgb=[120, 156, 184], outline=ring(-482, 113, 9.6)),
    dict(kind='plaza', name='StepFountain, yellow ring', paving='brick', rgb=[205, 164, 100], outline=ring(-482, 113, 8.4)),
    dict(kind='lawn', name='garden steps, upper basins', outline=turned(-568.6, -9.9, 39, 13.6, 18)), dict(kind='lawn', name='garden steps, lower basins', outline=turned(-559.2, -39.5, 39, 13.6, 18)),
    dict(kind='plaza', name='PhilharmonicFountain, pale marble', paving='slab', rgb=[205, 190, 165], outline=ring(-889, -606, 8.6)),
    dict(kind='plaza', name='GlobeFountain, pale grey slabs', paving='slab', rgb=[186, 189, 191], outline=ring(2162.9, 2210.4, 34, 48))], 'trees': []}
