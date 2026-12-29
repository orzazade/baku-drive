"""Where every piece of Nizami stands: writes station.json.   python3 metro/nizami_station.py
x along the platform (0 to 102), y = 0 the middle of the hall, z = 0 the floor of the platform. turn: degrees about z, against the clock."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
SIDE, SIDES, END_A, BAY, BAYS, END_B, LENGTH = 7.25, 3, 5.075, 6.1, 8, 4.625, 102.
EDGE, TRACK, WALL, FOOT, HALL = 9.05, 10.50, 12.40, 8.5, 3.75
SLOPES, DEEP = 9, dict(foot=5.0, middle=4.3301, head=4.4)
L = []
R = lambda v: round(float(v), 4) + 0.
def put(name, x, y=0., z=0., turn=0): L.append(dict(name=name, x=R(x), y=R(y), z=R(z), turn=turn))


def both(name, x, y, z, length):
    """The same on both tracks: at x on the left one, turned round on the right one."""
    put(name, x, y, z); put(name, x + length, -y, z, 180)


a = SIDE*SIDES; first = a + END_A                         # the escalators' end wall; the middle of the first pillar
for i in range(SIDES):
    for x in (i*SIDE, first + BAYS*BAY + END_B + i*SIDE): put('NizamiSide', x); put('NizamiSide', x + SIDE, turn=180)
put('NizamiEndEscalators', a); [put('NizamiBay', first + i*BAY) for i in range(BAYS)]; last = first + BAYS*BAY; put('NizamiEndPoet', last); wall = last + END_B
for i in range(9): put(f'NizamiPanel{i + 1:02d}', first + i*BAY); put(f'NizamiPanel{i + 10:02d}', first + i*BAY, turn=180)
put('NizamiPoet', wall + .069, 0, .17, 270)
for y in (1.275 + .37 + .46, -(1.275 + .37 + .46)): put('StaffDoor', wall, y, 0, 270)
for i in range(17): both('PlatformEdge', i*6., EDGE, 0, 6.); both('TrackWallStone', i*6., WALL, 0, 6.)
for x, k, w in [(-21., 'TrackShort', 2.), (-19., 'TrackShort', 2.)] + [(i*10. - 17., 'Track', 10.) for i in range(14)]: both(k, x, TRACK, 0, w)
for s in (1, -1):
    y = s*TRACK
    put('TunnelMouth', LENGTH, y, 0, 0) if s > 0 else put('TunnelMouth', 0, y, 0, 180)
    put('TunnelMouthLeft', 0, y, 0, 180) if s > 0 else put('TunnelMouthLeft', LENGTH, y, 0, 0)
    for i in range(2): put('Tunnel', LENGTH + 1 + 10*i, y) if s > 0 else put('Tunnel', LENGTH + 11 + 10*i, y, 0, 180); put('Tunnel', -11 - 10*i, y) if s > 0 else put('Tunnel', -1 - 10*i, y, 0, 180)
    put('TunnelEnd', LENGTH + 21, y); put('TunnelEnd', -21, y, 0, 180)
# down and up: everything here runs towards -x
x = a; put('NizamiFoot', x, turn=180); x -= FOOT; comb = x; put('EscalatorFoot', x, turn=180); x -= DEEP['foot']
bend = 2.5 - math.sqrt(2.5**2 - 1.25**2); rise_f = bend + .75*math.tan(math.radians(30)); rise_h = bend + (4.4 - 3.0 - 1.25)*math.tan(math.radians(30)); z = rise_f
for i in range(SLOPES): put('EscalatorMiddle', x, 0, z, 180); x -= DEEP['middle']; z += 2.5
put('EscalatorHead', x, 0, z, 180); x -= DEEP['head']; z += rise_h; TOPX, TOPZ = x, z; put('NizamiTop', x, 0, z, 180)
extra = os.path.join(HERE, 'nizami_goods.py')
goods = {}
if os.path.exists(extra): exec(open(extra).read())
doors = [dict(name='street', what='from the street into the hall with the turnstiles; a passage or stairs can be joined here', x=R(TOPX - 22.), y=0., z=R(TOPZ), turn=0, width=2.20, height=2.35),
         dict(name='escalators top', what='from the hall with the turnstiles into the slanting tunnel', x=R(TOPX), y=0., z=R(TOPZ), turn=0, width=6.6, height=3.73),
         dict(name='escalators foot', what='from the slanting tunnel into the low hall', x=R(comb), y=0., z=0., turn=0, width=6.6, height=3.73),
         dict(name='platform', what='from the low hall to the platforms', x=R(a), y=0., z=0., turn=0, width=4.87, height=2.92)]
steps = [dict(step='EscalatorStep', y=R(y), every=.405, speed=.75, runs=d, pieces=['EscalatorFoot'] + ['EscalatorMiddle']*SLOPES + ['EscalatorHead'], start=[R(comb), 0., 0.], turn=180) for y, d in ((-2.06, 'down'), (0., 'stands'), (2.06, 'up'))]
import riding, laying
at = laying.Station('Nizami', 'green', LENGTH); at.doors = doors; place = at.on_map({'street': (40.379249, 49.829994)}, 250.7)
rows = [{'y': k*TRACK, 'edge': k*EDGE, 'from': 0., 'to': LENGTH, 'ends': (-21., LENGTH + 21.), 'travel': -k} for k in (1, -1)]
q = lambda v: '[\n  ' + ',\n  '.join(json.dumps(d, ensure_ascii=False) for d in v) + ']' if isinstance(v, list) and v and isinstance(v[0], dict) else json.dumps(v, ensure_ascii=False)
out = dict(name='Nizami', line='green', length=102.0, rise=R(TOPZ), map=place, **riding.fields('Nizami', L, doors, rows, ('round', 'round'), (HERE,), place), doors_note='turn: the way one looks when one walks through the opening from the street towards the trains; 0 is +x. x, y, z: middle of the sill', doors=doors, escalators_note='EscalatorStep runs along `path` of the pieces, one every `every` metres; on the slope each step lies 0.351 m farther and 0.2025 m higher', escalators=steps, pieces=L)
with open(os.path.join(HERE, 'station.json'), 'w') as f: f.write('{' + ',\n '.join(f'{json.dumps(k)}: {q(v)}' for k, v in out.items()) + '}\n')
print(len(L), 'pieces stand in the station; the upper floor lies', round(TOPZ, 3), 'm over the platform, x =', round(TOPX, 3))
