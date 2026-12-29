#!/usr/bin/env python3
"""python3 check.py [folder]   ends with 0 when the lists hold together. Only the standard library."""
import json, math, sys, os, collections, subprocess, tempfile
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
bad = []
def no(*a): bad.append(" ".join(map(str, a)))
dist = lambda a, b: math.hypot((a["lon"]-b["lon"])*111320*math.cos(math.radians(40.4)), (a["lat"]-b["lat"])*111050)
S = json.load(open(f"{D}/stations.json")); U = json.load(open(f"{D}/underpasses.json")); T = S["stations"]
LINE = {"red": "İçərişəhər|Sahil|28 May|Gənclik|Nəriman Nərimanov|Bakmil|Ulduz|Koroğlu|Qara Qarayev|Neftçilər|Xalqlar Dostluğu|Əhmədli|Həzi Aslanov".split("|"),
        "green": "Şah İsmayıl Xətai|Cəfər Cabbarlı|Nizami|Elmlər Akademiyası|İnşaatçılar|20 Yanvar|Memar Əcəmi|Nəsimi|Azadlıq prospekti|Dərnəgül".split("|"),
        "purple": "Xocəsən|Avtovağzal|Memar Əcəmi-2|8 Noyabr".split("|")}
SURE = {"source", "photo", "guess"}; KNOWN = set(S["sources"]) | set(U["sources"])
WHAT = {"street", "turn", "crossing", "hall", "escalator top", "escalator foot", "platform"}; KIND = {"stairs", "passage", "escalator", "ramp", "lift"}
HALL = {"pylons", "columns", "one vault", "shallow", "open air"}
# 1. every station in its line, in order, with its neighbours
for l, names in LINE.items():
    got = [s["name"] for s in T if s["line"] == l]
    if got != names: no("line", l, "is not", names, "but", got)
by = {s["name"]: s for s in T}
for s in T:
    for a, b in (("before", "after"), ("after", "before")):
        if s[a] and s[a] not in by: no(s["name"], a, s[a], "is no station")
    if not s["before"] and not s["after"]: no(s["name"], "has no neighbour")
# 2. in Baku   3. a number has a source
def inside(o, who):
    if "lat" in o and not (40.25 <= o["lat"] <= 40.55 and 49.65 <= o["lon"] <= 50.15): no(who, "lies outside Baku:", o["lat"], o["lon"])
def walk(o, who, ok=False):
    if isinstance(o, dict):
        if "source" in o:
            if o["source"] not in KNOWN: no(who, "unknown source", o["source"])
            if o.get("sure") not in SURE: no(who, "sure is", o.get("sure"))
            if "guess" in (o.get("sure"), o["source"]) and not o.get("how"): no(who, "a guess that does not say how:", json.dumps(o, ensure_ascii=False)[:90])
            ok = True
        inside(o, who)
        for k, v in o.items(): walk(v, f"{who}.{k}", ok)
    elif isinstance(o, list):
        for v in o: walk(v, who, ok)
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and not ok: no(who, "number without a source:", o)
for s in T: walk(s, s["name"])
for u in U["underpasses"]: walk(u, u["id"])
# 4. nets
def reach(P, L, start):
    g = collections.defaultdict(set); [(g[l["from"]].add(l["to"]), g[l["to"]].add(l["from"])) for l in L]
    seen = {start}; todo = [start]
    while todo:
        for n in g[todo.pop()] - seen: seen.add(n); todo.append(n)
    return seen
def net(P, L, who):
    ids = [p["id"] for p in P]; I = {p["id"]: p for p in P}
    if len(ids) != len(I): no(who, "point named twice")
    for p in P:
        if p["what"] not in WHAT: no(who, p["id"], "what is", p["what"])
    for l in L:
        if l["from"] not in I or l["to"] not in I: no(who, "link to nowhere", l["from"], l["to"]); continue
        if l["kind"] not in KIND: no(who, "kind", l["kind"])
        if not 0.8 <= l["width"] <= 25: no(who, "width", l["width"])
        a, b = I[l["from"]], I[l["to"]]; up = abs(a["depth"] - b["depth"]); run = dist(a, b)
        if l["kind"] == "passage" and up > 0.6: no(who, "level passage climbs", round(up, 1), "m:", a["id"], b["id"])
        if l["kind"] == "escalator" and run and not 20 <= math.degrees(math.atan2(up, run)) <= 40 and l["source"] != "osm": no(who, "escalator is", round(math.degrees(math.atan2(up, run))), "degrees steep")
        if l["kind"] == "stairs" and up and math.degrees(math.atan2(up, max(run, .1))) > 60 and l["source"] != "osm": no(who, "stairs too steep", a["id"], b["id"])
    return I
ways = 0
for s in T:
    n = s["name"]; m = s["platform_middle"]; I = net(s["ways_in"]["points"], s["ways_in"]["links"], n)
    if s["hall"] not in HALL: no(n, "hall is", s["hall"])
    if not 0 <= m["turn"] <= 180: no(n, "turn", m["turn"])
    if not s["entrances"]: no(n, "has no entrance")
    if "platform" not in I: no(n, "no point platform"); continue
    if dist(I["platform"], m) > 1: no(n, "platform in the net is not the middle")
    if abs(I["platform"]["depth"] - s["depth"]["value"]) > .1: no(n, "depth in the net is not the depth of the station")
    can = reach(I, s["ways_in"]["links"], "platform")
    for i in set(I) - can: no(n, "point", i, "hangs on nothing")
    for e in s["entrances"]:
        if dist(e, m) > 600: no(n, "entrance", e["number"], "is", round(dist(e, m)), "m from the platform")
        if e.get("point") not in I or e["point"] not in can: no(n, "entrance", e["number"], "has no way to the platform"); continue
        ways += 1
        if I[e["point"]]["what"] != "street" and "note" not in e: no(n, "entrance", e["number"], "does not begin on the street")
        if dist(e, I[e["point"]]) > 30: no(n, "entrance", e["number"], "begins", round(dist(e, I[e["point"]])), "m away")
for u in U["underpasses"]:
    I = net(u["points"], u["links"], u["id"]); a = u["points"][0]["id"]
    if len(reach(I, u["links"], a)) != len(I): no(u["id"], "falls into pieces")
    if u["mouths"] < 1: no(u["id"], "has no way up")
seen = [e["osm_node"] for s in T for e in s["entrances"]]
for i, c in collections.Counter(seen).items():
    if c > 1: no("entrance", i, "belongs to", c, "stations")
g = collections.Counter(s["passage_from"] for s in T)
# underpass/places.json is laid on these numbers: it must be what places.py gives now (about 40 s)
UP = os.path.join(D, "..", "underpass")
if os.path.exists(f"{UP}/places.py"):
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, f"{UP}/places.py", f"out={t}/places.json"], capture_output=True, text=True)
        if r.returncode or not os.path.exists(f"{t}/places.json"): no("underpass/places.py", "stops:", (r.stderr.strip().splitlines() or ["no file"])[-1])
        elif json.load(open(f"{t}/places.json")) != json.load(open(f"{UP}/places.json")): no("underpass/places.json", "is older than the list: python3 underpass/places.py, then check.py of underpass, and commit both")
else: print("no underpass/ beside this folder: whether its places fit was not looked at")
print(f"{len(T)} stations, {len(seen)} entrances, {ways} with a way to the platform; passages: " + ", ".join(f"{v} {k}" for k, v in sorted(g.items())))
print(f"{len(U['underpasses'])} underpasses, {sum(u['metres'] for u in U['underpasses'])} m, {sum(u['mouths'] for u in U['underpasses'])} mouths")
for b in bad[:60]: print("WRONG", b)
print(f"{len(bad)} mistakes" if bad else "all good"); sys.exit(bool(bad))
