"""The father's map of the film: art/film/paper.py <lap.json from tools/film/lap.py> <folder>. The city's own map (target/city/map.png, OpenStreetMap, ODbL) in the colours of an old printed plan,
folded in pockets for years, with his red pen on it: the lap, seven marks, two words. Two steps, as no Python here has both picture tools: with PIL (/usr/bin/python3) it draws, then
Blender's Python with numpy mixes the paper: the same line again with that Python."""
import json, math, os, random, sys, zlib, struct
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
lap = json.load(open(sys.argv[1])); out = sys.argv[2]; random.seed(7)
W, H = 6144, 4344
X0, Y1, S = -4700.0, 7950.0, 14650.0 / W                  # metres at the left and the upper edge, metres in a dot
M = json.load(open(ROOT + '/target/city/map.json')); m = M['metres']
at = lambda p: ((p[0] - X0) / S, (Y1 - p[1]) / S)
try: import numpy as np
except ImportError: np = None
if np is None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    Image.MAX_IMAGE_PIXELS = None
    box = ((X0 - M['west']) / m, (M['north'] - Y1) / m, (X0 + W * S - M['west']) / m, (M['north'] - Y1 + H * S) / m)
    open(out + '/map.raw', 'wb').write(Image.open(ROOT + '/target/city/map.png').convert('RGB').crop([round(v) for v in box]).resize((W, H), Image.LANCZOS).tobytes())
    # --- His pen. Drawn on a sheet of its own and rubbed into the paper.
    pen = Image.new('L', (W, H), 0); D = ImageDraw.Draw(pen)
    way = [at(p) for p in lap['way']]; line = [way[0]]
    for p in way[1:]:
        if math.dist(p, line[-1]) > 16: line.append(p)
    smooth = []
    for i in range(len(line)):
        q = line[max(0, i - 3):i + 4]; smooth.append((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)))
    step = 0.0
    for a, b in zip(smooth, smooth[1:]):
        n = max(1, int(math.dist(a, b) / 2))
        for k in range(n):
            t = k / n; step += .012; r = 8.5 + 1.6 * math.sin(step) + .9 * math.sin(step * 3.7)
            x = a[0] + (b[0] - a[0]) * t + 2.4 * math.sin(step * 1.7); y = a[1] + (b[1] - a[1]) * t + 2.4 * math.cos(step * 1.3); D.ellipse((x - r, y - r, x + r, y + r), fill=235)
    HAND = ImageFont.truetype('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf', 210)
    BIG = ImageFont.truetype('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf', 470)
    def write(text, x, y, font, lean):
        """The font has no Azerbaijani letter ə: it is its e, turned round."""
        sheet = Image.new('L', (4600, 1000), 0); d = ImageDraw.Draw(sheet); cx = 60.0
        for c in text:
            if c == 'ə':
                b = font.getbbox('e'); t = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(t).text((4 - b[0], 4 - b[1]), 'e', font=font, fill=240)
                sheet.paste(t.rotate(180), (round(cx + b[0] - 4), 150 + b[1] - 4)); cx += font.getlength('e')
            else: d.text((cx, 150 + random.uniform(-5, 5)), c, font=font, fill=240); cx += font.getlength(c)
        sheet = sheet.rotate(lean, resample=Image.BICUBIC, center=(60, 300)); pen.paste(255, (round(x) - 60, round(y) - 150), sheet)
    OFF = [(-210, 40), (-60, -300), (130, -20), (110, 60), (-60, -300), (-250, -170), (-60, 110)]
    for k, p in enumerate(lap['marks']):
        x, y = at(p)
        for turn in range(2):                                                    # a ring drawn in one go, a little more than once round
            for a in range(0, 380, 1):
                t = math.radians(a + 40 * k); r = 62 + 5 * turn + 5 * math.sin(t * 1.3 + k) + a * .02; q = 6.5
                if turn and a > 210: break
                D.ellipse((x + r * math.cos(t) - q, y + r * .93 * math.sin(t) - q, x + r * math.cos(t) + q, y + r * .93 * math.sin(t) + q), fill=235)
        write(str(k + 1), x + OFF[k][0], y + OFF[k][1] - 60, HAND, 6)
    write('Məni tap.', W * .43, H * .84, BIG, 7)
    open(out + '/pen.raw', 'wb').write(pen.filter(ImageFilter.GaussianBlur(1.6)).tobytes())
    print('DRAWN, now with the Python that has numpy'); sys.exit()
rng = np.random.default_rng(7)
def grow(n, w, h):
    """A small sheet drawn large, soft between its dots."""
    y = np.linspace(0, n.shape[0] - 1.001, h); x = np.linspace(0, n.shape[1] - 1.001, w); i = y.astype(int); j = x.astype(int); f = y - i; g = x - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g)
    rows = n[i] * (1 - f)[:, None] + n[i + 1] * f[:, None]; return (rows[:, j] * (1 - g) + rows[:, j + 1] * g).astype(np.float32)
def blur(a, r):
    for _ in range(3):
        for ax in (0, 1):
            p = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], mode='edge'), axis=ax, dtype=np.float64); n = a.shape[ax]
            a = ((np.take(p, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(p, np.arange(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a
src = np.fromfile(out + '/map.raw', np.uint8).reshape(H, W, 3).astype(np.float32)
def hexa(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
FROM = [hexa(c) for c in ('E2D6BA', 'C4AC7E', '302F2F', '54514E', '706C66', '8C9862', '2E6E7C')]
TO = [hexa(c) for c in ('E9DDBF', 'C9A77C', 'FBF4DF', 'FBF4DF', 'F4EBD2', 'C3C495', 'A9BDB6')]
far = np.stack([((src - f) ** 2).sum(-1) for f in FROM], -1); w = np.exp(-far / 700.0) + 1e-9; w /= w.sum(-1, keepdims=True)
page = sum(w[..., i:i + 1] * t for i, t in enumerate(TO))
sea = blur(w[..., 6].astype(np.float32), 2)
# The sea in fine lines, thicker along the shore.
near = grow(blur(sea[::8, ::8], 9), W, H)
yy = np.arange(H)[:, None] + 3 * np.sin(np.arange(W)[None, :] / 90.0)
page -= (sea * np.clip(np.cos(yy * math.tau / 15) * .5 + .5, 0, 1) ** 4 * (8 + 40 * (1 - near)))[..., None] * np.array([1, .75, .6])
# A dark edge round whatever changes its colour: the ink of the printer.
g = page.mean(-1); e = np.abs(np.gradient(g)[0]) + np.abs(np.gradient(g)[1]); page -= np.clip(e * 1.5, 0, 60)[..., None]
def soft(cell, much):
    n = rng.random((H // cell + 3, W // cell + 3)).astype(np.float32)
    return (grow(n, W, H) - .5) * much
age = soft(900, 26) + soft(260, 16) + soft(40, 7) + soft(5, 6) + rng.normal(0, 3, (H, W))
page = page * .93 + age[..., None] * np.array([.8, 1, 1.35])
# Folded in eight: along each fold the print has gone, one side lies in the light, the other in the shade.
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
for k in (1, 2, 3):
    d = X - W * k / 4 - 6 * np.sin(Y / 300 + k); page += (np.exp(-(d / 5) ** 2) * (55 + soft(30, 90)))[..., None]; page += (np.sign(d) * np.exp(-np.abs(d) / 130) * 11 * (1 if k % 2 else -1))[..., None]
d = Y - H / 2 - 5 * np.sin(X / 340); page += (np.exp(-(d / 5) ** 2) * (55 + soft(30, 90)))[..., None]; page += (np.sign(d) * np.exp(-np.abs(d) / 130) * 11)[..., None]
edge = np.minimum.reduce([X, Y, W - X, H - Y]); page -= (np.exp(-edge / 120) * 38)[..., None] * np.array([.7, 1, 1.4])
# A glass of tea stood here.
r = np.hypot(X - W * .84, (Y - H * .76)); ring = np.exp(-((r - 330) / 11) ** 2) * .9 + np.exp(-((r - 318) / 30) ** 2) * .35; ring *= np.clip(.75 + soft(300, 1.3), .1, 1)
page -= (ring * 62)[..., None] * np.array([.55, .85, 1.1])
page = np.clip(page, 0, 255)
a = np.fromfile(out + '/pen.raw', np.uint8).reshape(H, W).astype(np.float32) / 255; a *= np.clip(.86 + soft(5, .5) + soft(60, .3), 0, .97)
page = page * (1 - a[..., None]) + (np.array([158, 18, 26], np.float32) * (.55 + .45 * page / 230)) * a[..., None]
rows = np.concatenate([np.zeros((H, 1), np.uint8), np.clip(page, 0, 255).astype(np.uint8).reshape(H, -1)], 1).tobytes()
part = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
open(out + '/paper.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows, 3)) + part(b'IEND', b''))
os.remove(out + '/map.raw'); os.remove(out + '/pen.raw')
print('PAPER OK', W, H, 'marks', [[round(v / W, 4), round(u / H, 4)] for v, u in map(at, lap['marks'])])
