"""Draws the seven tiling pictures of the road walls into textures/. Every picture is 1024 px for 4 x 4 m, so 1 px is about 4 mm.
nice blender -b --factory-startup --python-exit-code 1 -P road-walls/textures.py

RoadAshlar    smooth cut limestone, courses of 40 cm, blocks of 80 cm in half bond; tiles both ways
RoadRubble    rough limestone in uneven courses, brown-grey, as in the underpasses of the avenue
RoadKubik     bare sawn limestone blocks of 40 x 20 cm with open mortar joints, the yard walls of the old quarters
RoadSplit     concrete blocks with a split face, 40 x 20 cm
RoadConcrete  cast concrete with the lines of the boards, ties and water stains
RoadTrim      stone without courses, in bands (see TRIM): caps, mouldings, streaks under a cap, splashes at the foot
RoadMetal     paint, in bands (see METAL)
build.py takes the places of the stones from here (`rubble`, `kubik`), so that a block that stands out in the model is a block in the picture."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import numpy as np

N, M = 1024, 4.0
# metres from the lower edge of the picture
TRIM = dict(streak=(0., 1.2), top=(1.2, 1.6), mould=(1.6, 2.0), foot=(2.0, 3.0), plain=(3.0, 3.6), white=(3.6, 4.0))
METAL = dict(iron=(0., .5), green=(.5, 1.), blue=(1., 1.5), tingreen=(1.5, 2.), beige=(2., 2.5), cream=(2.5, 3.), zinc=(3., 3.5), brown=(3.5, 4.))


def bond(rows, width, seed, jitter=0., half=True):
    """Blocks as (x0, x1, z0, z1) in metres; x may run over the edge at 4 m."""
    r = np.random.default_rng(seed); out = []; z = 0.
    for i, h in enumerate(rows):
        n = max(3, round(M/width(r) if callable(width) else M/width)); w = np.ones(n) + r.uniform(-jitter, jitter, n); w *= M/w.sum(); x = np.cumsum(np.r_[0, w])[:-1] + ((i % 2)*M/n/2 if half else r.uniform(0, M))
        out += [(x[k] % M, x[k] % M + w[k], z, z + h) for k in range(n)]; z += h
    return out


def heights(lo, hi, seed):
    r = np.random.default_rng(seed); h = []
    while sum(h) < M - lo: h.append(r.uniform(lo, hi))
    h = np.array(h); return list(h*M/h.sum())


def ashlar(): return bond([.4]*10, .8, 1)
def rubble(): return bond(heights(.15, .23, 5), lambda r: r.uniform(.29, .4), 6, .42, False)
def kubik(): return bond([.2]*20, .4, 8)
def split(): return bond([.2]*20, .4, 9)


def lay(stones, seed, wob):
    """For every point: distance to the edge of its block (metres), the number of the block, and random numbers of the block."""
    from pictures import band
    y, x = np.mgrid[0:N, 0:N]; a, b = band(N, 6, 60, seed)*wob, band(N, 6, 60, seed + 1)*wob; X, Y = ((x + .5)/N*M + a) % M, ((y + .5)/N*M + b) % M; d = np.full((N, N), -1.); who = np.zeros((N, N), int)
    for i, (x0, x1, z0, z1) in enumerate(stones):
        for s in (0, -M):
            q = np.minimum(np.minimum(X - x0 - s, x1 + s - X), np.minimum(Y - z0, z1 - Y)); m = (q >= 0) & (q > d); d[m] = q[m]; who[m] = i
    r = np.random.default_rng(seed + 2).random((len(stones), 4)); return np.maximum(d, 0), r[who], X, Y


def ramp(x, a, b): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)


def streaks(seed, k=26):
    """Narrow lines from rain, the same all the way down but uneven."""
    from pictures import band
    a = band(N, 3, 70, seed, 1., k); return np.clip(a - .35, 0, 2.5)/2.5


def out(name, col, h, rough, metal=0., depth=1.):
    from pictures import save, normal, orm, band
    f = os.path.join(HERE, 'textures'); save(f, name + '_color', col, 88); save(f, name + '_normal', normal(h, depth*N/M/2), 88)
    low = h - h.min(); low = np.clip(1 - (np.maximum.reduce([np.roll(h, s, a) for s in (-3, 3) for a in (0, 1)]) - h)*28, .45, 1); save(f, name + '_orm', orm(low, np.clip(rough, 0, 1), metal), 85)


def main():
    from pictures import band
    rgb = lambda *c: np.array(c)/255.
    grain, fine, blot, big = band(N, 60, 400, 11), band(N, 150, 500, 12), band(N, 3, 18, 13), band(N, 1, 5, 14)
    pits = np.clip(band(N, 60, 200, 15) - 1.55, 0, 1.5); lump = band(N, 12, 60, 16)
    mix = lambda a, b, t: a + (b - a)*np.clip(t, 0, 1)[..., None]
    tone = lambda c, t: np.clip(c*(1 + t)[..., None], 0, 1)

    d, r, X, Y = lay(ashlar(), 21, .0012); joint = 1 - ramp(d, .002, .007); s = streaks(31)
    c = tone(mix(rgb(205, 187, 153), rgb(193, 167, 126), r[..., 0]*.75), (r[..., 1] - .5)*.13 + blot*.028 + big*.025 + grain*.022); c = mix(c, rgb(120, 104, 82), joint*.6 + s*.2 + pits*.35)
    out('RoadAshlar', c, -joint*.004 - pits*.0015 + lump*.0004 + (r[..., 2] - .5)*.002 + fine*.0002, .84 + grain*.03)

    d, r, X, Y = lay(rubble(), 22, .0055); joint = 1 - ramp(d, .003, .013); edge = ramp(d, 0, .05); rough = band(N, 18, 90, 17)*(.4 + r[..., 3])
    c = tone(mix(rgb(166, 147, 120), rgb(143, 130, 110), r[..., 0]), (r[..., 1] - .5)*.2 + blot*.05 + big*.03 + grain*.045 + rough*.045); c = mix(c, rgb(188, 162, 124), (r[..., 2] > .86)*.45); c = mix(c, rgb(74, 66, 56), joint*.75 + pits*.4)
    out('RoadRubble', c, edge*.008 - joint*.010 + rough*.0022*edge - pits*.004 + (r[..., 1] - .5)*.006, .92 + grain*.02)

    d, r, X, Y = lay(kubik(), 23, .0035); joint = 1 - ramp(d, .004, .015); saw = band(N, 40, 260, 18, .12, 1.); chip = np.clip(band(N, 14, 60, 19) - 1.1, 0, 2)*(1 - ramp(d, .01, .06))
    c = tone(mix(rgb(192, 166, 122), rgb(160, 134, 98), r[..., 0]), (r[..., 1] - .5)*.17 + blot*.045 + big*.05 + grain*.04 + saw*.025); c = mix(c, rgb(150, 142, 126), (r[..., 2] > .88)*.25); c = mix(c, rgb(84, 73, 58), joint*.75 + chip*.35 + pits*.45 + streaks(32)*.22)
    out('RoadKubik', c, -joint*.011 - chip*.005 - pits*.004 + saw*.0007 + (r[..., 3] - .5)*.006 + lump*.0008, .93 + grain*.02)

    d, r, X, Y = lay(split(), 24, .003); joint = 1 - ramp(d, .004, .012); face = ramp(d, 0, .07)*.03; crag = band(N, 14, 80, 20)
    c = tone(mix(rgb(196, 186, 160), rgb(182, 170, 143), r[..., 0]), (r[..., 1] - .5)*.12 + blot*.03 + grain*.04 + crag*.04); c = mix(c, rgb(104, 97, 84), joint*.7 + streaks(33)*.22)
    out('RoadSplit', c, face + crag*.0035*ramp(d, 0, .03) - joint*.006, .93 + grain*.02)

    y, x = (np.mgrid[0:N, 0:N] + .5)/N*M; board = np.minimum(np.abs((y % (4/3)) - .003), np.abs((x % 2) - .003)); line = 1 - ramp(board, .003, .012); tie = np.zeros((N, N))
    for i in range(4):
        for k in range(3):
            for dz in (.33, 1.0): tie = np.maximum(tie, 1 - ramp(np.hypot(x - .5 - i, y - k*4/3 - dz), .012, .02))
    c = tone(rgb(172, 167, 156), blot*.05 + big*.05 + grain*.025 + (np.floor(x/2)*1.7 % 1 - .4)*.05); w = streaks(34, 34); c = mix(c, rgb(98, 92, 82), w*.75 + line*.35 + tie*.6 + pits*.3); c = mix(c, rgb(186, 180, 168), np.clip(streaks(35, 40) - .3, 0, 1)*.7)
    # Water that comes out of the drains, at x = 1 and 3 m: the model has its pipes there.
    for u in (1., 3.): q = np.exp(-((x - u + blot*.012)/.055)**2)*(.75 + .1*big); c = mix(c, rgb(84, 76, 62), q*.6); c = mix(c, rgb(190, 184, 170), np.exp(-((x - u - .075 + blot*.01)/.02)**2)*.35)
    out('RoadConcrete', c, -line*.006 - tie*.008 - pits*.002 + lump*.0008, .88 + grain*.03 - w*.05)

    c = np.zeros((N, N, 3)); h = lump*.0005 - pits*.0012 + fine*.0002; m = (y*0).astype(bool); base = mix(rgb(206, 188, 154), rgb(193, 169, 130), .4 + blot*.18 + big*.12); base = tone(base, grain*.022)
    seam = 1 - ramp(np.minimum(x % 1, 1 - x % 1), .002, .006); long = streaks(36, 30); short = streaks(37, 14)
    for k, (a, b) in TRIM.items():
        q = (y >= a) & (y < b); t = (y - a)/(b - a); z = base
        if k == 'streak': z = mix(z, rgb(96, 84, 68), (long*.75 + short*.45)*ramp(t, .1 + .25*(big + 1), 1.05) + ramp(t, .93, 1.)*.45)
        if k == 'top': z = mix(z, rgb(134, 122, 102), .55 + blot*.16 + short*.3); z = mix(z, rgb(100, 94, 80), np.clip(band(N, 20, 90, 38) - .8, 0, 1)*.6)
        if k == 'mould': z = mix(z, rgb(112, 98, 78), seam*.6 + long*.3 + .06)
        if k == 'foot': z = mix(z, rgb(118, 102, 80), (1 - ramp(t + blot*.05, .0, .55))*.62 + short*.12)
        if k == 'plain': z = mix(z, rgb(140, 122, 96), short*.16)
        if k == 'white': z = mix(tone(rgb(214, 210, 200), grain*.02 + blot*.02), rgb(120, 116, 108), short*.6 + pits*.5)
        c[q] = z[q]
        if k == 'mould': h = h - np.where(q, seam*.004, 0)
    out('RoadTrim', c, h, .84 + grain*.03)

    c = np.zeros((N, N, 3)); rough = np.full((N, N), .5); metal = np.zeros((N, N)); rust = np.clip(band(N, 10, 60, 40, 1., .5) + band(N, 3, 12, 41)*.5 - 1.5, 0, 1); dust = np.clip(.3 + big*.15 + blot*.1, 0, 1); drip = streaks(42, 40)
    for k, col, ro, me, ru in (('iron', rgb(56, 57, 56), .5, 0., .35), ('green', rgb(38, 96, 62), .5, 0., .25), ('blue', rgb(58, 104, 148), .5, 0., .45), ('tingreen', rgb(52, 102, 80), .5, 0., .45), ('beige', rgb(188, 181, 160), .55, 0., .03), ('cream', rgb(214, 186, 116), .5, 0., .4), ('zinc', rgb(150, 154, 156), .42, .7, .15), ('brown', rgb(84, 50, 36), .5, 0., .5)):
        a, b = METAL[k]; q = (y >= a) & (y < b); t = (y - a)/(b - a); z = tone(np.broadcast_to(col, c.shape), grain*.02 + blot*.03); z = mix(z, rgb(150, 138, 116), dust*.3*(1.2 - t) + drip*.22); z = mix(z, rgb(104, 62, 36), rust*ru*1.4); c[q] = z[q]; rough[q] = (ro + rust*.35*ru + dust*.15)[q]; metal[q] = (me*(1 - rust*ru))[q]
    out('RoadMetal', c, lump*.0002 + rust*.0004, rough, metal)


if __name__ == '__main__': main()
