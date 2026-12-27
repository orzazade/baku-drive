"""One kind of kiosk: all its looks in one .glb, the hull for cars beside it.
nice blender -b --factory-startup --python-exit-code 1 -P kiosks/build.py -- out=<dir>/KioskPress.glb          the name says which one
Writes <Name>.glb, <Name>Hit.glb and the line of the kind in pieces.json (table=no: not)."""
import sys, os, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import parts, looks, art, pack, glb
import numpy as np
KINDS = {'KioskPress': 'press', 'KioskPainters': 'painters', 'KioskHood': 'hood', 'KioskSweets': 'sweets', 'KioskThings': 'things'}
FLOOR = {'KioskInside': .78, 'KioskGoodsInside': .75, 'KioskGoods': .45, 'KioskSign': .5, 'KioskPoster': .5, 'KioskPrint': .5, 'KioskCanvas': .5, 'KioskCloth': .45, 'KioskWood': .3, 'KioskLamp': 1., 'Glass': 1.}      # how dark the darkest corner may get


def weather(S):
    """Dust where it lies: on what looks up, and splashed 35 cm up from the pavement; the cloth is bleached where the sun reaches it."""
    for k, s in S.items():
        if k not in ('KioskMetal', 'KioskWood', 'KioskCloth', 'KioskStone'): continue
        up = np.clip((s['N'][:, 2] - .5)*2, 0, 1); low = np.clip(1 - s['V'][:, 2]/.38, 0, 1)**1.5; q = ((s['V']*[3.1, 2.3, 1.7]).sum(1) % 1.7)/1.7; d = np.clip(up*(.10 + .06*q) + low*(.22 + .12*q), 0, .4)[:, None]
        if k == 'KioskCloth': d = d*.8
        s['C'] = s['C']*(1 - d) + np.array([.42, .36, .28])*d


def shaded(S):
    weather(S); pack.shade(S)
    for k, s in S.items(): out = (s['ao'] - .22)/.78; f = FLOOR.get(k, .22); s['ao'] = np.clip(f + (1 - f)*out, 0, 1)
    return S


def hull(path, name, boxes):
    """Plain boxes that a car bumps into, one mesh, no picture."""
    p = parts.Kiosk(name, 'hull'); [p.box('KioskMetal', a, b, 'ffffff') for a, b in boxes]; S = p.done(); s = S['KioskMetal']; s['ao'] = np.ones(len(s['V'])); keep = looks.LOOK['KioskMetal']; looks.LOOK['KioskMetal'] = (None, 1, 0, None, None); looks.write(path, [(name, S)], name, None); looks.LOOK['KioskMetal'] = keep; return len(s['F'])


def main():
    _, o = glb.options(sys.argv); out = os.path.abspath(o['out']); name = os.path.splitext(os.path.basename(out))[0]; t0 = time.time(); kind = __import__(KINDS[name]); made, table = [], []; R = lambda a: [round(float(x), 3) + 0. for x in a]
    for p in kind.make():
        if 'only' in o and p.name not in o['only'].split(','): continue
        S = shaded(p.done()); V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); made.append((p.name, S)); more = {}
        if p.glass:      # see-through panes are a mesh of their own: the game may draw them another way or leave them out
            g = parts.Kiosk(p.name + 'Glass', 'panes'); [g.box('Glass', a, b, 'ffffff') for a, b in p.glass]; G = g.done(); G['Glass']['ao'] = np.ones(len(G['Glass']['V'])); made.append((g.name, G)); more = dict(glass=g.name, glass_triangles=len(G['Glass']['F']))
        table.append(dict(name=p.name, file=name + '.glb', what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=p.limit, materials=[m for m in looks.LOOK if m in S], **more, **p.about)); print(f"{p.name:18s} {n:6d} of {p.limit:6d} triangles, {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2]:.2f} m, {time.time() - t0:.0f} s", {k: len(s['F']) for k, s in S.items()}, flush=True)
    b = looks.write(out, made, name, KINDS[name]); h = hull(out[:-4] + 'Hit.glb', name + 'Hit', kind.HULL) if kind.HULL else 0; print(f'{name}: {b/1e6:.1f} MB, hull {h} triangles, {time.time() - t0:.0f} s, sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16])
    if o.get('table') != 'no' and 'only' not in o:
        q = os.path.join(HERE, 'pieces.json'); old = [t for t in json.load(open(q)) if t['file'] != name + '.glb'] if os.path.exists(q) else []; order = list(KINDS); T = sorted(old + table, key=lambda t: order.index(t['file'][:-4]))
        with open(q, 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in T) + '\n]\n')


main()
