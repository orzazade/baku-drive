"""Lays the stones and writes ShirvanshahPalace.glb, and ShirvanshahPalaceHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, parts, palace, levels
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
mason.TILE = 2.2; mason.TONES = np.array([parts.GOLD, parts.SAND, parts.PALE, parts.SAND*.94, parts.GREY]); mason.TRIM = parts.SAND*1.0; mason.MORTAR = parts.GOLD*.5
t0 = time.time(); palace.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.6, samples=24); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('ashlar', 1., 1.), 'HeroCarved': ('carved', 1., 1.), 'HeroScript': ('script', 1., 1.), 'HeroPave': ('pave', 1., 1.), 'HeroWood': ('wood', 1., 1.), 'HeroIron': (None, .5, .4), 'HeroDark': (None, .9, 0.), 'HeroGlass': (None, .12, 0.)}
V_ = np.concatenate([s['V'][np.abs(s['N'][:, 2]) < .4] for k, s in S.items() if k == 'HeroStone']).astype(float); cell = lambda P: np.round(P[:, 0]/.6).astype(np.int64)*100003 + np.round(P[:, 1]/.6).astype(np.int64)
key, back = np.unique(cell(V_), return_inverse=True); TOP = np.full(len(key), -99.); np.maximum.at(TOP, back, V_[:, 2])
def above(P, up):
    """How far under the top of its wall each corner lies."""
    i = np.clip(np.searchsorted(key, cell(P)), 0, len(key) - 1); return np.where(key[i] == cell(P), np.maximum(TOP[i] - P[:, 2], 0), 9.)
def floor_under(P):
    """The ground next to it: the land outside, else the court it stands in."""
    x, y = P[:, 0], P[:, 1]; k = np.round(P[:, :2]/2).astype(np.int64); q, i = np.unique(k, axis=0, return_inverse=True); q = q*2.; h = levels.land(q[:, 0], q[:, 1]); court = np.where(q[:, 0] < -14.5, np.where(q[:, 0] < -46, levels.BATH - 2.3, levels.LOW), np.where(q[:, 1] < -20, -2.4, np.where(q[:, 0] > 22, -1.5, 0.))); return np.where(h < -16, court, h)[i.ravel()]
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroCarved', 'HeroScript', 'HeroPave'):
        big, small, fine = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2), glb.noise3(P, .24, 3); C = C*1.64            # the pictures are .62 light on average
        left = 1 - .34*(big - .45) - .16*(small - .45) - .09*(fine - .5); left *= 1 - (.62 if k in ('HeroCarved', 'HeroScript') else .46)*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)          # dirt where little light gets in, most of it in the carving
        up = np.clip(1 - np.abs(N[:, 2])*1.6, 0, 1); high = above(P, up); low = P[:, 2] - floor_under(P)
        # rain: a dark hem under every edge, from it runs that fade downwards; damp and moss at the foot
        hem = np.exp(-high/.45)*(.35 + 1.1*small); run = np.clip((glb.noise3(P*[1, 1, .10], .62, 4) - .47)/.17, 0, 1)*np.exp(-high/3.); damp = np.clip(1.15 - np.maximum(low, 0)/1.1, 0, 1)*(low > -.6)*np.clip(.2 + 1.5*(small - .3), 0, 1)
        stain = np.clip(.52*hem + .72*run, 0, .66)*up*(k == 'HeroStone'); left *= 1 - stain; left *= 1 - .24*damp*up
        flat = np.clip((N[:, 2] - .93)/.05, 0, 1)*(k == 'HeroStone'); left *= 1 - .20*flat*(.4 + big)          # ledges and caps, not the domes
        moss = np.clip(np.clip((glb.noise3(P, 1.7, 8) - .52)/.2, 0, 1)*(damp*up*.8 + .45*flat + .5*hem*up), 0, 1)[:, None]
        C = mason.soiled(C, np.clip(left, .2, 1.15)); warm = np.clip((glb.noise3(P, 2.4, 5) - .50)/.28, 0, 1)[:, None]; C = C*(1 + warm*np.array([.0, -.04, -.11]))*(1 - moss*np.array([.30, .20, .46]))          # the brown skin in patches, moss
    elif k != 'HeroDark': C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'ShirvanshahPalace.glb'))
print(out, round(glb.write(out, 'ShirvanshahPalace', S, LOOK, os.path.join(here, 'textures'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if hasattr(palace, 'hull') and not some: palace.hull(); glb.write_hull(out, 'ShirvanshahPalace')
