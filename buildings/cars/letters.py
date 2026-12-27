"""Letters for the sides of cars, drawn here: a narrow heavy face without feet and a broad one with feet.

A glyph is (width, parts) for a height of one. A part is (+1 or -1, outline): laid on or cut out, one after the other."""
import numpy as np


def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def soft(x0, y0, x1, y1, r):
    """Rectangle with round corners; r: one radius, or four (foot left, foot right, head right, head left)."""
    r = (r,) * 4 if np.isscalar(r) else r
    out = []
    for (cx, cy, a), q in zip(((x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)), r):
        if q <= 0: out.append((cx, cy)); continue
        mx, my = cx + (q if cx == x0 else -q), cy + (q if cy == y0 else -q)
        out += [(mx + q * np.cos(t), my + q * np.sin(t)) for t in np.radians(np.linspace(a, a + 90, 8))]
    return out


def ring(cx, cy, a, b, n=40): return [(cx + a * np.cos(t), cy + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def flip(parts, w): return [(s, [(w - x, y) for x, y in p]) for s, p in parts]
def turn(parts, w): return [(s, [(w - x, 1 - y) for x, y in p]) for s, p in parts]


def narrow():
    w, t, b, r, i = .46, .155, .135, .13, .035
    m0, m1 = .5 - b * .45, .5 + b * .45
    o = [(1, soft(0, 0, w, 1, r)), (-1, soft(t, b, w - t, 1 - b, i))]
    g = {}
    g['O'] = g['0'] = w, o
    g['L'] = w * .90, [(1, rect(0, 0, t, 1)), (1, rect(0, 0, w * .90, b))]
    g['U'] = w, [(1, soft(0, 0, w, 1, (r, r, 0, 0))), (-1, soft(t, b, w - t, 1.2, (i, i, 0, 0)))]
    g['D'] = w, [(1, soft(0, 0, w, 1, (0, r, r, 0))), (-1, soft(t, b, w - t, 1 - b, i))]
    bowl = [(1, soft(0, .40, w, 1, (0, r, r, 0))), (-1, soft(t, .40 + b, w - t, 1 - b, i)), (1, rect(0, 0, t, 1))]
    g['P'] = w, bowl
    g['R'] = w, bowl + [(1, soft(w - t, 0, w, .485, (0, 0, .07, 0)))]
    g['A'] = .53, [(1, [(0, 0), (.165, 1), (.365, 1), (.53, 0)]), (-1, [(.155, -.1), (.155, 0), (.182, .165), (.348, .165), (.375, 0), (.375, -.1)]), (-1, [(.205, .30), (.265, .76), (.325, .30)])]
    g['T'] = w * .98, [(1, rect(0, 1 - b, w * .98, 1)), (1, rect((w * .98 - t) / 2, 0, (w * .98 + t) / 2, 1))]
    g['Y'] = .52, [(1, [(0, 1), (.165, 1), (.26, .66), (.355, 1), (.52, 1), (.26 + t / 2, .40), (.26 - t / 2, .40)]), (1, rect(.26 - t / 2, 0, .26 + t / 2, .42))]
    g['X'] = .53, [(1, [(0, 0), (.17, 0), (.52, 1), (.35, 1)]), (1, [(.53, 0), (.36, 0), (.01, 1), (.18, 1)])]
    g['I'] = t, [(1, rect(0, 0, t, 1))]
    g['İ'] = t, [(1, rect(0, 0, t, 1)), (1, rect(0, 1.075, t, 1.205))]
    g['M'] = .64, [(1, rect(0, 0, .135, 1)), (1, rect(.505, 0, .64, 1)), (1, [(0, 1), (.19, 1), (.32, .44), (.45, 1), (.64, 1), (.385, 0), (.255, 0)])]
    g['Ə'] = w, o + [(-1, rect(-.1, m1, t + .001, .69)), (1, rect(t * .5, m0, w - t * .5, m1))]
    s = [(1, soft(0, 0, w, 1, r)), (-1, soft(t, m1, w - t, 1 - b, i)), (-1, soft(t, b, w - t, m0, i)), (-1, rect(w - t - .001, m1, w + .1, .69)), (-1, rect(-.1, .31, t + .001, m0))]
    g['S'] = w, s
    g['2'] = w, flip(s, w) + [(1, rect(0, 0, w, b)), (1, rect(0, 0, t, m0))]
    g['5'] = w, s + [(1, rect(0, 1 - b, w, 1)), (1, rect(0, m1, t, 1))]
    g['1'] = .30, [(1, rect(.30 - t, 0, .30, 1)), (1, [(0, .70), (.30 - t, .78), (.30 - t, 1), (.17, 1), (.12, .90), (0, .86)])]
    g['3'] = w, [(1, soft(0, 0, w, 1, r)), (-1, soft(t, m1, w - t, 1 - b, i)), (-1, soft(t, b, w - t, m0, i)), (-1, rect(-.1, .31, t + .001, .69)), (1, rect(t * .8, m0, w - t * .5, m1))]
    g['7'] = w, [(1, rect(0, 1 - b, w, 1)), (1, [(w, 1), (w, .84), (.24, 0), (.07, 0), (w - .17, .9)])]
    g['8'] = w, [(1, soft(0, 0, w, 1, r)), (-1, soft(t, m1, w - t, 1 - b, i)), (-1, soft(t, b, w - t, m0, i))]
    # Small letters, 0.7 high.
    v, t, b, h = .40, .125, .11, .70
    low = [(1, soft(0, 0, v, h, .1)), (-1, soft(t, b, v - t, h - b, .03))]
    u = lambda x: [(1, soft(x, 0, x + v, h, (.1, .1, 0, 0))), (-1, soft(x + t, b, x + v - t, h + .1, (.03, .03, 0, 0)))]
    g['o'] = v, low
    g['d'] = v, low + [(1, rect(v - t, 0, v, 1))]
    g['p'] = v, low + [(1, rect(0, -.26, t, h))]
    tail = [(1, rect(v - t, -.16, v, h)), (1, soft(.02, -.26, v, -.26 + b, (.04, .08, 0, 0)))]
    g['g'] = v, low + tail
    g['y'] = v, u(0) + tail
    g['v'] = .42, [(1, [(0, h), (.135, h), (.21, .22), (.285, h), (.42, h), (.285, 0), (.135, 0)])]
    g['w'] = v * 2 - t, u(0) + u(v - t)
    g['a'] = v, [(1, soft(0, 0, v, h, (.1, 0, .1, .1))), (-1, soft(t, b, v - t, .30, .02)), (-1, rect(-.1, .40, v - t, h - b)), (1, rect(.03, h - b, v - .1, h))]
    g['z'] = v * .9, [(1, rect(0, 0, .36, b)), (1, rect(0, h - b, .36, h)), (1, [(0, .06), (.15, .06), (.36, h - .06), (.21, h - .06)])]
    g['.'] = t, [(1, rect(0, 0, t, t))]
    g[' '] = .22, []
    return g


def broad():
    g = {}
    f = .085
    stem = lambda x, a, b: [(1, rect(x, 0, x + .23, 1)), (1, rect(x - a, 0, x + .23 + b, f)), (1, rect(x - a, 1 - f, x + .23 + b, 1))]
    g['P'] = .84, stem(.10, .10, .10) + [(1, soft(.20, .40, .84, 1, (0, .29, .29, 0))), (-1, soft(.33, .40 + f, .60, 1 - f, (0, .20, .20, 0)))]
    g['D'] = .94, stem(.10, .10, .10) + [(1, soft(.20, 0, .94, 1, (0, .42, .42, 0))), (-1, soft(.33, f, .69, 1 - f, (0, .30, .30, 0)))]
    g['O'] = .98, [(1, ring(.49, .5, .49, .52)), (-1, ring(.49, .5, .245, .42))]
    g['L'] = .80, stem(.10, .10, .10) + [(1, rect(.1, 0, .80, f)), (1, [(.80, 0), (.80, .33), (.735, .33), (.66, .16), (.56, f), (.56, 0)])]
    g['İ'] = .43, stem(.10, .10, .10) + [(1, ring(.215, 1.19, .125, .115))]
    a = np.radians(np.linspace(25, 262, 26)); b = np.radians(np.linspace(82, -155, 26))
    mid = [(.40 + .24 * np.cos(q), .735 + .215 * np.sin(q)) for q in a] + [(.40 + .27 * np.cos(q), .262 + .222 * np.sin(q)) for q in b]
    n = len(mid)
    wide = [.045 + .075 * np.exp(-((i / (n - 1) - .5) / .24) ** 2) for i in range(n)]
    m = np.array(mid); d = np.gradient(m, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    e = np.stack([-d[:, 1], d[:, 0]], -1) * np.array(wide)[:, None]
    g['S'] = .78, [(1, np.vstack([m + e, (m - e)[::-1]]).tolist()), (1, [(.60, 1.01), (.68, 1.01), (.70, .66), (.63, .66), (.56, .86)]), (1, [(.10, -.01), (.17, -.01), (.22, .14), (.13, .37), (.06, .37)])]
    g['Y'] = 1.0, [(1, [(.06, 1), (.36, 1), (.62, .50), (.62, .38), (.38, .38), (.38, .46)]), (1, [(.745, 1), (.86, 1), (.61, .44), (.50, .52)]), (1, rect(.385, 0, .615, .46)),
                   (1, rect(0, 1 - f, .44, 1)), (1, rect(.64, 1 - f, .97, 1)), (1, rect(.26, 0, .74, f))]
    g['X'] = 1.0, [(1, [(.07, 1), (.37, 1), (.93, 0), (.63, 0)]), (1, [(.75, 1), (.87, 1), (.25, 0), (.13, 0)]),
                   (1, rect(0, 1 - f, .45, 1)), (1, rect(.62, 1 - f, .97, 1)), (1, rect(.02, 0, .37, f)), (1, rect(.54, 0, 1, f))]
    g[' '] = .4, []
    return g


FACES = {'narrow': (narrow(), .115), 'broad': (broad(), .10)}


def length(text, high, face='narrow', wide=1., gap=None):
    g, k = FACES[face]
    k = k if gap is None else gap
    return (sum(g[c][0] for c in text) + k * (len(text) - 1)) * high * wide


def cover(px, py, poly, dot):
    """How much of each picture point lies inside the outline: 0..1."""
    q = np.asarray(poly, float)
    r = np.zeros(px.shape)
    lo, hi = q.min(0) - dot, q.max(0) + dot
    w = (px > lo[0]) & (px < hi[0]) & (py > lo[1]) & (py < hi[1])
    if not w.any(): return r
    x, y = px[w], py[w]
    d, odd = np.full(len(x), 1e9), np.zeros(len(x), bool)
    for a, b in zip(q, np.roll(q, -1, 0)):
        e = b - a
        t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-15), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
        c = (a[1] > y) != (b[1] > y)
        if c.any(): odd ^= c & (x < e[0] * (y - a[1]) / (e[1] if e[1] else 1) + a[0])
    r[w] = np.clip(.5 + np.where(odd, d, -d) / dot, 0, 1)
    return r


def ink(px, py, text, x, y, high, face='narrow', wide=1., gap=None):
    """Ink of a line of text at the places (px, py) in metres. x: its middle, y: its foot; px grows in the direction of reading."""
    g, k = FACES[face]
    k = k if gap is None else gap
    dot = abs(px[0, 1] - px[0, 0])
    x = x - length(text, high, face, wide, gap) / 2
    out = np.zeros(px.shape)
    for c in text:
        w, parts = g[c]
        one = np.zeros(px.shape)
        for s, p in parts:
            a = cover(px, py, np.asarray(p, float) * [high * wide, high] + [x, y], dot)
            one = np.maximum(one, a) if s > 0 else np.minimum(one, 1 - a)
        out = np.maximum(out, one)
        x += (w + k) * high * wide
    return out
