"""Lays the bricks and writes OperaTheatre.glb, and OperaTheatreHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts), who=<file.npz>."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, house, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); house.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('plaster', 1., 1.), 'HeroBrick': ('brick', 1., 1.), 'HeroGranite': ('granite', 1., 1.), 'HeroStep': ('step', 1., 1.), 'HeroRoof': ('roof', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroPoster': ('poster', 1., 1.), 'HeroWood': (None, .50, 0.), 'HeroPaint': (None, .58, .12), 'HeroGlow': (None, .25, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); n3 = lambda step, salt, tall=1.: glb.noise3(P*(1, 1, 1/tall), step, salt)
    grime = np.clip((.85 - a)/.85, 0, 1); z = P[:, 2]
    if k == 'HeroStone':
        big, small, run, spot = n3(4.5, 1), n3(.8, 2), n3(.34, 3, 7.), n3(1.7, 4, 2.2); grey = C.sum(1)/3; warm = (C[:, 0] - C[:, 2])/np.maximum(grey, 1e-6)            # warm: how yellow the paint of this part is
        old = np.clip((run - .45)*2.6 + (big - .5)*1.6 + .5*np.clip(z - 13.6, 0, 2.2)/2.2, 0, 1)*np.clip(1 - warm, 0, 1)*(P[:, 1] < -20)*(np.abs(P[:, 0]) < 18)          # the ochre of before comes through, most near the roof
        C = C*(1 - .70*old[:, None]) + np.array([.36, .262, .145])*.70*old[:, None]; soot = np.clip((spot - .52)*2.4, 0, 1)*np.clip(warm*1.4, 0, 1)*np.where(P[:, 1] < -19, 1., .2); C = C*(1 - .55*soot[:, None]) + np.array([.10, .10, .095])*.55*soot[:, None]
        left = (1 - .16*(big - .4) - .14*(small - .45) - .16*(run - .5))*(1 - np.where(warm > .75, .55, .80)*grime*(.6 + .7*small)); left *= 1 - .22*np.exp(-np.maximum(z, 0)/1.1)*(.4 + small); C = C*np.clip(left, .15, 1.2)[:, None]; C *= (1 + np.clip(N[:, 2:] - .5, 0, 1)*np.array([.10, .10, .02]))
        # soot: under the arch over the great window, under the towers' cornices, on everything the rain does not reach
        r = np.hypot(P[:, 0] - house.MID, z - 2.73); on = P[:, 1] < -25.; f = .5 + .5*np.clip(small*1.4 - .2, 0, 1); lit = np.clip((C.sum(1)/3)/.20, .5, 1.6)
        black = np.maximum.reduce([np.clip((r - 11.25)/.12, 0, 1)*np.clip((12.98 - r)/.10, 0, 1)*(np.abs(P[:, 0] - house.MID) < 4.95)*(z > 12.5), np.clip((r - 12.8)/.1, 0, 1)*np.clip((13.4 - r)/.1, 0, 1)*(N[:, 2] < -.3)*(np.abs(P[:, 0] - house.MID) < 4.95)*(z > 13.), .55*np.clip((z - 14.35)/.5, 0, 1)*np.clip((15.56 - z)/.04, 0, 1)*(np.abs(np.abs(P[:, 0] - house.MID) - 7.01) < 2.3)*(P[:, 1] < -26.)]); C *= (1 - on*black*.80/lit*f)[:, None]
    elif k == 'HeroBrick':
        big, small, run = n3(3.2, 5), n3(.6, 6), n3(.3, 7, 8.); left = (1 - .18*(big - .45) - .10*(small - .5))*(1 - .60*grime*(.5 + .8*small)); damp = np.clip(1 - (z - 4.0)/2.2, 0, 1)*np.clip(run*1.6 - .55, 0, 1); C = C*np.clip(left*(1 - .18*damp), .2, 1.2)[:, None]; C *= 1 - np.clip(1 - (10.8 - z)/1.1, 0, 1)[:, None]*(z < 10.85)[:, None]*np.clip(run[:, None]*1.5 - .4, 0, 1)*np.array([.18, .22, .34])
    elif k in ('HeroGranite', 'HeroStep', 'HeroRoof'):
        big, small = n3(5., 8), n3(.9, 9); left = (1 - .20*(big - .45) - .14*(small - .45))*(1 - .45*grime); C = C*np.clip(left, .2, 1.25)[:, None]
        if k == 'HeroGranite': salt = np.clip((n3(.28, 10, 6.) - .74)*4, 0, 1)*np.clip(1 - z/1.6, 0, 1)*(np.abs(N[:, 2]) < .5); C = C + (np.array([.34, .34, .33]) - C)*.55*salt[:, None]          # white salt washed out of the joints
    elif k == 'HeroWood': C = C*(.62 + .38*a[:, None])*(1 - .25*(n3(.5, 11, 3.) - .5))[:, None]
    elif k == 'HeroPaint': C = C*(.70 + .30*a[:, None])*(1 + .5*(n3(.9, 12) - .5))[:, None]
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
if 'who' in opt: np.savez(opt['who'], who=np.concatenate([S[k]['W'] for k in LOOK if k in S]), names=mason.makers)
out = opt.get('out', os.path.join(here, 'OperaTheatre.glb'))
print(out, round(glb.write(out, 'OperaTheatre', S, LOOK, os.path.join(here, 'textures'), flat=('pane', 'poster'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
house.hull(); glb.write_hull(out, 'OperaTheatre')
