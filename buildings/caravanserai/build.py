"""Lays the stones and writes Caravanserai.glb, and CaravanseraiHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'kit'), os.path.join(up, 'shirvanshah-palace')]
import mason, glb, parts, yard
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
mason.TILE = 2.2; mason.TONES = np.array([parts.GOLD, parts.SAND, parts.PALE, parts.SAND*.94, parts.GREY]); mason.TRIM = parts.SAND*1.0; mason.MORTAR = parts.GOLD*.5
t0 = time.time(); yard.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.6, samples=24); print('shade', round(time.time() - t0), 's')

P_ = '../../shirvanshah-palace/textures/'          # stone, paving and wood are the pictures of the palace of the Shirvanshahs, from the same quarries
LOOK = {'HeroStone': (P_ + 'ashlar', 1., 1.), 'HeroPave': (P_ + 'pave', 1., 1.), 'HeroWood': (P_ + 'wood', 1., 1.), 'HeroSign': ('sign', 1., 1.), 'HeroIron': (None, .5, .4), 'HeroDark': (None, .9, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroPave'):
        big, small, fine = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2), glb.noise3(P, .24, 3); C = C*1.64*np.array([1.01, .995, .91])            # the pictures are .62 light on average
        left = 1 - .34*(big - .45) - .13*(small - .45) - .09*(fine - .5); left *= 1 - .46*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)          # dirt where little light gets in
        streak = np.clip((glb.noise3(P*[1, 1, .16], .55, 4) - .56)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left *= 1 - .16*streak*(k == 'HeroStone')
        left *= 1 - .13*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')
        up = 1 - np.clip(np.abs(N[:, 2]), 0, 1); X, Y, Z = P.T
        run = np.clip((glb.noise3(P*[1, 1, .10], .42, 6) - .42)/.3, 0, 1)*np.clip((Z - 2.5)/1.3, 0, 1); left *= 1 - .42*run*up*(k == 'HeroStone')            # what the rain washes down from the copings
        way = np.clip((1.80 - np.abs(X - yard.CX))/.12, 0, 1)*np.clip((Y - yard.PY - .02)/.5, 0, 1)*(Y < yard.HALL)*(Z < 3.72); left *= 1 - way*np.where(Z > 1.7, .60 + .25*(small - .5), .22)            # soot under the vaults of the way in
        yardside = (Y > yard.HALL + .1 - 2.5)*(Y < 7.5)*(np.abs(X) < 17.5); left *= 1 - yardside*(1 - up)*(Z > 1.5)*(N[:, 2] < 0)*.45
        left *= 1 - .20*np.clip((.7 + .8*(big - .5) - Z)/.7, 0, 1)*up*(k == 'HeroStone')                   # splashed foot
        C = mason.soiled(C, np.clip(left, .14, 1.15)); warm = np.clip((glb.noise3(P, 2.4, 5) - .50)/.28, 0, 1)[:, None]; C = C*(1 + warm*np.array([.01, -.055, -.17]))           # the brown skin in patches
    elif k not in ('HeroDark', 'HeroSign'): C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld()
if 'who' in opt: np.savez(opt['who'], who=np.concatenate([S[k]['W'] for k in LOOK if k in S]), names=mason.makers)
glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'Caravanserai.glb'))
print(out, round(glb.write(out, 'Caravanserai', S, LOOK, os.path.join(here, 'textures'), flat=('sign',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if hasattr(yard, 'hull') and not some: yard.hull(); glb.write_hull(out, 'Caravanserai')
