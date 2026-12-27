"""Is MaidenTower.glb good enough for the game? The checks are in kit/check.py, the numbers of the tower here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <MaidenTower.glb> [hit=<MaidenTowerHit.glb>] [list=30]"""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import check
# (low x, high x, low y, high y) in metres between two heights; y runs to the back
HEIGHTS = {'all heights': (-1e9, 1e9), 'end wall, lamp and round wall, 1.6 to 2 m': (1.6, 2.), 'old walls, 5.5 to 7 m': (5.5, 7.), 'spur foot and tower, 10 to 12 m': (10., 12.), 'spur and tower, 16 to 26 m': (16., 26.), 'top, over 27 m': (27., 40.)}
LINES = {'all heights': (-12.595, 50.212, -22.59, 24.691), 'end wall, lamp and round wall, 1.6 to 2 m': (-11.209, 29.933, -7.892, 24.62), 'old walls, 5.5 to 7 m': (-10.739, 29.838, -7.786, 13.438), 'spur foot and tower, 10 to 12 m': (-7.792, 21.238, -7.692, 7.67), 'spur and tower, 16 to 26 m': (-7.722, 20.487, -7.729, 7.707), 'top, over 27 m': (-7.627, 7.627, -7.627, 7.627)}
# The tower without the spur against the first model (first-outlines.json): height -> how much smaller the radius is now, and it is meant to be. Why: README.md
SLIMMER = {1.0: .48, 4.3: .66, 8.7: .65, 14.4: .62, 20.2: .57, 24.5: .55, 27.4: .66}
EYES = check.ring(70, 1.6, x=9) + check.ring(38, 1.6, shift=.13, x=9, y=1) + check.ring(22., 1.2, 16, .3, x=8, y=1) + check.ring(120, 70., 12, .2) + check.ring(60, 45., 12, .4)


# How much light the stone throws back (red, green, blue, linear). Measured on photographs against white things that stand in the same sun: README.md, "Colour". No light of ours is in it,
# so this holds in Blender, in Unreal, in the morning and in the evening.
STONE = {'wall, 1 to 12 m': (1., 12., (.33, .25, .19)), 'ribs, 13 to 26 m': (13., 26., (.27, .205, .155))}


def colour(say, path):
    """The colour of the round tower as the file has it: picture times corner colour, by area."""
    import bpy, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]; got = {k: [] for k in STONE}; here_ = os.path.join(here, 'textures')
    def get(i, w, kind): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; return np.frombuffer(blob, kind, a['count']*w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for m in doc['meshes']:
        for p in m['primitives']:
            name = doc['materials'][p['material']]['name']
            if name not in ('HeroStone', 'HeroDressed'): continue
            I = bpy.data.images.load(os.path.join(here_, {'HeroStone': 'worn', 'HeroDressed': 'dressed'}[name] + '_color.jpg')); x = np.empty(len(I.pixels), np.float32); I.pixels.foreach_get(x); x = x.reshape(-1, 4)[:, :3]; pic = np.where(x <= .04045, x/12.92, ((x + .055)/1.055)**2.4).mean(0)
            v = get(p['attributes']['POSITION'], 3, '<f4'); a = doc['accessors'][p['attributes']['COLOR_0']]; wide = {'VEC3': 3, 'VEC4': 4}[a['type']]; c = get(p['attributes']['COLOR_0'], wide, {5121: 'u1', 5123: '<u2'}[a['componentType']])[:, :3]/(255. if a['componentType'] == 5121 else 65535.)
            i = doc['accessors'][p['indices']]; f = get(p['indices'], 1, {5125: '<u4', 5123: '<u2'}[i['componentType']]).reshape(-1, 3); P = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)[f]; area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); o = P.mean(1); C = c[f].mean(1)*pic
            for k, (z0, z1, _) in STONE.items(): q = (np.hypot(o[:, 0], o[:, 1]) < 8.6) & (o[:, 1] < 2) & (o[:, 0] < 2) & (o[:, 2] > z0) & (o[:, 2] < z1); got[k].append((area[q], C[q]))
    for k, (_, _, want) in STONE.items():
        w = np.concatenate([a for a, _ in got[k]]); c = np.concatenate([c for _, c in got[k]]); is_ = (c*w[:, None]).sum(0)/w.sum(); off = abs(is_/want - 1).max(); say(off <= .12, f'colour, {k}: {is_.round(3).tolist()}, photographs {want}, {off*100:.0f} % beside them (at most 12)')


def against_first(say, P, F, M, names, N):
    """The round tower beside the first model, by the middle of the outer line over all directions that have no spur or old wall."""
    old = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['MaidenTower']['lines']; r, a = np.hypot(P[:, 0], P[:, 1]), np.degrees(np.arctan2(P[:, 1], P[:, 0]))
    stone = np.zeros(len(P), bool); stone[F[np.isin(M, [i for i, k in enumerate(names) if k in ('HeroStone', 'HeroDressed')])]] = True
    def now(z, half=.35): q = stone & (abs(P[:, 2] - z) < half) & (a > -150) & (a < -20) & (r < 9.2); return float(np.median([r[q & (abs(a - c) < 2.5)].max() for c in range(-145, -20, 5)]))
    for z, less in SLIMMER.items():
        p = np.concatenate([np.array(l) for l in old[str(z)]]); b = np.degrees(np.arctan2(p[:, 1], p[:, 0])); q = (b > -150) & (b < -30); was = float(np.percentile(np.hypot(*p[q].T), 25)); d = now(z) - was + less
        say(abs(d) <= .05, f'tower at {z} m: radius {now(z):.2f}, first model {was:.2f}, meant to be {less:.2f} less, {abs(d)*100:.1f} cm beside that (at most 5)')
    d = now(-.1, .15)*2; say(abs(d - 16.5) <= .15, f'tower at the ground: {d:.2f} m across, known size 16.5')
    top = P[:, 2][(r > 7.3) & (r < 7.7)].max(); say(abs(top - 28.) <= .05, f'top of the wall {top:.2f} m, known size 28'); say(P[:, 2].min() <= -3., f'foot at {P[:, 2].min():.2f} m, at least 3 m below the ground')


def more(say, *a): against_first(say, *a); colour(say, [x for x in sys.argv[sys.argv.index('--') + 1:] if '=' not in x][0])


if __name__ == '__main__': check.main(LINES, HEIGHTS, EYES, ((-9, -9, .0), (30, 13, 28.)), solid=('HeroStone', 'HeroDressed', 'HeroPave', 'HeroRock'), more=more, hull_slack=.5)
