"""Writes place.json for the map maker: where every model of the Old City stands, what it replaces, what must go. python3 place.py        (README.md, "place.json")"""
import json, os
from math import cos, sin, radians
here = os.path.dirname(os.path.abspath(__file__)); LON, LAT, EX, NY = 49.8425, 40.37, 84931.25, 111041.76
deg = lambda x, y: [round(LAT + y/NY, 7), round(LON + x/EX, 7)]
ZERO = -17.7                                   # the game's height of the Maiden Tower's zero; the models round it share it
M = []
def model(name, folder, x, y, turn=0., replaces=(), **k): la, lo = deg(x, y); M.append(dict(name=name, folder=folder, lat=la, lon=lo, turn=turn, **k, replaces=list(replaces)))
model('MaidenTower', 'maiden-tower', -448.95, -427.95, 16.7, ['w299418016'], z=ZERO, over_street=0.)
model('Caravanserai', 'caravanserai', -438.8, -343.6, 90., ['w299450010'], over_street=0.)
CUT = [(-517.5, -418.5), (-516.7, -420.9), (-495.2, -426.7), (-493.6, -429.2), (-484., -434.3), (-480., -432.), (-474., -422.), (-463.6, -427.4), (-462.6, -412.), (-466.5, -403.4), (-474.6, -400.4), (-480.9, -405.8), (-489.2, -390.2), (-504.4, -398.2), (-508.3, -404.2), (-516.8, -409.8)]
model('OldBazaar', 'old-bazaar', -490., -408., 0., ['w1416581099'], z=ZERO, holes=[[deg(*p) for p in CUT]])
model('CornerHouse', 'tower-square', -508., -430., 0., ['w822846455'], z=ZERO)
model('GasimbeyInn', 'tower-square', -490., -484., 0., ['w299418022'], z=ZERO)
model('MadrasaMosque', 'tower-square', -511., -455., 0., ['w299418021'], z=ZERO)
model('TowerGarages', 'tower-square', -443., -466., 0., ['w447360329'], z=ZERO)
model('CourtRow', 'tower-square', -508., -385., 0., ['w505549056', 'w1416581100', 'w624702751', 'w335253152', 'w1416581102', 'w1416581098', 'w1416581095'], z=ZERO)
model('HajinskiHouse', 'tower-square', -398., -410., 0., ['w152191374'], z=ZERO)
model('TowerGarden', 'tower-square', -450., -450., 0., (), z=ZERO)
# the old stone buildings between the lanes: their zero is the street of the game at their own place
COURT = [(-476.2, -358.9), (-467.6, -372.0), (-455.0, -363.8), (-463.7, -350.7)]          # the level court of the inn and its niches: the street of the game climbs through it
model('BukharaInn', 'old-stones', -454.2, -351.9, 0., ['r3980140'], over_street=0., holes=[[deg(*p) for p in COURT]])
model('SmallInn', 'old-stones', -577.0, -539.3, 0., ['w1411050897'], over_street=0.)
model('MurtuzaMosque', 'old-stones', -613.4, -593.15, 0., ['w299418023'], over_street=.18)
model('KhidirMosque', 'old-stones', -705.8, -570.0, 0., ['w1325630834'], over_street=0.)
model('KhansPalace', 'old-stones', -495.19, -229.84, 0., ['w809349515'], over_street=0.)
model('KhansHouse', 'old-stones', -507.35, -175.45, 0., ['w809349516'], over_street=0.)
model('GasimbeyBath', 'old-stones', -700.3, -684.9, 0., ['w809349518'], over_street=0.)
model('UndergroundBath', 'old-stones', -466.4, -154.0, 0., ['w694786373'], over_street=0.)
CLEAR = []
def clear(what, x, y, radius, why, **k): la, lo = deg(x, y); CLEAR.append(dict(what=what, lat=la, lon=lo, radius=radius, **k, why=why))
clear(['outline'], -452., -502., 5., 'way w152191309 of the free map: two photographs of the garages with the tower behind them were taken from inside this outline, over a lawn with a round flower bed, so the house was gone then. Likely what stands as a white house in the garden', replaces=['w152191309'])
clear(['guessed house', 'shop'], -470., -440., 48., 'everything real on the square is one of the models above; the lone carpet shop before the tower is not in any photograph')
clear(['guessed house', 'shop'], -430., -462., 40., 'garden, garages and lawn: no house stands there')
clear(['tree', 'hedge'], -482., -448., 24., 'the square is paved; no tree on it')
clear(['tree', 'hedge'], -440., -446., 36., 'garden: only the trees of maiden-tower/ground.json')
clear(['tree', 'hedge'], -446., -394., 34., 'small park and lanes north of the tower: only the trees of maiden-tower/ground.json, no hedges')
clear(['tree', 'hedge'], -492., -412., 26., 'the sunken court, the bath and the ruins')
if __name__ == '__main__':
    import sys; sys.path.insert(0, here); import land
    for o in M:          # the model's zero over the street of the game at the model's own place
        if 'z' in o: x, y = land.world(o['lat'], o['lon']); o['over_street'] = round(o['z'] - float(land.height(x, y)), 2)
    json.dump(dict(models=M, clear=CLEAR), open(os.path.join(here, 'place.json'), 'w'), indent=1, ensure_ascii=False); print(len(M), 'models', len(CLEAR), 'to clear')
