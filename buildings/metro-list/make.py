#!/usr/bin/env python3
"""Writes stations.json and underpasses.json from what was fetched into /tmp/baku-ref/metro-list (see README.md) and from the facts in facts.py.
   python3 make.py            nothing but the standard library is used
Every number carries source + sure. A number that is worked out here carries "how"."""
import json, math, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from facts import SOURCES, STATIONS, LINES, STEP
from photos import PAGES
from looks import BUILD, LOOKS, ORDER
REF = os.environ.get("METRO_REF", "/tmp/baku-ref/metro-list")
LA0, LO0 = 40.40, 49.87
KY = 111050.0; KX = 111320 * math.cos(math.radians(LA0))
xy = lambda la, lo: ((lo - LO0) * KX, (la - LA0) * KY)
ll = lambda p: (round(p[1] / KY + LA0, 6), round(p[0] / KX + LO0, 6))
dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
PASS = 4.5          # floor of a passage under the street
TAN = math.tan(math.radians(30))

osm = json.load(open(f"{REF}/osm/all.json"))["elements"]; walk = json.load(open(f"{REF}/osm/pass.json"))["elements"]
NODE = {e["id"]: e for e in osm if e["type"] == "node"}
TRACK = [[xy(q["lat"], q["lon"]) for q in e["geometry"]] for e in osm if e["type"] == "way" and e.get("tags", {}).get("railway") == "subway" and "service" not in e["tags"]]
WAY = {e["id"]: e for e in walk if e["type"] == "way"}
ENT = {e["id"]: e for e in walk if e["type"] == "node" and e["tags"].get("railway") == "subway_entrance"}

def under(t):
    return t.get("tunnel", "no") not in ("no", "building_passage", "covered") or str(t.get("layer", "0")).startswith("-") or t.get("location") == "underground" or str(t.get("level", "0")).startswith("-")

def nearest(p, line):
    best = (1e9, p, 0.0)
    for a, b in zip(line, line[1:]):
        L = dist(a, b)
        if not L: continue
        t = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0]) + (p[1]-a[1])*(b[1]-a[1])) / L / L)); q = (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))
        if dist(p, q) < best[0]: best = (dist(p, q), q, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1])) % 180)
    return best

def turn_near(b, ref):                       # the same direction, on the side of ref
    while b - ref > 90: b -= 180
    while b - ref < -90: b += 180
    return b

def follow(p, turn, s, reach):
    """walk s metres along the middle of the mapped tracks, starting at p"""
    step = 5.0 if s >= 0 else -5.0; n = int(round(abs(s) / 5))
    def fit(p, turn):
        c = [nearest(p, l) for l in TRACK]; c = [(D, q, turn_near(b, turn)) for D, q, b in c if D < reach and abs(turn_near(b, turn) - turn) < 25]
        r = math.radians(turn); c = [v for v in c if abs((v[1][0]-p[0])*math.sin(r) + (v[1][1]-p[1])*math.cos(r)) < 1.5]     # beside us, not the end of a line behind us
        c.sort(); c = c[:2]
        return (tuple(sum(q[i] for _, q, _ in c) / len(c) for i in (0, 1)), sum(b for *_, b in c) / len(c)) if c else (p, turn)
    p, turn = fit(p, turn)
    for _ in range(n):
        r = math.radians(turn); q = (p[0] + step*math.sin(r), p[1] + step*math.cos(r)); p2, t2 = fit(q, turn)
        p, turn = (p2, t2) if dist(p2, q) < 6 else (q, turn)
    return p, turn

# ---- groups of walkways that hang together
par = {}
def root(a):
    par.setdefault(a, a)
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for w in WAY.values():
    if w["tags"]["highway"] != "steps" and not under(w["tags"]): continue
    for n in w["nodes"]: par[root(n)] = root(("w", w["id"]))
GROUP = collections.defaultdict(list)
for w in WAY.values():
    if ("w", w["id"]) in par: GROUP[root(("w", w["id"]))].append(w)
GROUPS = [sorted(g, key=lambda w: w["id"]) for g in GROUP.values() if any(under(w["tags"]) for w in g)]
def group_of(way): return next(g for g in GROUPS if any(w["id"] == way for w in g))

class Net:
    def __init__(s, local=None): s.P = {}; s.L = []; s.local = local; s.door = {}
    def add(s, i, p, depth, what, source, sure, how=None, **k):
        if i in s.P: return i
        la, lo = ll(p); o = {"id": i, "lat": la, "lon": lo, "depth": round(depth, 2), "what": what}
        if s.local: x, y = s.local(p); o["x"], o["y"] = round(x, 1), round(y, 1)
        o.update(source=source, sure=sure, **k)
        if how: o["how"] = how
        s.P[i] = o; return i
    def xy(s, i): return xy(s.P[i]["lat"], s.P[i]["lon"])
    def link(s, a, b, kind, width, source, sure, how=None, **k):
        if a == b: return
        o = {"from": a, "to": b, "kind": kind, "width": width, "source": source, "sure": sure, **k}
        if how: o["how"] = how
        s.L.append(o)
    def group(s, ways, skip=(), inner=()):
        """takes over a mapped group: nodes become points, ways become links"""
        ways = [w for w in ways if w["id"] not in skip]
        U = {n for w in ways if w["tags"]["highway"] != "steps" for n in w["nodes"]}
        deg = collections.Counter(); steps_at = collections.defaultdict(list)
        for w in ways:
            for a, b in zip(w["nodes"], w["nodes"][1:]): deg[a] += 1; deg[b] += 1
            if w["tags"]["highway"] == "steps" and w["tags"].get("tunnel_inside") is None:
                for n in (w["nodes"][0], w["nodes"][-1]): steps_at[n].append(w)
        pos = {n: xy(q["lat"], q["lon"]) for w in ways for n, q in zip(w["nodes"], w["geometry"])}
        howd = f"{PASS} m: 25 steps are the middle value of the stairs that are counted on the map, two flights with a rest; the brief says 4 to 6 m"
        for n, p in pos.items():
            if n in U:
                lonely = deg[n] == 1 and not steps_at[n]
                if lonely and n not in inner and (n in ENT or s.local is None):
                    # the map has no stairs here: they are put into the last metres of the passage
                    m = next(b if a == n else a for w in ways for a, b in zip(w["nodes"], w["nodes"][1:]) if n in (a, b))
                    s.add(f"n{n}", p, 0, "street", "osm", "source", "place from the map, the depth is the street"); D = dist(p, pos[m]); run = PASS / TAN
                    if deg[m] == 1 and not steps_at[m] and D > run + 2: run = min(run, D/2 - .5)          # both ends are mouths: neither stair may reach past the other
                    if D > run + 2:
                        q = (p[0] + (pos[m][0]-p[0])*run/D, p[1] + (pos[m][1]-p[1])*run/D)
                        s.add(f"n{n}-foot", q, PASS, "turn", "guess", "guess", "foot of stairs the map does not show, " + ("30 degrees steep" if run > PASS/TAN - .01 else "in the middle: both ends are mouths"))
                    continue
                s.add(f"n{n}", p, PASS, "crossing" if deg[n] > 2 else "turn", "osm", "source", "place from the map; depth guessed, " + howd, depth_sure="guess")
        for w in ways:
            if w["tags"]["highway"] != "steps": continue
            N = w["nodes"]; a, b = N[0] in U, N[-1] in U
            for k, n in enumerate(N):
                if n in U: continue
                f = k / (len(N) - 1); da, db = (PASS if a else 0), (PASS if b else 0)
                s.add(f"n{n}", pos[n], da + (db-da)*f, "street" if k in (0, len(N)-1) else "turn", "osm", "source", "place from the map, the depth is the street" if k in (0, len(N)-1) else "between both ends")
        for w in ways:
            t = w["tags"]; st = t["highway"] == "steps"; kind = "escalator" if t.get("conveying", "no") != "no" else "stairs" if st else "passage"
            wd = float(t["width"]) if t.get("width", "").replace(".", "").isdigit() else None; k = {"osm_way": w["id"]}
            if t.get("step_count", "").isdigit(): k["steps"] = int(t["step_count"])
            for a, b in zip(w["nodes"], w["nodes"][1:]):
                ia, ib = f"n{a}", f"n{b}"
                for n, i in ((a, ia), (b, ib)):
                    if f"n{n}-foot" in s.P and not st:
                        s.link(i, i + "-foot", "stairs", 4, "guess", "guess", "stairs the map does not show")
                        if i == ia: ia += "-foot"
                        else: ib += "-foot"
                low = {s.P[ia]["depth"], s.P[ib]["depth"]}
                kk = kind if st or len(low) == 1 else "ramp"
                s.link(ia, ib, kk, wd or (4 if st else 5), "osm", "source", None if wd else "line from the map; width guessed (4 m stairs, 5 m passages)", width_sure="source" if wd else "guess", **k)
        for n in pos:                               # where the door of each entrance is on the street
            if n not in ENT: continue
            i = f"n{n}"
            if s.P[i]["what"] != "street":
                up = [w["nodes"][-1] if w["nodes"][0] == n else w["nodes"][0] for w in steps_at[n]]; up = [f"n{m}" for m in up if s.P[f"n{m}"]["what"] == "street"]
                if up: i = up[0]
                elif n not in inner:                # a mouth in the middle of a passage: it goes up beside it
                    m = next(b if a == n else a for w in ways for a, b in zip(w["nodes"], w["nodes"][1:]) if n in (a, b)); p, q = pos[n], pos[m]; k = PASS/TAN/dist(p, q)
                    i = s.add(f"n{n}-up", (p[0] - (q[1]-p[1])*k, p[1] + (q[0]-p[0])*k), 0, "street", "guess", "guess", "the map has the mouth on the passage itself; drawn as a way up at a right angle to it")
                    s.link(f"n{n}", i, "escalator", 5, "guess", "guess", "the metro site gives this exit escalators")
            s.door[n] = i
        return [f"n{n}" for n in pos if s.P[f"n{n}"]["what"] in ("turn", "crossing")] + [f"n{n}-foot" for n in pos if f"n{n}-foot" in s.P]

def tidy(s):                                        # passages that end in another one count as a crossing
    deg = collections.Counter(i for l in s.L for i in (l["from"], l["to"]))
    for p in s.P.values():
        if p["what"] == "turn" and deg[p["id"]] > 2: p["what"] = "crossing"

def number(v, source, sure, how=None):
    o = {"value": v, "source": source, "sure": sure}
    if how: o["how"] = how
    return o

used = set(); out = []
api = {i: json.load(open(f"{REF}/api/info_{i}.json")) for i in range(1, 27)}
HAS = {"Stairs": "stairs", "Escalator": "escalator", "Elevator": "lift", "StairsElevator": "stair lift", "WheelchairAccessible": "wheelchair", "TactilePaving": "tactile paving", "Travolator": "moving walkway"}
for S in STATIONS:
    n = NODE[S["node"]]; p0 = xy(n["lat"], n["lon"]); t0 = S["axis"]
    # ---- the middle of the platform
    m = S["middle"]
    if m[0] == "hall":                              # from the street hall down the escalators
        sd = m[2]; s = m[1] - sd*(S["length"][0]/2 + 2 + 6 + S["depth"][0]/TAN + 8); mid, turn = follow(p0, t0, s, S.get("reach", 16))
    elif m[0] == "at": mid, turn = xy(m[1], m[2]), m[3]          # measured: a model that stands on its doors
    elif m[0] == "track": mid, turn = follow(p0, t0, m[1], S.get("reach", 16))
    else:                                           # halfway between two groups of entrances
        A, B = ([xy(ENT[e]["lat"], ENT[e]["lon"]) for e in g] for g in m[1:3]); A, B = (tuple(sum(q[i] for q in g)/len(g) for i in (0, 1)) for g in (A, B))
        mid = ((A[0]+B[0])/2, (A[1]+B[1])/2); turn = turn_near(math.degrees(math.atan2(B[0]-A[0], B[1]-A[1])), t0)
    turn = S.get("turn", turn); r = math.radians(turn); u = (math.sin(r), math.cos(r)); left = (-u[1], u[0])
    if S.get("shift"): mid = (mid[0] + left[0]*S["shift"], mid[1] + left[1]*S["shift"])
    local = lambda p, mid=mid, u=u, left=left: ((p[0]-mid[0])*u[0] + (p[1]-mid[1])*u[1], (p[0]-mid[0])*left[0] + (p[1]-mid[1])*left[1])
    world = lambda x, y, mid=mid, u=u, left=left: (mid[0] + u[0]*x + left[0]*y, mid[1] + u[1]*x + left[1]*y)
    N = Net(local); L = S["length"][0]; D = S["depth"][0]; la, lo = ll(mid)
    N.add("platform", mid, D, "platform", "guess", "guess", "the middle; see platform_middle")
    comes = set()
    for k, h in enumerate(S["halls"]):
        name = "ABC"[k]; sd = h["end"]; P = h.get("floor", PASS); esc = h.get("escalators", 0); top_src, top_sure = h.get("src", "guess"), h.get("sure", "guess")
        run = (D - P) / TAN; onto = h.get("onto", L/2 + 2); e = onto * sd; gap = h.get("gap", 6)          # onto: from the middle to where the escalators' low hall opens; it can lie inside the length of the platform
        if "hall_at" in h: hx, hy = local(xy(*h["hall_at"]))
        else: hx, hy = sd*(onto + gap + run + 8), 0
        N.add(f"hall-{name}", world(hx, hy), P, "hall", h.get("place", "guess"), h.get("place_sure", "guess"), h.get("how", "the ticket hall lies on the line of the platform, just past the upper end of the stairs"))
        if abs(D - P) < 0.6:                        # open air: the platform is level with the hall
            N.add(f"platform-{name}", world(e if sd else hx, 0), D, "platform", "guess", "guess", "where one steps on to the platform"); N.link(f"hall-{name}", f"platform-{name}", "passage", 4, top_src, top_sure, h.get("how2", "doors between hall and platform"))
        else:
            foot = sd*(onto + gap); topx = foot + sd*run; F, T = (foot, 0), (topx, 0)
            if h.get("near_hall"):                  # the escalators start at the hall, a level tunnel does the rest
                v = (e - hx, -hy); q = math.hypot(*v); T = (hx + v[0]/q*8, hy + v[1]/q*8); F = (hx + v[0]/q*(8+run), hy + v[1]/q*(8+run))
            wtop = "escalator top" if esc else "turn"; wfoot = "escalator foot" if esc else "turn"
            N.add(f"down-{name}", world(*T), P, wtop, "guess", "guess", "upper end, 30 degrees steep"); N.add(f"foot-{name}", world(*F), D, wfoot, "guess", "guess", "lower end, straight towards the platform" if h.get("near_hall") else f"lower end, {gap} m before the platform begins")
            N.link(f"hall-{name}", f"down-{name}", "passage", 8, "guess", "guess", "inside the ticket hall")
            if esc: N.link(f"down-{name}", f"foot-{name}", "escalator", round(esc*1.7, 1), top_src, top_sure, h.get("esc_how", "width: 1.7 m for each escalator with its share of the balustrade"), count=esc, width_sure="guess")
            if h.get("stairs", not esc): N.link(f"down-{name}", f"foot-{name}", "stairs", h.get("stairs_w", 6), h.get("st_src", top_src), h.get("st_sure", top_sure), "width guessed from people and doors on the photos", width_sure="guess")
            N.add(f"platform-{name}", world(e, 0), D, "platform", "guess", "guess", "end of the platform"); 
            t = h.get("tunnel"); N.link(f"foot-{name}", f"platform-{name}", "passage", 5 if t else 8, *(t or ("guess", "guess", "level")))
        N.link(f"platform-{name}", "platform", "passage", S["width"][0], "guess", "guess", "along the platform")
        # ---- mapped passages that belong to this hall
        for w in h.get("groups", ()):
            g = group_of(w); used.add(id(g)); low = N.group(g, h.get("skip", ()), h.get("inner", ()))
            j = h.get("joins", {}).get(w) or min(low, key=lambda i: dist(N.xy(i), N.xy(f"hall-{name}")))
            N.link(j, f"hall-{name}", "passage", 6, "guess", "guess", "straight from the nearest point of the mapped passage to the swing doors of the hall")
            comes.add("map")
        if h.get("same_group"):                     # both halls hang on one mapped group
            j = min((i for i in N.P if i.startswith("n") and N.P[i]["what"] in ("turn", "crossing")), key=lambda i: dist(N.xy(i), N.xy(f"hall-{name}")))
            N.link(j, f"hall-{name}", "passage", 6, "guess", "guess", "straight from the nearest point of the mapped passage to the swing doors of the hall"); comes.add("map")
        # ---- entrances the map gives without a passage
        rows = h.get("rows", ())
        for q, row in enumerate(rows):              # row: x of the cross passage, [entrances]
            c = f"cross-{name}{q+1}"; ex = [local(xy(ENT[i]["lat"], ENT[i]["lon"])) for i in row]; run2 = PASS/TAN
            xs = [v[0] for v in ex]; x = h["row_x"][q] if "row_x" in h else (sum(xs)/len(xs) - sd*(run2 + 4) if max(xs)-min(xs) < 20 else sum(xs)/len(xs))
            if len(row) == 1:                       # one mouth: its stairs lead towards the hall, not away from it and back under themselves
                to = 1 if hx > xs[0] else -1
                if (x - xs[0])*to < run2: x = xs[0] + to*(run2 + 4)
            N.add(c, world(x, 0 if min(v[1] for v in ex) < 0 < max(v[1] for v in ex) else sum(v[1] for v in ex)/len(ex)), PASS, "crossing", "guess", "guess", "one passage across the street that joins the feet of the stairs on both sides, as at the stations where it is mapped")
            for i, (vx, vy) in zip(row, ex):
                sg = -1 if vx > x else 1; turned = h.get("turned", {}).get(i)
                if turned:                          # a glass hall that is open towards the station: in at its front, down towards its back, and back beside it under the ground
                    m, long, side = turned; how = "the hall over it is open on the side of the station; the way turns round below and comes back beside it"; vx += sg*m
                    N.add(f"n{i}", world(vx, vy), 0, "street", "osm", "guess", f"place from the map, {m} m further to the front of its hall; the depth is the street"); N.door[i] = f"n{i}"
                    for name_, px, py in (("foot", vx - sg*long, vy), ("back", vx - sg*long, vy + side), ("corner", x, vy + side)): N.add(f"n{i}-{name_}", world(px, py), PASS, "turn", "guess", "guess", how)
                    N.link(f"n{i}", f"n{i}-foot", "stairs", 4, "guess", "guess", how, width_sure="guess"); N.link(f"n{i}-foot", f"n{i}-back", "passage", 5, "guess", "guess", how)
                    N.link(f"n{i}-back", f"n{i}-corner", "passage", 5, "guess", "guess", how); N.link(f"n{i}-corner", c, "passage", 5, "guess", "guess", "across the street"); continue
                N.add(f"n{i}", world(vx, vy), 0, "street", "osm", "source", "place from the map, the depth is the street"); N.door[i] = f"n{i}"
                N.add(f"n{i}-foot", world(vx + sg*run2, vy), PASS, "turn", "guess", "guess", "foot of the stairs, 30 degrees steep, along the street"); N.link(f"n{i}", f"n{i}-foot", "stairs", 4, "guess", "guess", "stairs run along the street, as at the stations where they are mapped", width_sure="guess")
                if (x - vx)*sg < run2 + .5:         # the foot already lies at the cross passage or past it: from there straight to its middle, else the way would run back under the stairs
                    N.link(f"n{i}-foot", c, "passage", 5, "guess", "guess", "from the foot of the stairs straight to the middle of the cross passage"); continue
                N.add(f"n{i}-corner", world(x, vy), PASS, "turn", "guess", "guess", "where the stairs meet the cross passage"); N.link(f"n{i}-foot", f"n{i}-corner", "passage", 5, "guess", "guess", "shortest way"); N.link(f"n{i}-corner", c, "passage", 5, "guess", "guess", "across the street")
            N.link(c, f"hall-{name}", "passage", 6, "guess", "guess", "to the swing doors of the hall"); comes.add("guess")
        for i in h.get("doors", ()):                # doors that open straight into the hall
            v = xy(ENT[i]["lat"], ENT[i]["lon"]); N.add(f"n{i}", v, 0, "street", "osm", "source", "place from the map"); N.door[i] = f"n{i}"
            N.link(f"n{i}", f"hall-{name}", h.get("door_kind", "passage"), 6, h.get("door_src", "guess"), h.get("door_sure", "guess"), h.get("door_how", "straight through the hall"), width_sure="guess"); comes.add("photo" if h.get("door_sure") in ("photo", "source") else "guess")
    take = lambda w: (used.add(id(group_of(w))), group_of(w))[1]
    take.ent = lambda i: xy(ENT[i]["lat"], ENT[i]["lon"])
    for f in S.get("extra", ()): f(N, world, local, take)
    for w in S.get("inside", ()): used.add(id(group_of(w)))      # ways drawn inside the station, too rough to take over
    tidy(N)
    # ---- entrances
    info = api[S["site"]] if S["site"] else None; ents = []
    for i in S["entrances"]:                        # the map has the entrance a few metres beside the upper end of the stairs
        if i not in N.door:
            v = xy(ENT[i]["lat"], ENT[i]["lon"]); c = min((dist(v, N.xy(k)), k) for k in N.P if N.P[k]["what"] == "street")
            if c[0] < 15: N.door[i] = c[1]
    for i, ref in S["entrances"].items():
        e = ENT[i]; o = {"osm_node": i, "number": ref, "lat": round(e["lat"], 6), "lon": round(e["lon"], 6), "point": N.door.get(i), "source": "osm", "sure": "source"}
        x = [q for q in (info["exits"] if info else ()) if str(q["exitNumber"]) == ref.split()[0]]
        if x: o["has"] = sorted({HAS.get(c, c) for c in x[0]["capabilities"]}); o["leads_to"] = [q["name"].split("\t")[0] for q in x[0]["places"]]; o["has_source"] = "metro_site"
        if i in S.get("notes", {}): o["note"] = S["notes"][i]
        ents.append(o)
    miss = [str(q["exitNumber"]) for q in (info["exits"] if info else ()) if str(q["exitNumber"]) not in {v.split()[0] for v in S["entrances"].values()}]
    come = S.get("passage_from") or ("map" if comes == {"map"} else "map and guess" if "map" in comes else "photo" if comes == {"photo"} else "guess")
    st = {"name": S["name"], "old_names": S["old"], "line": S["line"], "before": None, "after": None, "also_changes_to": S.get("change", []),
          "opened": number(S["year"][0], *S["year"][1:]),
          "platform_middle": {"lat": la, "lon": lo, "turn": round(turn % 180, 1), "source": m[-2], "sure": S.get("middle_sure", "guess"), "how": m[-1]},
          "depth": number(*S["depth"]), "hall": S["hall"], "hall_source": S["hall_source"], "platform": S["platform"], "platform_source": S["platform_source"],
          "length": number(*S["length"]), "width": number(*S["width"]), "down_to_platform": S["down"], "down_source": S["down_source"],
          "mouth": S["mouth"], "mouth_sure": S["mouth_sure"], "entrances": ents, "entrances_missing_on_map": miss, "passage_from": come,
          "ways_in": {"points": list(N.P.values()), "links": N.L}, "photos_inside": S["photos"], "can_be_built": BUILD.get(S["name"], (None, None))[0], "can_be_built_why": BUILD.get(S["name"], (None, None))[1]}
    out.append(st)
for ln in LINES:
    row = [s for s in out if s["line"] == ln["name"]]
    names = [s["name"] for s in row]
    for s in row: s["before"] = ln["before"].get(s["name"], names[names.index(s["name"])-1] if names.index(s["name"]) else None); s["after"] = ln["after"].get(s["name"], names[names.index(s["name"])+1] if names.index(s["name"])+1 < len(names) else None)

# ---- underpasses
U = []; mids = [(s["name"], xy(s["platform_middle"]["lat"], s["platform_middle"]["lon"])) for s in out]
for g in GROUPS:
    if id(g) in used: continue
    if not any(w["tags"].get("tunnel", "no") not in ("no", "building_passage", "covered", "culvert") or w["tags"].get("location") == "underground" or (str(w["tags"].get("layer", "0")).startswith("-") and w["tags"]["highway"] != "steps" and any(v["tags"]["highway"] == "steps" for v in g)) for w in g): continue
    N = Net(); N.group(g); tidy(N); pts = [N.xy(i) for i in N.P]; st, dm = min(((s, min(dist(q, p) for p in pts)) for s, q in mids), key=lambda v: v[1])
    c = (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)); la, lo = ll(c)
    names = sorted({w["tags"]["name"] for w in g if "name" in w["tags"]})
    U.append({"id": f"u{min(w['id'] for w in g)}", "name": names[0] if names else None, "lat": la, "lon": lo, "metres": round(sum(dist(N.xy(l["from"]), N.xy(l["to"])) for l in N.L)), "source": "osm", "sure": "source",
              "mouths": sum(p["what"] == "street" for p in N.P.values()), "near_station": st if dm < 300 else None, "near_metres": round(dm) if dm < 300 else None, "points": list(N.P.values()), "links": N.L})
U.sort(key=lambda u: u["id"])
def dump(name, head, key, rows):
    with open(f"{HERE}/{name}", "w") as f:
        f.write(json.dumps(head, ensure_ascii=False, indent=1)[:-2] + f',\n "{key}": [\n')
        for k, o in enumerate(rows):
            L = [f'  {{']; items = list(o.items())
            for q, (a, b) in enumerate(items):
                end = "," if q < len(items)-1 else ""
                if a == "ways_in": L.append('   "ways_in": {"points": [\n' + ",\n".join("     " + json.dumps(p, ensure_ascii=False) for p in b["points"]) + '\n    ], "links": [\n' + ",\n".join("     " + json.dumps(p, ensure_ascii=False) for p in b["links"]) + '\n    ]}' + end)
                elif isinstance(b, list) and b and isinstance(b[0], dict): L.append(f'   "{a}": [\n' + ",\n".join("     " + json.dumps(p, ensure_ascii=False) for p in b) + '\n    ]' + end)
                else: L.append(f'   "{a}": {json.dumps(b, ensure_ascii=False)}' + end)
            f.write("\n".join(L) + "\n  }" + ("," if k < len(rows)-1 else "") + "\n")
        f.write(" ]\n}\n")
HEAD = [("hall", "Shape"), ("floor", "Floor"), ("walls", "Walls"), ("ceiling", "Ceiling and lamps"), ("things", "Columns, benches, signs"), ("top", "Upstairs and the way in"), ("colours", "Colours"), ("art", "Works of art")]
def pages(rows):
    by = collections.OrderedDict()
    for page, which, shows, good in rows: by.setdefault(page, []).append((which, shows, good))
    for page, v in by.items():
        if len(v) == 1 and "commons" in page: yield f"- [{v[0][0]}]({page.replace('(', '%28').replace(')', '%29')}): {v[0][1]}" + ("" if v[0][2] else " (not counted)")
        else: yield f"- {page}: " + "; ".join(f"{w} {s}" + ("" if g else " (not counted)") for w, s, g in v)
def md():
    M = ["# The stations of the Baku metro, from inside", "", "Written from photos that were all looked at; numbers and the ways in are in `stations.json`, the ways under roads without a metro in `underpasses.json`. Sources and rules: `README.md`.",
         "", "\"not counted\" means: outside, very old, dark or full of people. The pictures of the metro's own site have no page of their own; open the page of the station and count.", "", "Materials (granite, marble, travertine) are read from photos unless a source is named.", ""]
    n = 0
    for ln in LINES:
        M += [f"## Line: {ln['name']}, {ln['from']} to {ln['to']}", ""]
        for s in [s for s in out if s["line"] == ln["name"]]:
            n += 1; k = LOOKS[s["name"]]; d = s["depth"]; dd = f"{abs(d['value']):g} m " + ("above" if d["value"] < 0 else "under") + " the street" + ({"source": "", "photo": " (from a photo)"}.get(d["sure"], " (guess)")) if d["value"] else "level with the street"
            M += [f"### {n}. {s['name']}", "", f"Opened {s['opened']['value']}" + (f", once {', '.join(s['old_names'])}" if s["old_names"] else "") + f". Hall: {s['hall']}. Platform {s['platform']}, {s['length']['value']} m long" + ("" if s["length"]["sure"] == "source" else " (guess)") + f", {dd}. Down: {s['down_to_platform']}. {len(s['entrances'])} entrance{'s' if len(s['entrances']) != 1 else ''} on the map, passages: {s['passage_from']}.", ""]
            M += [f"- **{t}.** {k[a]}" for a, t in HEAD if k.get(a)] + [f"- **From the street.** {s['mouth'][0].upper() + s['mouth'][1:]}" + ("" if s["mouth_sure"] == "photo" else " (guess)") + ".", "", f"Photos, {s['photos_inside']['value']} good ones:", ""] + list(pages(PAGES[s["name"]])) + [""]
    W = {b: [s["name"] for s in out if s["can_be_built"] == b] for b in ("well", "half", "not at all")}
    M += ["## Which can be built", ""] + [f"- **{b}** ({len(v)}): {', '.join(v) if v else 'none'}" for b, v in W.items()] + ["", "Well: the platform hall is clear and at most one small part has to be guessed. Half: at least one whole room has to be guessed. Both are about the looks only; how sure the passages are stands in the line under each name.", "", "| | station | photos | can be built | why there in the row | what the photos show, what is missing |", "|---|---|---|---|---|---|"]
    by = {s["name"]: s for s in out}
    M += [f"| {i+1} | {a} | {by[a]['photos_inside']['value']} | {by[a]['can_be_built']} | {w} | {by[a]['can_be_built_why']} |" for i, (a, w) in enumerate(ORDER)]
    assert sorted(a for a, _ in ORDER) == sorted(by), "ORDER"
    open(f"{HERE}/STATIONS.md", "w").write("\n".join(M) + "\n")
md()
AX = "lat/lon in degrees (WGS 84), metres for the rest. depth is under the street. x, y in ways_in: metres from the middle of the platform, x along 'turn', y to the left. turn: degrees clockwise from north."
dump("stations.json", {"about": "Every station of the Baku metro. Looks: STATIONS.md. " + AX, "sure": {"source": "stands in the source", "photo": "read from photos", "guess": "worked out or guessed, 'how' says how"}, "sources": SOURCES, "lines": [{k: l[k] for k in ("name", "colour", "from", "to")} for l in LINES]}, "stations", out)
dump("underpasses.json", {"about": "Ways under roads that lead to no metro, same net as ways_in. " + AX, "sources": {"osm": SOURCES["osm"], "guess": "worked out here, see how"}}, "underpasses", U)
print(len(out), "stations;", len(U), "underpasses,", sum(u["metres"] for u in U), "m;", collections.Counter(s["passage_from"] for s in out))
