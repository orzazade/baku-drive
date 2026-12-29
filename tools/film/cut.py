"""Cuts a film together: FILM=night python3 tools/film/cut.py <folder of the takes> <song.wav> <out folder> [height]. The film (night.py, trailer.py) says what comes after what: every cut lies on
   the music's bar. GRAIN=0 is for the small copy on the project's page: no grain, and it starts bright, since a player shows its first picture until somebody presses play.
   Writes tools/film/cut.json for sound.py, colours each piece, sets the titles and puts sound under it."""
import importlib, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
NAME = os.environ.get('FILM', 'night'); film = importlib.import_module(NAME)
takes, song, out = sys.argv[1:4]; H = int(sys.argv[4]) if len(sys.argv) > 4 else 2160; W = H * 16 // 9; RATE = 30
WIDE = getattr(film, 'WIDE', 16 / 9)          # wider than the screen: the height gets smaller, a player shows black above and below
if WIDE > 1.8: H = int(W / WIDE) // 8 * 8
CUT, TEXTS, TITLE_BARS = film.CUT, film.TEXTS, film.TITLE_BARS
BAR = getattr(film, 'BAR', 60 / 130 * 4)
PIECES = 'lt' if H > 1500 else 'hq'          # two minutes of the best kind would take 10 GB of the disk, of this one 4.5
SONG = getattr(film, 'SONG', 1.32) # the first bar of the song starts here, seconds
FONT = ROOT + '/art/letters/FiraSans-Bold.ttf'
def frame(bar): return round(bar * BAR * RATE)
shots, bar = [], 0.0
for one in CUT:
    name, long, start = one[:3]; a, b = frame(bar), frame(bar + long)
    s = dict(take=name, at=a / RATE, long=(b - a) / RATE, frames=b - a, **{'from': start})
    if len(one) > 3: s['car'] = one[3]
    if len(one) > 4: s.update(one[4])
    shots.append(s); bar += long
END = bar
seconds = frame(END + TITLE_BARS) / RATE
at = lambda k: SONG + k * BAR
music, hits, sea, *more = film.sound(BAR, at, END)      # more: sounds of the game, [file, when, how loud]
json.dump(dict(bar=BAR, seconds=seconds, music=music, sea=sea, hits=hits, shots=shots, extra=more[0] if more else []), open(HERE + '/cut.json', 'w'), indent=1)

os.makedirs(out, exist_ok=True)
def run(*a):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], capture_output=True, text=True)
    if r.returncode: sys.exit('CUT FAILED: ' + r.stderr[-600:] + ' '.join(map(str, a))[:3000])
# Film colours: soft shoulder, cooler shade, warmer light, a glow round what is bright, a little grain.
LOOK = ("scale={w}:{h}:flags=lanczos,format=gbrp16le,"
        "curves=master='0/0 0.10/0.075 0.28/0.268 0.55/0.59 0.82/0.89 1/0.99',"
        "curves=r='0/0 0.2/0.19 0.6/0.61 1/1':g='0/0 0.2/0.2 0.6/0.6 1/0.99':b='0/0.012 0.2/0.212 0.6/0.585 1/0.95',"
        "split[a][b];[b]scale=iw/4:-2,curves=master='0/0 0.70/0 0.9/0.5 1/1',gblur=sigma={g},scale={w}:{h}[c];[a][c]blend=all_mode=screen:all_opacity=0.28,"
        "vignette=angle=PI/9:eval=init")
LOOKS = dict(dict(day=LOOK), **getattr(film, 'LOOKS', {}))
# Every piece says the same about its colours: where one differs ffmpeg builds its titles anew in the middle of the film and stops there for ever.
SAME = 'setparams=range=tv:colorspace=bt709'
LAST = ",format=yuv422p10le," + SAME + ("" if os.environ.get("GRAIN") == "0" else ",noise=c0s=5:c0f=t")
def ends(s):
    """A flash of light at the start of a piece, a fade into black at its end."""
    return (',fade=t=in:st=0:d=%.2f:color=white' % s['flash'] if s.get('flash') else '') + (',fade=t=out:st=%.3f:d=%.2f' % (s['long'] - s['dark'], s['dark']) if s.get('dark') else '')
KIND = ['-c:v', 'prores_videotoolbox', '-profile:v', PIECES, '-pix_fmt', 'p210le'] if H <= 1500 else ['-c:v', 'hevc_videotoolbox', '-profile:v', 'main10', '-b:v', '200M', '-tag:v', 'hvc1', '-pix_fmt', 'p010le']      # the big one in a third of the room
def piece(i):
    s = shots[i]; to = '%s/%02d_%s-%d.mov' % (out, i, s['take'], H); src = '%s/%s.mov' % (takes, s['take'])
    if not os.path.exists(src): missing.append(s['take']); run('-f', 'lavfi', '-i', 'color=c=0x202020:s=%dx%d:r=%d' % (W, H, RATE), '-vf', 'format=yuv422p10le,' + SAME, '-frames:v', s['frames'], *KIND, to); return to
    if os.path.exists(to) and os.path.getmtime(to) > max(os.path.getmtime(p) for p in (src, __file__, film.__file__, HERE + '/night.py')): return to
    has = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip(' ,\n') or 0)
    if has < round(s['from'] * RATE) + s['frames'] and not ROUGH: short.append('%s has %d pictures, %d are needed' % (s['take'], has, round(s['from'] * RATE) + s['frames']))
    two, front = [], ''
    if s.get('under'):      # a take under this one, which comes over it place by place: film.runs_on says how late (0 to 1), `run`: from when to when, `soft`: a smaller number makes the edge wider, `over`: a filter for the take that comes. So the night runs along the shore
        low = '%s/%s.mov' % (takes, s['under']); late = '%s/%s-late.png' % (out, s['take'])
        if not os.path.exists(low): missing.append(s['under'])
        else: film.runs_on(W // 4, H // 4).save(late); two = ['-ss', s['from'], '-i', low, '-loop', 1, '-framerate', RATE, '-i', late]; a, b = s['run']; soft = s.get('soft', 9); front = "[0:v]%sformat=gbrp16le[l];[1:v]format=gbrp16le[d];[2:v]format=gray,geq=lum='clip(((T-%.3f)/%.3f*%.1f-lum(X,Y))*%.1f,0,255)'[m];[m][0:v]scale2ref=flags=bilinear[m2][x];[x]nullsink;[m2]format=gbrp16le[mm];[d][l][mm]maskedmerge," % (s['over'] + ',' if s.get('over') else '', a, b - a, 255 + 255 / soft, soft)
    run('-ss', s['from'], '-i', src, *two, '-frames:v', s['frames'], '-filter_complex', front + ('crop=iw*%.3f:ih*%.3f,' % (s['crop'], s['crop']) if s.get('crop') else '') + (s['fix'] + ',' if s.get('fix') else '') + LOOKS[s.get('look', 'day')].format(w=W, h=H, g=H / 240, s=H / 24) + (',tpad=stop_mode=clone:stop_duration=9' if ROUGH else '') + ends(s) + LAST, '-r', RATE, '-an', *KIND, to)
    return to
missing, short = [], []
ROUGH = os.environ.get('ROUGH') == '1'      # a try: a take that is too short stands still at its end
with ThreadPoolExecutor(3) as pool: pieces = list(pool.map(piece, range(len(shots))))
if short: sys.exit('CUT FAILED: ' + '; '.join(short))      # everything behind a short piece would come too early for the music

def spaced(text, size, space):
    """Letters with room between them, as one picture."""
    f = ImageFont.truetype(FONT, size); x, places = 0, []
    for c in text: places.append(x); x += f.getlength(c) + space
    im = Image.new('L', (int(x - space) + 8, int(size * 1.4)), 0); d = ImageDraw.Draw(im)
    for c, p in zip(text, places): d.text((p + 4, size * 0.1), c, font=f, fill=255)
    return im
def card(items):
    """[text, size, room, middle height, brightness]: a line each, in the middle."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for text, size, space, y, light, x in items:
        m = spaced(text, int(size * H), space * size * H); white = Image.new('RGBA', m.size, (light, light, int(light * .97), 255)); white.putalpha(m)
        px, py = (W - m.width) // 2 if x is None else int(x * W), int(y * H - m.height / 2)
        # A soft dark behind the letters, so they can be read over sky and houses.
        dark = Image.new('L', (W, H), 0); dark.paste(m, (px, py)); near = dark.filter(ImageFilter.GaussianBlur(H / 300)); wide = dark.filter(ImageFilter.GaussianBlur(H / 60))
        for soft, much in ((wide, 1.5), (near, .75)): under = Image.new('RGBA', (W, H), (0, 0, 0, 0)); under.putalpha(soft.point(lambda v, much=much: min(int(v * much), 200))); im.alpha_composite(under)
        im.alpha_composite(white, (px, py))
    return im
over = []
for i, (text, b0, long, where, size) in enumerate(TEXTS):
    p = '%s/text%d.png' % (out, i); card([(text, size, .02, .5 if where == 'mid' else .86, 250, None if where == 'mid' else .055)]).save(p); over.append((p, b0 * BAR, long * BAR, 0.28))
def dots(full):
    """The marks of a film that counts them (DOTS): seven small rings in the middle below, the full ones in the red of his pen."""
    k = 4; im = Image.new('RGBA', (W * k // 4, H * k // 4), (0, 0, 0, 0)); big = Image.new('L', (H * 2, H // 4), 0); red = Image.new('L', big.size, 0); r = H * .0115 * 4 / 2; gap = H * .036 * 4 / 2; cy = big.height / 2
    for i in range(7):
        x = big.width / 2 + (i - 3) * gap; ImageDraw.Draw(big).ellipse((x - r, cy - r, x + r, cy + r), outline=235, width=max(2, round(r * .22)))
        if i < full: ImageDraw.Draw(red).ellipse((x - r * .74, cy - r * .74, x + r * .74, cy + r * .74), fill=255)
    size = (big.width // 2, big.height // 2); at = (W // 2 - size[0] // 2, round(H * .925) - size[1] // 2); ring, fill = big.resize(size, Image.LANCZOS), red.resize(size, Image.LANCZOS)
    dark = Image.new('L', (W, H), 0); dark.paste(ring, at); under = Image.new('RGBA', (W, H), (0, 0, 0, 0)); under.putalpha(dark.filter(ImageFilter.GaussianBlur(H / 160)).point(lambda v: min(v * 2, 150))); im.alpha_composite(under)
    for mask, colour in ((fill, (214, 38, 52)), (ring, (255, 250, 240))): sheet = Image.new('RGBA', size, colour + (0,)); sheet.putalpha(mask); im.alpha_composite(sheet, at)
    return im
D = getattr(film, 'DOTS', [])
for (b0, full), (b1, _) in zip(D, D[1:]):
    if full is None: continue
    p = '%s/dots%d.png' % (out, full); dots(full).save(p); parts = [(b0, b1)]
    for c0, c1 in getattr(film, 'NODOTS', []): parts = [q for x, y in parts for q in ((x, min(y, c0)), (max(x, c1), y)) if q[1] - q[0] > .2]
    over += [(p, x * BAR, (y - x) * BAR + .28, 0.28) for x, y in parts]
def count(keys):
    """A year that runs (COUNT: [[beat, year], ...]), on the right below, as a film of its own with nothing behind it. Every figure has its own place, so the number does not dance."""
    size = .062; f = ImageFont.truetype(FONT, int(size * H)); cell = max(f.getlength(c) for c in '0123456789') + .02 * size * H; w, h = int(cell * 4 + H * .06) // 2 * 2, int(H * .13) // 2 * 2; made = out + '/count.mov'
    a, b = frame(keys[0][0]), frame(keys[-1][0]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (w, h), '-r', str(RATE), '-i', '-', '-c:v', 'qtrle', made], stdin=subprocess.PIPE); was = [None, None]
    for n in range(a, b):
        t = n / RATE / BAR; k = max([0] + [i for i in range(len(keys) - 1) if keys[i][0] <= t + 1e-6]); (t0, y0), (t1, y1) = keys[k], keys[k + 1]; year = str(int(y0 + (y1 - y0) * (t - t0) / (t1 - t0)))
        if year != was[0]:
            m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
            for i, c in enumerate(year): d.text((H * .03 + cell * i + (cell - f.getlength(c)) / 2, h / 2 - size * H * .62), c, font=f, fill=250)
            im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            for soft, much in ((H / 60, 1.5), (H / 300, .75)): under = Image.new('RGBA', (w, h), (0, 0, 0, 0)); under.putalpha(m.filter(ImageFilter.GaussianBlur(soft)).point(lambda v, much=much: min(int(v * much), 200))); im.alpha_composite(under)
            white = Image.new('RGBA', (w, h), (250, 250, 242, 0)); white.putalpha(m); im.alpha_composite(white); was = [year, im.tobytes()]
        p.stdin.write(was[1])
    p.stdin.close(); p.wait(); return made, keys[0][0] * BAR, (b - a) / RATE, .6, (W - w - int(W * .055) + int(H * .03), int(H * .86) - h // 2)
if getattr(film, 'COUNT', None): over.append(count(film.COUNT))
def bet(i, text, t0, struck, t1, high=.47):
    """A guess in big letters in the middle of the picture (BETS: [[text, from beat, beat of the line, gone, how far down], ...]): it stands at once, a red line goes through it, it is gone at once. struck None: no line."""
    m = spaced(text, int(.15 * H), .01 * .15 * H); pad = int(H * .06); w, h = (m.width + 2 * pad) // 2 * 2, (int(m.height * 1.25) + 2 * pad) // 2 * 2; made = '%s/bet%d.mov' % (out, i); box = m.getbbox()
    big = Image.new('L', (w, h), 0); big.paste(m, (pad, (h - m.height) // 2)); plain = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = (h - m.height) // 2 + (box[1] + box[3]) / 2 + H * .012
    for soft, much in ((H / 40, 1.1), (H / 200, .7)): under = Image.new('RGBA', (w, h), (0, 0, 0, 0)); under.putalpha(big.filter(ImageFilter.GaussianBlur(soft)).point(lambda v, much=much: min(int(v * much), 170))); plain.alpha_composite(under)
    white = Image.new('RGBA', (w, h), (252, 252, 246, 0)); white.putalpha(big); plain.alpha_composite(white)
    a, b, cut = frame(t0), frame(t1), frame(struck) if struck is not None else 10 ** 9
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (w, h), '-r', str(RATE), '-i', '-', '-c:v', 'qtrle', made], stdin=subprocess.PIPE); was = {}
    for n in range(a, b):
        k = max(0, min(5, n - cut + 1))      # the line is through in five pictures
        if k not in was:
            im = plain.copy()
            if k: x0, x1 = pad * .35, w - pad * .35; e = 1 - (1 - k / 5) ** 2; ImageDraw.Draw(im).line((x0, y + H * .010, x0 + (x1 - x0) * e, y + H * .010 - H * .020 * e), fill=(222, 34, 46, 255), width=max(3, round(H * .020)))
            was[k] = im.tobytes()
        p.stdin.write(was[k])
    p.stdin.close(); p.wait(); return made, t0 * BAR, (b - a) / RATE, 0, ((W - w) // 2, max(0, int(H * high) - h // 2))
for i, one in enumerate(getattr(film, 'BETS', [])): over.append(bet(i, *one))
E1 = '%s/end1.png' % out; E2 = '%s/end2.png' % out
TY = getattr(film, 'TITLE_Y', .44); BIG = getattr(film, 'LINE_SIZE', .036)      # how far down the name stands, how large the lines under it are
card([('BAKU DRIVE', .165, .10, TY, 252, None)]).save(E1)
card([(getattr(film, 'LINE', 'Free and open source'), BIG, .03, TY + .125 + BIG, 235, None), ('github.com/orzazade/baku-drive', BIG, .02, TY + .154 + BIG * 2, 235, None),
      (getattr(film, 'CREDIT', 'Music: "Ride The Wind" by Scott Buckley, shortened, CC BY 4.0    Map data: OpenStreetMap contributors, ODbL    Made with Unreal Engine'), .019 if WIDE < 1.8 else .025, .02, .93, 150, None)]).save(E2)
# The name stands on black, or comes earlier, over the last picture.
T0 = getattr(film, 'TITLE_AT', END); T1 = getattr(film, 'LINE_AT', END + (1 if T0 == END else 0.25) if T0 <= END else T0 + 0.5)
over += [(E1, T0 * BAR, (END + TITLE_BARS - T0) * BAR, 0.0 if T0 == END else 0.8), (E2, T1 * BAR, (END + TITLE_BARS - T1) * BAR, 0.5)]
listing = out + '/list.txt'; tail = frame(END + TITLE_BARS) - frame(END); black = out + '/black.mov'
run('-f', 'lavfi', '-i', 'color=c=black:s=%dx%d:r=%d' % (W, H, RATE), '-vf', 'format=yuv422p10le,' + SAME, '-frames:v', tail, *KIND, black)
open(listing, 'w').write(''.join("file '%s'\n" % os.path.abspath(p) for p in pieces + [black]))
blender = subprocess.run('ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3.*', shell=True, capture_output=True, text=True).stdout.split()[0]
if os.path.exists(out + '/mix.wav'): os.remove(out + '/mix.wav')
r = subprocess.run([blender, HERE + '/sound.py', song, takes, out + '/mix.wav'], capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-400:])
if r.returncode or not os.path.exists(out + '/mix.wav'): sys.exit('CUT FAILED: no sound')
# Loudness as the big video sites want it, by one step for the whole film: the quiet part stays quiet.
said = subprocess.run(['ffmpeg', '-hide_banner', '-i', out + '/mix.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
gain = -14.0 - float(said.split('I:')[-1].split('LUFS')[0])
ins, graph, last = [], "[0:v]null[v0]" if os.environ.get("GRAIN") == "0" else "[0:v]fade=t=in:st=0:d=1.1[v0]", 'v0'
for i, (p, t, long, f, *place) in enumerate(over):
    ins += ['-loop', 1, '-framerate', RATE, '-t', round(long, 3), '-i', p] if p.endswith('.png') else ['-i', p]
    ease = 'fade=t=in:st=0:d=%.2f:alpha=1,' % f if f else ''
    gone = '' if '/bet' in p else 'fade=t=out:st=%.2f:d=%.2f:alpha=1,' % (long - (1.4 if p in (E1, E2) else .28), 1.4 if p in (E1, E2) else .28)
    graph += ';[%d:v]format=rgba,%s%ssetpts=PTS+%.4f/TB[t%d];[%s][t%d]overlay=%s:eof_action=pass:format=yuv422p10[v%d]' % (i + 1, ease, gone, t, i, last, i, '%d:%d' % place[0] if place else '0:0', i + 1); last = 'v%d' % (i + 1)
if getattr(film, 'BETS', None): graph = graph.replace('fade=t=in:st=0:d=1.1', 'null')      # it starts in the middle of a slide
made = '%s/trailer-%d.mp4' % (out, H)
run('-f', 'concat', '-safe', 0, '-i', listing, *ins, '-i', out + '/mix.wav', '-filter_complex', graph + ';[%d:a]volume=%.2fdB,alimiter=limit=0.87:level=disabled:attack=3:release=80[s]' % (len(over) + 1, gain), '-map', '[%s]' % last, '-map', '[s]',
    '-t', seconds, '-r', RATE, '-c:v', 'hevc_videotoolbox', '-profile:v', 'main10', '-pix_fmt', 'p010le', '-b:v', '%dM' % (65 if H > 1500 else 18), '-tag:v', 'hvc1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-c:a', 'aac', '-b:a', '320k', '-ar', 48000, '-movflags', '+faststart', made)
if missing: sys.exit('CUT FAILED: grey in %s, no take yet of %s' % (made, ' '.join(missing)))
# The film is there and whole: its loose parts go (2 GB for a small one). The takes stay, and the next cut makes the parts again in half a minute. A cut that failed keeps them.
long = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', made], capture_output=True, text=True).stdout or 0)
if abs(long - seconds) > .2: sys.exit('CUT FAILED: %s is %.1f s long, not %.1f' % (made, long, seconds))
for part in os.listdir(out):
    if re.fullmatch(r'\d\d_.+-\d+\.mov|bet\d+\.mov|count\.mov|black\.mov', part): os.remove(out + '/' + part)
print('CUT OK: %s, %.1f s, %d shots' % (made, seconds, len(shots)))
