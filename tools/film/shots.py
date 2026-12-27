"""Writes the shots of a film to target/film/shots: FILM=night python3 tools/film/shots.py [name ...]. Then: zsh -f tools/film/take.zsh target/film/takes target/film/shots/<name>.json"""
import importlib, json, math, os, sys
import roads
QUICK = os.environ.get('QUICK') == '1'                   # rough shots to look at a move: a fourth of the steps, into another folder
OUT = roads.ROOT + ('/target/film/quick' if QUICK else '/target/film/shots')
RISE = dict(pitch=-10, yaw=165, power=10, sky=1.5)      # the sun over the sea, on the fronts that look to it
SET = dict(pitch=-9, yaw=-20, power=10, sky=1.5)        # the sun over the hills
FINE = {'r.DynamicGlobalIlluminationMethod': '1', 'r.ReflectionMethod': '1', 'r.Lumen.DiffuseIndirect.Allow': '1', 'r.Lumen.Reflections.Allow': '1', 'sg.GlobalIlluminationQuality': '4',
        'sg.ReflectionQuality': '4', 'sg.ShadowQuality': '4', 'sg.EffectsQuality': '4', 'sg.PostProcessQuality': '4', 'r.Nanite.MaxPixelsPerEdge': '0.5', 'r.StaticMeshLODDistanceScale': '0.3'}
SHOTS = {}
BAR = 60 / 130 * 4                                       # of the music, seconds

def shot(name, seconds, keys, mode='fly', sun=RISE, warm=12, args=(), car=None, roll=0.0, look=None, clock=None, speeds=None, man=None, steps=None, more=None, story=None, **eye):
    """keys: [time, eye x y z, looks at x y z, degrees wide, lean]. mode fly: places in the city; car: metres forward, right, up of the car; watch: the eye stands in the city and looks at the car.
    With a man on foot `car` and `watch` go by him. clock: the hour, or [second, hour] pairs; speeds: [second, times as fast as life] pairs; man: dict(goes=[[second, x, y, runs], ...], door=second)."""
    s = dict(seconds=seconds, warm=warm, roll=roll, steps=32 if car else 12, sun=sun, settings=FINE, camera=dict(mode=mode, keys=keys, **eye), args=list(args))
    if car: s['car'] = car
    if look: s['look'] = look
    if clock is not None:
        # The clock moves the sun itself.
        s['clock'] = clock if isinstance(clock, list) else [[0, clock]]; s.pop('sun'); s['args'] += ['-BakuClock=%.3f' % s['clock'][0][1], '-BakuDay=0']
    if speeds: s['speeds'] = speeds
    if man: s['man'] = man
    if steps: s['steps'] = steps
    if QUICK: s['steps'] = max(4, s['steps'] // 4); s['warm'] = 7
    if more: s['settings'] = dict(FINE, **more)
    if story: s.update(story)                            # the other cars, who stands about, what lies on the hood, dents, lamps, steam: README.md, "A story"
    SHOTS[name] = s

def ride(name, seconds, keys, at, toward, speed, mode='car', side=1.7, names=None, roll=2.5, metres=None, empty=False, clear=False, hands=None, begin=None, with_=(), wears=None, model=0, **more):
    """The car drives by itself from `at` along the street towards `toward`, with `speed` km/h. wears: another car of the street by its name in art/cars, `model`: which one of them (its colour)."""
    way = roads.walk(at, toward, metres or (speed / 3.6 * (seconds + roll) + 120), side, names)
    a, b = way[0], way[min(3, len(way) - 1)]
    # Too fast for a bend: it would end in a shop.
    far, worst = 0.0, (0.0, 0.0)
    for i in range(3, len(way) - 3):
        far += math.dist(way[i][:2], way[i - 1][:2])
        if far > speed / 3.6 * (seconds + roll): break
        u, v = roads.unit(way[i - 3], way[i]), roads.unit(way[i], way[i + 3])
        turn = abs(math.asin(max(-1, min(1, u[0] * v[1] - u[1] * v[0])))) / max(math.dist(way[i - 3][:2], way[i + 3][:2]) / 2, 1)
        worst = max(worst, (turn * (speed / 3.6) ** 2, far))
    if worst[0] > 5 and not hands: print('%s: %.0f m/s2 in the bend %.0f m on, at %.1f s' % (name, *worst, worst[1] / (speed / 3.6) - roll))
    args = ['-BakuStart=%.2f %.2f %.2f %.2f %.2f' % (*a, b[0], b[1])] + (['-BakuEmpty'] if empty else []) + (['-BakuClear'] if clear else []) + list(with_)
    car = dict(way=[p[:2] for p in way], speed=speed, begin=speed if begin is None else begin)
    if hands: car['hands'] = hands
    if wears: car.update(wears=wears, model=model)
    shot(name, seconds, keys, mode, args=args, car=car, roll=roll, **more)
    return way

def along(way, metres, side=0.0, up=0.0):
    """The place `metres` along a way, moved to the right and up."""
    d = 0.0
    for p, q in zip(way, way[1:]):
        n = math.dist(p[:2], q[:2])
        if d + n >= metres:
            u = roads.unit(p, q); f = (metres - d) / n
            return [round(p[0] + (q[0] - p[0]) * f + u[1] * side, 2), round(p[1] + (q[1] - p[1]) * f - u[0] * side, 2), round(p[2] + (q[2] - p[2]) * f + up, 2)]
        d += n
    raise SystemExit('the way is only %.0f m long' % d)

def bars(n): return round(n * BAR + 0.35, 2) # a little longer than it is needed

def from_(route, metres, **more):
    """The same way, but it starts further on."""
    w = roads.walk(route['at'], route['toward'], metres + 60, 0, route.get('names'))
    a, b = along(w, metres), along(w, metres + 30)
    return dict(at=tuple(a[:2]), toward=tuple(b[:2]), **more)

def pass_by(name, n, route, start, speed, meet, side, up, wide, roll=2.0, to=(1.0, 0, 0.6), drift=0.0, **more):
    """The eye stands beside the road, `meet` seconds into the shot the car goes by."""
    r = from_(route, start, side=1.7, speed=speed, roll=roll)
    w = roads.walk(r['at'], r['toward'], 700, 1.7)
    e = along(w, speed / 3.6 * (roll + meet), side, up); f = along(w, speed / 3.6 * (roll + meet) + drift, side, up) if drift else e
    ride(name, bars(n), [[0, *e, *to, wide], [bars(n), *f, *to, wide]], mode='watch', steps=96, **r, **more)          # the wall behind runs by so fast that 32 steps leave stripes

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sys.modules['shots'] = sys.modules['__main__']
    importlib.import_module(os.environ.get('FILM', 'night'))
    for name in sys.argv[1:] or SHOTS:
        json.dump(SHOTS[name], open('%s/%s.json' % (OUT, name), 'w'), indent=1); print(name, end=' ')
    print()
