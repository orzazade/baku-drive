//! Reads the map file. All positions come out in metres: x east, y north, from the middle of the box.
use crate::region::Region;
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::io::Read;

pub type P = [f64; 2];

/// Metres on a flat map. The middle never moves, or every photo reading would point to the wrong place: only the edges do.
pub struct Frame {
    pub lo: P,
    pub hi: P,
    kx: f64,
    ky: f64,
    /// Strips beside the box.
    pub more: Option<Region>,
}
/// The middle of the first map, 23 Dec 2026.
pub const MIDDLE: (f64, f64) = (40.37, 49.8425);
/// The first map. Houses the computer saw are numbered in the order they come, and the photo readings know them by that number.
pub const CORE: [f64; 4] = [40.355, 49.820, 40.385, 49.865];
impl Frame {
    pub fn new([s, w, n, e]: [f64; 4]) -> Self {
        let lat = MIDDLE.0.to_radians();
        // Metres per degree on the WGS84 ellipsoid.
        let ky = 111132.954 - 559.822 * (2.0 * lat).cos() + 1.175 * (4.0 * lat).cos();
        let kx = 111412.84 * lat.cos() - 93.5 * (3.0 * lat).cos();
        let mut f = Frame { lo: [0.0; 2], hi: [0.0; 2], kx, ky, more: None };
        (f.lo, f.hi) = (f.to_m(s, w), f.to_m(n, e));
        f
    }
    pub fn to_m(&self, lat: f64, lon: f64) -> P { [(lon - MIDDLE.1) * self.kx, (lat - MIDDLE.0) * self.ky] }
    pub fn to_deg(&self, p: P) -> (f64, f64) { (p[1] / self.ky + MIDDLE.0, p[0] / self.kx + MIDDLE.1) }
    pub fn holds(&self, p: P) -> bool { self.first(p) || self.more.as_ref().is_some_and(|r| r.strip(p)) }
    /// In the box itself.
    pub fn first(&self, p: P) -> bool { p[0] >= self.lo[0] && p[0] <= self.hi[0] && p[1] >= self.lo[1] && p[1] <= self.hi[1] }
}

#[derive(Default)]
pub struct Road {
    pub id: i64,
    pub nodes: Vec<i64>,
    pub kind: String,
    pub name: String,
    /// The name as it stands on the street sign, in Azerbaijani.
    pub sign: String,
    pub width: f64,
    pub lanes: u32,
    /// 1 = one way along the line, -1 = one way against it, 0 = both ways.
    pub dir: i32,
    /// Below 0: a tunnel, that many levels down. Above 0: a bridge.
    pub level: i32,
    /// Laid with stones, the map says.
    pub setts: bool,
    /// On or off a motorway: nobody walks beside it.
    pub ramp: bool,
}
pub struct Building {
    pub id: i64,
    pub outer: Vec<P>,
    pub holes: Vec<Vec<P>>,
    /// Metres above the ground. None when the map does not say.
    pub height: Option<f64>,
    /// Height seen from space: a hint, often 2 or 3 floors wrong.
    pub sat: Option<f64>,
    /// The map calls it a block of flats.
    pub flats: bool,
}
/// What planes use: `aeroway` in the map. An apron is a ring.
pub struct Air { pub kind: String, pub line: Vec<P>, pub width: Option<f64>, pub name: String }
/// A bridge for people. `steps`: the map's own stairs at its first and its last end, each from the bridge down.
pub struct Over { pub id: i64, pub line: Vec<P>, /// A path of a park or for bicycles, not a covered way.
    pub plain: bool, pub steps: [Vec<Vec<P>>; 2] }
#[derive(Default)]
pub struct Map {
    pub over: Vec<Over>,
    /// Bridges for people that bend, with the ways that go on at both ends: somewhere there they meet the ground.
    pub bent: Vec<(i64, Vec<P>)>,
    pub pos: HashMap<i64, P>,
    pub roads: Vec<Road>,
    pub buildings: Vec<Building>,
    pub coast: Vec<Vec<P>>,
    /// Open squares of asphalt, one with the streets beside them.
    pub asphalt: Vec<Vec<P>>,
    /// Paved squares whose stone has a colour of its own, 0 to 255, read from photos.
    pub tints: Vec<(Vec<P>, [f64; 3])>,
    /// Squares whose paving a photograph shows, and which it is.
    pub paved: Vec<(Vec<P>, usize)>,
    pub signals: Vec<P>,
    /// Barriers that lift, as the number of their point: they stand on a street.
    pub gates: Vec<i64>,
    pub bus_stops: Vec<P>,
    pub crossings: Vec<P>,
    pub trees: Vec<P>,
    /// Parks, gardens and lawns.
    pub greens: Vec<Vec<P>>,
    /// For each of `greens` that comes from the map, the share of 10 m squares with a tree.
    pub leafy: Vec<f64>,
    /// Orchards, which stand in rows, and the heath with a bush here and there.
    pub orchards: Vec<Vec<P>>,
    pub heath: Vec<Vec<P>>,
    /// Tracks of the railway on the ground.
    pub rails: Vec<Vec<P>>,
    /// Pools and canals.
    pub water: Vec<Vec<P>>,
    /// Ways for walkers, with their width, and the squares.
    pub paths: Vec<(Vec<P>, f64)>,
    /// Those of the paths that are stairs, under the open sky.
    pub stairs: Vec<Vec<P>>,
    pub squares: Vec<Vec<P>>,
    pub lamps: Vec<P>,
    /// Where a street leaves the map: its last node, and the way it goes on.
    pub cuts: Vec<(i64, P)>,
    /// Walls and fences that stand free: line and kind.
    /// The line, what it is, and its number in the map (0: from a things.json).
    pub walls: Vec<(Vec<P>, String, i64)>,
    pub air: Vec<Air>,
    /// Car parks beside the first box. In it they were never asked for.
    pub parks: Vec<Vec<P>>,
    /// Lawns of an airfield: no trees, no hedges.
    pub lawns: Vec<Vec<P>>,
}

pub const FLOOR: f64 = 3.2;

fn tag<'a>(e: &'a Value, k: &str) -> &'a str {
    e["tags"][k].as_str().unwrap_or("")
}
fn num(s: &str) -> Option<f64> {
    s.trim().trim_end_matches('m').trim().parse().ok().filter(|v: &f64| *v > 0.0 && *v < 400.0)
}
fn height(e: &Value) -> Option<f64> {
    num(tag(e, "height")).or_else(|| num(tag(e, "building:levels")).map(|l| l * FLOOR + 0.8))
}
fn is_solid(e: &Value) -> bool {
    !matches!(tag(e, "building"), "" | "no" | "roof" | "carport")
}

/// Street width from the lane count when the map has it, else a usual number of lanes for that kind of street.
fn shape(kind: &str, dir: i32, lanes: Option<u32>) -> (u32, f64) {
    let two = dir == 0;
    let base = kind.trim_end_matches("_link");
    let guess = match (base, kind.ends_with("_link")) {
        (_, true) => 1,
        ("motorway" | "trunk" | "primary", _) => if two { 4 } else { 3 },
        ("secondary", _) => if two { 4 } else { 2 },
        ("tertiary", _) => 2,
        _ => if two { 2 } else { 1 },
    };
    let n = lanes.filter(|l| (1..=10).contains(l)).unwrap_or(guess);
    let lane = match base {
        "motorway" | "trunk" | "primary" | "secondary" => 3.4,
        "service" => if n == 1 { 4.0 } else { 2.8 },
        _ => if n == 1 { 5.0 } else { 3.1 },
    };
    (n, n as f64 * lane + 0.6)
}

fn rings(ways: Vec<&Vec<i64>>) -> Vec<Vec<i64>> {
    let mut left: Vec<Vec<i64>> = ways.into_iter().cloned().collect();
    let mut out = vec![];
    while let Some(mut r) = left.pop() {
        while r.first() != r.last() {
            let end = *r.last().unwrap();
            let Some(i) = left.iter().position(|w| w.first() == Some(&end) || w.last() == Some(&end)) else { break };
            let mut w = left.swap_remove(i);
            if w[0] != end {
                w.reverse();
            }
            r.extend(&w[1..]);
        }
        if r.len() > 3 && r.first() == r.last() {
            out.push(r);
        }
    }
    out
}

/// The middle of its corners.
pub fn middle(ring: &[P]) -> P {
    let n = ring.len().max(1) as f64;
    [ring.iter().map(|p| p[0]).sum::<f64>() / n, ring.iter().map(|p| p[1]).sum::<f64>() / n]
}

pub fn inside(p: P, ring: &[P]) -> bool {
    let mut hit = false;
    let mut j = ring.len() - 1;
    for i in 0..ring.len() {
        let (a, b) = (ring[i], ring[j]);
        if (a[1] > p[1]) != (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] {
            hit = !hit;
        }
        j = i;
    }
    hit
}
pub fn area(r: &[P]) -> f64 {
    (0..r.len()).map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); a[0] * b[1] - b[0] * a[1] }).sum::<f64>() / 2.0
}

/// The pieces of a line that lie on the map. What lies in the first box is cut out as if there were nothing beside it, so a wider map changes no street there;
/// what goes on beyond it is a piece of its own that begins at the last point of the old one.
fn pieces<'a>(ns: &'a [i64], first: &dyn Fn(i64) -> bool, near: &dyn Fn(i64) -> bool) -> Vec<&'a [i64]> {
    let mut all: Vec<&[i64]> = ns.split(|n| !first(*n)).filter(|p| p.len() > 1).collect();
    let mut from = 0;
    for i in 1..=ns.len() {
        if i < ns.len() && near(ns[i - 1]) && near(ns[i]) && !(first(ns[i - 1]) && first(ns[i])) { continue }
        if i - from > 1 { all.push(&ns[from..i]) }
        // The last point in the box is the first one of what goes on.
        from = i;
    }
    all
}

/// `paths`: the first download, then what came later and was not in it. `gone`: ways whose place a model takes, whole or north and east of a spot.
pub fn read(paths: &[&str], f: &Frame, gone: &[crate::floors::Gone]) -> Map {
    let docs: Vec<Value> = paths.iter().map(|path| {
        let mut text = String::new();
        flate2::read::GzDecoder::new(std::fs::File::open(path).expect("open map file")).read_to_string(&mut text).expect("unpack map file");
        serde_json::from_str(&text).expect("read map file")
    }).collect();
    // The file lists some things twice, the second time with no tags. The copy with tags has to win.
    let (mut nodes, mut ways) = (HashMap::<i64, &Value>::new(), HashMap::<i64, &Value>::new());
    let mut rels = vec![];
    for e in docs.iter().flat_map(|d| d["elements"].as_array().expect("elements")) {
        let id = e["id"].as_i64().unwrap();
        let into = match e["type"].as_str() {
            Some("node") => &mut nodes,
            Some("way") => &mut ways,
            _ => { rels.push(e); continue }
        };
        if e["tags"].is_object() || !into.contains_key(&id) {
            into.insert(id, e);
        }
    }
    let pos: HashMap<i64, P> = nodes.iter().map(|(i, n)| (*i, f.to_m(n["lat"].as_f64().unwrap(), n["lon"].as_f64().unwrap()))).collect();
    for (id, north) in gone { if north.is_none() { ways.remove(id); } }
    let stays = |way: &i64, n: &i64| gone.iter().all(|(id, north)| id != way || north.is_none_or(|[lat, lon]| nodes[n]["lat"].as_f64().unwrap() < lat || nodes[n]["lon"].as_f64().unwrap() < lon));
    let way_nodes: HashMap<i64, Vec<i64>> = ways.iter()
        .map(|(i, w)| (*i, w["nodes"].as_array().unwrap().iter().filter_map(|n| n.as_i64()).filter(|n| pos.contains_key(n) && stays(i, n)).collect())).collect();
    let near = |p: &P| f.holds(*p);
    let cut = |ns: &Vec<i64>| -> Vec<Vec<i64>> { pieces(ns, &|n| f.first(pos[&n]), &|n| f.holds(pos[&n])).into_iter().map(|p| p.to_vec()).collect() };
    let ring = |ns: &Vec<i64>| -> Vec<P> { ns[..ns.len() - 1].iter().map(|n| pos[n]).collect() };

    let mut ids: Vec<i64> = ways.keys().copied().collect();
    ids.sort();
    // Bridges for people that go straight, and the stairs that begin at their ends.
    let (mut over, mut bent) = (vec![], vec![]);
    for id in &ids {
        let (w, ns) = (ways[id], &way_nodes[id]);
        if !matches!(tag(w, "highway"), "footway" | "path" | "pedestrian" | "cycleway") || matches!(tag(w, "bridge"), "" | "no") || ns.len() < 2 || !ns.iter().all(|n| near(&pos[n])) { continue }
        let line: Vec<P> = ns.iter().map(|n| pos[n]).collect();
        let long = crate::dist(line[0], line[line.len() - 1]);
        if line.iter().any(|p| crate::to_wall(*p, line[0], line[line.len() - 1]) > 0.05 * long) {
            // On past each end, as long as one way for people begins or ends there and no other.
            let mut whole = ns.clone();
            for _ in 0..2 {
                whole.reverse();
                let mut have = 0.0;
                while have < 90.0 {
                    let end = whole[whole.len() - 1];
                    let on: Vec<&i64> = ids.iter().filter(|i| *i != id && matches!(tag(ways[i], "highway"), "footway" | "path" | "pedestrian" | "cycleway") && { let l = &way_nodes[i]; l.len() > 1 && (l[0] == end) != (l[l.len() - 1] == end) }).collect();
                    let [one] = on[..] else { break };
                    let mut l = way_nodes[one].clone();
                    if l[0] != end { l.reverse() }
                    if l[1..].iter().any(|n| whole.contains(n) || !near(&pos[n])) { break }
                    have += l.windows(2).map(|s| crate::dist(pos[&s[0]], pos[&s[1]])).sum::<f64>();
                    whole.extend(&l[1..]);
                }
            }
            bent.push((*id, whole.iter().map(|n| pos[n]).collect()));
            continue
        }
        if !(12.0..150.0).contains(&long) { continue }
        let steps = [ns[0], ns[ns.len() - 1]].map(|end| ids.iter().filter(|i| tag(ways[i], "highway") == "steps" && way_nodes[i].len() > 1).filter_map(|i| {
            let mut l = way_nodes[i].clone();
            if l[l.len() - 1] == end { l.reverse() }
            (l[0] == end).then(|| l.iter().map(|n| pos[n]).collect::<Vec<P>>())
        }).collect());
        over.push(Over { id: *id, line, plain: tag(w, "highway") != "footway", steps });
    }
    let mut m = Map { over, bent, pos: HashMap::new(), roads: vec![], buildings: vec![], coast: vec![], asphalt: vec![], tints: vec![], paved: vec![], signals: vec![], gates: vec![], bus_stops: vec![], crossings: vec![], trees: vec![], greens: vec![], leafy: vec![], orchards: vec![], heath: vec![], rails: vec![], water: vec![], paths: vec![], stairs: vec![], squares: vec![], lamps: vec![], cuts: vec![], walls: vec![], air: vec![], parks: vec![], lawns: vec![] };
    let beside = |ns: &Vec<i64>| ns.iter().any(|n| near(&pos[n])) && !ns.iter().any(|n| f.first(pos[n]));
    let airfields: Vec<Vec<P>> = ids.iter().filter(|i| tag(ways[i], "aeroway") == "aerodrome" && way_nodes[i].len() > 3 && beside(&way_nodes[i])).map(|i| ring(&way_nodes[i])).collect();
    // Where planes roll: 90 m around it nobody planted anything.
    let rolls: Vec<P> = ids.iter().filter(|i| matches!(tag(ways[i], "aeroway"), "runway" | "taxiway" | "taxilane" | "apron") && beside(&way_nodes[i]))
        .flat_map(|i| way_nodes[i].windows(2).flat_map(|s| { let (a, b) = (pos[&s[0]], pos[&s[1]]); let n = (crate::dist(a, b) / 40.0).ceil().max(1.0); (0..n as usize).map(move |k| crate::mix(a, b, k as f64 / n)) }).collect::<Vec<_>>()).collect();
    let mut done = HashSet::new();
    for r in &rels {
        if !is_solid(r) || tag(r, "type") != "multipolygon" { continue }
        let part = |role: &str| -> Vec<Vec<P>> {
            let ws = r["members"].as_array().unwrap().iter().filter(|m| m["role"] == role && m["type"] == "way")
                .filter_map(|m| way_nodes.get(&m["ref"].as_i64()?)).collect();
            rings(ws).iter().map(ring).collect()
        };
        let holes = part("inner");
        for o in part("outer") {
            if !near(&o[0]) { continue }
            let mine = holes.iter().filter(|x| inside(x[0], &o)).cloned().collect();
            m.buildings.push(Building { id: r["id"].as_i64().unwrap(), outer: o, holes: mine, height: height(r), sat: None, flats: tag(r, "building") == "apartments" });
        }
        for x in r["members"].as_array().unwrap() {
            if x["role"] == "outer" { done.insert(x["ref"].as_i64().unwrap()); }
        }
    }
    for id in ids {
        let (w, ns) = (ways[&id], &way_nodes[&id]);
        if ns.len() < 2 { continue }
        let kind = tag(w, "highway");
        if is_solid(w) && !done.contains(&id) && ns.len() > 3 && ns.first() == ns.last() && near(&pos[&ns[0]]) {
            m.buildings.push(Building { id, outer: ring(ns), holes: vec![], height: height(w), sat: None, flats: tag(w, "building") == "apartments" });
        }
        if ns.len() > 3 && ns.first() == ns.last() && ns.iter().any(|n| near(&pos[n])) && (matches!(tag(w, "leisure"), "park" | "garden") || matches!(tag(w, "landuse"), "grass" | "forest" | "flowerbed" | "village_green") || matches!(tag(w, "natural"), "wood" | "scrub" | "grassland")) {
            // How much of it trees cover: the map says where a wood is. A park has some, and what it calls grass is grass.
            let r = ring(ns);
            if airfields.iter().any(|a| inside(r[0], a)) && rolls.iter().any(|q| crate::dist(*q, r[0]) < 90.0) { m.lawns.push(r); continue }
            m.leafy.push(if tag(w, "landuse") == "forest" || tag(w, "natural") == "wood" { 0.4 } else if matches!(tag(w, "leisure"), "park" | "garden") { 0.3 } else { 0.05 });
            m.greens.push(r);
        }
        let ring_here = ns.len() > 3 && ns.first() == ns.last() && ns.iter().any(|n| near(&pos[n]));
        if matches!(tag(w, "barrier"), "city_wall" | "wall" | "retaining_wall" | "fence") {
            for piece in cut(ns) { m.walls.push((piece.iter().map(|n| pos[n]).collect(), tag(w, "barrier").to_string(), id)) }
        }
        if tag(w, "aeroway") != "" && tag(w, "building") == "" && beside(ns) {
            m.air.push(Air { kind: tag(w, "aeroway").to_string(), line: if tag(w, "aeroway") == "apron" && ring_here { ring(ns) } else { ns.iter().map(|n| pos[n]).collect() }, width: num(tag(w, "width")), name: tag(w, "ref").to_string() });
        }
        if ring_here && tag(w, "landuse") == "orchard" { m.orchards.push(ring(ns)) }
        if ring_here && tag(w, "natural") == "heath" { m.heath.push(ring(ns)) }
        if tag(w, "railway") == "rail" && tag(w, "tunnel") == "" && tag(w, "bridge") == "" { for piece in cut(ns) { m.rails.push(piece.iter().map(|n| pos[n]).collect()) } }
        if ring_here && tag(w, "amenity") == "parking" && tag(w, "building") == "" && beside(ns) { m.parks.push(ring(ns)) }
        // A basin of more than 27 m has the water of the map with the jets in its middle, a smaller fountain brings its own.
        if ring_here && (tag(w, "natural") == "water" || tag(w, "amenity") == "fountain" && area(&ring(ns)).abs() > 570.0) { m.water.push(ring(ns)) }
        if tag(w, "natural") == "tree_row" {
            // One tree every 6 m.
            for s in ns.windows(2) {
                let (a, b) = (pos[&s[0]], pos[&s[1]]);
                let n = ((b[0] - a[0]).hypot(b[1] - a[1]) / 6.0).ceil();
                m.trees.extend((0..n as usize).map(|i| { let t = i as f64 / n; [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] }).filter(near));
            }
        }
        let walk = match kind { "pedestrian" => 6.0, "footway" | "steps" => 2.4, "path" => 1.6, "cycleway" => 2.0, "track" => 3.0, _ => 0.0 };
        // Under the ground and in the air there is nothing to pave.
        if walk > 0.0 && !matches!(tag(w, "tunnel"), "yes" | "building_passage") && tag(w, "bridge") != "yes" && !tag(w, "layer").starts_with('-') {
            if tag(w, "area") == "yes" { if ring_here { m.squares.push(ring(ns)) } }
            else { for piece in cut(ns) {
                let l: Vec<P> = piece.iter().map(|n| pos[n]).collect();
                if kind == "steps" && tag(w, "indoor") != "yes" && tag(w, "conveying") == "" { m.stairs.push(l.clone()) }
                m.paths.push((l, walk))
            } }
        }
        if tag(w, "natural") == "coastline" {
            m.coast.push(ns.iter().map(|n| pos[n]).collect());
        }
        let base = kind.trim_end_matches("_link");
        if matches!(base, "motorway" | "trunk" | "primary" | "secondary" | "tertiary" | "residential" | "unclassified" | "living_street" | "service") && tag(w, "area") != "yes" {
            let dir = match tag(w, "oneway") { "yes" | "1" | "true" => 1, "-1" => -1, _ if tag(w, "junction") == "roundabout" => 1, _ => 0 };
            let (lanes, width) = shape(kind, dir, tag(w, "lanes").parse().ok());
            let layer: i32 = tag(w, "layer").parse().unwrap_or(0);
            // A tunnel with no layer is a passage through a house, on the ground.
            let level = if tag(w, "tunnel") == "yes" { layer.min(0) } else if tag(w, "bridge") == "yes" { layer.max(1) } else { 0 };
            let name = [tag(w, "name:en"), tag(w, "name")].into_iter().find(|s| !s.is_empty()).unwrap_or("").to_string();
            let sign = [tag(w, "name:az"), tag(w, "name")].into_iter().find(|s| !s.is_empty()).unwrap_or("").to_string();
            for s in ns.windows(2) { for (a, b) in [(s[0], s[1]), (s[1], s[0])] { if near(&pos[&a]) && !near(&pos[&b]) {
                let (p, q) = (pos[&a], pos[&b]);
                let d = (q[0] - p[0]).hypot(q[1] - p[1]).max(1e-6);
                m.cuts.push((a, [(q[0] - p[0]) / d, (q[1] - p[1]) / d]));
            } } }
            // A street that leaves the box is cut where it leaves.
            for piece in cut(ns) {
                m.roads.push(Road { id, nodes: piece.clone(), kind: base.to_string(), name: name.clone(), sign: sign.clone(), width, lanes, dir, level, ramp: matches!(kind, "motorway_link" | "trunk_link"), setts: matches!(tag(w, "surface"), "sett" | "cobblestone" | "unhewn_cobblestone") });
                m.pos.extend(piece.iter().map(|n| (*n, pos[n])));
            }
        }
    }
    let mut points: Vec<_> = nodes.iter().filter(|(i, _)| near(&pos[i])).collect();
    points.sort_by_key(|(i, _)| **i);
    for (i, n) in points {
        if tag(n, "barrier") == "lift_gate" { m.gates.push(*i) }
        match tag(n, "highway") {
            "traffic_signals" => m.signals.push(pos[i]),
            "bus_stop" => m.bus_stops.push(pos[i]),
            "crossing" => m.crossings.push(pos[i]),
            "street_lamp" => m.lamps.push(pos[i]),
            _ => {}
        }
        if tag(n, "natural") == "tree" { m.trees.push(pos[i]) }
    }
    m
}

/// Adds the houses OpenStreetMap doesn't have, and the heights seen from space. Gives how many houses were new.
/// `first`: the number before the first house, `f`: where they may stand, `not`: where they may not.
pub fn add_houses(path: &str, f: &Frame, not: Option<&Frame>, first: i64, m: &mut Map) -> usize {
    let doc: Value = serde_json::from_reader(flate2::read::GzDecoder::new(std::fs::File::open(path).expect("open extra houses"))).expect("read extra houses");
    // No block of flats is lower than two floors: seen from space it was the hut before it, or a mistake.
    for b in &mut m.buildings { if let Some(s) = doc["sat"][b.id.to_string()].as_f64() { b.sat = (!b.flats || s > 7.5).then_some(s) } }
    let known: Vec<(P, P, usize)> = m.buildings.iter().enumerate().map(|(i, b)| { let e = ends(&b.outer); (e.0, e.1, i) }).collect();
    let mut new = vec![];
    // Readings of photos hold on to these numbers. A house has the number of its place in the file, so a bigger map changes nothing.
    // The first list once counted only the houses in use: those numbers are written down beside it, line 1 is the place of house -1.
    let old: HashMap<usize, i64> = if not.is_some() { HashMap::new() } else {
        let list = std::path::Path::new(path).with_file_name("houses-extra-numbers.txt");
        std::fs::read_to_string(&list).expect("read houses-extra-numbers.txt").lines().map(|l| l.parse().expect("a place in the file")).zip(1..).map(|(row, n)| (row, -n)).collect()
    };
    let number = |row: usize| old.get(&row).copied().unwrap_or(first - 1 - row as i64);
    for (row, x) in doc["more"].as_array().expect("more").iter().enumerate() {
        let ring: Vec<P> = x["ring"].as_array().unwrap().iter().map(|p| f.to_m(p[1].as_f64().unwrap(), p[0].as_f64().unwrap())).collect();
        let c = [0, 1].map(|k| ring.iter().map(|p| p[k]).sum::<f64>() / ring.len() as f64);
        // Tiny shapes are sheds, cars and mistakes of the computer that drew them.
        if ring.len() < 3 || !f.holds(c) || not.is_some_and(|n| n.holds(c)) || area(&ring).abs() < 20.0 { continue }
        let (lo, hi) = ends(&ring);
        let clash = known.iter().filter(|(a, b, _)| a[0] < hi[0] && b[0] > lo[0] && a[1] < hi[1] && b[1] > lo[1])
            .any(|(_, _, i)| { let o = &m.buildings[*i].outer; inside(c, o) || ring.iter().any(|p| inside(*p, o)) || o.iter().any(|p| inside(*p, &ring)) });
        if !clash { new.push(Building { id: number(row), outer: ring, holes: vec![], height: None, sat: x["sat"].as_f64(), flats: false }) }
    }
    let n = new.len();
    m.buildings.extend(new);
    n
}
/// The map calls a short way through a house a tunnel one level down. With both ends on ways at the height of the street, and with no way over it, it has nothing to
/// dive for: it dived all the same, and one of them became too steep to drive. Such ways stay on the ground. Gives how many there were.
pub fn passages(m: &mut Map) -> usize {
    let line = |r: &Road| r.nodes.iter().filter_map(|n| m.pos.get(n).copied()).collect::<Vec<P>>();
    let side = |a: P, b: P, c: P| (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    let cross = |a: P, b: P, c: P, d: P| side(a, b, c) * side(a, b, d) < 0.0 && side(c, d, a) * side(c, d, b) < 0.0;
    let flat: Vec<usize> = (0..m.roads.len()).filter(|&i| {
        let r = &m.roads[i];
        if r.level >= 0 || r.kind != "service" || r.nodes.len() < 2 { return false }
        let l = line(r);
        if l.windows(2).map(|s| (s[0][0] - s[1][0]).hypot(s[0][1] - s[1][1])).sum::<f64>() > 45.0 { return false }
        [r.nodes[0], r.nodes[r.nodes.len() - 1]].iter().all(|n| m.roads.iter().any(|q| q.level >= 0 && q.nodes.contains(n)))
            && !m.roads.iter().any(|q| q.level > r.level && line(q).windows(2).any(|t| l.windows(2).any(|s| cross(s[0], s[1], t[0], t[1]))))
    }).collect();
    for i in &flat { m.roads[*i].level = 0 }
    flat.len()
}
pub fn ends(r: &[P]) -> (P, P) {
    r.iter().fold(([f64::MAX; 2], [f64::MIN; 2]), |e, p| ([e.0[0].min(p[0]), e.0[1].min(p[1])], [e.1[0].max(p[0]), e.1[1].max(p[1])]))
}

#[cfg(test)]
mod tests {
    use super::{passages, pieces, Map, Road};

    /// Seven of them in Baku, one 21 % steep beside Məhəmməd Hadi Street.
    #[test]
    fn a_short_way_through_a_house_stays_on_the_ground_and_an_underpass_does_not() {
        let road = |id, nodes: &[i64], kind: &str, level| Road { id, nodes: nodes.to_vec(), kind: kind.into(), name: String::new(), sign: String::new(), width: 3.0, lanes: 1, dir: 0, level, setts: false, ramp: false };
        let mut m = Map::default();
        for (n, p) in [(1, [0.0, 0.0]), (2, [26.0, 2.0]), (3, [-40.0, 0.0]), (4, [55.0, 5.0]), (5, [0.0, 100.0]), (6, [26.0, 100.0]), (7, [-40.0, 100.0]), (8, [60.0, 100.0]), (9, [13.0, 60.0]), (10, [13.0, 140.0]), (11, [80.0, 5.0])] { m.pos.insert(n, p); }
        m.roads = vec![road(1, &[1, 2], "service", -1), road(2, &[3, 1], "service", 0), road(3, &[2, 4], "service", 0),
            // The same under a street; and one that ends below, in a car park.
            road(4, &[5, 6], "service", -1), road(5, &[7, 5], "service", 0), road(6, &[6, 8], "service", 0), road(7, &[9, 10], "primary", 0), road(8, &[4, 11], "service", -1)];
        assert_eq!(passages(&mut m), 1);
        assert_eq!(m.roads.iter().map(|r| r.level).collect::<Vec<_>>(), [0, 0, 0, -1, 0, 0, 0, -1]);
    }

    #[test]
    fn a_street_over_the_seam_keeps_its_old_piece_and_goes_on_from_its_last_point() {
        // 1 to 9 lie in the first box, 10 to 19 on the strip, 20 and more nowhere.
        let cut = |l: &[i64]| pieces(l, &|n| n < 10, &|n| n < 20).into_iter().map(|p| p.to_vec()).collect::<Vec<_>>();
        assert_eq!(cut(&[1, 2, 3, 10, 11]), [vec![1, 2, 3], vec![3, 10, 11]]);
        assert_eq!(cut(&[10, 11, 1, 2, 12]), [vec![1, 2], vec![10, 11, 1], vec![2, 12]]);
        assert_eq!(cut(&[1, 2, 20, 3, 4]), [vec![1, 2], vec![3, 4]]);
        assert_eq!(cut(&[10, 1, 11, 20, 12, 13]), [vec![10, 1, 11], vec![12, 13]]);
        assert_eq!(cut(&[1, 20, 10]), Vec::<Vec<i64>>::new());
    }
}
