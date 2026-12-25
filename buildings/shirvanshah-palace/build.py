"""Lays the stones and writes ShirvanshahPalace.glb, and ShirvanshahPalaceHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, parts, palace
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
mason.TILE = 2.2; mason.TONES = np.array([parts.GOLD, parts.SAND, parts.PALE, parts.SAND*.94, parts.GREY]); mason.TRIM = parts.SAND*1.0; mason.MORTAR = parts.GOLD*.5
t0 = time.time(); palace.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.6, samples=24); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('ashlar', 1., 1.), 'HeroCarved': ('carved', 1., 1.), 'HeroScript': ('script', 1., 1.), 'HeroPave': ('pave', 1., 1.), 'HeroWood': ('wood', 1., 1.), 'HeroIron': (None, .5, .4), 'HeroDark': (None, .9, 0.), 'HeroGlass': (None, .12, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroCarved', 'HeroScript', 'HeroPave'):
        big, small, fine = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2), glb.noise3(P, .24, 3); C = C*1.64            # the pictures are .62 light on average
        left = 1 - .34*(big - .45) - .13*(small - .45) - .09*(fine - .5); left *= 1 - .46*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)          # dirt where little light gets in
        streak = np.clip((glb.noise3(P*[1, 1, .16], .55, 4) - .56)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left *= 1 - .16*streak*(k == 'HeroStone')
        left *= 1 - .13*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')
        C = mason.soiled(C, np.clip(left, .2, 1.15)); warm = np.clip((glb.noise3(P, 2.4, 5) - .50)/.28, 0, 1)[:, None]; C = C*(1 + warm*np.array([.01, -.055, -.17]))           # the brown skin in patches
    elif k != 'HeroDark': C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'ShirvanshahPalace.glb'))
print(out, round(glb.write(out, 'ShirvanshahPalace', S, LOOK, os.path.join(here, 'textures'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if hasattr(palace, 'hull') and not some: palace.hull(); glb.write_hull(out, 'ShirvanshahPalace')
