"""Mixes the sounds of things that break and of the car that hits a wall, out of real recordings in art/sounds/source (all CC0, see art/sounds/README.md).
Each is a few layers: the blow, the thing itself (wood, metal, glass), a low thump one feels, and what falls down after it. Needs ffmpeg.
  python3 tools/sounds.py            writes unreal/Content/Sounds/*.wav, 48 kHz, one channel
  python3 tools/sounds.py city       only the sounds of the city out of baku-buildings/sounds (sea, wind, birds, steps ...; loops with two channels). Its README says where each comes from.
SOUNDS_OUT=<folder> writes somewhere else."""
import glob, os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC, OUT = os.path.join(ROOT, "art/sounds/source"), os.environ.get("SOUNDS_OUT") or os.path.join(ROOT, "unreal/Content/Sounds")
# One layer: what (a name, several to choose from), when (s), pitch, loudness (dB), lowest and highest tone (Hz).
def L(what, at=0.0, pitch=1.0, db=0.0, low=30, high=18000): return (what, at, pitch, db, low, high)
CRACK = [f"crack{i:02d}" for i in range(1, 11)]; WOOD = [f"impactwood{i:02d}" for i in (1, 5, 9, 15, 16, 20, 24)]; PLANK = [f"wood_breaking_0{i}" for i in (1, 2)] + [f"wood_falling_0{i}" for i in range(1, 7)]
TWIG = ["1299", "1300", "1301"]; BAR = ["1771", "1772", "1773", "1775", "1776", "1777", "1778"]; HIT = [f"metal_hit_0{i}" for i in (1, 2, 4, 5)]; SHEET = [f"metal_sheet_0{i}" for i in (2, 3, 5, 6)]
GLASS = ["0148", "0387", "0771", "1121"]; TINK = [f"glass_0{i}" for i in range(1, 6)]; SLAM = ["slam_02", "slam_03", "slam_06", "metal_slam_01"]
RECIPES = {
    # A tree: the trunk gives with a deep crack, splinters, the crown rustles down, a log lands.
    "tree": (6, 3.2, lambda: [L("thump", 0, 1, -3), L(CRACK, 0, .62, 2), L(CRACK, .03, .95, -3, 300), L(WOOD, 0, .6, -5, 40, 5000), L(PLANK, .10, .8, -4), L(TWIG, .12, .9, 7, 900), L(TWIG, .5, 1.1, 4, 1200), L(WOOD, .85, .5, -11, 40, 2500), L(PLANK, 1.05, .7, -11)]),
    # Bush and hedge: only twigs and leaves.
    "bush": (4, 1.4, lambda: [L(TWIG, 0, 1.0, 9, 500), L(TWIG, .08, 1.25, 7, 900), L(CRACK, 0, 1.35, -12, 500)]),
    # A lamp post: steel rings, the pole falls, its glass comes last.
    "lamp": (6, 3.4, lambda: [L("thump", 0, 1, -5), L(SLAM, 0, .75, 0), L(HIT, 0, .6, 0), L(BAR, .02, .62, 3), L(SHEET, .05, .8, -4), L(GLASS, .22, 1.0, 2, 1500), L(TINK, .5, 1.1, -7, 1200), L(BAR, .9, .7, -4), L("metal_falling_01", 1.1, .75, -8)]),
    # A sign on a thin pipe.
    "sign": (4, 1.5, lambda: [L(SHEET, 0, 1.0, 0), L(HIT, .01, .95, -3), L(BAR, .05, 1.05, -3), L("metal_falling_02", .45, 1.0, -10)]),
    # Benches, crates, fences of wood.
    "plank": (5, 1.8, lambda: [L("thump", 0, 1.3, -8), L(CRACK, 0, 1.0, 0), L(PLANK, 0, 1.0, 1), L(PLANK, .09, .9, -2), L(PLANK, .35, 1.05, -7), L("wood_falling_05", .7, 1.0, -10)]),
    # Bins, boxes, bollards.
    "box": (4, 1.6, lambda: [L("thump", 0, 1.3, -9), L(SLAM, 0, .95, 0), L(SHEET, .02, .8, 0), L(BAR, .12, .95, -5), L("metal_falling_01", .4, 1.0, -9)]),
    # Stone tubs.
    "stone": (3, 1.6, lambda: [L("thump", 0, .9, -2), L(WOOD, 0, .45, 0, 40, 3000), L(SLAM, .01, .55, -2), L(TINK, .12, .5, -10, 400), L(WOOD, .25, .7, -10)]),
    # Advert box and bus stop: mostly glass.
    "glass": (4, 2.6, lambda: [L("thump", 0, 1.1, -8), L(SLAM, 0, .9, -3), L(GLASS, 0, .9, 4, 500), L(GLASS, .07, 1.1, 1, 900), L(TINK, .3, 1.0, -6), L(TINK, .55, 1.2, -9), L(BAR, .5, .8, -9)]),
    # A car door falls shut: short and full. A step on the pavement.
    "door": (3, .7, lambda: [L("thump", 0, 1.7, -5), L(SLAM, 0, 1.15, -4, 60, 5200), L(HIT, .004, .8, -15, 200, 6000), L(SLAM, .055, 1.5, -15, 300, 7000)]),
    "step": (6, .24, lambda: [L("thump", 0, 2.4, -13), L(TWIG, 0, .7, -4, 500, 5200), L(WOOD, 0, 1.3, -17, 150, 2600)]),
    # The car against a wall or another car. All of it is one finished game sound that the maker chose by ear (28 Dec 2026), from the moment of the hit on: metal that folds over a deep blow. Mixes of small recordings,
    # metal sheets and bottles, stayed an "empty can and broken glass bottle". Hard: the whole of it, with itself a little later and lower, so that no two are the same. Between: short and without its bright part. Soft: a thud.
    "bump": (4, .4, lambda: [L("headon", 0, random.uniform(1.2, 1.4), -5, 40, 1500), L("thump", 0, 1.3, -7)]),
    "knock": (5, .85, lambda: [L("headon", 0, random.uniform(1.04, 1.22), 0, 35, 5200), L("thump", 0, 1.1, -7)]),
    "crash": (6, 1.75, lambda: [L("headon", 0, random.uniform(.88, 1.06), 5), L("headon", random.uniform(.07, .13), random.uniform(.74, .84), -3, 30, 7000)]),
}
def find(name):
    hits = glob.glob(os.path.join(SRC, name + ".*")); assert hits, name; return hits[0]
def make(job):
    name, number, long, layers = job
    how, mix = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"], []
    for i, (what, at, pitch, db, low, high) in enumerate(layers):
        if what == "thump":
            # A low blow that falls from 95 to 42 Hz: more felt than heard.
            how += ["-f", "lavfi", "-i", f"aevalsrc='0.9*sin(2*PI*({42 * pitch}*t+{53 * pitch}/24*(1-exp(-24*t))))*exp(-9*t)*min(1,t*400)':s=48000:d=0.6"]; pitch = 1.0
        else: how += ["-i", find(what)]
        first = "" if what == "thump" else "silenceremove=start_periods=1:start_threshold=-34dB,"
        mix.append(f"[{i}:a]aformat=channel_layouts=mono,aresample=48000,{first}asetrate={int(48000 * pitch)},aresample=48000,highpass=f={low},lowpass=f={high},volume={db}dB,adelay={int(at * 1000)}[l{i}]")
    end = "".join(f"[l{i}]" for i in range(len(layers))) + f"amix=inputs={len(layers)}:normalize=0:duration=longest,acompressor=threshold=-15dB:ratio=3:attack=4:release=140:makeup=2,alimiter=limit=0.92:level=disabled,atrim=0:{long},afade=t=out:st={long * .7:.2f}:d={long * .3:.2f}[o]"
    out = os.path.join(OUT, f"{name}_{number}.wav")
    subprocess.run(how + ["-filter_complex", ";".join(mix + [end]), "-map", "[o]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", out], check=True)
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "volumedetect,ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    return f"{name}_{number} {float(re.search(r'max_volume: ([-.0-9]+)', t)[1]):.0f}/{re.findall(r'I: +([-.0-9]+)', t)[-1]}"
def loops():
    """Sounds that go round and round: the engine at six speeds (they close by themselves), tyres that slide (the end is faded into the start), a car that rolls by; and horns."""
    import array, math, wave
    def read(path):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True, check=True).stdout; return array.array("h", raw)
    def write(name, a):
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(array.array("h", a).tobytes())
    # Standing: a real V8, five seconds, its end faded into its start. Driving: the five loops, they close by themselves.
    a = read(find("0534"))[int(14.2 * 48000):int(19.6 * 48000)]; n = 19200; loud = math.sqrt(sum(x * x for x in a) / len(a))
    a = [x * 13000 / loud for x in a]; write("engine_0", [max(-32767, min(32767, int(a[k] * math.sin(k / n * math.pi / 2) + a[len(a) - n + k] * math.cos(k / n * math.pi / 2) if k < n else a[k]))) for k in range(len(a) - n)])
    for i in range(1, 6): write(f"engine_{i}", read(find(f"engine{i}")))
    # Each slide is only a second and a half long: four in a row, each faded into the next and the last into the first, so that one does not hear it come round.
    cuts = {"2371": (4.65, 6.35), "2368": (.3, 1.7), "2370": (.25, 1.7), "2369": (.25, 1.7)}; n = 9600
    for i, order in enumerate((("2371", "2368", "2370", "2369"), ("2370", "2371", "2369", "2368"))):
        out = array.array("f")
        for what in order:
            a = read(find(what))[int(cuts[what][0] * 48000):int(cuts[what][1] * 48000)]; loud = math.sqrt(sum(x * x for x in a) / len(a)); a = [x * 7000 / loud for x in a]
            if out:
                for k in range(n): out[len(out) - n + k] = out[len(out) - n + k] * math.cos(k / n * math.pi / 2) + a[k] * math.sin(k / n * math.pi / 2)
                out.extend(a[n:])
            else: out.extend(a)
        for k in range(n): out[k] = out[k] * math.sin(k / n * math.pi / 2) + out[len(out) - n + k] * math.cos(k / n * math.pi / 2)
        write(f"skid_{i}", [max(-32767, min(32767, int(x))) for x in out[:len(out) - n]])
    # The other cars: one that rolls by with 50 km/h, two seconds round its loudest moment, made as loud all the way and faded into itself. How it comes and goes the game does.
    a = read(find("2987")); r = 2400; much = [math.sqrt(sum(x * x for x in a[i:i + r]) / r) for i in range(0, len(a) - r, r)]; top = max(range(len(much)), key=much.__getitem__) * r + r // 2
    a, n = a[top - 60000:top + 60000], 19200; around = [math.sqrt(sum(x * x for x in a[max(0, i - 4800):i + 4800]) / len(a[max(0, i - 4800):i + 4800])) for i in range(0, len(a) + 1200, 1200)]
    a = [x * 5200 / (around[k // 1200] + (around[k // 1200 + 1] - around[k // 1200]) * (k % 1200) / 1200) for k, x in enumerate(a)]
    write("pass_0", [max(-32767, min(32767, int(a[k] * math.sin(k / n * math.pi / 2) + a[len(a) - n + k] * math.cos(k / n * math.pi / 2) if k < n else a[k]))) for k in range(len(a) - n)])
    # Their horns: from the first loud moment on, at most a second.
    for i, what in enumerate(("0257", "0258", "0260", "3506")):
        a = read(find(what)); top = max(map(abs, a)); start = next(k for k, x in enumerate(a) if abs(x) > top * .12); a = a[max(0, start - 200):start + 46000]; loud = math.sqrt(sum(x * x for x in a[2000:16000]) / 14000)
        while abs(a[-1]) < top * .02 and len(a) > 9000: a.pop()
        write(f"horn_{i + 1}", [max(-32767, min(32767, int(x * 7500 / loud * min(1, k / 200, (len(a) - k) / 1500)))) for k, x in enumerate(a)])
# What the game calls them, and the files of baku-buildings/sounds they are made of. door_car_3 stays out: it may only open and not shut. shout_* stays out: they sound silly.
CITY = os.path.join(os.environ.get("BAKU_BUILDINGS", os.path.join(ROOT, "buildings")), "sounds")
AIR = {"aircity": "city_day", "aircitynight": "city_night", "airsea": "sea", "airwind": "wind_2", "airpark": "park", "aircrickets": "crickets", "aircrowd": "crowd", "aircafe": "cafe", "airfountain": "fountain", "airunder": "passage"}
SHORT = {"gull": "gull_*", "crow": "crow_*", "dog": "dog_*", "cat": "cat_*", "phone": "phone_*", "step": "step_stone_*", "steprun": "step_run_*", "stepgrass": "step_grass_*", "door": "door_car_[12]", "lock": "lock_*"}
def city():
    if not os.path.isdir(CITY): print("no sounds of the city: baku-buildings/sounds is not there"); return
    def turn(src, dst, *how): subprocess.run(["ffmpeg", "-v", "error", "-y", *how[:how.index("|")], "-i", src, *how[how.index("|") + 1:], "-c:a", "pcm_s16le", "-map_metadata", "-1", "-bitexact", dst], check=True)
    jobs = []
    for name, src in AIR.items():
        f = os.path.join(CITY, src + ".flac"); long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)
        # Three rounds are brought to 48 kHz and the middle one is kept: so the loop has no click where it closes.
        jobs.append((f, os.path.join(OUT, name + "_0.wav"), "-stream_loop", "2", "|", "-af", f"aresample=48000,atrim=start_sample={round(long * 48000)}:end_sample={round(long * 48000) * 2}", "-ac", "2"))
    for name, src in SHORT.items():
        found = sorted(glob.glob(os.path.join(CITY, src + ".flac"))); assert found, src
        jobs += [(f, os.path.join(OUT, f"{name}_{i}.wav"), "|", "-ar", "48000", "-ac", "1") for i, f in enumerate(found, 1)]
    with ThreadPoolExecutor(4) as pool: list(pool.map(lambda j: turn(*j), jobs))
    print(f"CITY OK, {len(AIR)} loops and {len(jobs) - len(AIR)} short ones")
def main():
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ["city"]: return city()
    city(); loops(); dice = random.Random(12); jobs = []
    for name, (count, long, recipe) in RECIPES.items():
        for n in range(1, count + 1):
            layers = [(dice.choice(w) if isinstance(w, list) else w, at * dice.uniform(.85, 1.15), p * dice.uniform(.95, 1.05), db, lo, hi) for w, at, p, db, lo, hi in recipe()]
            jobs.append((name, n, long, layers))
    with ThreadPoolExecutor(8) as pool: said = list(pool.map(make, jobs))
    print("loudest dB / loudness LUFS: " + "; ".join(said)); print(f"SOUNDS OK, {len(said)}")
main()
