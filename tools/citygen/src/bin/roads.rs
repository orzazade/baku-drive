//! `roads <city folder> <art folder> [limits.json]`: drives every lane of every street of the finished city and says what is in the way, where the road breaks, where it is too narrow,
//! and which barriers and lines are wrong. It asks the finished tiles and copies, not the way they were made. `limits.json`: how many places of each fault may be left, else it fails.
//! ROADS_AT="x y metres": all faults round one place. ROADS_ALL=<file>: every fault, a line each.
#[path = "../near.rs"]
mod near;
use near::{boxes, passes, Mask, Tri, COBBLES, GRASS, GROUND, HOUSE, KERB, LINES, PAVE, ROAD, UNSEEN};
use serde_json::Value;
use std::collections::{BTreeMap, HashMap};
use std::path::Path;

type P = [f64; 2];
/// The car: half its width and its height, metres. What lies lower than `LOW` it rolls over.
const HALF: f64 = 1.05;
const TALL: f64 = 1.6;
const LOW: f64 = 0.25;
/// Between two places along a lane.
const EVERY: f64 = 0.5;
const STEP: f64 = 0.10;
const KINK: f64 = 6.0;
const LEAN: f64 = 0.08;
/// Motorways, trunk roads and primary ones are driven at 120 km/h. There a step counts from 5 cm; the road leans at most 6 %, into a bend 10 %; and its climb changes
/// at most by 3 % from the 10 m before a spot to the 10 m after it (a third of the car's weight at that speed), and by 3.5 % within a car's length.
const FAST_STEP: f64 = 0.05;
const FAST_LEAN: [f64; 2] = [0.06, 0.10];
const FAST_BEND: [f64; 2] = [0.03, 0.035];
fn fast(kind: &str) -> bool { matches!(kind.trim_end_matches("_link"), "motorway" | "trunk" | "primary") }
const ROOM: f64 = 4.4;

fn dist(a: P, b: P) -> f64 { (a[0] - b[0]).hypot(a[1] - b[1]) }
fn mix(a: P, b: P, t: f64) -> P { [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] }
fn way(a: P, b: P) -> P { let d = dist(a, b).max(1e-9); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] }

struct Street { name: String, kind: String, lanes: usize, one_way: i64, line: Vec<[f64; 3]>, half: Vec<f64> }
impl Street {
    fn p(&self, i: usize) -> P { [self.line[i][0], self.line[i][1]] }
    fn class(&self) -> usize { match self.kind.as_str() { "motorway" | "trunk" | "primary" | "secondary" | "tertiary" => 0, "service" => 2, _ => 1 } }
    /// The middle of each lane a driver may use in one direction (`along`: as the line runs), as a share of half the width, right of the middle line for the driver.
    fn lanes_of(&self, along: bool, half: f64) -> Vec<f64> {
        if self.one_way > 0 && !along || self.one_way < 0 && along { return vec![] }
        let n = if self.one_way != 0 { self.lanes.max(1) } else { (self.lanes / 2).max(1) };
        if self.one_way != 0 { return (0..n).map(|k| -1.0 + (2 * k + 1) as f64 / n as f64).collect() }
        // Too narrow for two: everybody drives in the middle.
        if half < 2.4 { return vec![0.0] }
        (0..n).map(|k| (2 * k + 1) as f64 / (2 * n) as f64).collect()
    }
    /// Left hand side at a point of the line, longer in a bend.
    fn side(&self, i: usize) -> P {
        let n = self.line.len();
        let a = if i > 0 { way(self.p(i - 1), self.p(i)) } else { way(self.p(0), self.p(1)) };
        let b = if i + 1 < n { way(self.p(i), self.p(i + 1)) } else { a };
        let (x, y) = (-(a[1] + b[1]), a[0] + b[0]);
        let l = x.hypot(y);
        if l < 0.5 { return [-b[1], b[0]] }
        let k = (2.0 / l).min(1.5) / l;
        [x * k, y * k]
    }
    /// A lane as a line with the height the street has there, in the way one drives.
    fn lane(&self, along: bool, share: f64) -> Vec<[f64; 3]> {
        let mut l: Vec<[f64; 3]> = (0..self.line.len()).map(|i| {
            let (s, h) = (self.side(i), self.half[i]);
            // A car keeps 1.25 m from the kerb.
            let off = share.abs().min(((h - 1.25) / h).max(0.0)) * share.signum() * h * if along { -1.0 } else { 1.0 };
            [self.line[i][0] + s[0] * off, self.line[i][1] + s[1] * off, self.line[i][2]]
        }).collect();
        if !along { l.reverse() }
        l
    }
}

/// Things that were put down: a box on the ground, turned.
struct Copy { part: u16, at: P, u: P, x: [f64; 2], y: [f64; 2], z: [f64; 2] }

struct City { rails: Vec<Rail>, streets: Vec<Street>, tris: Vec<Tri>, at: HashMap<(i32, i32), (u32, u32)>, ids: Vec<u32>, copies: Vec<Copy>, near: HashMap<(i32, i32), Vec<u32>>, names: Vec<String> }
const SQUARE: f64 = 2.0;
fn sq(v: f64) -> i32 { (v / SQUARE).floor() as i32 }

/// The check cannot say anything about this city.
fn stop(why: &str) -> ! { println!("FAIL roads: {why}\nROADS BAD"); std::process::exit(1) }

/// Does `work` for every number below `n` on all cores. What comes out lies in the order of the numbers, whichever core was the first.
fn all_cores<T: Send>(n: usize, work: impl Fn(usize, &mut Vec<T>) + Sync) -> Vec<T> {
    let next = std::sync::atomic::AtomicUsize::new(0);
    std::thread::scope(|on| {
        let t: Vec<_> = (0..std::thread::available_parallelism().map_or(4, |n| n.get())).map(|_| on.spawn(|| { let mut out = vec![]; loop { let i = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed); if i >= n { break } let mut one = vec![]; work(i, &mut one); if !one.is_empty() { out.push((i, one)) } } out })).collect();
        let mut all: Vec<(usize, Vec<T>)> = t.into_iter().flat_map(|t| t.join().expect("a thread")).collect();
        all.sort_unstable_by_key(|x| x.0);
        all.into_iter().flat_map(|x| x.1).collect()
    })
}

/// The triangles the map maker kept, `roadside.bin`. The tiles say nothing in its place: in a load those that lie in the game already have no shapes.
fn kept(folder: &Path) -> Result<Vec<Tri>, String> {
    let path = folder.join("roadside.bin");
    let tris = near::unpack(&std::fs::read(&path).map_err(|e| format!("{} cannot be read: {e}", path.display()))?);
    if tris.len() < 1000 { return Err(format!("{} holds only {} triangles", path.display(), tris.len())) }
    Ok(tris)
}
fn streets(doc: &Value) -> Vec<Street> {
    let n = |v: &Value| v.as_f64().expect("a number");
    doc["streets"].as_array().expect("streets").iter().map(|s| Street { name: s["name"].as_str().unwrap_or("").into(), kind: s["kind"].as_str().unwrap_or("").into(), lanes: s["lanes"].as_u64().unwrap_or(1) as usize, one_way: s["one_way"].as_i64().unwrap_or(0),
            line: s["line"].as_array().unwrap().iter().map(|p| [n(&p[0]), n(&p[1]), n(&p[2])]).collect(), half: s["half"].as_array().unwrap().iter().map(n).collect() }).filter(|s| s.line.len() > 1).collect()
}
impl City {
    fn read(folder: &Path, art: &Path) -> City {
        let doc: Value = serde_json::from_slice(&std::fs::read(folder.join("city.json")).expect("city.json")).expect("city.json");
        let n = |v: &Value| v.as_f64().expect("a number");
        let streets = streets(&doc);
        let rails: Vec<Value> = std::fs::read(folder.join("rails.json")).map_err(|e| e.to_string()).and_then(|b| serde_json::from_slice(&b).map_err(|e| e.to_string())).unwrap_or_else(|e| stop(&format!("{}/rails.json cannot be read: {e}", folder.display())));
        let rails: Vec<Rail> = rails.iter().map(|x| Rail { name: x["name"].as_str().unwrap_or("a track").into(), half: n(&x["half"]), line: x["line"].as_array().expect("a line").iter().map(|p| [n(&p[0]), n(&p[1]), n(&p[2])]).collect() }).collect();
        let beside: Vec<Vec<f64>> = rails.iter().map(|r| vec![r.half; r.line.len()]).collect();
        let mask = Mask::new(streets.iter().map(|s| (&s.line[..], &s.half[..])).chain(rails.iter().zip(&beside).map(|(r, h)| (&r.line[..], &h[..]))));
        let tris = kept(folder).unwrap_or_else(|e| stop(&e));
        let size = boxes(art).unwrap_or_else(|e| stop(&e));
        let of_a_house = near::of_a_house(art).unwrap_or_else(|e| stop(&e));
        let mut fronts = 0;
        let raw = std::fs::read(folder.join("copies.bin")).expect("copies.bin");
        let (mut names, mut copies, mut unknown) = (vec![], vec![], vec![]);
        for c in doc["copies"].as_array().expect("copies") {
            let part = c["part"].as_str().unwrap();
            let (first, many) = (c["first"].as_u64().unwrap() as usize, c["count"].as_u64().unwrap() as usize);
            let Some(e) = size.get(part) else { if of_a_house(part) { fronts += 1 } else if !passes(part) { unknown.push(part) } continue };
            names.push(part.to_string());
            for k in first..first + many {
                let v: [f64; 9] = std::array::from_fn(|i| f32::from_le_bytes(raw[48 * k + 4 * i..48 * k + 4 * i + 4].try_into().unwrap()) as f64);
                let t = v[3].to_radians();
                let scale = |k: usize, s: f64| [e[k][0] * s, e[k][1] * s];
                let c = Copy { part: names.len() as u16 - 1, at: [v[0], v[1]], u: [t.cos(), -t.sin()], x: scale(0, v[6]), y: scale(1, v[7]), z: scale(2, v[8]).map(|z| z + v[2]) };
                let q = c.corners().map(|p| [p[0] as f32, p[1] as f32, c.z[0] as f32]);
                if part == "BusStop" || mask.holds(ROAD, &[q[0], q[1], q[2]]) || mask.holds(ROAD, &[q[0], q[2], q[3]]) { copies.push(c) }
            }
        }
        println!("{fronts} shapes are parts of houses and not looked at");
        // Its model file is not in the list of near.rs: a new kind of thing, and nobody would see it stand in a lane.
        if !unknown.is_empty() { stop(&format!("{} shapes whose size is not known, add their file to near.rs: {}", unknown.len(), unknown.join(" "))) }
        City { rails, ..City::new(streets, tris, copies, names) }
    }
    fn new(streets: Vec<Street>, tris: Vec<Tri>, copies: Vec<Copy>, names: Vec<String>) -> City {
        // For each square the numbers of its triangles.
        let shards = 256;
        let parts = tris.len().div_ceil(shards);
        let pairs: Vec<(i32, i32, u32)> = all_cores(shards, |s, out| for i in s * parts..((s + 1) * parts).min(tris.len()) {
            let t = &tris[i].1;
            let end = |a: usize| (t[0][a].min(t[1][a]).min(t[2][a]) as f64 - 0.01, t[0][a].max(t[1][a]).max(t[2][a]) as f64 + 0.01);
            let (x, y) = (end(0), end(1));
            for a in sq(x.0)..=sq(x.1) { for b in sq(y.0)..=sq(y.1) { out.push((a, b, i as u32)) } }
        });
        let mut count: HashMap<(i32, i32), (u32, u32)> = HashMap::new();
        for p in &pairs { count.entry((p.0, p.1)).or_default().1 += 1 }
        let mut from = 0;
        for v in count.values_mut() { v.0 = from; from += v.1; v.1 = 0 }
        let mut ids = vec![0; pairs.len()];
        for p in &pairs { let v = count.get_mut(&(p.0, p.1)).unwrap(); ids[(v.0 + v.1) as usize] = p.2; v.1 += 1 }
        // The tiles come in any order. Where two surfaces lie within half a centimetre the first one counted, and a count near its limit changed from run to run.
        let mut rest = &mut ids[..];
        let mut squares: Vec<(u32, u32)> = count.values().copied().collect();
        squares.sort_unstable();
        let mut cut = vec![];
        for s in &squares { let (a, b) = std::mem::take(&mut rest).split_at_mut(s.1 as usize); cut.push(a); rest = b }
        let part = cut.len().div_ceil(std::thread::available_parallelism().map_or(4, |n| n.get())).max(1);
        std::thread::scope(|on| for some in cut.chunks_mut(part) { on.spawn(|| for ids in some { ids.sort_unstable_by_key(|i| { let t = &tris[*i as usize]; (t.0, t.1.map(|p| p.map(f32::to_bits))) }) }); });
        let mut near: HashMap<(i32, i32), Vec<u32>> = HashMap::new();
        for (i, c) in copies.iter().enumerate() {
            let q = c.corners();
            let end = |a: usize| (q.iter().map(|p| p[a]).fold(f64::MAX, f64::min), q.iter().map(|p| p[a]).fold(f64::MIN, f64::max));
            for a in sq(end(0).0)..=sq(end(0).1) { for b in sq(end(1).0)..=sq(end(1).1) { near.entry((a, b)).or_default().push(i as u32) } }
        }
        City { rails: vec![], streets, tris, at: count, ids, copies, near, names }
    }
    fn around(&self, x: i32, y: i32) -> impl Iterator<Item = &Tri> { let v = self.at.get(&(x, y)).copied().unwrap_or((0, 0)); self.ids[v.0 as usize..(v.0 + v.1) as usize].iter().map(|i| &self.tris[*i as usize]) }
    /// The highest surface at `p` between two heights: how high and what.
    fn top(&self, p: P, lo: f64, hi: f64) -> Option<(f64, u8)> {
        let mut best: Option<(f64, u8)> = None;
        for (k, t) in self.around(sq(p[0]), sq(p[1])) {
            if matches!(*k, LINES | HOUSE | UNSEEN | KERB) { continue }
            let Some(z) = over(p, t) else { continue };
            // Where asphalt and earth share an edge the asphalt counts.
            if z >= lo && z <= hi && best.is_none_or(|b| z > b.0 + 0.005 || z > b.0 - 0.005 && *k < b.1) { best = Some((z, *k)) }
        }
        best
    }
    /// The lowest thing over a spot that is higher than `z`: a roof, a road, a beam or a lamp under it.
    fn over_head(&self, p: P, z: f64) -> Option<f64> {
        let flat = self.around(sq(p[0]), sq(p[1])).filter(|(k, _)| !matches!(*k, LINES)).filter_map(|(_, t)| over(p, t)).filter(|h| *h > z).min_by(f64::total_cmp);
        let hung = self.near.get(&(sq(p[0]), sq(p[1]))).into_iter().flatten().map(|i| &self.copies[*i as usize]).filter(|c| { let n = &self.names[c.part as usize]; n.contains("Ceiling") || n.contains("Lamps") }).filter(|c| {
            let d = [p[0] - c.at[0], p[1] - c.at[1]];
            let (a, b) = (d[0] * c.u[0] + d[1] * c.u[1], -d[0] * c.u[1] + d[1] * c.u[0]);
            a > c.x[0] && a < c.x[1] && b > c.y[0] && b < c.y[1] && c.z[0] > z
        }).map(|c| c.z[0]).min_by(f64::total_cmp);
        flat.into_iter().chain(hung).min_by(f64::total_cmp)
    }
    /// A slab of the car, `long` metres of it, on a plane with these slopes ahead and to the left: what is in it.
    fn hit(&self, p: P, u: P, z: f64, slope: [f64; 2], long: f64) -> Option<String> {
        let l = long / 2.0;
        let r = l.hypot(HALF);
        let local = |q: [f64; 3]| { let (x, y) = (q[0] - p[0], q[1] - p[1]); let (a, b) = (x * u[0] + y * u[1], -x * u[1] + y * u[0]); [a, b, q[2] - z - a * slope[0] - b * slope[1]] };
        for x in sq(p[0] - r)..=sq(p[0] + r) { for y in sq(p[1] - r)..=sq(p[1] + r) {
            for (k, t) in self.around(x, y) {
                if *k == LINES { continue }
                let q = t.map(|v| local(v.map(|x| x as f64)));
                if inside(&q, l) { return Some(match *k { UNSEEN => self.whose(p, z), HOUSE => "house or wall".into(), ROAD | COBBLES => "another road".into(), PAVE | KERB => "pavement".into(), _ => "earth".into() }) }
            }
            for c in self.near.get(&(x, y)).into_iter().flatten().map(|i| &self.copies[*i as usize]) {
                let name = &self.names[c.part as usize];
                if passes(name) { continue }
                let g = c.corners();
                let mid = local([p[0], p[1], 0.0])[2] - 0.0;
                if c.z[1] + mid < LOW || c.z[0] + mid > TALL { continue }
                let q: Vec<[f64; 3]> = g.iter().map(|v| { let w = local([v[0], v[1], z]); [w[0], w[1], 0.8] }).collect();
                if inside(&q, l) { return Some(name.clone()) }
            }
        } }
        None
    }
    /// The solid boxes of bridges, tunnels and walls have no name: that of the nearest piece.
    fn whose(&self, p: P, z: f64) -> String {
        let mut best = (9.0, "a solid box");
        for x in sq(p[0]) - 2..=sq(p[0]) + 2 { for y in sq(p[1]) - 2..=sq(p[1]) + 2 { for c in self.near.get(&(x, y)).into_iter().flatten().map(|i| &self.copies[*i as usize]) {
            let n = &self.names[c.part as usize];
            if !["Span", "Tube", "Side", "Over", "Under"].iter().any(|f| n.starts_with(f)) || ["Girder", "Box", "Ceiling", "Lamps", "Joint"].iter().any(|f| n.contains(f)) || c.z[1] < z + LOW || c.z[0] > z + TALL { continue }
            let w = [p[0] - c.at[0], p[1] - c.at[1]];
            let (a, b) = (w[0] * c.u[0] + w[1] * c.u[1], -w[0] * c.u[1] + w[1] * c.u[0]);
            let d = (c.x[0] - a).max(a - c.x[1]).max(0.0).hypot((c.y[0] - b).max(b - c.y[1]).max(0.0));
            if d < best.0 { best = (d, n) }
        } } }
        best.1.to_string()
    }
    /// The lowest thing over a lane: another road or a roof, between the top of a car and `ROOM`.
    fn over(&self, p: P, z: f64) -> Option<f64> {
        self.around(sq(p[0]), sq(p[1])).filter(|(k, _)| matches!(*k, ROAD | COBBLES | HOUSE | GROUND | PAVE | GRASS)).filter_map(|(_, t)| over(p, t)).filter(|h| *h > z + TALL && *h < z + ROOM).min_by(f64::total_cmp)
    }
}
impl Copy {
    fn corners(&self) -> [P; 4] { [(0, 0), (1, 0), (1, 1), (0, 1)].map(|(i, j)| { let (a, b) = (self.x[i], self.y[j]); [self.at[0] + self.u[0] * a - self.u[1] * b, self.at[1] + self.u[1] * a + self.u[0] * b] }) }
    fn end(&self, k: usize) -> P { let (a, b) = (self.x[k], 0.0); [self.at[0] + self.u[0] * a - self.u[1] * b, self.at[1] + self.u[1] * a + self.u[0] * b] }
}
/// The height of a triangle over a spot, if it lies over it. A hair of tolerance, so a seam is no hole.
fn over(p: P, t: &[[f32; 3]; 3]) -> Option<f64> {
    let q = t.map(|v| [v[0] as f64 - p[0], v[1] as f64 - p[1]]);
    let cross = |a: [f64; 2], b: [f64; 2]| a[0] * b[1] - a[1] * b[0];
    let w = [cross(q[1], q[2]), cross(q[2], q[0]), cross(q[0], q[1])];
    let all: f64 = w.iter().sum();
    if all.abs() < 1e-7 { return None }
    // One thin as a hair would else lie over all that is in line with it, metres past its ends.
    if (0..2).any(|k| q.iter().all(|v| v[k] > 0.004) || q.iter().all(|v| v[k] < -0.004)) { return None }
    let long = dist(q[0], q[1]).max(dist(q[1], q[2])).max(dist(q[2], q[0]));
    if w.iter().any(|v| v / all.signum() < -0.004 * long) { return None }
    Some((0..3).map(|k| w[k] / all * t[k][2] as f64).sum())
}
/// Does a flat shape in the car's own measure reach into it?
fn inside(q: &[[f64; 3]], l: f64) -> bool {
    let ends = [[-l, l], [-HALF, HALF], [LOW, TALL]];
    if (0..3).any(|k| q.iter().all(|v| v[k] < ends[k][0]) || q.iter().all(|v| v[k] > ends[k][1])) { return false }
    let mut poly = q.to_vec();
    for k in 0..3 { for (e, s) in [(ends[k][0], 1.0), (ends[k][1], -1.0)] {
        let old = std::mem::take(&mut poly);
        for i in 0..old.len() {
            let (a, b) = (old[i], old[(i + 1) % old.len()]);
            let (u, v) = ((a[k] - e) * s, (b[k] - e) * s);
            if u >= 0.0 { poly.push(a) }
            if (u >= 0.0) != (v >= 0.0) { let t = u / (u - v); poly.push(std::array::from_fn(|c| a[c] + (b[c] - a[c]) * t)) }
        }
        if poly.is_empty() { return false }
    } }
    true
}

#[derive(Clone)]
struct Fault { what: &'static str, of: String, street: usize, at: [f64; 3], size: f64, long: f64 }

/// Points every `EVERY` metres of a line, with the way it runs there.
fn even(l: &[[f64; 3]], every: f64) -> Vec<([f64; 3], P)> {
    let mut out = vec![];
    let mut left = 0.0;
    for w in l.windows(2) {
        let (a, b) = ([w[0][0], w[0][1]], [w[1][0], w[1][1]]);
        let d = dist(a, b);
        if d < 1e-6 { continue }
        let u = way(a, b);
        let mut s = left;
        while s < d { let t = s / d; let p = mix(a, b, t); out.push(([p[0], p[1], w[0][2] + (w[1][2] - w[0][2]) * t], u)); s += every }
        left = s - d;
    }
    out
}

/// What only somebody fast feels at the spot `i`.
fn at_speed(spots: &[([f64; 3], P)], z: &[[Option<f64>; 3]], i: usize, tell: &mut dyn FnMut(&'static str, String, [f64; 3], f64)) {
    let (p, n) = (spots[i].0, spots.len());
    if i > 1 && i + 2 < n { for k in 0..3 { if let [Some(a), Some(b), Some(d), Some(e)] = [z[i - 2][k], z[i - 1][k], z[i][k], z[i + 1][k]] {
        let over = (d - b) - ((b - a) + (e - d)) / 2.0;
        if over.abs() > FAST_STEP { tell("step at speed", String::new(), p, over.abs()); break }
    } } }
    let Some(m) = z[i][0] else { return };
    let turns = |by: f64| { let f = (by / EVERY) as usize; let (a, b) = (spots[i.saturating_sub(f)].1, spots[(i + f).min(n - 1)].1); (a[0] * b[1] - a[1] * b[0]).clamp(-1.0, 1.0).asin() };
    if let [Some(a), Some(b)] = [z[i][1], z[i][2]] {
        // `a` is the left wheel: in a bend to the left it may be the lower one. A bend: less than 860 m of radius.
        let (lean, t) = ((a - b) / 1.6, turns(15.0));
        let most = if t.abs() > 0.035 && lean * t < 0.0 { FAST_LEAN[1] } else { FAST_LEAN[0] };
        if i % 2 == 0 && lean.abs() > most { tell("leans at speed", String::new(), p, lean.abs() * 100.0) }
    }
    for (by, most) in [(10.0, FAST_BEND[0]), (2.5, FAST_BEND[1])] {
        let f = (by / EVERY) as usize;
        if i < f || i + f >= n { continue }
        if let (Some(a), Some(b)) = (z[i - f][0], z[i + f][0]) { let bend = ((b - m) - (m - a)).abs() / by; if bend > most { tell("bump at speed", String::new(), p, bend * 100.0) } }
    }
}
/// Drives one line. `turn`: across a junction, where only what stops a car counts.
fn drive(c: &City, street: usize, line: &[[f64; 3]], turn: bool, out: &mut Vec<Fault>) {
    let spots = even(line, EVERY);
    if spots.len() < 3 { return }
    let mut had: Vec<Fault> = vec![];
    let mut tell = |what: &'static str, of: String, at: [f64; 3], size: f64| {
        // One fault goes on as long as the next one of its kind comes within 3 m.
        if let Some(f) = had.iter_mut().rev().take(12).find(|f| f.what == what && f.of == of && dist([f.at[0], f.at[1]], [at[0], at[1]]) < f.long + 3.0) { f.long = f.long.max(dist([f.at[0], f.at[1]], [at[0], at[1]])); if size > f.size { f.size = size } return }
        had.push(Fault { what, of, street, at, size, long: 0.0 });
    };
    // Heights under the middle and both wheels.
    let mut z: Vec<[Option<f64>; 3]> = vec![];
    for (p, u) in &spots {
        let side = |y: f64| [p[0] - u[1] * y, p[1] + u[0] * y];
        let got = [0.0, 0.8, -0.8].map(|y| c.top(side(y), p[2] - 1.2, p[2] + 1.0));
        match got.iter().find(|g| g.is_none_or(|g| g.1 > COBBLES)) {
            Some(None) => tell("hole", "nothing under a wheel".into(), *p, 1.0),
            Some(Some((h, k))) => tell("no asphalt", (if *k == PAVE { "pavement" } else if *k == GRASS { "grass" } else { "earth" }).into(), *p, (h - p[2]).abs().max(0.1)),
            None => (),
        }
        z.push(got.map(|g| g.map(|g| g.0)));
    }
    let n = spots.len();
    let quick = !turn && fast(&c.streets[street].kind);
    for i in 0..n {
        let (p, _) = spots[i];
        if quick { at_speed(&spots, &z, i, &mut tell) }
        // A step: so much more from one spot to the next than the slope before and after explains.
        if i > 1 && i + 2 < n { for k in 0..3 { if let [Some(a), Some(b), Some(d), Some(e)] = [z[i - 2][k], z[i - 1][k], z[i][k], z[i + 1][k]] {
            let over = (d - b) - ((b - a) + (e - d)) / 2.0;
            if over.abs() > STEP { tell("step", String::new(), p, over.abs()); break }
        } } }
        let Some(m) = z[i][0] else { continue };
        if let (true, [Some(a), Some(b)]) = (i % 2 == 0, [z[i][1], z[i][2]]) {
            let lean = (a - b).abs() / 1.6;
            if lean > LEAN && !turn { tell("leans", String::new(), p, lean * 100.0) }
        }
        // 2.5 m before and behind, as long as a car.
        let far = (2.5 / EVERY) as usize;
        let slope = if i >= far && i + far < n { if let (Some(a), Some(b)) = (z[i - far][0], z[i + far][0]) {
            let bend = (((b - m) / 2.5).atan() - ((m - a) / 2.5).atan()).to_degrees().abs();
            if bend > KINK { tell("kink", String::new(), p, bend) }
            (b - a) / 5.0
        } else { 0.0 } } else { let (a, b) = (z[i.saturating_sub(2)][0], z[(i + 2).min(n - 1)][0]); if let (Some(a), Some(b)) = (a, b) { (b - a) / (((i + 2).min(n - 1) - i.saturating_sub(2)) as f64 * EVERY) } else { 0.0 } };
        if i % 2 == 0 {
            let cross = if let [Some(a), Some(b)] = [z[i][1], z[i][2]] { ((a - b) / 1.6).clamp(-0.2, 0.2) } else { 0.0 };
            if let Some(what) = c.hit([p[0], p[1]], spots[i].1, m, [slope.clamp(-0.3, 0.3), cross], 2.0 * EVERY) { tell("in the way", what, p, 1.0) }
            if let Some(h) = c.over([p[0], p[1]], m) { tell("low", String::new(), p, ROOM - (h - m)) }
        }
    }
    out.extend(had);
}

/// Between its kerbs: how far the asphalt goes to both sides of each point.
fn widths(c: &City, k: usize, out: &mut Vec<Fault>) {
    let s = &c.streets[k];
    // In a yard one car waits for the other: such a way is a single lane also where it goes both ways.
    let least = if s.one_way != 0 || s.kind == "service" { 3.5 } else { 5.5 };
    let (mut run, mut from): (f64, Option<([f64; 3], f64)>) = (0.0, None);
    let mut last: Option<P> = None;
    for i in 0..s.line.len() {
        let (p, d) = (s.p(i), s.side(i));
        let l = d[0].hypot(d[1]);
        let reach = |sign: f64| { let mut far = 0.0; while far < s.half[i] + 3.0 { let q = [p[0] + d[0] / l * (far + 0.1) * sign, p[1] + d[1] / l * (far + 0.1) * sign]; if !c.top(q, s.line[i][2] - 0.6, s.line[i][2] + 0.6).is_some_and(|t| t.1 <= COBBLES) { break } far += 0.1 } far };
        let wide = reach(1.0) + reach(-1.0);
        let step = last.map_or(0.0, |q| dist(q, p));
        if wide < least - 0.15 { from = Some(from.map_or((s.line[i], wide), |f| (f.0, f.1.min(wide)))); run += step }
        else if let Some((at, w)) = from.take() { out.push(Fault { what: "narrow", of: format!("{:.1} m", least), street: k, at, size: least - w, long: run }); run = 0.0 }
        last = Some(p);
    }
    if let Some((at, w)) = from { out.push(Fault { what: "narrow", of: format!("{:.1} m", least), street: k, at, size: least - w, long: run }) }
    let n = s.lanes.max(1) as f64;
    let half = { let mut h = s.half.clone(); h.sort_by(f64::total_cmp); h[h.len() / 2] };
    // A small street for both ways has two lanes and no line; painted lanes have 3 m each.
    let each = if s.one_way == 0 && s.lanes == 2 { half + 0.25 } else { (2.0 * half - 0.3) / n };
    if each < 2.98 && s.lanes > 1 { let long = (1..s.line.len()).map(|i| dist(s.p(i - 1), s.p(i))).sum(); out.push(Fault { what: "lanes too narrow", of: format!("{} lanes", s.lanes), street: k, at: s.line[s.line.len() / 2], size: 3.0 - each, long }) }
    for i in 1..s.line.len() {
        let (d, by) = (dist(s.p(i - 1), s.p(i)), (s.half[i] - s.half[i - 1]).abs());
        if by > 0.3 && by > d / 5.0 { out.push(Fault { what: "width jumps", of: "in one street".into(), street: k, at: s.line[i], size: 2.0 * by, long: 0.0 }) }
    }
}

/// An end of a street or a point in its middle where others meet it: the street, the point, does it go up the line from here?
type Arm = (usize, usize, bool);
fn arms(c: &City) -> Vec<Vec<Arm>> {
    let mut at: HashMap<(i64, i64), Vec<Arm>> = HashMap::new();
    let key = |p: P| ((p[0] * 100.0).round() as i64, (p[1] * 100.0).round() as i64);
    let mut many: HashMap<(i64, i64), usize> = HashMap::new();
    for s in &c.streets { for i in 0..s.line.len() { *many.entry(key(s.p(i))).or_default() += 1 } }
    for (k, s) in c.streets.iter().enumerate() { for i in 0..s.line.len() {
        if many[&key(s.p(i))] < 2 { continue }
        let e = at.entry(key(s.p(i))).or_default();
        if i > 0 { e.push((k, i, false)) }
        if i + 1 < s.line.len() { e.push((k, i, true)) }
    } }
    let mut all: Vec<_> = at.into_iter().filter(|x| x.1.len() > 1).collect();
    all.sort_by_key(|x| x.0);
    all.into_iter().map(|x| x.1).collect()
}
/// All ways a driver may take over a point where streets meet, and how the widths fit there.
fn junction(c: &City, arms: &[Arm], out: &mut Vec<Fault>) {
    let heading = |a: &Arm| { let s = &c.streets[a.0]; let mut i = a.1; let from = s.p(a.1); loop { let next = if a.2 { i + 1 } else { i.wrapping_sub(1) }; if next >= s.line.len() { break } i = next; if dist(s.p(i), from) > 6.0 { break } } way(from, s.p(i)) };
    let ends: Vec<P> = arms.iter().map(heading).collect();
    // Two pieces of one street that go on straight: as wide as each other, or a kerb sticks out.
    for i in 0..arms.len() { for j in i + 1..arms.len() {
        let (a, b) = (&c.streets[arms[i].0], &c.streets[arms[j].0]);
        if arms[i].0 == arms[j].0 || ends[i][0] * ends[j][0] + ends[i][1] * ends[j][1] > -0.94 { continue }
        let same = if a.name.is_empty() || b.name.is_empty() { arms.len() == 2 } else { a.name == b.name };
        if !same || (a.one_way == 0) != (b.one_way == 0) { continue }
        let by = (a.half[arms[i].1] - b.half[arms[j].1]).abs() * 2.0;
        if by > 0.4 { out.push(Fault { what: "width jumps", of: "where two pieces meet".into(), street: arms[i].0, at: a.line[arms[i].1], size: by, long: 0.0 }) }
    } }
    for (i, a) in arms.iter().enumerate() { for (j, b) in arms.iter().enumerate() {
        if i == j || a.0 == b.0 && a.1 == b.1 && a.2 != b.2 { continue }
        let (s, t) = (&c.streets[a.0], &c.streets[b.0]);
        // Into the point against the way the arm runs, out along it.
        let (into, from) = (s.lanes_of(!a.2, s.half[a.1]), t.lanes_of(b.2, t.half[b.1]));
        if into.is_empty() || from.is_empty() { continue }
        let (u, v) = ([-ends[i][0], -ends[i][1]], ends[j]);
        let turn = (u[0] * v[1] - u[1] * v[0]).atan2(u[0] * v[0] + u[1] * v[1]).to_degrees();
        if turn.abs() > 115.0 { continue }
        // Right turns from and to the lane on the right, all others beside the middle.
        let pick = |l: &[f64]| if turn < 20.0 { l[l.len() - 1] } else { l[0] };
        let piece = |s: &Street, i: usize, up: bool, along: bool, share: f64, far: f64| -> Vec<[f64; 3]> {
            let mut l = s.lane(along, share);
            if !along { l.reverse() }
            let mut out = vec![l[i]];
            let (mut k, mut have) = (i, 0.0);
            loop {
                let next = if up { k + 1 } else { k.wrapping_sub(1) };
                if next >= l.len() || have > far { break }
                have += dist([l[k][0], l[k][1]], [l[next][0], l[next][1]]);
                k = next;
                out.push(l[k]);
            }
            out
        };
        let far = |other: &Street, i: usize| if turn.abs() < 20.0 { 6.0 } else { (other.half[i] + 5.0).clamp(7.0, 14.0) };
        let (mut p, q) = (piece(s, a.1, a.2, !a.2, pick(&into), far(t, b.1)), piece(t, b.1, b.2, b.2, pick(&from), far(s, a.1)));
        p.reverse();
        let (e, f) = (p[0], q[q.len() - 1]);
        let (e2, f2) = ([e[0], e[1]], [f[0], f[1]]);
        // The corner of the two lanes; where they run on straight, half way.
        let (d1, d2) = (way(e2, [p[1][0], p[1][1]]), way([q[q.len() - 2][0], q[q.len() - 2][1]], f2));
        let den = d1[0] * d2[1] - d1[1] * d2[0];
        let far = dist(e2, f2);
        let corner = if den.abs() > 0.17 { let k = ((f2[0] - e2[0]) * d2[1] - (f2[1] - e2[1]) * d2[0]) / den; if k > 0.0 && k < 1.6 * far { [e2[0] + d1[0] * k, e2[1] + d1[1] * k] } else { mix(e2, f2, 0.5) } } else { mix(e2, f2, 0.5) };
        let mid = s.line[a.1][2];
        let bow: Vec<[f64; 3]> = (0..=16).map(|k| { let t = k as f64 / 16.0; let (x, y) = (mix(e2, corner, t), mix(corner, f2, t)); let r = mix(x, y, t); let z = if t < 0.5 { e[2] + (mid - e[2]) * 2.0 * t } else { mid + (f[2] - mid) * (2.0 * t - 1.0) }; [r[0], r[1], z] }).collect();
        let mut had = vec![];
        drive(c, a.0, &bow, true, &mut had);
        for f in &mut had { f.what = match f.what { "in the way" => "in the way of a turn", "hole" => "hole in a junction", "no asphalt" => "no asphalt in a junction", w => w }; if t.class() > c.streets[f.street].class() { f.street = b.0 } }
        out.extend(had);
    } }
}

/// How straight what stands between the two halves of a road runs, and rails beside it: what a driver sees as clean or as made by a drunk.
#[derive(Default)]
struct Rows { metres: f64, rows: usize, /// Sideways off its own soft line, at each joint.
    off: Vec<(f64, P)>, /// Joints where it turns more than 3 degrees more than the bend it is in.
    turns: Vec<(f64, P)>, /// Where a row of one kind goes on as another.
    changes: Vec<P>, short: Vec<(f64, P)>, loose: Vec<P>, crossed: Vec<P> }
/// The line `l` against the bend that fits it best within 20 m: how far each point lies off it, and how much more it turns there, in degrees.
fn against_bend(l: &[P]) -> Vec<(f64, f64)> {
    let far: Vec<f64> = std::iter::once(0.0).chain(l.windows(2).scan(0.0, |s, w| { *s += dist(w[0], w[1]); Some(*s) })).collect();
    (0..l.len()).map(|i| {
        let (a, b) = (l[i.saturating_sub(1)], l[(i + 1).min(l.len() - 1)]);
        let u = way(a, b);
        let near: Vec<(f64, f64)> = (0..l.len()).filter(|k| (far[*k] - far[i]).abs() < 20.0).map(|k| (far[k] - far[i], -(l[k][0] - l[i][0]) * u[1] + (l[k][1] - l[i][1]) * u[0])).collect();
        if near.len() < 5 { return (0.0, 0.0) }
        let m: Vec<f64> = (0..5).map(|p| near.iter().map(|x| x.0.powi(p)).sum()).collect();
        let mut q: Vec<[f64; 4]> = (0..3).map(|r| [m[r], m[r + 1], m[r + 2], near.iter().map(|x| x.1 * x.0.powi(r as i32)).sum()]).collect();
        for r in 0..3 { let p = q[r][r]; if p.abs() < 1e-9 { return (0.0, 0.0) } for v in &mut q[r] { *v /= p } for o in 0..3 { if o != r { let f = q[o][r]; for c in 0..4 { q[o][c] -= f * q[r][c] } } } }
        let turn = if i == 0 || i + 1 == l.len() { 0.0 } else {
            let (v, w) = (way(l[i - 1], l[i]), way(l[i], l[i + 1]));
            (v[0] * w[1] - v[1] * w[0]).asin().to_degrees() - (2.0 * q[2][3] * (far[i + 1] - far[i - 1]) / 2.0).to_degrees()
        };
        (q[0][3].abs(), turn.abs())
    }).collect()
}
fn rows(c: &City) -> Rows {
    let mut out = Rows::default();
    let key = |p: P| ((p[0] / 6.0).floor() as i64, (p[1] / 6.0).floor() as i64);
    let round = |p: P| { let q = key(p); (-1..=1).flat_map(move |x| (-1..=1).map(move |y| (q.0 + x, q.1 + y))) };
    let kind = |k: &Copy| ["CrashRail", "CrashWall", "MedianWall"].into_iter().find(|r| c.names[k.part as usize] == *r);
    let mine: Vec<(&Copy, &str)> = c.copies.iter().filter_map(|k| Some((k, kind(k)?))).filter(|k| k.0.x[1] - k.0.x[0] > 0.3).collect();
    // What else a row may end at: its own end piece, a parapet of a bridge.
    let mut tails: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    for k in &c.copies { let n = &c.names[k.part as usize]; if (n.starts_with("Crash") || n.starts_with("Median")) && n.contains("End") { tails.entry(key(k.at)).or_default().push(k.at) } else if n.contains("Parapet") || n.starts_with("TubeRamp") { for e in 0..2 { tails.entry(key(k.end(e))).or_default().push(k.end(e)) } } }
    let mut ends: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (i, k) in mine.iter().enumerate() { for e in 0..2 { ends.entry(key(k.0.end(e))).or_default().push((i, e)) } }
    let next = |i: usize, e: usize, far: f64, same: bool| { let p = mine[i].0.end(e); round(p).filter_map(|k| ends.get(&k)).flatten().filter(|o| o.0 != i && (mine[o.0].1 == mine[i].1) == same).map(|o| (*o, dist(mine[o.0].0.end(o.1), p))).filter(|o| o.1 < far).min_by(|a, b| a.1.total_cmp(&b.1)).map(|o| o.0) };
    // The wall across the end of a filled strip: it stands square to the row that ends there.
    let square = |a: usize, b: usize| (mine[a].0.u[0] * mine[b].0.u[0] + mine[a].0.u[1] * mine[b].0.u[1]).abs() < 0.7;
    let shut: Vec<bool> = (0..mine.len()).map(|i| mine[i].1 == "MedianWall" && (0..2).any(|e| next(i, e, 0.7, true).is_some_and(|(o, _)| square(i, o))) && (0..2).filter(|e| next(i, *e, 0.7, true).is_some_and(|(o, _)| !square(i, o))).count() == 0).collect();
    for (i, k) in mine.iter().enumerate().filter(|(i, _)| shut[*i]) { let _ = i; for e in 0..2 { tails.entry(key(k.0.end(e))).or_default().push(k.0.end(e)) } }
    let mut seen = shut.clone();
    let next = |i: usize, e: usize, far: f64, same: bool| next(i, e, far, same).filter(|(o, _)| !shut[*o]);
    for i in 0..mine.len() {
        if seen[i] { continue }
        // Back to its begin first, then along to its other end.
        let (mut at, mut from) = (i, 0);
        for _ in 0..mine.len() { match next(at, from, 0.7, true) { Some((o, e)) if o != i => (at, from) = (o, 1 - e), _ => break } }
        let mut l = vec![mine[at].0.end(from)];
        let first = (at, from);
        let last = loop {
            seen[at] = true;
            l.push(mine[at].0.end(1 - from));
            match next(at, 1 - from, 0.7, true) { Some((o, e)) if !seen[o] => (at, from) = (o, e), _ => break (at, 1 - from) }
        };
        let long: f64 = l.windows(2).map(|w| dist(w[0], w[1])).sum();
        out.metres += long;
        out.rows += 1;
        if long < 30.0 { out.short.push((long, l[l.len() / 2])) }
        for ((off, turn), p) in against_bend(&l).into_iter().zip(&l) { out.off.push((off, *p)); if turn > 3.0 { out.turns.push((turn, *p)) } }
        for (k, e) in [first, last] {
            let p = mine[k].0.end(e);
            if let Some((o, _)) = next(k, e, 6.0, false) { if o > k { out.changes.push(p) } continue }
            if !round(p).filter_map(|q| tails.get(&q)).flatten().any(|t| dist(*t, p) < 2.6) { out.loose.push(p) }
        }
    }
    let mut middle: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (i, k) in mine.iter().enumerate() { middle.entry(key(k.0.at)).or_default().push(i) }
    let across = |a: P, b: P, c: P, d: P| { let s = |p: P, q: P, r: P| (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); s(a, b, c) * s(a, b, d) < 0.0 && s(c, d, a) * s(c, d, b) < 0.0 };
    for (i, k) in mine.iter().enumerate() {
        // A little shorter than they are: where two of them touch they do not cross.
        let cut = |k: &Copy| (mix(k.end(0), k.end(1), 0.06), mix(k.end(0), k.end(1), 0.94));
        let (a, b) = cut(k.0);
        if round(k.0.at).filter_map(|q| middle.get(&q)).flatten().any(|o| *o > i && { let (d, e) = cut(mine[*o].0); across(a, b, d, e) }) { out.crossed.push(k.0.at) }
    }
    out.off.sort_by(|a, b| b.0.total_cmp(&a.0));
    out.turns.sort_by(|a, b| b.0.total_cmp(&a.0));
    out
}

/// ROADS_DRAW="x y metres file.bmp; ...": pictures from straight above, north up, for a look at the edges of what lies and stands on the roads. Asphalt grey, lines white, paving pale, grass green, earth
/// brown, kerbs yellow, houses dark red; what stands in rows is red, hedges and fences violet, everything else blue.
fn draw(c: &City, places: &str) {
    const SIZE: usize = 1000;
    for one in places.split(';').filter(|x| !x.trim().is_empty()) {
        let w: Vec<&str> = one.split_whitespace().collect();
        let n = |i: usize| w[i].parse::<f64>().expect("ROADS_DRAW: a number");
        let (x0, y0, k) = (n(0) - n(2) / 2.0, n(1) - n(2) / 2.0, SIZE as f64 / n(2));
        let mut pic = vec![([90u8, 80, 60], f64::MIN); SIZE * SIZE];
        let mut fill = |t: [[f64; 3]; 3], color: [u8; 3], up: f64| {
            let q = t.map(|p| [(p[0] - x0) * k, (p[1] - y0) * k]);
            let turn = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]);
            if turn.abs() < 1e-9 { return }
            let lo = [0, 1].map(|a| q.iter().map(|p| p[a]).fold(f64::MAX, f64::min).max(0.0) as usize);
            let hi = [0, 1].map(|a| q.iter().map(|p| p[a]).fold(f64::MIN, f64::max).min(SIZE as f64 - 1.0));
            if hi[0] < 0.0 || hi[1] < 0.0 { return }
            for y in lo[1]..=hi[1] as usize { for x in lo[0]..=hi[0] as usize {
                let p = [x as f64 + 0.5, y as f64 + 0.5];
                let part = |a: usize, b: usize| ((q[b][0] - q[a][0]) * (p[1] - q[a][1]) - (q[b][1] - q[a][1]) * (p[0] - q[a][0])) / turn;
                let (a, b, d) = (part(1, 2), part(2, 0), part(0, 1));
                if a < 0.0 || b < 0.0 || d < 0.0 { continue }
                let z = a * t[0][2] + b * t[1][2] + d * t[2][2] + up;
                let at = &mut pic[y * SIZE + x];
                if z > at.1 { *at = (color, z) }
            } }
        };
        for (kind, t) in &c.tris {
            let color = match *kind { ROAD | COBBLES => [95, 95, 100], LINES => [250, 250, 250], PAVE => [200, 190, 170], GRASS => [90, 150, 70], KERB => [240, 210, 60], HOUSE => [120, 50, 40], GROUND => [140, 115, 80], _ => continue };
            fill(t.map(|p| p.map(|v| v as f64)), color, if *kind == LINES { 0.02 } else { 0.0 });
        }
        for x in &c.copies {
            let name = &c.names[x.part as usize];
            let color = if name.starts_with("Crash") || name.starts_with("Median") || name.contains("Parapet") || name.contains("Rail") { [230, 40, 40] } else if name.contains("Hedge") || name.contains("Fence") { [170, 60, 200] } else { [60, 110, 220] };
            let q = x.corners().map(|p| [p[0], p[1], x.z[1].min(x.z[0] + 3.0)]);
            fill([q[0], q[1], q[2]], color, 0.0);
            fill([q[0], q[2], q[3]], color, 0.0);
        }
        let mut raw: Vec<u8> = vec![];
        raw.extend(b"BM"); raw.extend((54 + 3 * SIZE * SIZE).to_le_bytes()[..4].iter()); raw.extend([0; 4]); raw.extend(54u32.to_le_bytes()); raw.extend(40u32.to_le_bytes());
        raw.extend((SIZE as u32).to_le_bytes()); raw.extend((SIZE as u32).to_le_bytes()); raw.extend(1u16.to_le_bytes()); raw.extend(24u16.to_le_bytes()); raw.extend([0; 24]);
        for (c, _) in &pic { raw.extend([c[2], c[1], c[0]]) }
        std::fs::write(w[3], raw).expect("a picture");
    }
}

fn kerbs(c: &City) -> Vec<(&'static str, f64)> {
    let (long, off, turns, wide) = strips(c);
    let part = |v: &[(f64, P)], of: usize| v.get(v.len() / of).map_or(0.0, |x| x.0 * 100.0);
    let kerbs = vec![("kerbs off their line, 95 of 100, in cm", part(&off, 20)), ("kerbs off their line, 99 of 100, in cm", part(&off, 100)), ("kerbs turn over 3 degrees", turns.len() as f64), ("strips uneven, 95 of 100, in cm", part(&wide, 20)), ("strips uneven, 99 of 100, in cm", part(&wide, 100))];
    println!("strips between two halves: {:.1} km of kerb; {}", long / 1000.0, kerbs.iter().map(|(k, v)| format!("{k}: {v:.1}")).collect::<Vec<_>>().join("; "));
    println!("  most off at {}; turns at {}; uneven at {}", spots(&off), spots(&turns), spots(&wide));
    kerbs
}
fn spots(v: &[(f64, P)]) -> String { v.iter().take(8).map(|p| format!("{:.0} {:.0}", p.1[0], p.1[1])).collect::<Vec<_>>().join(", ") }
/// The kerbs of the strips between two halves of a road: the inner edge of each half, over all its pieces, where the other half runs beside it. Their metres, how far each point lies off its own bend,
/// where it turns more than 3 degrees more than that, and by how much the strip is wider or narrower than around that spot.
fn strips(c: &City) -> (f64, Vec<(f64, P)>, Vec<(f64, P)>, Vec<(f64, P)>) {
    let big = |s: &Street| s.one_way != 0 && matches!(s.kind.trim_end_matches("_link"), "motorway" | "trunk" | "primary" | "secondary" | "tertiary");
    let key = |p: P| ((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64);
    let round = |p: P| { let q = key(p); (-1..=1).flat_map(move |x| (-1..=1).map(move |y| (q.0 + x, q.1 + y))) };
    let mut at: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, s) in c.streets.iter().enumerate().filter(|x| big(x.1)) { for i in 1..s.line.len() { at.entry(key(mix(s.p(i - 1), s.p(i), 0.5))).or_default().push((k, i)) } }
    // On the asphalt of a street that runs across, or that forks off here, there is no kerb.
    let mut across: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, s) in c.streets.iter().enumerate() { for i in 1..s.line.len() { across.entry(key(mix(s.p(i - 1), s.p(i), 0.5))).or_default().push((k, i)) } }
    let open = |q: P, u: P| round(q).filter_map(|x| across.get(&x)).flatten().any(|&(k, i)| { let s = &c.streets[k]; let (a, b) = (s.p(i - 1), s.p(i)); let v = way(a, b); let along = (u[0] * v[0] + u[1] * v[1]).abs() > 0.9; let t = ((q[0] - a[0]) * v[0] + (q[1] - a[1]) * v[1]).clamp(0.0, dist(a, b)); dist(q, [a[0] + v[0] * t, a[1] + v[1] * t]) < if along { s.half[i].min(s.half[i - 1]) - 0.1 } else { s.half[i].max(s.half[i - 1]) + 2.0 } });
    // Pieces of an edge, in the way one drives there, each point with the gap.
    let mut lines: Vec<Vec<(P, f64)>> = vec![];
    for (k, s) in c.streets.iter().enumerate().filter(|x| big(x.1)) {
        let mut l: Vec<(P, f64)> = vec![];
        let n = s.line.len();
        let order: Vec<usize> = if s.one_way < 0 { (0..n).rev().collect() } else { (0..n).collect() };
        for i in order {
            let p = s.p(i);
            let u = { let u = way(s.p(i.saturating_sub(1)), s.p((i + 1).min(n - 1))); if s.one_way < 0 { [-u[0], -u[1]] } else { u } };
            let gap = round(p).filter_map(|q| at.get(&q)).flatten().filter(|x| x.0 != k).filter_map(|&(o, j)| {
                let t = &c.streets[o];
                let (a, b) = (t.p(j - 1), t.p(j));
                let v = way(a, b);
                let v = if t.one_way < 0 { [-v[0], -v[1]] } else { v };
                let off = -(a[0] - p[0]) * u[1] + (a[1] - p[1]) * u[0];
                let f = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / dist(a, b).powi(2).max(1e-9);
                (u[0] * v[0] + u[1] * v[1] < -0.95 && off > 0.0 && (-0.05..=1.05).contains(&f) && (t.line[j][2] - s.line[i][2]).abs() < 3.0).then(|| dist(p, mix(a, b, f.clamp(0.0, 1.0))) - s.half[i] - (t.half[j - 1] + (t.half[j] - t.half[j - 1]) * f))
            }).min_by(f64::total_cmp).filter(|g| (0.3..9.0).contains(g) && !open([p[0] - u[1] * s.half[i], p[1] + u[0] * s.half[i]], u));
            match gap { Some(g) => l.push(([p[0] - u[1] * s.half[i], p[1] + u[0] * s.half[i]], g)), None => if l.len() > 1 { lines.push(std::mem::take(&mut l)) } else { l.clear() } }
        }
        if l.len() > 1 { lines.push(l) }
    }
    // The next piece of the road goes on where this one ends.
    let near = |p: P| [(p[0] * 0.5).round() as i64, (p[1] * 0.5).round() as i64];
    let mut begins: HashMap<[i64; 2], Vec<usize>> = HashMap::new();
    for (k, l) in lines.iter().enumerate() { begins.entry(near(l[0].0)).or_default().push(k) }
    let next = |l: &[(P, f64)]| { let (p, q) = (l[l.len() - 1].0, near(l[l.len() - 1].0)); let u = way(l[l.len() - 2].0, p); (-1..=1).flat_map(|x| (-1..=1).map(move |y| [q[0] + x, q[1] + y])).filter_map(|q| begins.get(&q)).flatten().copied().find(|k| { let v = way(lines[*k][0].0, lines[*k][1].0); dist(lines[*k][0].0, p) < 2.0 && u[0] * v[0] + u[1] * v[1] > 0.8 }) };
    let after: Vec<Option<usize>> = lines.iter().map(|l| next(l)).collect();
    let mut first = vec![true; lines.len()];
    for k in after.iter().flatten() { first[*k] = false }
    let (mut long, mut off, mut turns, mut wide) = (0.0, vec![], vec![], vec![]);
    let mut seen = vec![false; lines.len()];
    for k in (0..lines.len()).filter(|k| first[*k]).chain(0..lines.len()) {
        if seen[k] { continue }
        let (mut l, mut at) = (vec![], Some(k));
        while let Some(k) = at.filter(|k| !seen[*k]) { seen[k] = true; let from = usize::from(l.last().is_some_and(|x: &(P, f64)| dist(x.0, lines[k][0].0) < 0.5)); l.extend(&lines[k][from..]); at = after[k] }
        let p: Vec<P> = l.iter().map(|x| x.0).collect();
        long += p.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>();
        for ((d, t), p) in against_bend(&p).into_iter().zip(&p) { off.push((d, *p)); if t > 3.0 { turns.push((t, *p)) } }
        for i in 4..l.len().saturating_sub(4) { let mut g: Vec<f64> = l[i - 4..=i + 4].iter().map(|x| x.1).collect(); g.sort_by(f64::total_cmp); wide.push(((l[i].1 - g[4]).abs(), l[i].0)) }
    }
    for v in [&mut off, &mut turns, &mut wide] { v.sort_by(|a, b| b.0.total_cmp(&a.0)) }
    (long, off, turns, wide)
}

/// Rows of rails and walls: where they break off, wave, float or sink.
fn barriers(c: &City) -> Vec<Fault> {
    let mut out = vec![];
    const ROWS: [&str; 7] = ["CrashRail", "CrashWall", "MedianWall", "SideParapetLow", "SpanParapet", "TubeRampRail", "LifeKerbRail"];
    for row in ROWS {
        let mine: Vec<&Copy> = c.copies.iter().filter(|k| { let n = &c.names[k.part as usize]; n.starts_with(row) && !n.contains("End") && !n.contains("Post") && k.x[1] - k.x[0] > 0.8 }).collect();
        let tails: Vec<&Copy> = c.copies.iter().filter(|k| { let n = &c.names[k.part as usize]; n.starts_with(row) && n.contains("End") }).collect();
        let key = |p: P| ((p[0] / 4.0).floor() as i64, (p[1] / 4.0).floor() as i64);
        let mut ends: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
        for (i, k) in mine.iter().enumerate() { for e in 0..2 { ends.entry(key(k.end(e))).or_default().push((i, e)) } }
        let next = |i: usize, e: usize, far: f64| { let p = mine[i].end(e); let q = key(p); (-2..=2).flat_map(move |x| (-2..=2).map(move |y| (q.0 + x, q.1 + y))).filter_map(|k| ends.get(&k)).flatten().filter(|o| o.0 != i).map(|o| (*o, dist(mine[o.0].end(o.1), p))).filter(|o| o.1 < far && (mine[o.0 .0].z[0] - mine[i].z[0]).abs() < 1.5).min_by(|a, b| a.1.total_cmp(&b.1)) };
        let of = row.to_string();
        let mut group = vec![usize::MAX; mine.len()];
        for i in 0..mine.len() {
            if group[i] != usize::MAX { continue }
            let (mut open, mut all) = (vec![i], vec![]);
            group[i] = i;
            while let Some(k) = open.pop() { all.push(k); for e in 0..2 { if let Some((o, _)) = next(k, e, 0.7) { if group[o.0] == usize::MAX { group[o.0] = i; open.push(o.0) } } } }
            let long: f64 = all.iter().map(|k| mine[*k].x[1] - mine[*k].x[0]).sum();
            let at = |k: usize| [mine[k].at[0], mine[k].at[1], mine[k].z[0]];
            if long < 10.0 { out.push(Fault { what: "a stub of a barrier", of: of.clone(), street: usize::MAX, at: at(i), size: 1.0, long }) }
        }
        let turn = |a: P, b: P| (a[0] * b[1] - a[1] * b[0]).atan2(a[0] * b[0] + a[1] * b[1]).to_degrees();
        for (i, k) in mine.iter().enumerate() {
            let at = [k.at[0], k.at[1], k.z[0]];
            // Its foot against what lies under both its ends.
            if !matches!(row, "SpanParapet" | "TubeRampRail") {
                let gap = [0.1, 0.9].map(|t| { let p = mix(k.end(0), k.end(1), t); c.top(p, k.z[0] - 2.0, k.z[0] + 2.0).map(|g| k.z[0] - g.0) });
                if let [Some(a), Some(b)] = gap { let foot = if row == "MedianWall" { 0.35 } else { 0.0 }; let _ = foot; let mid = (a + b) / 2.0; if mid > 0.15 { out.push(Fault { what: "a barrier floats", of: of.clone(), street: usize::MAX, at, size: mid, long: 0.0 }) } }
            }
            // To its next one: a hand's breadth beside or above, or bent one way and back.
            let (l, r) = (next(i, 0, 0.7), next(i, 1, 0.7));
            for (e, o) in [(0, l), (1, r)] { if o.is_none() && !tails.iter().any(|t| dist(t.at, k.end(e)) < 2.6) {
                if let Some((_, d)) = next(i, e, 7.0) { out.push(Fault { what: "a hole in a barrier", of: of.clone(), street: usize::MAX, at, size: d, long: d }) }
            } }
            if let (Some((a, da)), Some((b, db))) = (l, r) {
                let look = |o: (usize, usize), far: usize| { let q = mine[o.0]; if o.1 == far { q.u } else { [-q.u[0], -q.u[1]] } };
                let (t1, t2) = (turn(look(a, 1), k.u), turn(k.u, look(b, 0)));
                if t1.abs() > 5.0 && t2.abs() > 5.0 && t1.signum() != t2.signum() { out.push(Fault { what: "a barrier waves", of: of.clone(), street: usize::MAX, at, size: t1.abs().min(t2.abs()), long: 0.0 }) }
                let up = (k.z[0] - mine[a.0].z[0], mine[b.0].z[0] - k.z[0]);
                if up.0.abs() > 0.2 && up.1.abs() > 0.2 && up.0.signum() != up.1.signum() { out.push(Fault { what: "a barrier waves", of: of.clone(), street: usize::MAX, at, size: 10.0 * up.0.abs().min(up.1.abs()), long: 0.0 }) }
                let _ = (da, db);
            }
        }
    }
    out
}

/// Painted lines that run across another street, and lane lines that jump sideways where two pieces of a street meet.
fn lines(c: &City, zebras: &[P]) -> Vec<Fault> {
    let key = |p: P| ((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64);
    let mut lies: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, s) in c.streets.iter().enumerate() { if s.kind != "service" { for i in 1..s.line.len() { let q = key(mix(s.p(i - 1), s.p(i), 0.5)); for x in -1..=1 { for y in -1..=1 { lies.entry((q.0 + x, q.1 + y)).or_default().push((k, i)) } } } } }
    let mut stripes: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    for p in zebras { let q = key(*p); for x in -1..=1 { for y in -1..=1 { stripes.entry((q.0 + x, q.1 + y)).or_default().push(*p) } } }
    let mut painted: Vec<usize> = (0..c.tris.len()).filter(|i| c.tris[*i].0 == LINES).collect();
    painted.sort_unstable_by_key(|i| c.tris[*i].1.map(|p| p.map(f32::to_bits)));
    let n = painted.len().div_ceil(200).max(1);
    all_cores(200, |part, out| for i in painted.iter().skip(part * n).take(n) {
        let t = c.tris[*i].1.map(|v| v.map(|x| x as f64));
        let m = [0, 1].map(|k| (t[0][k] + t[1][k] + t[2][k]) / 3.0);
        let z = (t[0][2] + t[1][2] + t[2][2]) / 3.0;
        let (a, b) = [(0, 1), (1, 2), (2, 0)].map(|(i, j)| ([t[i][0], t[i][1]], [t[j][0], t[j][1]])).into_iter().max_by(|x, y| dist(x.0, x.1).total_cmp(&dist(y.0, y.1))).unwrap();
        if dist(a, b) < 1.0 || stripes.get(&key(m)).into_iter().flatten().any(|q| dist(*q, m) < 12.0) { continue }
        let u = way(a, b);
        let on: Vec<(usize, f64, f64)> = lies.get(&key(m)).into_iter().flatten().filter_map(|(k, i)| {
            let s = &c.streets[*k];
            let (p, q) = (s.p(i - 1), s.p(*i));
            let (d, w) = (dist(p, q).max(1e-9), way(p, q));
            let s1 = (m[0] - p[0]) * w[0] + (m[1] - p[1]) * w[1];
            let off = ((m[0] - p[0]) * w[1] - (m[1] - p[1]) * w[0]).abs();
            let h = s.half[*i].min(s.half[i - 1]);
            (s1 > 0.0 && s1 < d && off < h - 0.6 && (s.line[*i][2] - z).abs() < 1.5).then_some((*k, (u[0] * w[0] + u[1] * w[1]).abs(), h))
        }).collect();
        // Along one street and across the lanes of another.
        if on.iter().any(|x| x.1 > 0.97) { if let Some(x) = on.iter().find(|x| x.1 < 0.8) { out.push(Fault { what: "a line runs through a junction", of: String::new(), street: x.0, at: [m[0], m[1], z], size: 1.0, long: 0.0 }) } }
    })
}

/// A track with a cutting of its own, `rails.json` of the map maker: the funicular. Somebody runs along it.
struct Rail { name: String, half: f64, line: Vec<[f64; 3]> }
/// How high it has to be over a track, also at the sides where one walks.
const OVER_RAIL: f64 = 2.6;
/// The stretches of a track where it is lower than that: from, to in metres along it, the least height and where.
fn low_over(c: &City, r: &Rail) -> Vec<(f64, f64, f64, P)> {
    let mut out: Vec<(f64, f64, f64, P)> = vec![];
    for (k, (p, u)) in even(&r.line, 0.5).into_iter().enumerate() {
        let s = k as f64 * 0.5;
        // The very first spot lies in the wall that ends the cutting.
        if k == 0 { continue }
        let n = ((r.half - 0.6) / 0.4) as i32;
        for y in -n..=n {
            let y = y as f64 * 0.4;
            let q = [p[0] - u[1] * y, p[1] + u[0] * y];
            // From the knee up: what lies lower is the track itself.
            let Some(h) = c.over_head(q, p[2] + 0.6).map(|z| z - p[2]).filter(|h| *h < OVER_RAIL) else { continue };
            match out.last_mut() { Some(l) if s - l.1 < 1.6 => { l.1 = s; if h < l.2 { l.2 = h; l.3 = q } } _ => out.push((s, s, h, q)) }
        }
    }
    out
}

/// Bus shelters nearer to a lane than `BESIDE` metres: a car that keeps to its lane by a hand sticks in them.
fn shelters(c: &City) -> (usize, Vec<(f64, P)>) {
    const BESIDE: f64 = 1.5;
    let all: Vec<&Copy> = c.copies.iter().filter(|x| c.names[x.part as usize] == "BusStop").collect();
    let mut near: Vec<f64> = vec![f64::MAX; all.len()];
    for s in &c.streets { for i in 1..s.line.len() {
        let (a, b, half) = (s.p(i - 1), s.p(i), s.half[i - 1].max(s.half[i]));
        for (x, n) in all.iter().zip(&mut near) {
            if (x.at[0] - a[0]).abs().max((x.at[1] - a[1]).abs()) > 30.0 { continue }
            let q = x.corners();
            for k in 0..4 { for t in [0.0, 0.25, 0.5, 0.75] {
                let p = mix(q[k], q[(k + 1) % 4], t);
                let u = way(a, b);
                let t = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1]).clamp(0.0, dist(a, b));
                *n = n.min(dist(p, [a[0] + u[0] * t, a[1] + u[1] * t]) - half);
            } }
        }
    } }
    let mut bad: Vec<(f64, P)> = near.iter().zip(&all).filter(|(n, _)| **n < BESIDE - 0.05).map(|(n, x)| (*n, x.at)).collect();
    bad.sort_by(|a, b| a.0.total_cmp(&b.0));
    (all.len(), bad)
}

/// Can one step out of the cutting of a track on to the land near its begin and near its end? `land`: the ground as it would be without the cutting.
fn open_ends(r: &Rail, land: &dyn Fn(P) -> f64) -> [bool; 2] {
    const STEP: f64 = 0.45;
    const NEAR: f64 = 60.0;
    let l = even(&r.line, 0.5);
    let long = l.len() as f64 * 0.5;
    let out = |from: f64, to: f64| l.iter().enumerate().filter(|(k, _)| (from..=to).contains(&(*k as f64 * 0.5))).filter(|(_, (p, _))| (land([p[0], p[1]]) - p[2]).abs() < STEP).count() > 1;
    [out(0.0, NEAR), out(long - NEAR, long)]
}

/// What stands of the ways under the street: of the plan's nets, pieces, stairs and doors into metro halls, how many there are and how many are missing.
#[derive(Debug, Default, PartialEq)]
struct Under { nets: [usize; 2], pieces: [usize; 2], stairs: [usize; 2], doors: [usize; 2], torn: Vec<String> }
/// `stands`: is there a piece of this name so many metres from this spot? Half a metre, and as far as main.rs moves the red M of a stair that a hall hides.
/// A net without any piece was not laid, one with only some of them is torn.
fn under(nets: &Value, stands: &dyn Fn(&str, P, f64) -> bool) -> Under {
    let mut u = Under::default();
    let n = |v: &Value| v.as_f64().expect("a number");
    for net in nets.as_array().expect("UnderpassPlaces.json").iter().filter(|x| x["mouths"].as_array().is_some_and(|m| !m.is_empty())) {
        // Metres from the middle of the map, as osm.rs has them.
        let o = [(n(&net["lon"]) - 49.8425) * 84931.25, (n(&net["lat"]) - 40.37) * 111041.76];
        let all: Vec<(&str, P, bool)> = net["pieces"].as_array().expect("pieces").iter().map(|p| { let (name, at) = (p[0].as_str().expect("a name"), [o[0] + n(&p[1]), o[1] + n(&p[2])]); (name, at, stands(name, at, if name.ends_with("SignMetro") { 13.5 } else { 0.5 })) }).collect();
        let add = |to: &mut [usize; 2], of: &str| for p in all.iter().filter(|p| p.0.contains(of)) { to[0] += 1; to[1] += !p.2 as usize };
        add(&mut u.doors, "DoorToHall");
        let lost = all.iter().filter(|p| !p.2).count();
        u.nets[0] += 1;
        if lost == all.len() { u.nets[1] += 1; continue }
        add(&mut u.pieces, "");
        add(&mut u.stairs, "Mouth");
        if lost > 0 { u.torn.push(format!("{} ({lost} of {} pieces gone)", net["name"].as_str().or(net["id"].as_str()).unwrap_or("?"), all.len())) }
    }
    u
}
/// The same for a finished city.
fn under_city(city: &Path, art: &Path, doc: &Value) -> Under {
    let file = art.join("spans/UnderpassPlaces.json");
    let nets: Value = std::fs::read(&file).map_err(|e| e.to_string()).and_then(|b| serde_json::from_slice(&b).map_err(|e| e.to_string())).unwrap_or_else(|e| stop(&format!("{} cannot be read: {e}", file.display())));
    let raw = std::fs::read(city.join("copies.bin")).expect("copies.bin");
    let cell = |p: P| (p[0].floor() as i64, p[1].floor() as i64);
    let mut have: HashMap<(String, i64, i64), Vec<P>> = HashMap::new();
    for c in doc["copies"].as_array().expect("copies") {
        let Some(name) = c["part"].as_str().and_then(|p| p.strip_prefix("Under")) else { continue };
        let (first, many) = (c["first"].as_u64().expect("first") as usize, c["count"].as_u64().expect("count") as usize);
        for k in first..first + many {
            let v = |i: usize| f32::from_le_bytes(raw[48 * k + 4 * i..48 * k + 4 * i + 4].try_into().unwrap()) as f64;
            let p = [v(0), v(1)];
            let q = cell(p);
            have.entry((name.to_string(), q.0, q.1)).or_default().push(p);
        }
    }
    under(&nets, &|name, p, near| { let (q, k) = (cell(p), near.ceil() as i64); (-k..=k).any(|x| (-k..=k).any(|y| have.get(&(name.to_string(), q.0 + x, q.1 + y)).is_some_and(|v| v.iter().any(|h| dist(*h, p) < near)))) })
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    // Only how the streets lie, before anything is built on them.
    if a.get(1).is_some_and(|x| x == "streets") { let doc: Value = serde_json::from_slice(&std::fs::read(&a[2]).expect("the streets")).expect("JSON"); kerbs(&City::new(streets(&doc), vec![], vec![], vec![])); return }
    if a.len() < 3 { eprintln!("roads <city folder> <art folder> [limits.json]"); std::process::exit(2) }
    let start = std::time::Instant::now();
    let doc: Value = serde_json::from_slice(&std::fs::read(Path::new(&a[1]).join("city.json")).expect("city.json")).expect("city.json as JSON");
    let u = under_city(Path::new(&a[1]), Path::new(&a[2]), &doc);
    println!("under the street: {} of {} nets of ways stand; of those {} of {} pieces and {} of {} stairs; {} of {} doors into metro halls", u.nets[0] - u.nets[1], u.nets[0], u.pieces[0] - u.pieces[1], u.pieces[0], u.stairs[0] - u.stairs[1], u.stairs[0], u.doors[0] - u.doors[1], u.doors[0]);
    if !u.torn.is_empty() { println!("torn: {}", u.torn.join(", ")) }
    let c = City::read(Path::new(&a[1]), Path::new(&a[2]));
    if let Ok(at) = std::env::var("ROADS_AT") { for q in at.split(';') { let v: Vec<f64> = q.split(',').map(|x| x.parse().unwrap()).collect(); println!("AT {v:?}"); for (k, t) in &c.tris { let s = |a: usize, b: usize| (t[b][0] as f64 - t[a][0] as f64) * (v[1] - t[a][1] as f64) - (t[b][1] as f64 - t[a][1] as f64) * (v[0] - t[a][0] as f64); let (x, y, z) = (s(0, 1), s(1, 2), s(2, 0)); if x > 0.0 && y > 0.0 && z > 0.0 || x < 0.0 && y < 0.0 && z < 0.0 { println!("  {k} {:.2?}", t.map(|p| [p[0] as f64 - v[0], p[1] as f64 - v[1], p[2] as f64])) } } } return }
    if let Ok(places) = std::env::var("ROADS_DRAW") { draw(&c, &places); return }
    println!("{} streets, {} triangles and {} things on and beside their lanes ({:.0} s)", c.streets.len(), c.tris.len(), c.copies.len(), start.elapsed().as_secs_f64());
    let mut all = all_cores(c.streets.len(), |k, out| {
        let s = &c.streets[k];
        widths(&c, k, out);
        let half = s.half.iter().copied().fold(f64::MAX, f64::min);
        let mut done: Vec<f64> = vec![];
        for along in [true, false] { for share in s.lanes_of(along, half) {
            let share_signed = if along { share } else { -share };
            // The same line the other way round has the same faults.
            if done.iter().any(|d| (d - share_signed).abs() < 0.01) { continue }
            done.push(share_signed);
            drive(&c, k, &s.lane(along, share), false, out);
        } }
    });
    let meet = arms(&c);
    all.extend(all_cores(meet.len(), |k, out| junction(&c, &meet[k], out)));
    all.extend(barriers(&c));
    all.extend(lines(&c, &doc["crossings"].as_array().unwrap().iter().map(|p| [p[0].as_f64().unwrap(), p[1].as_f64().unwrap()]).collect::<Vec<_>>()));
    // Streets the map maker moved off their line on the map, so that a flyover beside them does not hang in their lanes: no fault, but their number may not grow unseen.
    let off = std::fs::read(Path::new(&a[1]).join("aside.json")).map_err(|e| e.to_string()).and_then(|b| serde_json::from_slice::<Vec<Value>>(&b).map_err(|e| e.to_string())).unwrap_or_else(|e| stop(&format!("{}/aside.json cannot be read: {e}", a[1])));
    for x in off {
        let n = |k: &str| x[k].as_f64().expect("aside.json");
        all.push(Fault { what: "moved off its line", of: String::new(), street: n("street") as usize, at: [n("x"), n("y"), n("z")], size: n("by"), long: n("long") });
    }
    // Which street a barrier stands at.
    let key = |p: P| ((p[0] / 30.0).floor() as i64, (p[1] / 30.0).floor() as i64);
    let mut by: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, s) in c.streets.iter().enumerate() { for i in 0..s.line.len() { by.entry(key(s.p(i))).or_default().push((k, i)) } }
    for f in all.iter_mut().filter(|f| f.street == usize::MAX) {
        let p = [f.at[0], f.at[1]];
        let q = key(p);
        f.street = (-1..=1).flat_map(|x| (-1..=1).map(move |y| (q.0 + x, q.1 + y))).filter_map(|k| by.get(&k)).flatten().min_by(|a, b| dist(c.streets[a.0].p(a.1), p).total_cmp(&dist(c.streets[b.0].p(b.1), p))).map_or(0, |x| x.0);
    }
    // On the ground, on a bridge or below it.
    let raw = std::fs::read(Path::new(&a[1]).join("ground.bin")).expect("ground.bin");
    let g = |i: usize| f32::from_le_bytes(raw[4 * i..4 * i + 4].try_into().unwrap()) as f64;
    let (x0, y0, step, nx) = (g(0), g(1), g(2), g(3) as usize);
    let land = |p: [f64; 3]| { let (x, y) = ((p[0] - x0) / step, (p[1] - y0) / step); let (i, j) = (x as usize, y as usize); let (s, t) = (x.fract(), y.fract()); let h = |i: usize, j: usize| { let k = 4 + j * nx + i; if 4 * k + 4 <= raw.len() { g(k) } else { 0.0 } }; (h(i, j) * (1.0 - s) + h(i + 1, j) * s) * (1.0 - t) + (h(i, j + 1) * (1.0 - s) + h(i + 1, j + 1) * s) * t };
    // One place is one place, however many lanes find it: the worst of each kind within 12 m.
    all.sort_by(|a, b| (b.size * (1.0 + b.long)).total_cmp(&(a.size * (1.0 + a.long))).then(a.at[0].total_cmp(&b.at[0])).then(a.at[1].total_cmp(&b.at[1])).then_with(|| (a.what, &a.of, a.street).cmp(&(b.what, &b.of, b.street))));
    let mut seen: HashMap<(&str, i64, i64), Vec<[f64; 3]>> = HashMap::new();
    let mut places: Vec<(Fault, usize)> = vec![];
    for f in all {
        let k = ((f.at[0] / 12.0).floor() as i64, (f.at[1] / 12.0).floor() as i64);
        if (-1..=1).any(|x| (-1..=1).any(|y| seen.get(&(f.what, k.0 + x, k.1 + y)).into_iter().flatten().any(|q| dist([q[0], q[1]], [f.at[0], f.at[1]]) < 12.0 && (q[2] - f.at[2]).abs() < 3.0))) { continue }
        seen.entry((f.what, k.0, k.1)).or_default().push(f.at);
        let up = f.at[2] - land(f.at);
        places.push((f, if up > 0.6 { 1 } else if up < -0.6 { 2 } else { 0 }));
    }
    let mut table: BTreeMap<&str, ([usize; 6], f64)> = BTreeMap::new();
    let mut what: BTreeMap<(&str, String), usize> = BTreeMap::new();
    for (f, up) in &places { let e = table.entry(f.what).or_default(); e.0[c.streets[f.street].class()] += 1; e.0[3 + up] += 1; e.1 += f.long; if !f.of.is_empty() { *what.entry((f.what, f.of.clone())).or_default() += 1 } }
    let km: [f64; 3] = std::array::from_fn(|k| c.streets.iter().filter(|s| s.class() == k).map(|s| (1..s.line.len()).map(|i| dist(s.p(i - 1), s.p(i))).sum::<f64>()).sum::<f64>() / 1000.0);
    println!("places by fault: avenues ({:.0} km), streets ({:.0} km), yard ways ({:.0} km); on the ground, on bridges and ramps up, in tunnels and ramps down; metres", km[0], km[1], km[2]);
    for (k, (n, m)) in &table { println!("  {k:32} {:6} {:6} {:6} | {:6} {:5} {:5} | {m:.0} m", n[0], n[1], n[2], n[3], n[4], n[5]) }
    let mut of: Vec<_> = what.into_iter().collect();
    of.sort_by(|a, b| a.0 .0.cmp(b.0 .0).then(b.1.cmp(&a.1)));
    for k in table.keys() { let l: Vec<String> = of.iter().filter(|x| x.0 .0 == *k).take(16).map(|x| format!("{} {}", x.0 .1, x.1)).collect(); if !l.is_empty() { println!("  {k}: {}", l.join(", ")) } }
    // The worst: what stops a car on a big road comes first.
    let weight = |f: &Fault| [4.0, 2.0, 0.6][c.streets[f.street].class()] * match f.what { "in the way" => 6.0, "hole" => 6.0, "step" => 10.0 * f.size.min(1.0), "in the way of a turn" | "hole in a junction" => 3.0, "low" => 2.0 * f.size, "step at speed" => 8.0 * f.size.min(1.0), "leans at speed" => f.size / 16.0, "bump at speed" => f.size / 6.0, "kink" => f.size / 8.0, "narrow" => f.size, "width jumps" => f.size / 2.0, "no asphalt" | "no asphalt in a junction" => 1.0, "leans" => f.size / 12.0, _ => 0.7 } * (1.0 + (f.long / 20.0).min(2.0));
    let tell = |f: &Fault| format!("{:.0} {:.0} {:.1}: {}{} {:.2}, {:.0} m, '{}' ({})", f.at[0], f.at[1], f.at[2], f.what, if f.of.is_empty() { String::new() } else { format!(" ({})", f.of) }, f.size, f.long, c.streets[f.street].name, c.streets[f.street].kind);
    let mut order: Vec<&Fault> = places.iter().map(|x| &x.0).collect();
    order.sort_by(|a, b| weight(b).total_cmp(&weight(a)));
    let mut told: Vec<P> = vec![];
    println!("the 30 worst places:");
    for f in &order { let p = [f.at[0], f.at[1]]; if told.iter().any(|q| dist(*q, p) < 60.0) { continue } told.push(p); println!("  {}", tell(f)); if told.len() == 30 { break } }
    if let Ok(v) = std::env::var("ROADS_AT") { let v: Vec<f64> = v.split_whitespace().filter_map(|x| x.parse().ok()).collect(); for f in &order { if dist([v[0], v[1]], [f.at[0], f.at[1]]) < v[2] { println!("AT {}", tell(f)) } } }
    if let Ok(file) = std::env::var("ROADS_ALL") { std::fs::write(file, order.iter().map(|f| tell(f) + "\n").collect::<String>()).expect("write the list") }
    println!("roads looked at in {:.0} s", start.elapsed().as_secs_f64());
    let mut bad = false;
    let mut kerbs = kerbs(&c);
    let r = rows(&c);
    let km = (r.metres / 1000.0).max(0.001);
    let mut numbers = vec![("off its line, 95 of 100, in cm", r.off.get(r.off.len() / 20).map_or(0.0, |x| x.0 * 100.0)), ("off its line at most, in cm", r.off.first().map_or(0.0, |x| x.0 * 100.0)), ("turns over 3 degrees", r.turns.len() as f64),
        ("changes of kind in a km", r.changes.len() as f64 / km), ("shorter than 30 m", r.short.len() as f64), ("loose ends", r.loose.len() as f64), ("crossed", r.crossed.len() as f64)];
    numbers.append(&mut kerbs);
    println!("separators and rails: {km:.1} km in {} rows; {}", r.rows, numbers[..7].iter().map(|(k, v)| format!("{k}: {v:.1}")).collect::<Vec<_>>().join("; "));
    let some = |v: Vec<P>| v.iter().take(8).map(|p| format!("{:.0} {:.0}", p[0], p[1])).collect::<Vec<_>>().join(", ");
    println!("  most off its line at {}; turns at {}; short at {}; loose at {}; crossed at {}", some(r.off.iter().map(|x| x.1).collect()), some(r.turns.iter().map(|x| x.1).collect()), some(r.short.iter().map(|x| x.1).collect()), some(r.loose.clone()), some(r.crossed.clone()));
    if let Ok(f) = std::env::var("ROADS_ROWS") {
        let v = |x: &[(f64, P)]| x.iter().map(|x| [x.0, x.1[0], x.1[1]]).collect::<Vec<_>>();
        let w = |x: &[P]| x.iter().map(|x| [0.0, x[0], x[1]]).collect::<Vec<_>>();
        std::fs::write(f, serde_json::json!({ "off": v(&r.off[..r.off.len() / 10]), "turns": v(&r.turns), "changes": w(&r.changes), "short": v(&r.short), "loose": w(&r.loose), "crossed": w(&r.crossed) }).to_string()).expect("the rows");
    }
    if let Some(l) = a.get(3) {
        let most: Value = serde_json::from_slice(&std::fs::read(l).expect("the limits")).expect("the limits as JSON");
        for (k, v) in numbers { match most["separators"][k].as_f64() { None => { bad = true; println!("FAIL roads: the limits say nothing about separators {k}") } Some(may) if v > may => { bad = true; println!("FAIL roads: separators {k}: {v:.1}, {may} are allowed") } _ => () } }
        if r.rows == 0 { bad = true; println!("FAIL roads: there is no separator at all") }
    }
    let (all, near) = shelters(&c);
    println!("bus shelters: {all}, {} of them nearer than 1.5 m to a lane{}", near.len(), near.iter().take(6).map(|n| format!(", {:.1} m at {:.0} {:.0}", n.0, n.1[0], n.1[1])).collect::<String>());
    if !near.is_empty() || all == 0 { bad = true; println!("FAIL roads: {} of {all} bus shelters stand too near to a lane", near.len()) }
    if c.rails.is_empty() { bad = true; println!("FAIL roads: no track to look at, rails.json is empty") }
    for r in &c.rails {
        let low = low_over(&c, r);
        println!("over the track of the {}: {} places lower than {OVER_RAIL} m, {:.0} m of {:.0}", r.name, low.len(), low.iter().map(|l| l.1 - l.0 + 0.5).sum::<f64>(), r.line.windows(2).map(|w| dist([w[0][0], w[0][1]], [w[1][0], w[1][1]])).sum::<f64>());
        for (open, end) in open_ends(r, &|p| land([p[0], p[1], 0.0])).into_iter().zip(["begin", "end"]) { if !open { bad = true; println!("FAIL roads: nobody gets out of the cutting of the {} near its {end}", r.name) } }
        for l in &low { bad = true; println!("FAIL roads: only {:.2} m over the track of the {} at {:.0} {:.0}, from {:.0} to {:.0} m along it", l.2, r.name, l.3[0], l.3[1], l.0, l.1) }
    }
    if !u.torn.is_empty() { bad = true; println!("FAIL roads: {} torn ways under the street", u.torn.len()) }
    if u.doors[1] > 0 || u.doors[0] == 0 { bad = true; println!("FAIL roads: {} of {} doors into metro halls are missing", u.doors[1], u.doors[0]) }
    if let Some(l) = a.get(3) {
        let most: Value = serde_json::from_slice(&std::fs::read(l).expect("the limits")).expect("the limits as JSON");
        let may = most["ways under the street not built"].as_u64().unwrap_or(0);
        if u.nets[1] as u64 > may { bad = true; println!("FAIL roads: {} nets of ways under the street are not built, {may} are allowed", u.nets[1]) }
        // The fast roads each have limits of their own, by the name of their class.
        for class in ["motorway", "trunk", "primary"] {
            let mut n: BTreeMap<&str, u64> = BTreeMap::new();
            for (f, _) in &places { if c.streets[f.street].kind.trim_end_matches("_link") == class { *n.entry(f.what).or_default() += 1 } }
            println!("{class}: {}", n.iter().map(|(k, n)| format!("{k} {n}")).collect::<Vec<_>>().join(", "));
            let Some(may) = most[class].as_object() else { bad = true; println!("FAIL roads: the limits say nothing about a {class}"); continue };
            for (k, now) in &n { let may = may.get(*k).and_then(|v| v.as_u64()).unwrap_or(0); if *now > may { bad = true; println!("FAIL roads: {k} at {now} places on a {class}, {may} are allowed") } }
        }
        for (k, (n, _)) in &table { if k.ends_with("at speed") { continue } let (now, may) = (n[..3].iter().sum::<usize>() as u64, most[*k].as_u64().unwrap_or(0)); if now > may { bad = true; println!("FAIL roads: {k} at {now} places, {may} are allowed") } }
    }
    println!("{}", if bad { "ROADS BAD" } else { "ROADS OK" });
    if bad { std::process::exit(1) }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn flat(k: u8, a: P, b: P, z: [f64; 2]) -> Vec<Tri> {
        let q = |x: f64, y: f64, z: f64| [x as f32, y as f32, z as f32];
        vec![(k, [q(a[0], a[1], z[0]), q(b[0], a[1], z[1]), q(b[0], b[1], z[1])]), (k, [q(a[0], a[1], z[0]), q(b[0], b[1], z[1]), q(a[0], b[1], z[0])])]
    }
    fn street(line: Vec<[f64; 3]>, half: f64, one_way: i64) -> Street { Street { name: "A".into(), kind: "residential".into(), lanes: 2, one_way, half: vec![half; line.len()], line } }
    fn along(from: f64, to: f64) -> Vec<[f64; 3]> { (0..=((to - from) / 5.0) as usize).map(|i| [from + 5.0 * i as f64, 0.0, 0.0]).collect() }
    fn found(c: &City) -> Vec<&'static str> {
        let mut out = vec![];
        widths(c, 0, &mut out);
        for along in [true, false] { for s in c.streets[0].lanes_of(along, c.streets[0].half[0]) { drive(c, 0, &c.streets[0].lane(along, s), false, &mut out) } }
        let mut k: Vec<_> = out.iter().map(|f| f.what).collect();
        k.sort_unstable(); k.dedup(); k
    }
    #[test]
    fn a_strip_between_two_halves_that_wobbles_is_seen() {
        let half = |back: bool, f: &dyn Fn(f64) -> f64| { let mut l: Vec<[f64; 3]> = (0..=40).map(|i| { let x = 5.0 * i as f64; [x, if back { 7.0 + f(x) } else { 0.0 }, 0.0] }).collect(); if back { l.reverse() } Street { kind: "primary".into(), ..street(l, 3.0, 1) } };
        let look = |f: &dyn Fn(f64) -> f64| strips(&City::new(vec![half(false, &|_| 0.0), half(true, f)], flat(ROAD, [-5.0, -3.0], [205.0, 3.0], [0.0, 0.0]), vec![], vec![]));
        let (long, off, turns, wide) = look(&|_| 0.0);
        assert!((long - 400.0).abs() < 1.0 && off[0].0 < 1e-6 && turns.is_empty() && wide[0].0 < 1e-6, "{long} {} {} {}", off[0].0, turns.len(), wide[0].0);
        let (_, off, turns, wide) = look(&|x| if (x / 20.0) as i32 % 2 == 0 { 0.0 } else { 0.6 });
        assert!(off[off.len() / 20].0 > 0.1 && turns.len() > 5 && wide[wide.len() / 20].0 > 0.1);
    }
    /// Pieces of 4 m along a line, as the map maker lays them.
    fn row(l: &[P]) -> Vec<Copy> { l.windows(2).map(|w| Copy { part: 0, at: mix(w[0], w[1], 0.5), u: way(w[0], w[1]), x: [-dist(w[0], w[1]) / 2.0, dist(w[0], w[1]) / 2.0], y: [-0.3, 0.3], z: [0.0, 0.8] }).collect() }
    #[test]
    fn a_row_that_wobbles_breaks_off_or_crosses_another_is_seen() {
        let look = |c: Vec<Copy>| rows(&City::new(vec![street(along(0.0, 200.0), 3.0, 0)], flat(ROAD, [-5.0, -3.0], [205.0, 3.0], [0.0, 0.0]), c, vec!["CrashWall".into(), "MedianWall".into()]));
        let line = |f: &dyn Fn(f64) -> f64| (0..=40).map(|k| [4.0 * k as f64, 5.0 + f(4.0 * k as f64)]).collect::<Vec<P>>();
        let straight = look(row(&line(&|_| 0.0)));
        assert!(straight.rows == 1 && straight.off[0].0 < 1e-6 && straight.turns.is_empty() && straight.short.is_empty() && straight.loose.len() == 2);
        // A bend of 80 m radius is a bend and no wobble.
        let bend = look(row(&(0..=40).map(|k| { let t = k as f64 * 0.05; [80.0 * t.sin(), 80.0 - 80.0 * t.cos()] }).collect::<Vec<P>>()));
        assert!(bend.off[0].0 < 0.05 && bend.turns.is_empty(), "{} {:?}", bend.off[0].0, bend.turns);
        let drunk = look(row(&line(&|x| if (x / 8.0) as i32 % 2 == 0 { 0.0 } else { 0.4 })));
        assert!(drunk.off[drunk.off.len() / 20].0 > 0.15 && drunk.turns.len() > 10);
        let mut two = row(&line(&|_| 0.0));
        for k in &mut two[20..] { k.part = 1 }
        two.extend(row(&[[62.0, 3.0], [62.0, 7.0]]));
        let two = look(two);
        assert_eq!([two.rows, two.changes.len(), two.short.len(), two.crossed.len()], [3, 1, 1, 1]);
        // A filled strip that is shut at one end by a wall across.
        let mut shut = row(&line(&|_| 0.0));
        shut.extend(row(&[[160.0, 5.0], [160.0, 7.0]]));
        for k in &mut shut { k.part = 1 }
        let shut = look(shut);
        assert_eq!([shut.rows, shut.turns.len(), shut.loose.len()], [1, 0, 1]);
    }
    #[test]
    fn a_shelter_keeps_off_the_lanes_with_all_its_front() {
        let shelter = |y: f64, turn: f64| Copy { part: 0, at: [30.0, y], u: [turn.cos(), turn.sin()], x: [-2.0, 2.0], y: [-0.7, 0.7], z: [0.0, 2.4] };
        let near = |c: Copy| shelters(&City::new(vec![street(along(0.0, 60.0), 3.0, 0)], flat(ROAD, [-5.0, -3.0], [65.0, 3.0], [0.0, 0.0]), vec![c], vec!["BusStop".into()])).1.len();
        assert_eq!([near(shelter(5.3, 0.0)), near(shelter(5.0, 0.0)), near(shelter(5.3, 0.3)), near(shelter(-5.0, 0.0))], [0, 1, 1, 1]);
    }
    #[test]
    fn a_good_street_has_no_fault() {
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0)], flat(ROAD, [-5.0, -3.0], [65.0, 3.0], [0.0, 0.0]), vec![], vec![]);
        assert_eq!(found(&c), Vec::<&str>::new());
    }
    #[test]
    fn what_stands_in_a_lane_is_found_and_what_hangs_over_it_is_not() {
        let road = flat(ROAD, [-5.0, -3.0], [65.0, 3.0], [0.0, 0.0]);
        let wall = |lo: f32, hi: f32| (HOUSE, [[30.0f32, 1.0, lo], [30.0, 2.0, lo], [30.0, 1.5, hi]]);
        let with = |t: Tri| City::new(vec![street(along(0.0, 60.0), 3.0, 0)], [road.clone(), vec![t]].concat(), vec![], vec![]);
        assert_eq!(found(&with(wall(0.0, 1.0))), ["in the way"]);
        assert_eq!(found(&with(wall(2.0, 3.0))), Vec::<&str>::new());
        let lamp = Copy { part: 0, at: [30.0, -1.5], u: [1.0, 0.0], x: [-0.2, 0.2], y: [-0.2, 0.2], z: [0.0, 6.0] };
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0)], road.clone(), vec![lamp], vec!["LampOne".into()]);
        assert_eq!(found(&c), ["in the way"]);
    }
    #[test]
    fn a_fast_road_may_have_less_of_all_and_lean_only_into_a_bend() {
        // The ground as a height over x and y, in squares of 5 m.
        let city = |kind: &str, line: Vec<[f64; 3]>, high: &dyn Fn(f64, f64) -> f64| {
            let v = |x: f64, y: f64| [x as f32, y as f32, high(x, y) as f32];
            let tris = (-2..34).flat_map(|i| (-6..34).map(move |j| (i as f64 * 5.0, j as f64 * 5.0))).flat_map(|(x, y)| [(ROAD, [v(x, y), v(x + 5.0, y), v(x + 5.0, y + 5.0)]), (ROAD, [v(x, y), v(x + 5.0, y + 5.0), v(x, y + 5.0)])]).collect();
            let mut s = street(line.into_iter().map(|p| [p[0], p[1], high(p[0], p[1])]).collect(), 3.0, 1);
            s.kind = kind.into();
            City::new(vec![s], tris, vec![], vec![])
        };
        let speed = |c: &City| { let mut f = found(c); f.retain(|w| w.ends_with("at speed")); f.sort_unstable(); f.dedup(); f };
        let ahead = || along(0.0, 150.0);
        assert_eq!(speed(&city("trunk", ahead(), &|_, y| y * 0.07)), ["leans at speed"]);
        assert_eq!(speed(&city("trunk", ahead(), &|_, y| y * 0.05)), Vec::<&str>::new());
        assert_eq!(speed(&city("residential", ahead(), &|_, y| y * 0.07)), Vec::<&str>::new());
        // Over a top, up and down with 2.5 %: softer it is no bump.
        assert_eq!(speed(&city("primary_link", ahead(), &|x, _| -(x - 75.0).abs() * 0.025)), ["bump at speed"]);
        assert_eq!(speed(&city("primary_link", ahead(), &|x, _| -(x - 75.0).abs() * 0.01)), Vec::<&str>::new());
        // A bend to the left of 100 m radius: 8 % down to its inside is right, to its outside wrong.
        let bend = || (0..=26).map(|i| { let a = i as f64 * 0.05; [100.0 * a.sin(), 100.0 - 100.0 * a.cos(), 0.0] }).collect::<Vec<_>>();
        let out = |x: f64, y: f64| x.hypot(y - 100.0) - 100.0;
        assert!(!speed(&city("motorway", bend(), &|x, y| out(x, y) * 0.08)).contains(&"leans at speed"));
        assert!(speed(&city("motorway", bend(), &|x, y| -out(x, y) * 0.08)).contains(&"leans at speed"));
    }
    #[test]
    fn a_step_a_kink_a_hole_and_a_low_road_are_found() {
        let half = |a: [f64; 2], b: [f64; 2]| City::new(vec![street(along(0.0, 60.0), 3.0, 0)], [flat(ROAD, [-5.0, -3.0], [30.2, 3.0], a), flat(ROAD, [30.2, -3.0], [65.0, 3.0], b)].concat(), vec![], vec![]);
        assert_eq!(found(&half([0.0, 0.0], [0.15, 0.15])), ["step"]);
        assert_eq!(found(&half([0.0, 0.0], [0.05, 0.05])), Vec::<&str>::new());
        assert!(found(&half([0.0, 0.0], [0.0, 5.0])).contains(&"kink"));
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0)], [flat(ROAD, [-5.0, -3.0], [30.0, 3.0], [0.0; 2]), flat(ROAD, [31.0, -3.0], [65.0, 3.0], [0.0; 2])].concat(), vec![], vec![]);
        assert_eq!(found(&c), ["hole"]);
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0)], [flat(ROAD, [-5.0, -3.0], [65.0, 3.0], [0.0; 2]), flat(ROAD, [20.0, -9.0], [26.0, 9.0], [4.0; 2])].concat(), vec![], vec![]);
        assert_eq!(found(&c), ["low"]);
    }
    #[test]
    fn a_narrow_street_is_found_by_its_asphalt() {
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0)], [flat(ROAD, [-5.0, -3.0], [65.0, 1.8], [0.0; 2]), flat(PAVE, [-5.0, 1.8], [65.0, 5.0], [0.12; 2])].concat(), vec![], vec![]);
        assert!(found(&c).contains(&"narrow"));
    }
    #[test]
    fn a_kerb_that_jumps_where_two_pieces_meet_is_found() {
        let c = City::new(vec![street(along(0.0, 60.0), 3.0, 0), street(along(60.0, 120.0), 4.5, 0)], flat(ROAD, [-5.0, -5.0], [125.0, 5.0], [0.0; 2]), vec![], vec![]);
        let mut out = vec![];
        for a in arms(&c) { junction(&c, &a, &mut out) }
        assert_eq!(out.iter().map(|f| f.what).collect::<Vec<_>>(), ["width jumps"]);
    }
    /// Three surfaces 4 mm over each other: which one counted hung on the order in which the tiles came.
    #[test]
    fn the_order_of_the_triangles_changes_nothing() {
        let all: Vec<Vec<Tri>> = [(ROAD, 0.0), (GROUND, 0.004), (PAVE, 0.008)].iter().map(|(k, z)| flat(*k, [0.0, 0.0], [8.0, 8.0], [*z, *z])).collect();
        let look = |order: [usize; 3]| City::new(vec![], order.iter().flat_map(|i| all[*i].clone()).collect(), vec![], vec![]).top([3.3, 2.1], -1.0, 1.0);
        let first = look([0, 1, 2]);
        for order in [[0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]] { assert_eq!(look(order), first, "{order:?}") }
        assert_eq!(all_cores(500, |i, out| out.push(i)), (0..500).collect::<Vec<_>>());
    }
    #[test]
    fn without_what_the_map_maker_kept_there_is_no_answer() {
        assert!(kept(Path::new("/nowhere")).expect_err("no roadside.bin, and it goes on").contains("/nowhere/roadside.bin"));
    }
    #[test]
    fn a_model_file_that_is_missing_is_named() {
        let why = boxes(Path::new("/nowhere")).expect_err("no models, and it goes on");
        assert!(why.contains("/nowhere/astra/Bays.glb"), "{why}");
        assert!(near::of_a_house(Path::new("/nowhere")).is_err());
    }
    #[test]
    fn a_way_under_the_street_without_its_hall_door_is_torn_and_one_not_laid_is_counted() {
        let net = |lat: f64| serde_json::json!({ "id": "a", "name": "A", "lat": lat, "lon": 49.8425, "mouths": [{}], "pieces": [["PaleMouth", 0.0, 0.0, 0.0], ["PalePassage", 5.0, 0.0, -4.0], ["PaleDoorToHall", 9.0, 0.0, -4.0]] });
        let nets = serde_json::json!([net(40.37), net(40.38)]);
        let first = |p: P| p[1] < 1.0;
        let whole = under(&nets, &|_, p, _| first(p));
        assert_eq!((whole.nets, whole.pieces, whole.stairs, whole.torn.len()), ([2, 1], [3, 0], [1, 0], 0));
        assert_eq!(whole.doors, [2, 1], "the door of a net that was not laid is missing too");
        let torn = under(&nets, &|n, p, _| first(p) && n != "PaleDoorToHall");
        assert_eq!((torn.pieces, torn.stairs, torn.doors, torn.torn.len()), ([3, 1], [1, 0], [2, 2], 1));
    }
    /// 29 Dec 2026: the M of five stairs stepped out from behind their halls, and the finished map was called torn.
    #[test]
    fn a_red_m_that_moved_is_not_a_torn_way_but_one_that_is_gone_is() {
        let nets = serde_json::json!([{ "id": "a", "name": "A", "lat": 40.37, "lon": 49.8425, "mouths": [{}], "pieces": [["PaleMouth", 0.0, 0.0, 0.0], ["SignMetro", 2.0, 0.0, 0.0]] }]);
        let at = |x: f64| move |n: &str, p: P, near: f64| dist(p, [if n == "SignMetro" { x } else { 0.0 }, 0.0]) < near;
        assert_eq!(under(&nets, &at(13.0)).torn.len(), 0, "eleven metres on");
        assert_eq!(under(&nets, &at(40.0)).torn.len(), 1, "gone");
    }
    /// Heydar Aliyev Avenue at (4593, 4628): a sliver of pavement beside the lane lay "under the wheel" of every car that came along in line with it.
    #[test]
    fn a_sliver_lies_only_where_it_is() {
        let sliver = [[0.0f32, 0.0, 15.5], [0.5, 0.0, 15.5], [0.25, 0.00001, 15.5]];
        assert!(over([0.3, 0.0], &sliver).is_some());
        assert_eq!(over([1.6, 0.0], &sliver), None, "it is 1.1 m away");
        // A seam between two is still no hole.
        let half = [[0.0f32, 0.0, 1.0], [5.0, 0.0, 1.0], [0.0, 5.0, 1.0]];
        assert!(over([2.0, -0.003], &half).is_some() && over([2.5, 2.503], &half).is_some());
    }
    /// The funicular under UN 50th Anniversary Street: a roof 1.5 m over the rails.
    #[test]
    fn a_low_roof_over_a_track_is_found_also_at_its_side() {
        let rail = || Rail { name: "F".into(), half: 3.0, line: (0..=20).map(|i| [i as f64 * 5.0, 0.0, i as f64]).collect() };
        // The track climbs 20 %, the roof lies level at 20 m: at x 80 it is 4 m over the track, at 92 only 1.6 m.
        let roof = |a: P, b: P, z: f64| City::new(vec![], flat(HOUSE, a, b, [z, z]), vec![], vec![]);
        let l = low_over(&roof([80.0, -3.0], [92.0, 3.0], 20.0), &rail());
        assert!(l.len() == 1 && (l[0].0 - 87.0).abs() < 1.1 && (l[0].2 - 1.6).abs() < 0.2, "{l:?}");
        assert_eq!(low_over(&roof([80.0, -3.0], [86.0, 3.0], 20.0), &rail()).len(), 0);
        // The land lies as high as its first 20 m, and 3 m over its end.
        assert_eq!(open_ends(&rail(), &|p| (p[0] * 0.2).min(4.0) + (p[0] - 20.0).max(0.0) * 0.24), [true, false]);
        assert_eq!(open_ends(&rail(), &|p| if p[0] > 98.0 { 20.0 } else { 23.0 }), [false, true]);
        assert_eq!(low_over(&roof([80.0, 1.6], [92.0, 3.0], 20.0), &rail()).len(), 1, "at the side");
    }
}
