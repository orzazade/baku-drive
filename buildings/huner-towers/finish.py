"""From bodies to the file: shade in the corners, dirt, materials, hull. Used by huner-towers/ and raffle-tower/."""
import sys, os, time
import numpy as np
import mason, glb
import curtain as cw
LOOK = {'Tile': ('tile', 1., 0.), 'Wood': ('wood', 1., 0.), 'Glass': ('pane', 1., 1.), 'Glazing': (None, .08, 0.), 'Frame': (None, .45, .2), 'Rail': (None, .50, .6), 'Metal': (None, .48, .15), 'Dark': (None, .8, 0.), 'Green': (None, .9, 0.)}


def main(name, here, build, hull):
    t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, name + '.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(3)
    build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.6)
    for k, s in S.items():
        if k in ('Glass', 'Dark', 'Glazing', 'Rail'): continue
        v = s['V'].astype(float); dirt = 1 - .09*glb.noise3(v, 5., 5) - .10*glb.noise3(v*[1, 1, .12], .8, 6); low = .42; s['C'] = np.clip(s['C']*((low + (1 - low)*np.clip(ao[k], 0, 1)**.8)*dirt)[:, None], 0, 1)
    mason.weld(); glb.count(S, 14); textures = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, textures, flat=('pane',)); hull(); glb.write_hull(out, name); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
