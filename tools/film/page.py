"""Pictures for the project's page on GitHub: python3 tools/film/page.py [map] [photos] [loops] [rides] [top]. Needs the takes in target/film/mid (the film) or target/film/stills, and a city in target/city*/map.png.
   Everything goes to share/pictures. The page itself is share/README.md."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = ROOT + '/share/pictures'
Image.MAX_IMAGE_PIXELS = None
src = open(HERE + '/cut.py').read()
GOLD = dict(fix='')
# The film's colours without its grain, which would only make the files bigger.
os.environ['GRAIN'] = '0'; LOOK = eval(re.search(r'^LOOK = (\(.*?\))\n[A-Zd]', src, re.S | re.M).group(1))
NIGHT = eval(re.search(r'^NIGHT = (\(.*?\))\n\S', open(HERE + '/night.py').read(), re.S | re.M).group(1))
# These takes are at night: the film gives them colours of their own.
DARK = ('m1_walk', 'b4_behind')
def font(size, weight='Bold'): return ImageFont.truetype('%s/art/letters/FiraSans-%s.ttf' % (ROOT, weight), size)
def take(name):
    for folder in ('mid', 'k4', 'stills'):
        p = '%s/target/film/%s/%s.mov' % (ROOT, folder, name)
        if os.path.exists(p): return p
    sys.exit('no take of ' + name)
def frames(name, w, h, at=0.0, long=None, rate=None, fix='', crop='', fast=1.0):
    """Pictures of a take in the film's colours."""
    chain = ','.join(x for x in (crop, fix, (NIGHT if name in DARK else LOOK).format(w=w, h=h, g=h / 240, s=h / 24), 'setpts=PTS/%.3f' % fast if fast != 1 else '', 'fps=%d' % rate if rate else '', 'format=rgb24') if x)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(at)] + (['-t', str(long)] if long else []) + ['-i', take(name), '-filter_complex', chain] + ([] if long else ['-frames:v', '1']) + ['-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return [Image.frombytes('RGB', (w, h), raw[i:i + w * h * 3]) for i in range(0, len(raw), w * h * 3)]

def the_map():
    note = json.load(open(ROOT + '/target/city/map.json')); im = Image.open(ROOT + '/target/city/map.png').convert('RGB'); W = 2400; k = W / im.width
    im = im.resize((W, round(im.height * k)), Image.LANCZOS); d = ImageDraw.Draw(im)
    def at(x, y): return (x - note['west']) / note['metres'] * k, (note['north'] - y) / note['metres'] * k
    dark, paper = (38, 36, 34), (226, 215, 186)
    def name(text, x, y, side='right', light=False):
        px, py = at(x, y); f = font(29); w = f.getlength(text); ink, back = ((255, 255, 255), (45, 108, 124)) if light else (dark, paper)
        tx = {'right': px + 17, 'left': px - 17 - w, 'mid': px - w / 2}[side]; ty = py - 19 if side != 'mid' else py + 12
        d.text((tx, ty), text, font=f, fill=ink, stroke_width=6, stroke_fill=back)
        d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(214, 60, 30), outline=(255, 255, 255), width=3)
    name('Flame Towers', -1360, -1100, 'left'); name('Old City', -600, -400, 'left'); name('Government House', 863, 421, 'left'); name('Crescent Bay', 1353, 260, light=False)
    name('Heydar Aliyev Center', 2113, 2900); name('Flag Square', 230, -2824, light=True); name('Olympic Stadium', 6542, 6661, 'left'); name('Heydar Mosque', -1540, 6582, 'mid'); name('SOCAR Tower', 3495, 3937)
    name('Airport', 17960, 10250, 'left')
    x, y = 1520, 610
    d.text((x, y), 'Baku by car', font=font(112), fill=dark)
    for i, (big, small) in enumerate((('15 × 12 km', 'and the road to the airport'), ('2,962 km', 'of road'), ('96,600', 'houses, most on their real outlines'), ('241', 'well-known buildings, one by one'))):
        yy = y + 190 + i * 142; d.text((x, yy), big, font=font(64), fill=(176, 48, 24)); d.text((x, yy + 72), small, font=font(32, 'Regular' if os.path.exists(ROOT + '/art/letters/FiraSans-Regular.ttf') else 'Bold'), fill=dark)
    d.text((x, im.height - 62), 'Map data © OpenStreetMap contributors, ODbL', font=font(24, 'Regular' if os.path.exists(ROOT + '/art/letters/FiraSans-Regular.ttf') else 'Bold'), fill=(110, 102, 88))
    im.quantize(200, dither=Image.Dither.NONE).save(OUT + '/map.png', optimize=True); print('map', im.size, os.path.getsize(OUT + '/map.png') // 1024, 'KB')
def moving(path, pictures, rate, quality, near=9):
    pictures[0].save(path, save_all=True, append_images=pictures[1:], duration=round(1000 / rate), loop=0, quality=quality, method=4, kmin=1, kmax=near); print(os.path.basename(path), pictures[0].size, len(pictures), 'pictures', os.path.getsize(path) // 1024, 'KB')
def letters(im, text, size, x, y, room=0.0):
    """White letters with a soft dark behind them."""
    f = font(size); m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); px = x
    for c in text: d.text((px, y), c, font=f, fill=255); px += f.getlength(c) + room * size
    out = im.copy()
    for blur, much in ((size / 2.2, 1.1), (size / 12, .6)): out.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, much=much: min(255, int(v * much * .8))))
    out.paste((255, 254, 248), (0, 0), m); return out
def loops():
    # As wide as the film: the takes have nothing above and below.
    for out, name, at, long in (('night', 'b4_behind', 0, 2.1), ('crash', 'f11_fly', .9, 2.6), ('hill', 'f16_hill', 0, 2.6), ('walk', 'm1_walk', .2, 2.6)):
        moving('%s/%s.webp' % (OUT, out), frames(name, 640, 268, at, long, 15), 15, 62)
def rides():
    # The motorcycle, the metro, the old Lada and the bus, from the film "Seven" (small takes, 960 wide).
    for out, name, at, long in (('bike', 's3_murad', .2, 2.6), ('metro', 's3_late', .2, 2.6), ('lada', 's5_leyla', 0, 2.6), ('bus', 's5_aysel', .3, 2.6)):
        moving('%s/%s.webp' % (OUT, out), frames(name, 640, 268, at, long, 15), 15, 62)
def top():
    """The moving picture at the head of the page: the best second or two of each shot, the name over it, and that it leads to the film."""
    W, H, RATE = 1200, 506, 15; all = []
    for name, at, long, fix, fast in (('m1_walk', .3, 1.6, '', 1.0), ('b4_behind', .1, 1.5, '', 1.0), ('f2_mosque', .1, 1.6, '', 1.0), ('f4_chase', .1, 1.5, '', 1.0), ('f11_fly', 1.0, 2.2, '', 1.0), ('f16_hill', .5, 1.6, '', 1.0), ('n01_sunset', .2, 2.2, '', 1.0)):
        all += frames(name, W, H, at, long, RATE, fix, '', fast)
    pill = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(pill); f = font(44); text = 'Watch the film'; w = f.getlength(text)
    x1, y1 = W * 2 - 56, H * 2 - 52; x0, y0 = x1 - w - 130, y1 - 84; d.rounded_rectangle((x0, y0, x1, y1), 42, fill=255)
    ink = Image.new('L', pill.size, 0); d = ImageDraw.Draw(ink); d.polygon([(x0 + 38, y0 + 22), (x0 + 38, y1 - 22), (x0 + 74, (y0 + y1) / 2)], fill=255); d.text((x0 + 94, y0 + 14), text, font=f, fill=255)
    pill, ink = (m.resize((W, H), Image.LANCZOS) for m in (pill, ink)); done = []
    for im in all:
        im = letters(im, 'BAKU DRIVE', 76, 34, H - 118, .06); im.paste((255, 254, 248), (0, 0), pill.point(lambda v: int(v * .92))); im.paste((30, 28, 26), (0, 0), ink); done.append(im)
    moving(OUT + '/top.webp', done, RATE, 50, 2)
def photos():
    for out, name, at, fix in PHOTOS:
        im = frames(name, 1600, 900, at, fix=fix)[0]; p = '%s/%s.jpg' % (OUT, out); im.save(p, quality=86, optimize=True, progressive=True); print(out, os.path.getsize(p) // 1024, 'KB')
# name of the picture, take, second, extra colour
PHOTOS = [('funicular', 'g_funicular', 0, ''), ('heydar-aliyev-center', 'a3_center', .3, GOLD['fix']), ('crescent', 'a2_crescent', 2.0, ''), ('old-city', 'g_oldcity', 0, ''), ('government-house', 'g_government', 0, ''),
          ('deniz-mall', 'g_deniz', 0, ''), ('heydar-mosque', 'b2_mosque', .9, ''), ('maiden-tower', 'b3_maiden', .5, '')]
if __name__ == '__main__':
    what = sys.argv[1:] or ['map', 'photos', 'loops', 'rides', 'top']; os.makedirs(OUT, exist_ok=True)
    for one in what: dict(map=the_map, photos=photos, loops=loops, rides=rides, top=top)[one]()
