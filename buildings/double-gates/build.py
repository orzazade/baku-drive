"""Lays the stones and writes DoubleGates.glb, CityWallA/B/C.glb and CityWallTower.glb, and for each a ...Hit.glb (what cars bump into), all beside `out`.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<folder>/DoubleGates.glb] [DoubleGates CityWallA ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, relief, glb, wall, gates
words, opt = glb.options(sys.argv); quick = 'quick' in words; only = [a for a in words if a != 'quick'] + [a for a in opt.get('only', '').split(',') if a]; folder = os.path.dirname(os.path.abspath(opt.get('out', os.path.join(here, 'DoubleGates.glb')))); os.makedirs(folder, exist_ok=True)
WHITE = np.array([.955, 1., 1.21])                # the shades were read off warm photographs; this is the stone under white light
LOOK = {'HeroStone': ('worn', 1., 1.), 'HeroDressed': ('dressed', 1., 1.), 'HeroIron': (None, .5, .3)}
PARTS = {'DoubleGates': gates.build, 'CityWallA': lambda: wall.piece('A'), 'CityWallB': lambda: wall.piece('B'), 'CityWallC': lambda: wall.piece('C'), 'CityWallTower': wall.tower}


def noise(P, step, salt, stretch=1.):
    f = lambda x: glb.noise3(np.stack([x, P[:, 1], P[:, 2]*stretch], 1), step, salt); return wall.meet(f, P[:, 0])
def weather(C, P, a, k, ends):
    """Dirt on the finished stones. a: how much light each corner gets. ends: half the length of a piece that goes on into the next one, or None."""
    n = noise; big, small, fine, z = n(P, 5., 1), n(P, .8, 2, .45), glb.noise3(P, .22, 3), P[:, 2]
    left = 1 - .26*(big - .45) - .22*(small - .45) - .20*(fine - .5); left *= 1 - .42*np.clip((.75 - a)/.75, 0, 1)*(.6 + .8*small)                  # dirt where little light gets in
    out = np.clip((-P[:, 1] - (.4 if ends is None else -.3))*4, 0, 1); much = (gates if ends is None else wall).dirt(*P.T); q = .22*n(P, 2.3, 4, .7) + .20*n(P, .45, 9, .30) + .20*n(P, .42, 10, 1.3) + .20*glb.noise3(P, .17, 11) + .18*glb.noise3(P, .08, 6); crust = np.clip((q - .70 + .42*much)/.07, 0, 1); crust *= crust*(3 - 2*crust)
    run = n(P, .17, 7, .07)*.6 + n(P, .5, 8, .10)*.4; under = np.exp(-np.maximum(wall.TOP + .1 - z, 0)/.9)*(z < wall.TOP + .05); left *= 1 - .42*np.clip((run - .42)/.3, 0, 1)*under*out                  # streaks under the teeth
    foot = np.exp(-np.maximum(z - .1, 0)/.55); left *= 1 - .34*foot*(.45 + .9*small)*(.6 + .8*fine)                  # dark foot
    C = mason.soiled(C, np.clip(left, .16, 1.2))*(1 - (.45 + .55*n(P, .7, 12))[:, None]*crust[:, None]*[.66, .70, .70]); salt = np.clip((.5*n(P, .5, 13) + .5*glb.noise3(P, .10, 14) - .70)/.05, 0, 1)*np.clip((much - .5)*3, 0, 1)*(z < 5.5); C = C + (np.array([.50, .47, .42]) - C)*.55*salt[:, None]; C = C*(gates.shade(*P.T)[:, None] if ends is None else 1.)
    warm = np.clip((n(P, 2.6, 5) - .55)/.3, 0, 1)[:, None]; return C*(1 + warm*np.array([.06, 0., -.12]))


for name, make in PARTS.items():
    if only and name not in only: continue
    t0 = time.time(); mason.store.clear(); mason.hull.clear(); mason.weigh.clear(); mason.makers.clear(); relief.NAMES.clear(); mason.rng = np.random.default_rng(1951); make(); S = mason.store; mason.gather(); print(name, 'laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
    ao = glb.shade(S, opt.get('gpu'), quick, reach=1.2, samples=32)
    for k, s in S.items():
        C, a = s['C'].astype(float), np.clip(ao[k], 0, 1); s['C'] = np.clip(weather(C*1.50*WHITE, s['V'].astype(float), a, k, None if name == 'DoubleGates' else 5.) if k != 'HeroIron' else C*(.7 + .3*a[:, None]), 0, 1)          # 1.50: the pictures are .62 light on average
    mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = os.path.join(folder, name + '.glb'); print(out, round(glb.write(out, name, S, LOOK, os.path.join(here, 'textures'))/1e6, 1), 'MB in', round(time.time() - t0, 1), 's'); glb.write_hull(out, name); print(flush=True)
