//! Houses with their own real front. A reader wrote down what street photos show of a wall (mapdata/fronts/README.md); this makes the bare wall
//! with real holes in it, in the real stone and colour, and says which window, door, balcony, sign and moulding of art/parts goes where.
use crate::ground::Ground;
use crate::kit::Piece;
use crate::mesh::Mesh;
use crate::osm::P;
use crate::surface::KERB;
use crate::{chance, dist, mix, Tiles, LETTERS, SKINS_AT};
use serde_json::Value;
use std::collections::HashMap;

/// What walls are made of, in the order of their shapes. The scans are in art/parts/stone/walls; one picture covers so many metres.
pub const SKINS: [(&str, f64); 10] = [("stone", 4.0), ("rustic", 4.2), ("plaster", 4.0), ("brick", 2.0), ("tile", 2.0), ("granite", 3.6), ("panel", 6.0), ("glass", 3.0), ("metal", 3.0), ("wood", 3.0)];
/// How far the wall stands before the plain house behind it: room for the depth of the windows.
const OUT: f64 = 0.30;
/// Up to here a house is one of the low ones: they lend to and borrow from each other only.
pub const LOW: f64 = 8.0;

/// Windows, doors and shops that were put in where no photo shows the ground floor.
pub static FURNISHED: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static GONE_ON: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

struct Part { name: &'static str, of: String, frame: String, top: String, role: String, w: f64, h: f64, out: f64 }
/// One reading: a stretch of wall. `x` on the ruler becomes metres along the wall by adding `shift`.
/// A photographed wall: its middle, the way it looks, its size and the sheet that was read.
pub struct Shown { pub mid: P, pub out: P, pub long: f64, pub high: f64, pub sheet: String }

#[derive(Clone)]
struct Strip { doc: Value, x0: f64, x1: f64, shift: f64, ground: f64, high: f64, foot: f64 }
struct Sheet { house: i64, a: P, b: P, from: f64 }
/// Where a wall lies back so far that the plain body of the house behind it needs an opening.
pub struct Cut { pub a: P, pub b: P, pub z0: f64, pub z1: f64 }
impl Cut {
    /// From where to where it opens the wall, metres from `a`; nothing when it is a hole in another wall or runs the other way.
    pub fn on(&self, a: P, b: P) -> Option<[f64; 2]> {
        let long = dist(a, b);
        let on = |p: P| { let r = [p[0] - a[0], p[1] - a[1]]; ((r[0] * (b[0] - a[0]) + r[1] * (b[1] - a[1])) / long, (r[0] * (b[1] - a[1]) - r[1] * (b[0] - a[0])).abs() / long) };
        let ((x0, p), (x1, q)) = (on(self.a), on(self.b));
        (p < 0.6 && q < 0.6 && x1 > x0 && x1 > 0.1 && x0 < long - 0.1).then_some([x0, x1])
    }
}
/// A piece of wall that does not lie flat with the rest. `line`: seen from above, metres along the wall and metres out from it.
struct Bay { x0: f64, x1: f64, z0: f64, z1: f64, line: Vec<P>, skin: Option<usize>, colour: Option<[f32; 3]>, corner: bool }
impl Bay {
    fn holds(&self, x: f64, z: f64) -> bool { x > self.x0 && x < self.x1 && z > self.z0 && z < self.z1 }
    fn back(&self) -> bool { !self.corner && self.line.iter().any(|p| p[1] < 0.0) }
}
struct Hole { x0: f64, x1: f64, z0: f64, z1: f64 }

/// The wall seen from above at height `z`, from `x0` to `x1`, in straight pieces.
fn outline(bays: &[Bay], x0: f64, x1: f64, z: f64) -> Vec<(P, P, Option<&Bay>)> {
    let mut on: Vec<&Bay> = bays.iter().filter(|b| z > b.z0 && z < b.z1 && b.x1 > x0 && b.x0 < x1).collect();
    on.sort_by(|a, b| a.x0.total_cmp(&b.x0));
    let (mut all, mut at) = (vec![], x0);
    for b in on {
        if b.x0 > at + 1e-6 { all.push(([at, 0.0], [b.x0, 0.0], None)) }
        for s in b.line.windows(2) {
            let (p, q, w) = (s[0], s[1], s[1][0] - s[0][0]);
            if w < 1e-6 { if p[0] > x0 - 1e-6 && p[0] < x1 + 1e-6 { all.push((p, q, Some(b))) } continue }
            let (from, to) = (p[0].max(x0), q[0].min(x1));
            let o = |x: f64| p[1] + (q[1] - p[1]) * (x - p[0]) / w;
            if to > from + 1e-6 { all.push(([from, o(from)], [to, o(to)], Some(b))) }
        }
        at = b.x1;
    }
    if x1 > at + 1e-6 { all.push(([at, 0.0], [x1, 0.0], None)) }
    all
}
/// How far out the wall stands at a spot, and which way it runs there.
fn face(bays: &[Bay], x: f64, z: f64) -> (f64, P) {
    let Some(b) = bays.iter().find(|b| b.holds(x, z)) else { return (0.0, [1.0, 0.0]) };
    b.line.windows(2).find(|s| s[1][0] - s[0][0] > 1e-6 && x <= s[1][0]).map_or((0.0, [1.0, 0.0]), |s| {
        let (w, l) = (s[1][0] - s[0][0], dist(s[0], s[1]));
        (s[0][1] + (s[1][1] - s[0][1]) * (x - s[0][0]) / w, [w / l, (s[1][1] - s[0][1]) / l])
    })
}
/// The first of these parts that does not stand on a lane.
fn beside_lane<'a>(parts: &[Option<&'a Part>], lane: &dyn Fn(&Part) -> bool) -> Option<&'a Part> { parts.iter().flatten().copied().find(|p| !lane(p)) }
/// The bay less deep, until it is out of the lane. A flat one is none.
fn drawn_in(mut b: Bay, lane: &dyn Fn(&Bay) -> bool) -> Option<Bay> {
    while lane(&b) { for q in &mut b.line { q[1] -= q[1].clamp(0.0, 0.1) } if b.line.iter().all(|q| q[1] < 0.12) { return None } }
    Some(b)
}
/// A bay as a reader wrote it, made to fit the windows: each is all in it or all outside.
fn bay(o: &Value, x: f64, z: (f64, f64), wall: (f64, f64, f64, f64), low: f64, holes: &[Hole], had: &[Bay]) -> Option<Bay> {
    let (w, of) = (num(&o["w"], 2.4), text(&o["of"]));
    let (mut b, foot) = ([(x - w / 2.0).max(wall.0), (x + w / 2.0).min(wall.1), z.0, z.1.min(wall.3)], z.0 < low + 0.6);
    let part = |b: &[f64; 4], q: &Hole| ((b[1].min(q.x1) - b[0].max(q.x0)).max(0.0) * (b[3].min(q.z1) - b[2].max(q.z0)).max(0.0)) / ((q.x1 - q.x0) * (q.z1 - q.z0));
    for q in holes { if part(&b, q) >= 0.5 { b = [b[0].min(q.x0 - 0.08), b[1].max(q.x1 + 0.08), b[2].min(q.z0 - 0.08), b[3].max(q.z1 + 0.08)] } }
    for q in holes { let k = part(&b, q); if k > 0.0 && k < 0.5 {
        let ways = [q.x1 + 0.08 - b[0], b[1] - q.x0 + 0.08, q.z1 + 0.08 - b[2], b[3] - q.z0 + 0.08];
        match (0..4).min_by(|i, j| ways[*i].total_cmp(&ways[*j]))? { 0 => b[0] += ways[0], 1 => b[1] -= ways[1], 2 => b[2] += ways[2], _ => b[3] -= ways[3] }
    } }
    b = [b[0].max(wall.0), b[1].min(wall.1), if foot { wall.2 } else { b[2] }, b[3].min(wall.3)];
    let [x0, x1, z0, z1] = b;
    if x1 - x0 < 0.6 || z1 - z0 < 0.5 || holes.iter().any(|q| { let k = part(&b, q); k > 0.0 && k < 0.999 }) || had.iter().any(|h| x0 < h.x1 && x1 > h.x0 && z0 < h.z1 && z1 > h.z0) { return None }
    let within = |x: f64| holes.iter().find(|q| part(&b, q) > 0.5 && x > q.x0 - 0.02 && x < q.x1 + 0.02);
    let d = num(&o["d"], 0.6).clamp(0.12, 3.0);
    let (long, mid) = (x1 - x0, (x0 + x1) / 2.0);
    let line = match of {
        "slant" => {
            // The bend never goes through a window.
            let k = (d * 0.6).min(long * 0.28);
            let (mut u, mut v) = (x0 + k, x1 - k);
            for _ in 0..6 { if let Some(q) = within(u) { u = if q.x0 - 0.06 > x0 + 0.2 && u - q.x0 < q.x1 - u { q.x0 - 0.06 } else { q.x1 + 0.06 } } if let Some(q) = within(v) { v = if q.x1 + 0.06 < x1 - 0.2 && q.x1 - v < v - q.x0 { q.x1 + 0.06 } else { q.x0 - 0.06 } } }
            if v > u + 0.2 && u < x1 && v > x0 { vec![[x0, 0.0], [u, d.min(2.0)], [v, d.min(2.0)], [x1, 0.0]] } else { vec![[x0, 0.0], [x0, d.min(2.0)], [x1, d.min(2.0)], [x1, 0.0]] }
        }
        "round" => {
            // Every window is one flat piece of the round.
            let mut xs: Vec<f64> = (1..8).map(|k| mid - long / 2.0 * (std::f64::consts::PI * k as f64 / 8.0).cos()).filter(|x| within(*x).is_none()).collect();
            for q in holes.iter().filter(|q| part(&b, q) > 0.5) { for x in [q.x0, q.x1] { if !holes.iter().any(|p| part(&b, p) > 0.5 && x > p.x0 + 0.01 && x < p.x1 - 0.01) { xs.push(x) } } }
            xs.sort_by(f64::total_cmp);
            xs.dedup_by(|a, b| *a - *b < 0.05);
            let o = |x: f64| d.min(2.4) * (1.0 - ((x - mid) / long * 2.0).powi(2)).max(0.0).sqrt();
            [[x0, 0.0]].into_iter().chain(xs.into_iter().filter(|x| *x > x0 + 0.03 && *x < x1 - 0.03).map(|x| [x, o(x)])).chain([[x1, 0.0]]).collect()
        }
        "back" => vec![[x0, 0.0], [x0, -d], [x1, -d], [x1, 0.0]],
        _ => vec![[x0, 0.0], [x0, d.min(2.4)], [x1, d.min(2.4)], [x1, 0.0]],
    };
    let colour = text(&o["colour"]);
    Some(Bay { x0, x1, z0, z1, line, skin: SKINS.iter().position(|q| q.0 == text(&o["skin"])), colour: (colour.len() >= 6).then(|| rgb(&o["colour"], [0.5; 3])), corner: false })
}

/// One upright face from `p` to `q` with windows cut out: each the metres from `p` to its middle, its width, and from where to where up.
fn pane(m: &mut Mesh, spot: &dyn Fn(f64, f64, f64) -> [f64; 3], (p, q): (P, P), (z0, z1): (f64, f64), holes: &[[f64; 4]], size: f64) {
    let l = dist(p, q);
    let mut part = |a: f64, b: f64, c: f64, d: f64| if b > a + 1e-4 && d > c + 1e-4 {
        let (u, v) = (mix(p, q, a / l), mix(p, q, b / l));
        quad(m, [spot(u[0], u[1], c), spot(v[0], v[1], c), spot(v[0], v[1], d), spot(u[0], u[1], d)], [[a, c], [b, c], [b, d], [a, d]], size);
    };
    let mut at = 0.0;
    for [c, w, a, b] in holes { part(at, c - w / 2.0, z0, z1); part(c - w / 2.0, c + w / 2.0, z0, *a); part(c - w / 2.0, c + w / 2.0, *b, z1); at = c + w / 2.0 }
    part(at, l, z0, z1);
}
/// An upright block: `ring` is its outline from above as (along the wall, out from it), clockwise, `k` how wide the ring is at the top.
fn block(m: &mut Mesh, spot: &dyn Fn(f64, f64, f64) -> [f64; 3], mid: P, ring: &[P], (z0, z1): (f64, f64), (k0, k1): (f64, f64), size: f64) {
    let at = |p: P, k: f64| [mid[0] + (p[0] - mid[0]) * k, mid[1] + (p[1] - mid[1]) * k];
    let mut run = 0.0;
    for (i, p) in ring.iter().enumerate() {
        let q = ring[(i + 1) % ring.len()];
        let next = run + dist(*p, q);
        let c = [(at(*p, k0), z0), (at(q, k0), z0), (at(q, k1), z1), (at(*p, k1), z1)];
        quad(m, c.map(|(c, z)| spot(c[0], c[1], z)), [[run, z0], [next, z0], [next, z1], [run, z1]], size);
        run = next;
    }
}
fn lid(m: &mut Mesh, spot: &dyn Fn(f64, f64, f64) -> [f64; 3], mid: P, ring: &[P], z: f64, size: f64) {
    for (i, p) in ring.iter().enumerate() { let q = ring[(i + 1) % ring.len()]; quad(m, [mid, *p, q, mid].map(|c| spot(c[0], c[1], z)), [mid, *p, q, mid], size) }
}

/// The corner of a house where two walls meet square, cut or rounded off by `w` metres of both. It belongs to the first of the two walls.
#[derive(Clone, Copy)]
struct Turn { round: bool, w: f64 }
impl Turn {
    /// As a piece of the first wall, which would end at `x1`. A window on it is one flat piece.
    fn piece(&self, x1: f64, z0: f64, z1: f64, holes: &[Hole]) -> Bay {
        let (x0, w) = (x1 - self.w, self.w);
        let mut line = vec![[x0, 0.0], [x1, -w]];
        if self.round {
            let inside = |x: f64, q: &Hole| q.x0 > x0 && x > q.x0 - 0.02 && x < q.x1 + 0.02;
            let mut xs: Vec<f64> = (1..7).map(|k| x0 + w * (std::f64::consts::FRAC_PI_2 * k as f64 / 7.0).sin()).filter(|x| !holes.iter().any(|q| inside(*x, q))).collect();
            for q in holes.iter().filter(|q| q.x0 > x0) { for x in [q.x0, q.x1] { if !holes.iter().any(|p| inside(x, p) && x > p.x0 + 0.01 && x < p.x1 - 0.01) { xs.push(x) } } }
            xs.sort_by(f64::total_cmp);
            xs.dedup_by(|a, b| *a - *b < 0.04);
            let o = |x: f64| (w * w - (x - x0).powi(2)).max(0.0).sqrt() - w;
            line = [[x0, 0.0]].into_iter().chain(xs.into_iter().filter(|x| *x > x0 + 0.03 && *x < x1 - 0.02).map(|x| [x, o(x)])).chain([[x1, -w]]).collect();
        }
        Bay { x0, x1, z0, z1, line, skin: None, colour: None, corner: true }
    }
}

pub struct Own { parts: Vec<Part>, sheets: HashMap<String, Sheet>, read: HashMap<i64, Vec<Value>>, font: Vec<u8>, pub gone: Vec<i64>,
    /// Houses a photo of 2018 or later shows standing.
    pub stands: std::collections::HashSet<i64>,
    /// The asphalt: no bay hangs lower than a lorry over it.
    pub street: Option<crate::clear::Lanes> }

fn num(v: &Value, or: f64) -> f64 { v.as_f64().or_else(|| v.as_str().and_then(|s| s.parse().ok())).unwrap_or(or) }
fn text(v: &Value) -> &str { v.as_str().unwrap_or("") }
fn list(v: &Value) -> impl Iterator<Item = &Value> { v.as_array().into_iter().flatten() }
/// A colour as people write it, as light.
fn rgb(v: &Value, or: [f32; 3]) -> [f32; 3] {
    let s = text(v).trim_start_matches('#');
    if s.len() != 6 { return or }
    let c = |k: usize| u8::from_str_radix(&s[k..k + 2], 16).ok().map(|x| (x as f32 / 255.0).powf(2.2));
    match (c(0), c(2), c(4)) { (Some(r), Some(g), Some(b)) => [r, g, b], _ => or }
}
/// How strong the strongest paint of a front is, 0 grey to 1 pure. Brick, wood, glass and stone have the colour they have.
fn loud(front: &Value) -> f64 {
    list(&front["skin"]).filter(|k| matches!(text(&k[0]), "plaster" | "panel" | "metal" | "tile")).map(|k| {
        let c = rgb(&k[1], [0.5; 3]).map(|v| f64::from(v).powf(1.0 / 2.2));
        let (most, least) = (c[0].max(c[1]).max(c[2]), c[0].min(c[1]).min(c[2]));
        if most > 0.3 { 1.0 - least / most } else { 0.0 }
    }).fold(0.0, f64::max)
}
fn times(a: [f32; 3], k: f32) -> [f32; 3] { a.map(|c| (c * k).min(1.0)) }

/// What is written over a shop that nobody photographed: trades, no names.
const TRADES: [&str; 26] = ["APTEK", "MARKET", "ÇÖRƏK", "ƏT", "MEYVƏ TƏRƏVƏZ", "BƏRBƏR", "GÖZƏLLİK SALONU", "KAFE", "DƏRZİ", "OPTİKA", "MEBEL", "FOTO", "KİTAB", "ÇAY EVİ", "GÜL", "NOTARİUS",
    "TELEFON TƏMİRİ", "ŞİRNİYYAT", "DÖNƏR", "UŞAQ GEYİMLƏRİ", "AYAQQABI", "ZƏRGƏR", "XALÇA", "PARKET", "ELEKTRİK MALLARI", "TƏSƏRRÜFAT MALLARI"];

/// A photographed house that lends its front to houses nobody photographed.
pub struct Donor { pub house: i64, pub at: P, pub high: f64, pub long: f64, pub style: String, pub low: bool, strip: Strip }

/// The house that a house without a photo most likely looks like: near by, as high, of the same kind. Blocks of the same size in the same quarter were built from
/// one plan, so they all get the same one.
pub fn borrow<'a>(donors: &'a [Donor], house: i64, style: &str, at: P, high: f64, long: f64, area: f64) -> Option<&'a Donor> {
    // Its photo may show a wall the map does not have. Then its other walls look like that one.
    if let Some(d) = donors.iter().find(|d| d.house == house) { return Some(d) }
    const QUARTER: f64 = 500.0;
    // The low houses of the old streets were built one by one: neighbours differ, so each picks for itself, and from more lenders.
    let low = high < LOW;
    let own = at;
    let at = at.map(|c| ((c / QUARTER).floor() + 0.5) * QUARTER);
    let mut all: Vec<(f64, &Donor)> = donors.iter().filter(|d| d.low == low && (0.8..1.25).contains(&(high / d.high))).map(|d| {
        (dist(d.at, at).min(4000.0) / 1500.0 + (high / d.high).ln().abs() * 6.0 + (long / d.long).max(1.0).ln() * 0.35 + if d.style == style { 0.0 } else { 0.9 }, d)
    }).collect();
    all.sort_by(|a, b| a.0.total_cmp(&b.0));
    all.truncate(if low { 30 } else { 6 });
    // Only those that are about as likely as the first.
    let first = all.first()?.0;
    all.retain(|d| d.0 < first + if low { 1.5 } else { 0.5 });
    let luck = if low { chance(own, 78) } else { chance([at[0] + (high / 2.0).round() * 31.0 + (area / 40.0).round() * 7.3, at[1] + (long / 3.0).round() * 13.0], 77) };
    Some(all[(luck * all.len() as f64) as usize % all.len()].1)
}

impl Strip {
    /// How much of it is glass, in square metres. A glass front is all window, so nobody writes its windows down one by one.
    fn glass(&self) -> f64 {
        let over = |a: f64, b: f64, lo: f64, hi: f64| (b.min(hi) - a.max(lo)).max(0.0);
        list(&self.doc["skin"]).filter(|s| text(&s[0]) == "glass").map(|s| over(num(&s[2], 0.0), num(&s[3], 0.0), self.ground, self.ground + self.high)
            * over(num(&s[4], -1e4) + self.shift, num(&s[5], 1e4) + self.shift, self.x0, self.x1)).sum()
    }
    /// Hardly a window for its size: fewer than one for each 28 square metres that are not glass.
    fn bare(&self) -> bool {
        let n = list(&self.doc["open"]).map(|o| list(&o["x"]).count()).sum::<usize>() as f64;
        let (all, glass) = ((self.x1 - self.x0) * self.high, self.glass());
        // The bands of stone or metal between its rows of glass have no windows either.
        if glass > all * 0.35 { return false }
        if all - glass > 28.0 * n { return true }
        // Or only one end of the upper floors was to be seen, past a tree: one or two columns say nothing about a long wall.
        if text(&self.doc["see"]) == "good" || self.high < 6.5 { return false }
        let mut xs: Vec<f64> = list(&self.doc["open"]).filter(|o| num(&o["z"], 0.0) >= self.ground + 3.0).flat_map(|o| list(&o["x"]).map(|x| num(x, 0.0))).collect();
        xs.sort_by(f64::total_cmp);
        xs.dedup_by(|q, p| *q - *p < 1.0);
        let wide = list(&self.doc["open"]).any(|o| num(&o["w"], 1.2) > 5.0) || list(&self.doc["bay"]).next().is_some();
        xs.len() < 3 && !wide && self.x1 - self.x0 > 12.0
    }
}

impl Own {
    /// `folder`: mapdata/fronts with the readings and the list of sheets. `art`: the art folder.
    pub fn read(folder: &str, art: &str) -> Own {
        let lines = |p: &std::path::Path| std::fs::read_to_string(p).unwrap_or_default().lines().filter_map(|l| serde_json::from_str::<Value>(l).ok()).collect::<Vec<_>>();
        let folder = std::path::Path::new(folder);
        let point = |v: &Value| [num(&v[0], 0.0), num(&v[1], 0.0)];
        let mut sheets: HashMap<String, Sheet> = HashMap::new();
        for s in lines(&folder.join("sheets.jsonl")).iter().chain(&lines(&folder.join("commons.jsonl"))) {
            let (name, new) = (text(&s["sheet"]).to_string(), Sheet { house: s["house"].as_i64().unwrap_or(0), a: point(&s["a"]), b: point(&s["b"]), from: num(&s["from"], 0.0) });
            if let Some(old) = sheets.get(&name) { assert!(dist(old.a, new.a) < 0.1 && dist(old.b, new.b) < 0.1, "two walls are called {name}: the reading of one would lie on the other") }
            sheets.insert(name, new);
        }
        // An empty place on an old photo proves nothing: somebody may have built there since. The map is of 2026.
        let recent: std::collections::HashSet<String> = lines(&folder.join("sheets.jsonl")).iter().filter(|s| list(&s["photos"]).any(|p| p[2].as_i64().is_some_and(|year| year >= 2018))).map(|s| text(&s["sheet"]).to_string()).collect();
        let mut files: Vec<_> = std::fs::read_dir(folder.join("read")).into_iter().flatten().filter_map(|f| Some(f.ok()?.path())).filter(|p| p.extension().is_some_and(|e| e == "jsonl")).collect();
        files.sort();
        let (mut read, mut gone): (HashMap<i64, Vec<Value>>, Vec<i64>) = Default::default();
        let mut stands = std::collections::HashSet::new();
        for v in files.iter().flat_map(|f| lines(f)) {
            let Some(s) = sheets.get(text(&v["wall"])) else { continue };
            match text(&v["see"]) { "good" | "part" => { if recent.contains(text(&v["wall"])) { stands.insert(s.house); } read.entry(s.house).or_default().push(v) } "gone" if recent.contains(text(&v["wall"])) => gone.push(s.house), _ => {} }
        }
        gone.retain(|h| !read.contains_key(h));
        // What a second look added to a wall: pieces that stick out or lie back, and things the first form had no word for.
        let mut more: Vec<_> = std::fs::read_dir(folder.join("shapes")).into_iter().flatten().filter_map(|f| Some(f.ok()?.path())).filter(|p| p.extension().is_some_and(|e| e == "jsonl")).collect();
        more.sort();
        for a in more.iter().flat_map(|f| lines(f)) {
            let Some(s) = sheets.get(text(&a["wall"])) else { continue };
            for v in read.get_mut(&s.house).into_iter().flatten().filter(|v| v["wall"] == a["wall"]) {
                let (l, r) = (num(&v["left"], -1e3) - 0.6, num(&v["right"], 1e3) + 0.6);
                if v["bay"].is_null() { v["bay"] = list(&a["bay"]).filter(|b| list(&b["x"]).all(|x| (l..r).contains(&num(x, -1e4)))).cloned().collect() }
                if v["corner"].is_null() { v["corner"] = a["corner"].clone() }
                if v["crown"].is_null() { v["crown"] = list(&a["crown"]).filter(|c| (l..r).contains(&num(&c["x"], -1e4))).cloned().collect() }
                let new: Vec<Value> = list(&a["more"]).filter(|m| (l..r).contains(&num(&m[1], -1e4))).cloned().collect();
                if let Some(all) = v["more"].as_array_mut() { all.extend(new) } else { v["more"] = new.into() }
            }
        }
        let mut parts = vec![];
        for kit in ["openings", "balconies", "stone"] {
            let doc: Value = std::fs::read(format!("{art}/parts/{kit}/parts.json")).ok().and_then(|b| serde_json::from_slice(&b).ok()).unwrap_or(Value::Null);
            for p in list(&doc) {
                // A corner goes round the edge of a house, and a vase or a gable stands on the roof: neither may be picked for a plain wall.
                let name = text(&p["part"]);
                let role = if name.ends_with("Corner") { "corner" } else if matches!(name, "Urn" | "Gable") { "roof" } else { text(&p["role"]) };
                parts.push(Part { name: Box::leak(format!("Own{name}").into_boxed_str()), of: text(&p["of"]).into(), frame: text(&p["frame"]).into(), top: text(&p["top"]).into(), role: role.into(),
                    w: num(&p["w"], 1.0), h: num(&p["h"], 1.0), out: num(&p["out"], 0.0) });
            }
        }
        Own { parts, sheets, read, font: std::fs::read(format!("{art}/letters/FiraSans-Bold.ttf")).unwrap_or_default(), gone, stands, street: None }
    }
    pub fn knows(&self, house: i64) -> bool { self.read.contains_key(&house) && !self.parts.is_empty() }

    /// The part that comes closest: the right kind first, then the right top, the right frame, the right size.
    fn find(&self, of: &str, frame: &str, top: &str, w: f64, h: f64, luck: f64) -> Option<&Part> {
        let like: &[&str] = match of { "win1" => &["win1", "win2", "small"], "win2" => &["win2", "wintall", "win3"], "win3" => &["win3", "win2"], "wintall" => &["wintall", "win2"], "door" => &["door", "doorsteel"], "doorsteel" => &["doorsteel", "door"],
            "doorglass" => &["doorglass", "shopdoor"], "shopdoor" => &["shopdoor", "doorglass"], "gate" => &["gate"], "garage" => &["garage", "shut"], "shut" => &["shut", "garage"], x => return self.near(&[x], frame, top, w, h, luck) };
        self.near(like, frame, top, w, h, luck)
    }
    fn near(&self, like: &[&str], frame: &str, top: &str, w: f64, h: f64, luck: f64) -> Option<&Part> {
        let top = if top.is_empty() { "flat" } else { top };
        let cost = |p: &Part| {
            let Some(k) = like.iter().position(|l| *l == p.of) else { return f64::MAX };
            let same = |a: &str, b: &str| a == b || (a.is_empty() && b == "flat");
            k as f64 * 1.2 + if same(&p.top, top) { 0.0 } else if top != "flat" && p.top != "flat" && !p.top.is_empty() { 0.8 } else { 2.5 }
                + if p.frame == frame || p.frame.is_empty() { 0.0 } else if (frame, p.frame.as_str()) == ("grey", "dark") || (frame, p.frame.as_str()) == ("blue", "green") { 0.3 } else { 0.7 }
                + ((w / p.w) / (h / p.h)).ln().abs() * 1.5 + (w / p.w).ln().abs() * 0.5
        };
        let best = self.parts.iter().map(cost).fold(f64::MAX, f64::min);
        if best > 1e6 { return None }
        // The A and B looks of one kind cost the same: luck picks.
        let all: Vec<&Part> = self.parts.iter().filter(|p| cost(p) < best + 1e-6).collect();
        Some(all[(luck * all.len() as f64) as usize % all.len()])
    }
    fn named(&self, of: &str, role: &str) -> Vec<&Part> { self.parts.iter().filter(|p| p.of == of && p.role == role).collect() }
    fn called(&self, name: &str) -> Option<&Part> { self.parts.iter().find(|p| &p.name[3..] == name) }

    /// Height above the sea where the roof of this house begins, or None when the readings don't make sense.
    pub fn top(&self, house: i64, walls: &[(P, P)], g: &Ground) -> Option<f64> {
        let mut tops: Vec<(f64, f64)> = walls.iter().flat_map(|w| self.strips(house, *w, g)).map(|s| (s.foot + s.high, s.x1 - s.x0)).collect();
        tops.sort_by(|a, b| a.0.total_cmp(&b.0));
        let half = tops.iter().map(|t| t.1).sum::<f64>() / 2.0;
        let mut run = 0.0;
        tops.iter().find(|t| { run += t.1; run >= half }).map(|t| t.0)
    }
    /// The style and the main colour of the house.
    pub fn looks(&self, house: i64) -> (String, [f32; 3]) {
        // What most metres of its walls are, not what the first note says: that may be a small entrance block.
        let wide = |v: &Value| (num(&v["right"], 0.0) - num(&v["left"], 0.0)).max(0.0);
        let all = &self.read[&house];
        let share = |v: &Value| all.iter().filter(|o| o["style"] == v["style"]).map(|o| wide(o)).sum::<f64>();
        let v = all.iter().rev().max_by(|a, b| (share(a), wide(a)).partial_cmp(&(share(b), wide(b))).unwrap()).unwrap();
        let skin = v["skin"].as_array().and_then(|s| s.iter().max_by(|a, b| (num(&a[3], 0.0) - num(&a[2], 0.0)).total_cmp(&(num(&b[3], 0.0) - num(&b[2], 0.0)))));
        (text(&v["style"]).to_string(), skin.map_or([0.5, 0.4, 0.26], |s| rgb(&s[1], [0.5, 0.4, 0.26])))
    }

    /// The readings that lie on this wall, from left to right, none over another.
    fn strips(&self, house: i64, (a, b): (P, P), g: &Ground) -> Vec<Strip> {
        let long = dist(a, b);
        let d = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
        let mut all: Vec<Strip> = self.read.get(&house).into_iter().flatten().filter_map(|v| {
            let s = &self.sheets[text(&v["wall"])];
            let on = |p: P| { let r = [p[0] - a[0], p[1] - a[1]]; (r[0] * d[0] + r[1] * d[1], (r[0] * d[1] - r[1] * d[0]).abs()) };
            let ((u, off), (w, away)) = (on(s.a), on(s.b));
            // Where the sheet reaches past the wall, a neighbour or a cut stands there today: what is left of the wall keeps its part of the photo.
            if off > 0.5 || away > 0.5 || w < u { return None }
            let shift = u - s.from;
            // What lies outside the sheet's own piece belongs to its neighbour, unless the house goes on there.
            let (x0, x1) = ((num(&v["left"], s.from) + shift).max(u).max(0.0), (num(&v["right"], s.from + w - u) + shift).min(w).min(long));
            let (ground, eave) = (num(&v["ground"], 0.0), num(&v["eave"], 0.0));
            let high = eave - ground;
            if x1 - x0 < 1.5 || !(2.2..120.0).contains(&high) { return None }
            let m = mix(a, b, (x0 + x1) / 2.0 / long);
            Some(Strip { doc: v.clone(), x0, x1, shift, ground, high, foot: g.at([m[0] + d[1] * 0.6, m[1] - d[0] * 0.6]) + KERB })
        }).collect();
        all.sort_by(|p, q| p.x0.total_cmp(&q.x0));
        for k in 1..all.len() { if all[k].x0 < all[k - 1].x1 { let m = (all[k].x0 + all[k - 1].x1) / 2.0; all[k - 1].x1 = m; all[k].x0 = m } }
        all.retain(|s| s.x1 - s.x0 > 1.2);
        all
    }

    /// Readings that lie on none of the walls this house has today, and their metres.
    pub fn lost(&self, house: i64, walls: &[(P, P)], g: &Ground) -> (usize, f64) {
        let on: Vec<Strip> = walls.iter().flat_map(|w| self.strips(house, *w, g)).collect();
        self.read.get(&house).into_iter().flatten().filter(|v| !on.iter().any(|s| s.doc["wall"] == v["wall"])).fold((0, 0.0), |(n, m), v| (n + 1, m + (num(&v["right"], 0.0) - num(&v["left"], 0.0)).max(0.0)))
    }

    /// Every photographed house whose front is good enough to lend: wide, with whole rows of windows.
    pub fn donors(&self) -> Vec<Donor> {
        let mut all: Vec<Donor> = self.read.iter().filter_map(|(house, read)| {
            let wide = |v: &Value| num(&v["right"], 0.0) - num(&v["left"], 0.0);
            // A low house lends only when its photo shows a front with something on it: a window every four metres and two things more. Bare walls we have enough of.
            let rich = |v: &Value| {
                let n = list(&v["open"]).map(|o| list(&o["x"]).count()).sum::<usize>();
                if num(&v["eave"], 0.0) - num(&v["ground"], 0.0) >= LOW { return n >= 8 }
                let n = list(&v["open"]).filter(|o| !matches!(text(&o["of"]), "gate" | "garage" | "shut")).map(|o| list(&o["x"]).count()).sum::<usize>();
                n >= 3 && n as f64 >= 0.25 * wide(v) && ["line", "more", "bal", "awn", "post", "sign", "crown", "bay"].iter().map(|k| list(&v[*k]).count()).sum::<usize>() >= 2
            };
            let v = read.iter().filter(|v| rich(v)).max_by(|a, b| wide(a).total_cmp(&wide(b)))?;
            let s = &self.sheets[text(&v["wall"])];
            let (x0, x1, ground) = (num(&v["left"], 0.0), num(&v["right"], 0.0), num(&v["ground"], 0.0));
            let high = num(&v["eave"], 0.0) - ground;
            let style = text(&v["style"]).to_string();
            // One orange house is a house. Lent to a whole district it is a colour nobody ever saw there.
            if loud(v) > if high < LOW { 0.70 } else { 0.55 } { return None }
            if high < LOW {
                if high < 2.4 || x1 - x0 < 5.0 || !["yard", "new", "other", "oilboom", "soviet"].contains(&style.as_str()) || list(&v["post"]).any(|p| num(&p["w"], 0.5) > 2.5) { return None }
                return Some(Donor { house: *house, at: mix(s.a, s.b, 0.5), high, long: x1 - x0, style, low: true, strip: Strip { doc: v.clone(), x0, x1, shift: 0.0, ground, high, foot: 0.0 } })
            }
            // A plain house lends, a one of a kind does not: windows on most floors, and no broad panels between them.
            let mut rows: std::collections::BTreeMap<i64, usize> = Default::default();
            for o in list(&v["open"]) { *rows.entry((num(&o["z"], 0.0) - ground).round() as i64).or_default() += list(&o["x"]).count() }
            let full = rows.values().filter(|n| **n as f64 >= ((x1 - x0) / 8.0).max(2.0)).count() as f64;
            if full < 0.55 * high / 3.4 || list(&v["post"]).any(|p| num(&p["w"], 0.5) > 2.5) { return None }
            if x1 - x0 < 8.0 || !(8.0..120.0).contains(&high) || !["oilboom", "stalin", "soviet", "new", "glass"].contains(&style.as_str()) { return None }
            Some(Donor { house: *house, at: mix(s.a, s.b, 0.5), high, long: x1 - x0, style, low: false, strip: Strip { doc: v.clone(), x0, x1, shift: 0.0, ground, high, foot: 0.0 } })
        }).collect();
        all.sort_by_key(|d| d.house);
        all
    }

    /// Adds the walls of this outline that are not at a street but were read from a photo.
    pub fn also(&self, house: i64, ring: &[P], walls: &mut Vec<(P, P)>, g: &Ground) {
        let mut r = ring.to_vec();
        if crate::osm::area(&r) < 0.0 { r.reverse() }
        for i in 0..r.len() {
            let w = (r[i], r[(i + 1) % r.len()]);
            if dist(w.0, w.1) >= 4.2 && !walls.iter().any(|v| dist(v.0, w.0) < 0.05 && dist(v.1, w.1) < 0.05) && !self.strips(house, w, g).is_empty() { walls.push(w) }
        }
    }

    /// Builds all street walls of a house. `top`: where its roof begins. Gives how many metres came from photos of that very wall, and how many were filled.
    #[allow(clippy::too_many_arguments)]
    pub fn build(&self, out: &mut Vec<Piece>, t: &mut Tiles, g: &Ground, house: i64, seed: P, walls: &[(P, P)], shops: &[bool], top: f64, like: Option<&Donor>, spare: Option<&Donor>, (cuts, tips, below): (&mut Vec<Cut>, &mut Vec<Vec<P>>, &[Cut])) -> (f64, f64) {
        let (mut real, mut filled) = (0.0, 0.0);
        let lent = like.is_some();
        let best = walls.iter().flat_map(|w| self.strips(house, *w, g)).max_by(|a, b| (a.x1 - a.x0).min(24.0).total_cmp(&(b.x1 - b.x0).min(24.0))).or_else(|| like.map(|d| d.strip.clone()));
        let Some(best) = best else { return (0.0, 0.0) };
        // A photo from the pavement often shows only the shops, or only the blind end of the house. That says nothing about the rest of a long wall: it gets the
        // windows of another wall of the house, or of a house like it, on its own stone.
        let full = walls.iter().flat_map(|w| self.strips(house, *w, g)).filter(|s| !s.bare()).max_by(|a, b| (a.x1 - a.x0).min(24.0).total_cmp(&(b.x1 - b.x0).min(24.0))).or_else(|| {
            let mut s = spare?.strip.clone();
            // Windows of another house belong into a wall of stone: cut into glass, or into plaster of the glass's blue, they look like nothing on earth.
            let tall = |b: &&Value| ((text(&b[0]) != "glass") as u8 as f64) * 1e3 + num(&b[3], 0.0) - num(&b[2], 0.0);
            let skin = list(&best.doc["skin"]).max_by(|a, b| tall(a).total_cmp(&tall(b)))?;
            s.doc["skin"] = serde_json::json!([[skin[0], skin[1], s.ground, s.ground + s.high]]);
            Some(s)
        });
        let mut turned: Vec<(P, String, f64)> = vec![];
        // What a reader said about the corner after wall `k`, on either side of it.
        let turn = |k: usize| -> Option<Turn> {
            let (w, l) = (walls[k], dist(walls[k].0, walls[k].1));
            let next = *walls.iter().find(|v| dist(v.0, w.1) < 0.3)?;
            let m = dist(next.0, next.1);
            if ((w.1[0] - w.0[0]) * (next.1[1] - next.0[1]) - (w.1[1] - w.0[1]) * (next.1[0] - next.0[0])) / (l * m) < 0.96 { return None }
            // A wall that ends before its photo does has lost that corner.
            let whole = |s: &Strip, side: &str| if side == "right" { num(&s.doc["right"], -1e3) + s.shift < s.x1 + 1.0 } else { num(&s.doc["left"], 1e3) + s.shift > s.x0 - 1.0 };
            let said = |s: &Strip, side: &str| list(&s.doc["corner"]).find(|c| text(&c["side"]) == side && whole(s, side)).map(|c| (text(&c["of"]) == "round", num(&c["w"], 1.5)));
            let (a, b) = (self.strips(house, w, g), self.strips(house, next, g));
            let (round, w) = a.last().filter(|s| s.x1 > l - 4.0).and_then(|s| said(s, "right")).or_else(|| b.first().filter(|s| s.x0 < 4.0).and_then(|s| said(s, "left")))?;
            if l.min(m) < 3.5 { return None }
            Some(Turn { round, w: w.max(0.6).min(l * 0.4 - 0.5).min(m * 0.4 - 0.5).min(8.0) })
        };
        let turns: Vec<Option<Turn>> = (0..walls.len()).map(turn).collect();
        for (at, (w, shops)) in walls.iter().zip(shops).enumerate() {
            let long = dist(w.0, w.1);
            let end = turns[at];
            let start = walls.iter().zip(&turns).find(|(v, t)| t.is_some() && dist(v.1, w.0) < 0.3).and_then(|t| *t.1);
            // The walls it meets at a right angle, going round the house.
            let along = |w: &(P, P)| { let l = dist(w.0, w.1); [(w.1[0] - w.0[0]) / l, (w.1[1] - w.0[1]) / l] };
            let square = |p: P, q: P| p[0] * q[1] - p[1] * q[0] > 0.96;
            let before = walls.iter().find(|v| dist(v.1, w.0) < 0.3).map(along).filter(|v| square(*v, along(w)));
            let after = walls.iter().any(|v| dist(v.0, w.1) < 0.3 && square(along(w), along(v)));
            let mut known = self.strips(house, *w, g);
            if let Some(f) = &full { for s in &mut known { if s.bare() && s.x1 - s.x0 > 16.0 {
                let mut e = self.echo(f, s.x0, s.x1, *shops, true, *w, g);
                // What the photo does show stays: the shops, the signs, the foot of the house.
                for key in ["sign", "awn", "more", "front", "roof", "corner"] { if !s.doc[key].is_null() { let mut v = s.doc[key].clone(); if key == "front" || key == "roof" || key == "corner" { e.doc[key] = v } else if s.shift == e.shift { e.doc[key] = v.take() } } }
                *s = e;
            } } }
            real += known.iter().map(|s| s.x1 - s.x0).sum::<f64>();
            let mut row: Vec<Strip> = vec![];
            let mut x = 0.0;
            // A stretch nobody photographed gets the rhythm of the stretch beside it: the same house goes on.
            for s in known.iter().cloned().map(Some).chain([None]) {
                let next = s.as_ref().map_or(long, |s| s.x0);
                if next - x > 0.9 {
                    let like = if s.is_some() { s.as_ref() } else { row.last() }.unwrap_or(&best);
                    let like = full.as_ref().filter(|_| like.bare() && (next - x > 8.0 || long > 16.0)).unwrap_or(like).clone();
                    row.push(self.echo(&like, x, next, *shops, lent, *w, g));
                    filled += next - x;
                } else if next > x { if let Some(l) = row.last_mut() { l.x1 = next } }
                if let Some(mut s) = s { if s.x0 - x < 0.9 && row.is_empty() { s.x0 = x } x = s.x1; row.push(s) }
            }
            for s in &mut row {
                // Readings of one house differ, its roof is one line. Only when they differ by a third is it really a lower or a higher part. A lent front always goes up to the roof.
                if s.high > 3.0 { let k = (top - s.foot) / s.high; if lent || (0.75..1.34).contains(&k) { s.doc = stretch(&s.doc, s.ground, k); s.high = top - s.foot } }
                GONE_ON.fetch_add(Self::go_on(s), std::sync::atomic::Ordering::Relaxed);
                let (shift, foot) = (s.shift, s.foot);
                let land = |x: f64| { let at = mix(w.0, w.1, ((x + shift) / long).clamp(0.0, 1.0)); g.at([at[0] + (w.1[1] - w.0[1]) / long * 0.6, at[1] - (w.1[0] - w.0[0]) / long * 0.6]) + KERB - foot };
                FURNISHED.fetch_add(Self::furnish(s, *shops, seed, &land), std::sync::atomic::Ordering::Relaxed);
            }
            if let (Some(_), Some(s)) = (before, row.first_mut()) { s.x0 -= OUT }
            if let (true, Some(s)) = (after, row.last_mut()) { s.x1 += OUT }
            // The stretch at a corner has to be longer than the corner.
            if let Some(e) = end { while row.len() > 1 && row.last().is_some_and(|s| s.x1 - s.x0 < e.w + 1.0) { let x = row.pop().unwrap().x1; row.last_mut().unwrap().x1 = x } }
            if let Some(e) = start { while row.len() > 1 && row[0].x1 - row[0].x0 < e.w + 1.0 { let x = row.remove(0).x0; row[0].x0 = x } }
            // Where the corner is cut off, this wall begins later and the one before it goes round.
            if let (Some(t), Some(s)) = (start, row.first_mut()) { s.x0 += t.w }
            row.retain(|s| s.x1 - s.x0 > 0.5);
            let n = row.len();
            for (k, s) in row.iter().enumerate() { self.wall(out, t, g, *w, s, seed, (before.filter(|_| start.is_none()), after && end.is_none()), (k == 0 && start.is_some(), end.filter(|_| k + 1 == n)), &mut turned, (cuts, tips, below)) }
        }
        (real, filled)
    }

    /// Forgets readings of houses the map knows as far taller: the photo shows only the foot of a tower, or the low house that stood there before it.
    pub fn outgrown(&mut self, houses: &[crate::osm::Building]) -> usize {
        let mut n = 0;
        for b in houses {
            let (Some(tall), Some(read)) = (b.height, self.read.get(&b.id)) else { continue };
            let seen = read.iter().map(|v| num(&v["eave"], 0.0) - num(&v["ground"], 0.0)).fold(0.0, f64::max);
            if tall > 2.0 * seen && tall - seen > 12.0 { self.read.remove(&b.id); n += 1 }
        }
        n
    }
    /// What the photos show in front of the houses: the word, the spot, and the way it looks (to the street).
    pub fn before(&self) -> Vec<(String, P, P)> {
        let mut all: Vec<(String, P, P)> = self.read.values().flatten().flat_map(|v| {
            let s = &self.sheets[text(&v["wall"])];
            let l = dist(s.a, s.b).max(0.1);
            let d = [(s.b[0] - s.a[0]) / l, (s.b[1] - s.a[1]) / l];
            list(&v["front"]).filter_map(move |o| {
                let (x, out) = (o[1].as_f64()? - s.from, o[2].as_f64()?.clamp(0.4, 25.0));
                Some((text(&o[0]).to_string(), [s.a[0] + d[0] * x + d[1] * out, s.a[1] + d[1] * x - d[0] * out], [d[1], -d[0]]))
            }).collect::<Vec<_>>()
        }).collect();
        all.sort_by(|a, b| a.1[0].total_cmp(&b.1[0]).then(a.1[1].total_cmp(&b.1[1])));
        all
    }

    /// Where to stand to see the longest wall of a house that somebody photographed.
    pub fn shown(&self, house: i64, walls: &[(P, P)], g: &Ground) -> Option<Shown> {
        walls.iter().flat_map(|w| self.strips(house, *w, g).into_iter().map(|s| (*w, s))).max_by(|a, b| (a.1.x1 - a.1.x0).total_cmp(&(b.1.x1 - b.1.x0))).map(|((a, b), s)| {
            let l = dist(a, b);
            let (d, x) = ([(b[0] - a[0]) / l, (b[1] - a[1]) / l], (s.x0 + s.x1) / 2.0);
            Shown { mid: [a[0] + d[0] * x, a[1] + d[1] * x], out: [d[1], -d[0]], long: s.x1 - s.x0, high: s.high, sheet: text(&s.doc["wall"]).to_string() }
        })
    }

    /// Parked cars and trees hide the ground floor on half of the photos, and a reader writes only what is to be seen: 18 km of street wall had nothing below its first
    /// upper floor. Where no reading was sure of it, the ground floor gets windows with bars under those above, a street door, and on a street with trade some shops.
    /// `land`: how high the street is at a place along the wall, over or under the foot of the wall. Where it climbs, a door made for flat ground would reach into
    /// the windows above and a sign would hang before the shop: there only windows go in, and nothing where the street is almost at the upper floor.
    fn furnish(s: &mut Strip, shops: bool, seed: P, land: &dyn Fn(f64) -> f64) -> usize {
        let note = text(&s.doc["note"]).to_lowercase();
        if text(&s.doc["see"]) == "good" || s.high < 5.5 || ["blank", "windowless", "no window", "retaining"].iter().any(|w| note.contains(w)) { return 0 }
        let (a, b) = (s.x0 - s.shift, s.x1 - s.shift);
        let (mut low, mut above, mut kind) = (vec![], vec![], None);
        for o in list(&s.doc["open"]) {
            let (z, w) = (num(&o["z"], 0.0), num(&o["w"], 1.2));
            for x in list(&o["x"]).map(|x| num(x, 0.0)).filter(|x| *x > a && *x < b) {
                if z < s.ground + 3.0 { low.push((x - w / 2.0, x + w / 2.0)) }
                else if z < s.ground + 8.0 { above.push((x, z)); if kind.is_none() { kind = Some((w, text(&o["frame"]).to_string())) } }
            }
        }
        let Some((wide, frame)) = kind else { return 0 };
        low.push((b, b));
        low.sort_by(|p, q| p.0.total_cmp(&q.0));
        above.sort_by(|p, q| p.0.total_cmp(&q.0));
        let under = above.iter().map(|p| p.1).fold(f64::MAX, f64::min) - s.ground;
        let (mut at, mut gaps) = (a, vec![]);
        for (p, q) in low { if p - at > 8.0 { gaps.push((at, p)) } at = at.max(q) }
        let (mut windows, mut doors, mut fronts, mut ways, mut signs) = (vec![], vec![], vec![], vec![], vec![]);
        for (p, q) in gaps {
            let mut xs: Vec<f64> = vec![];
            for (x, _) in &above { if *x > p + 1.0 && *x < q - 1.0 && xs.last().is_none_or(|l| x - l > 2.1) { xs.push(*x) } }
            if (xs.len() as f64) < (q - p) / 7.0 { let n = ((q - p - 1.0) / 3.3).floor(); xs = (0..n as usize).map(|k| p + 0.5 + (k as f64 + 0.5) * (q - p - 1.0) / n).collect() }
            let luck = |x: f64, k: u64| chance([seed[0] + x * 1.7, seed[1] - x], k);
            let trade = shops && under > 3.6 && luck(p, 95) < 0.55;
            // One street door for every fifteen metres or so, not at the very end.
            let door = xs.len() / 2;
            for (k, x) in xs.iter().copied().enumerate() {
                let rise = land(x);
                if rise > under - 2.4 { continue }
                if rise.abs() > 0.6 { windows.push(x) }
                else if q - p > 11.0 && (k + 5 - door % 5) % 5 == 0 && (k > 0 || xs.len() < 3) { doors.push(x) }
                else if trade && (k / 2) % 3 != 2 {
                    if k % 2 == 0 { fronts.push(x); signs.push((x, luck(x, 96))) } else { ways.push(x) }
                }
                else { windows.push(x) }
            }
        }
        let made = windows.len() + doors.len() + fronts.len() + ways.len();
        if made == 0 { return 0 }
        let g = s.ground;
        let tall = (under - 1.0).clamp(1.2, 2.9);
        let bars = (chance(seed, 97) < 0.7) as u8;
        let mut more = vec![];
        if !windows.is_empty() { more.push(serde_json::json!({"of": "win2", "x": windows, "z": g + (tall - 1.5).clamp(0.5, 1.3), "w": wide.clamp(0.9, 1.5), "h": 1.5f64.min(tall - 0.4), "frame": frame, "bars": bars, "down": true})) }
        if !doors.is_empty() { more.push(serde_json::json!({"of": if chance(seed, 98) < 0.5 { "door" } else { "doorsteel" }, "x": doors, "z": g + 0.12, "w": 1.25, "h": 2.2f64.min(tall), "frame": "brown", "down": true})) }
        if !fronts.is_empty() { more.push(serde_json::json!({"of": "shop", "x": fronts, "z": g + 0.45, "w": 1.9, "h": (tall - 0.65).min(2.2), "frame": "dark", "down": true})) }
        if !ways.is_empty() { more.push(serde_json::json!({"of": "shopdoor", "x": ways, "z": g + 0.12, "w": 1.3, "h": (tall - 0.3).min(2.4), "frame": "dark", "down": true})) }
        match s.doc["open"].as_array_mut() { Some(all) => all.extend(more), None => s.doc["open"] = more.into() }
        const TRADES: [(&str, &str, &str); 14] = [("MARKET", "#b3243b", "#ffffff"), ("APTEK", "#ffffff", "#0a8f3c"), ("ÇAY EVİ", "#5a3a22", "#f2dfb0"), ("ÇÖRƏK", "#d79a2b", "#3a2412"), ("BƏRBƏR", "#1f2c4c", "#ffffff"), ("TƏMİR", "#e0b020", "#1a1a1a"),
            ("GÜLLƏR", "#2f6b45", "#ffffff"), ("DƏRZİ", "#6b2f4d", "#ffffff"), ("KAFE", "#2b2b2b", "#e9d8a6"), ("OPTİKA", "#1f4e8c", "#ffffff"), ("MEBEL", "#7a4a2a", "#ffffff"), ("PARÇA", "#a23a5a", "#ffffff"), ("TELEFON", "#0f6e9a", "#ffffff"), ("NOTARİUS", "#24406e", "#e8c860")];
        let boards: Vec<Value> = signs.iter().filter(|x| x.1 < 0.8).map(|(x, luck)| { let (text, back, ink) = TRADES[(luck / 0.8 * 14.0) as usize % 14]; serde_json::json!({"text": text, "x": x + 0.8, "z": g + tall - 0.05, "w": 2.6, "h": 0.55, "back": back, "ink": ink}) }).collect();
        if !boards.is_empty() { match s.doc["sign"].as_array_mut() { Some(all) => all.extend(boards), None => s.doc["sign"] = boards.into() } }
        made
    }

    /// A tree or a bus before the house hides some of its upper windows too, and the wall came out smooth there on all floors. Where the reader was not sure of the wall
    /// and named no blind part, the rhythm goes on: each new column is a copy of one that was seen, the nearest first.
    fn go_on(s: &mut Strip) -> usize {
        let note = text(&s.doc["note"]).to_lowercase();
        if text(&s.doc["see"]) == "good" || s.high < 6.5 || ["blank", "blind", "windowless", "no window", "retaining"].iter().any(|w| note.contains(w)) { return 0 }
        let (a, b, up) = (s.x0 - s.shift, s.x1 - s.shift, s.ground + 3.0);
        let mut seen: Vec<(f64, f64)> = vec![];
        for key in ["open", "bay"] { for o in list(&s.doc[key]) {
            let (z, w, h) = (num(&o["z"], 0.0), num(&o["w"], 1.2), num(&o["h"], 1.5));
            if if key == "bay" { z + h < up + 1.0 } else { z < up } { continue }
            seen.extend(list(&o["x"]).map(|x| num(x, -1e4)).filter(|x| *x > a && *x < b).map(|x| (x, w)));
        } }
        seen.sort_by(|p, q| p.0.total_cmp(&q.0));
        // Windows one above the other are one column.
        let mut cols: Vec<(f64, f64)> = vec![];
        for (x, w) in seen { match cols.last_mut() { Some(c) if x - c.0 < 1.0 => c.1 = c.1.max(w), _ => cols.push((x, w)) } }
        if cols.len() < 3 { return 0 }
        let mut steps: Vec<f64> = cols.windows(2).map(|c| c[1].0 - c[0].0).collect();
        steps.sort_by(f64::total_cmp);
        let step = steps[steps.len() / 2].clamp(2.2, 6.0);
        let lim = (2.2 * step).max(7.0);
        // Where a new column goes, and which one it copies.
        let mut new: Vec<(f64, f64)> = vec![];
        let n = cols.len();
        let (first, last) = (cols[0], cols[n - 1]);
        if first.0 - first.1 / 2.0 - a > lim { let mut k = 1; while first.0 - k as f64 * step > a + 1.2 { new.push((first.0 - k as f64 * step, cols[(k - 1) % n].0)); k += 1 } }
        if b - last.0 - last.1 / 2.0 > lim { let mut k = 1; while last.0 + k as f64 * step < b - 1.2 { new.push((last.0 + k as f64 * step, cols[n - 1 - (k - 1) % n].0)); k += 1 } }
        for (k, c) in cols.windows(2).enumerate() {
            let (p, q) = (c[0], c[1]);
            if q.0 - q.1 / 2.0 - p.0 - p.1 / 2.0 <= lim { continue }
            let many = ((q.0 - p.0) / step).round().max(2.0);
            for i in 1..many as usize { new.push((p.0 + (q.0 - p.0) * i as f64 / many, if 2 * i <= many as usize { cols[k - (i - 1) % (k + 1)].0 } else { cols[k + 1 + (many as usize - i - 1) % (n - k - 1)].0 })) }
        }
        let mut made = 0;
        for key in ["open", "bal"] { for o in s.doc[key].as_array_mut().into_iter().flatten() {
            if num(&o["z"], 0.0) < up - if key == "bal" { 0.6 } else { 0.0 } || num(&o["w"], 1.2) > step * 1.05 { continue }
            let xs: Vec<f64> = list(&o["x"]).map(|x| num(x, -1e4)).collect();
            let more: Vec<f64> = new.iter().flat_map(|(to, from)| xs.iter().filter(move |x| (*x - from).abs() < 1.0).map(move |x| to + x - from)).collect();
            made += more.len();
            if let Some(all) = o["x"].as_array_mut() { all.extend(more.into_iter().map(Value::from)) }
        } }
        made
    }

    /// The same windows, bands and roof edge on another stretch.
    fn echo(&self, s: &Strip, x0: f64, x1: f64, shops: bool, lent: bool, w: (P, P), g: &Ground) -> Strip {
        let mut v = s.doc.clone();
        let (long, was) = (x1 - x0, s.x1 - s.x0);
        // Whole fronts side by side, each a little wider or narrower, as blocks repeat their sections. When that would pull the windows too far apart
        // or push them together, they keep their size and the pattern is cut off at both ends.
        let n = (long / was).round().max(1.0);
        let (n, k, cut) = match long / (n * was) { k if (0.82..1.22).contains(&k) => (n, k, 0.0), _ => { let n = (long / was).ceil(); (n, 1.0, (n * was - long) / 2.0) } };
        let copies = |x: f64, wide: f64| -> Vec<f64> {
            let p = x + s.shift - s.x0;
            if !(0.0..=was).contains(&p) { return vec![] }
            (0..n as usize).map(|c| x0 + (c as f64 * was + p) * k - cut).filter(|x| x - wide / 2.0 > x0 + 0.2 && x + wide / 2.0 < x1 - 0.2).collect()
        };
        let door = |of: &str| matches!(of, "door" | "doorsteel" | "doorglass" | "gate" | "garage" | "passage");
        let had = v["open"].clone();
        for key in ["open", "bal", "bay", "post"] { if let Some(all) = v[key].as_array_mut() { for o in all.iter_mut() {
            let of = text(&o["of"]).to_string();
            if key == "open" && !shops && matches!(of.as_str(), "shop" | "shopdoor") { o["of"] = "win2".into(); o["h"] = num(&o["h"], 2.0).min(1.9).into(); o["z"] = (s.ground + 1.3).into(); o["w"] = num(&o["w"], 1.3).min(1.6).into() }
            // The hill under the copy is another one: what stood on the pavement stands on it again.
            if key == "open" && num(&o["z"], 9e9) < s.ground + 3.0 { o["down"] = true.into() }
            let wide = num(&o["w"], 1.0);
            let mut xs: Vec<f64> = list(&o["x"]).flat_map(|x| copies(num(x, 0.0), wide)).collect();
            xs.sort_by(f64::total_cmp);
            // A street door every 15 m at most.
            if key == "open" && door(&of) { let mut last = f64::MIN; xs.retain(|x| { let ok = x - last > 15.0; if ok { last = *x } ok }) }
            o["x"] = xs.into();
        } } }
        // A stretch so short that no window fell on it: evenly spread ones.
        if list(&v["open"]).all(|o| list(&o["x"]).next().is_none()) { if let Some(all) = v["open"].as_array_mut() { for (o, old) in all.iter_mut().zip(list(&had)) {
            if door(text(&o["of"])) { continue }
            let (many, wide) = (list(&old["x"]).count() as f64, num(&o["w"], 1.0));
            let n = (many * long / was).round().min(((long - 0.4) / (wide + 0.3)).floor()).max(0.0);
            o["x"] = (0..n as usize).map(|k| Value::from(x0 + long * (k as f64 + 0.5) / n)).collect();
        } } }
        v["more"] = list(&s.doc["more"]).flat_map(|o| copies(num(&o[1], 0.0), 0.8).into_iter().map(|x| { let mut o = o.clone(); o[1] = x.into(); o }).collect::<Vec<_>>()).collect();
        v["crown"] = if n < 1.5 && cut == 0.0 { list(&s.doc["crown"]).filter_map(|o| { let mut c = o.clone(); c["x"] = (*copies(num(&o["x"], 0.0), num(&o["w"], 1.0)).first()?).into(); Some(c) }).collect() } else { Value::Null };
        // A lent front keeps the places and colours of its signs, but not the names: those shops stand somewhere else.
        v["sign"] = if lent && shops { list(&s.doc["sign"]).flat_map(|o| copies(num(&o["x"], 0.0), num(&o["w"], 1.0)).into_iter().map(|x| {
            let mut o = o.clone();
            o["x"] = x.into();
            if !text(&o["text"]).is_empty() { o["text"] = TRADES[(chance([w.0[0] + x * 3.7, w.0[1] + x], 91) * TRADES.len() as f64) as usize % TRADES.len()].into() }
            o
        }).collect::<Vec<_>>()).collect() } else { Value::Null };
        for key in ["awn", "front"] { v[key] = Value::Null }
        for l in v["line"].as_array_mut().into_iter().flatten() { l["from"] = Value::Null; l["to"] = Value::Null }
        let m = mix(w.0, w.1, (x0 + x1) / 2.0 / dist(w.0, w.1));
        Strip { doc: v, x0, x1, shift: 0.0, foot: g.at(m) + KERB, ..*s }
    }

    #[allow(clippy::too_many_arguments)]
    fn wall(&self, out: &mut Vec<Piece>, t: &mut Tiles, g: &Ground, (a, b): (P, P), s: &Strip, seed: P, (before, after): (Option<P>, bool), (cut, end): (bool, Option<Turn>), turned: &mut Vec<(P, String, f64)>, (cuts, tips, below): (&mut Vec<Cut>, &mut Vec<Vec<P>>, &[Cut])) {
        let made = std::cell::RefCell::new(vec![]);
        let long = dist(a, b);
        let d = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
        let spot = |x: f64, o: f64, z: f64| [a[0] + d[0] * x + d[1] * o, a[1] + d[1] * x - d[0] * o, s.foot + z];
        let turn = (-d[1]).atan2(d[0]).to_degrees();
        let luck = |x: f64, z: f64, salt: u64| chance([a[0] + d[0] * x + z * 7.7, a[1] + d[1] * x + z * 3.1], salt);
        let v = &s.doc;
        let style = text(&v["style"]);
        // Heights on the ruler to heights over the pavement.
        let up = |z: f64| z - s.ground;
        let land = |x: f64| { let p = spot(x, OUT + 0.4, 0.0); g.at([p[0], p[1]]) + KERB - s.foot };
        let mut round = vec![];

        // The bands of wall.
        let plain = [0.50, 0.41, 0.28];
        let mut skins: Vec<(usize, [f32; 3], f64)> = list(&v["skin"]).filter_map(|k| Some((SKINS.iter().position(|q| q.0 == text(&k[0]))?, rgb(&k[1], plain), up(num(&k[3], 1e3))))).collect();
        skins.sort_by(|p, q| p.2.total_cmp(&q.2));
        if skins.is_empty() { skins.push((0, plain, 1e3)) }
        skins.last_mut().unwrap().2 = 1e4;
        let skin = |z: f64| skins.iter().find(|k| z < k.2).unwrap_or(&skins[0]);
        let paint = |z: f64| skin(z).1;

        // The holes, and what fills them.
        let mut holes: Vec<Hole> = vec![];
        let mut fits = vec![];
        let mut open: Vec<&Value> = list(&v["open"]).collect();
        // Doors and shops first: where a reader has two things in one place, they stay.
        open.sort_by_key(|o| if matches!(text(&o["of"]), "door" | "doorsteel" | "doorglass" | "gate" | "garage" | "passage" | "shop" | "shopdoor" | "shut") { 0 } else { 1 });
        let bars = ["BarsFan", "BarsScroll", "BarsPlain", "BarsFan", "BarsBelly"][(chance(seed, 301) * 5.0) as usize % 5];
        for o in open {
            let of = text(&o["of"]);
            let foot = matches!(of, "door" | "doorsteel" | "doorglass" | "gate" | "garage" | "passage" | "shop" | "shopdoor" | "shut");
            let (w, h) = (num(&o["w"], 1.2).clamp(0.35, 12.0), num(&o["h"], 1.5).clamp(0.35, 9.0));
            for x in list(&o["x"]).map(|x| num(x, -1.0) + s.shift) {
                let (mut z, mut h) = (up(num(&o["z"], 1.0)), h);
                let low = [x - w / 2.0, x, x + w / 2.0].map(land).into_iter().fold(f64::MIN, f64::max);
                // Doors stand on the pavement, whatever the hill does.
                if foot && o["down"] == true { z = low } else if foot && z < low + 1.1 { h = (z + h - low).max(if of == "garage" || of == "gate" { 2.2 } else { 2.0 }); z = low } else if z < low + 0.12 { let e = low + 0.12 - z; h -= e; z += e }
                let q = Hole { x0: x - w / 2.0, x1: x + w / 2.0, z0: z, z1: z + h };
                if h < 0.3 || q.x0 < s.x0 + 0.04 || q.x1 > s.x1 - 0.04 || q.z1 > s.high - 0.05 || end.is_some_and(|e| q.x0 < s.x1 - e.w + 0.04 && q.x1 > s.x1 - e.w - 0.04) || holes.iter().any(|p| q.x0 < p.x1 + 0.05 && q.x1 > p.x0 - 0.05 && q.z0 < p.z1 + 0.05 && q.z1 > p.z0 - 0.05) { continue }
                holes.push(q);
                fits.push((o, x, w, z, h, foot));
            }
        }
        let foot = (0..=4).map(|k| land(s.x0 + (s.x1 - s.x0) * k as f64 / 4.0)).fold(f64::MAX, f64::min) - 0.7;
        let mut bays: Vec<Bay> = vec![];
        if let Some(e) = end.filter(|e| s.x1 - s.x0 > e.w + 0.3) {
            let c = e.piece(s.x1, foot, s.high, &holes);
            // The same corner comes off the plain body of the house, its roof and its place on the ground, 0.3 m behind the wall.
            let (at, r) = (long + OUT - e.w, if e.round { e.w - OUT } else { e.w - 0.18 });
            let from = if e.round { at } else { long - r };
            let mut ring = vec![[from, 0.0]];
            if e.round { ring.extend((1..6).map(|k| { let a = std::f64::consts::FRAC_PI_2 * k as f64 / 6.0; [at + r * a.sin(), r * a.cos() - r] })) }
            ring.extend([[long, -r], [long + 1.0, -r], [long + 1.0, 1.0], [from, 1.0]]);
            tips.push(ring.into_iter().map(|q| { let p = spot(q[0], q[1], 0.0); [p[0], p[1]] }).collect());
            bays.push(c);
        }
        for o in list(&v["bay"]) { for x in list(&o["x"]).map(|x| num(x, -1.0) + s.shift) {
            let z = up(num(&o["z"], 3.0));
            if let Some(b) = bay(o, x, (z, z + num(&o["h"], 3.0)), (s.x0, s.x1, foot, s.high), land(x), &holes, &bays) {
                let lane = |b: &Bay| self.street.as_ref().is_some_and(|l| b.line.iter().any(|q| q[1] > 0.0 && l.holds({ let p = spot(q[0], q[1], 0.0); [p[0], p[1]] }, [s.foot + b.z0, s.foot + b.z1])));
                if let Some(b) = drawn_in(b, &lane) { bays.push(b) }
            }
        } }
        for b in bays.iter().filter(|b| b.back() && b.line.iter().any(|p| p[1] < -0.2)) { let (p, q) = (spot(b.x0, 0.0, 0.0), spot(b.x1, 0.0, 0.0)); cuts.push(Cut { a: [p[0], p[1]], b: [q[0], q[1]], z0: s.foot + b.z0, z1: s.foot + b.z1 }) }
        let paint = |x: f64, z: f64| bays.iter().find(|b| b.holds(x, z)).and_then(|b| b.colour).unwrap_or_else(|| paint(z));
        // A thing on the wall, `o` metres out from the plain house. It goes along where the wall sticks out.
        let way = |dir: P| (-(d[1] * dir[0] - d[0] * dir[1])).atan2(d[0] * dir[0] + d[1] * dir[1]).to_degrees();
        let on = |x: f64, o: f64, (f, dir): (f64, P)| [x - dir[1] * (o - OUT), OUT + f + dir[0] * (o - OUT)];
        let put = |name: &'static str, x: f64, o: f64, z: f64, size: [f64; 3], colour: [f32; 3]| {
            let f = face(&bays, x, z);
            let q = on(x, o, f);
            made.borrow_mut().push(Piece { part: name, at: spot(q[0], q[1], z), turn: way(f.1), pitch: 0.0, roll: 0.0, size: [size[0] / f.1[0].max(0.5), size[1], size[2]], colour })
        };
        // Rails and columns before an open gallery stand in front, where the wall would be.
        let front = |name: &'static str, x: f64, z: f64, size: [f64; 3], colour: [f32; 3]| {
            if bays.iter().any(|b| b.back() && b.holds(x, z + 0.3)) { made.borrow_mut().push(Piece { part: name, at: spot(x, OUT, z), turn, pitch: 0.0, roll: 0.0, size, colour }) } else { put(name, x, OUT, z, size, colour) }
        };
        for b in bays.iter().filter(|b| !b.back() && !b.corner && b.z0 > 2.0) { if let Some(p) = self.called("BalScrollFoot") {
            let (n, deep) = (((b.x1 - b.x0) / 1.4).round().max(2.0), b.line.iter().map(|p| p[1]).fold(0.0, f64::max));
            for k in 0..n as usize { let x = b.x0 + 0.25 + (b.x1 - b.x0 - 0.5) * k as f64 / (n - 1.0); put(p.name, x, OUT, b.z0, [1.0, (face(&bays, x, b.z0 + 0.01).0.max(deep * 0.4) * 0.9 / 0.77).clamp(0.3, 2.0), 1.0], times(paint(x, b.z0 - 0.1), 1.05)) }
        } }
        for (o, x, w, z, h, foot) in fits {
            { {
                let (of, q) = (text(&o["of"]), Hole { x0: x - w / 2.0, x1: x + w / 2.0, z0: z, z1: z + h });
                let (frame, top) = (text(&o["frame"]), text(&o["top"]));
                // Long glass is several panes side by side.
                let one = self.find(of, frame, top, w.min(3.4), h, 0.0).map_or(1.5, |p| p.w);
                let n = if matches!(of, "wide" | "shop" | "shut" | "win3" | "garage") { (w / one / 1.15).round().max(1.0) } else { 1.0 };
                for k in 0..n as usize {
                    let (pw, px) = (w / n, q.x0 + w / n * (k as f64 + 0.5));
                    if let Some(p) = self.find(of, frame, top, pw, h, luck(px, z, 302)) { put(p.name, px, OUT, z, [pw / p.w, 1.0, h / p.h], paint(x, z + h / 2.0)) }
                }
                let stone = rgb(&o["trimcolour"], times(paint(x, z + 0.05), 1.12));
                let name = match (text(&o["trim"]), style) { ("plain", "stalin") => "TrimStalin", ("plain", _) => "TrimPlain", ("ears", _) => "TrimEars", ("hood", "oilboom") if chance(seed, 303) < 0.5 => "TrimRich", ("hood", _) => "TrimHood",
                    ("pediment", _) => "TrimPediment", ("arch", _) => "TrimArch", ("key", _) => "TrimKey", _ => "" };
                let nominal = if name == "TrimKey" { 2.1 } else { 1.6 };
                if let Some(p) = self.called(name) { put(p.name, x, OUT, z, [w / 1.3, 1.0, h / nominal], stone) }
                if !foot && num(&o["sill"], if o["sill"] == true { 1.0 } else { 0.0 }) > 0.0 { if let Some(p) = self.called(if style == "oilboom" && chance(seed, 304) < 0.4 { "SillBrackets" } else { "Sill" }) { put(p.name, x, OUT, z, [w / 1.3, 1.0, 1.0], stone) } }
                if num(&o["bars"], if o["bars"] == true { 1.0 } else { 0.0 }) > 0.0 { if let Some(p) = self.called(bars) { put(p.name, x, OUT, z, [w / 1.3, 1.0, h / 1.6], [0.03; 3]) } }
                // A photographed door well above the pavement has its steps: a landing before it, and a flight down along the wall to the side with more room.
                let rise = z - [x - w / 2.0, x, x + w / 2.0].map(land).into_iter().fold(f64::MAX, f64::min);
                if matches!(of, "door" | "doorsteel" | "doorglass" | "shopdoor") && o["down"] != true && (0.5..3.2).contains(&rise) && w < 3.5 {
                    let (n, half) = ((rise / 0.17).ceil(), w / 2.0 + 0.25);
                    let side = if s.x1 - x > x - s.x0 { 1.0 } else { -1.0 };
                    let there = |x: f64, o: f64, z: f64| spot(x, OUT + o, z);
                    let here = spot(x, OUT + 0.6, 0.0);
                    let m = t.of([here[0], here[1]], SKINS_AT + 2);
                    for k in 0..n as usize {
                        let (from, to) = if k == 0 { (-half, half) } else { (half + 0.29 * (k as f64 - 1.0), half + 0.29 * k as f64) };
                        let (p, q) = if side > 0.0 { (x + from, x + to) } else { (x - to, x - from) };
                        let (mid, ring, high) = ([(p + q) / 2.0, 0.55], [[p, 0.0], [p, 1.1], [q, 1.1], [q, 0.0]], z - rise / n * k as f64);
                        block(m, &there, mid, &ring, (land(mid[0]) - 0.5, high), (1.0, 1.0), SKINS[2].1);
                        lid(m, &there, mid, &ring, high, SKINS[2].1);
                    }
                    m.paint([0.39, 0.36, 0.31]);
                }
            } }
        }

        // Balconies from metres of rail, two ends and their supports.
        for o in list(&v["bal"]) {
            let kind = match text(&o["of"]) { "iron" => if style == "soviet" { "BalFan" } else if style == "oilboom" || style == "stalin" || chance(seed, 305) < 0.4 { "BalScroll" } else { "BalPlain" }, "stone" => "BalBaluster", "solid" => if style == "soviet" { "BalPanel" } else { "BalPlaster" },
                "glazed" => if luck(num(&o["z"], 0.0), 0.0, 306) < 0.65 { "BalWhite" } else { "BalBrown" }, "tin" => "BalTin", "wood" => "BalWood", "glass" => "BalGlass", _ => "BalPlain" };
            let (w, deep) = (num(&o["w"], 2.4).clamp(0.9, 40.0), (num(&o["d"], 0.9) / 0.9).clamp(0.5, 1.8));
            let colour = rgb(&o["colour"], if matches!(kind, "BalScroll" | "BalFan" | "BalPlain") { [0.02; 3] } else { times(paint(-1e3, up(num(&o["z"], 3.0))), 1.05) });
            for x in list(&o["x"]).map(|x| num(x, -1.0) + s.shift) {
                let z = up(num(&o["z"], 3.0));
                if x < s.x0 - 0.5 || x > s.x1 + 0.5 || z < 1.8 || z > s.high { continue }
                // A closed balcony that is written down as a bay too is one and the same thing.
                if matches!(text(&o["of"]), "glazed" | "tin" | "wood") && bays.iter().any(|b| !b.back() && !b.corner && b.holds(x, z + 0.9)) { continue }
                let n = (w - 0.1).round().max(1.0);
                for k in 0..n as usize { if let Some(p) = self.called(&format!("{kind}Mid")) { front(p.name, x - w / 2.0 + w / n * (k as f64 + 0.5), z, [w / n / p.w, deep, 1.0], colour) } }
                if let Some(p) = self.called(&format!("{kind}End")) { front(p.name, x - w / 2.0, z, [1.0, deep, 1.0], colour); front(p.name, x + w / 2.0, z, [-1.0, deep, 1.0], colour) }
                if let Some(p) = self.called(&format!("{kind}Foot")) { let n = (w / 1.5).round().max(2.0); for k in 0..n as usize { put(p.name, x - w / 2.0 + 0.25 + (w - 0.5) * k as f64 / (n - 1.0), OUT, z, [1.0, deep, 1.0], times(paint(x, z), 1.05)) } }
            }
        }

        // What runs along the wall.
        for o in list(&v["line"]) {
            let of = text(&o["of"]);
            let (z, h) = (up(num(&o["z"], 1e3)), num(&o["h"], 0.3).clamp(0.06, 2.4));
            let (mut x0, mut x1) = ((num(&o["from"], -1e3) + s.shift).max(s.x0), (num(&o["to"], 1e3) + s.shift).min(s.x1));
            if x1 - x0 < 0.4 || z < 0.1 || z > s.high + 1.5 { continue }
            let Some(p) = self.named(of, "metre").into_iter().min_by(|p, q| (h / p.h).ln().abs().total_cmp(&(h / q.h).ln().abs())) else { continue };
            let colour = rgb(&o["colour"], times(paint(-1e3, z), 1.08));
            // Where it goes round the corner of the house a corner piece takes half a metre of both walls.
            if let Some(c) = self.called(&format!("{}Corner", &p.name[3..])).filter(|_| x1 - x0 > 1.6) {
                let size = [1.0, 1.0, h / p.h];
                if let Some(d) = before.filter(|_| x0 < 0.05) { round.push((c.name, spot(x0, OUT, z), (-d[1]).atan2(d[0]).to_degrees(), size, colour, of)); x0 += 0.5 }
                if after && x1 > long - 0.05 { round.push((c.name, spot(x1, OUT, z), turn, size, colour, of)); x1 -= 0.5 }
            }
            let deep = (num(&o["d"], p.out) / p.out.max(0.02)).clamp(0.5, 1.8);
            let level = z + h / 2.0;
            let gallery = bays.iter().any(|b| b.back() && level > b.z0 && level < b.z1) && matches!(of, "balustrade" | "canopy" | "ledge" | "bracket");
            for (mut u, mut v, b) in outline(if gallery { &[] } else { &bays }, x0, x1, level) {
                let l = dist(u, v);
                if l < 0.12 { continue }
                let dir = [(v[0] - u[0]) / l, (v[1] - u[1]) / l];
                // The front of a square bay reaches over the ends of its two sides.
                if b.is_some_and(|b| !b.back() && b.line.len() == 4) && dir[0] > 0.999 { u[0] -= p.out * deep; v[0] += p.out * deep }
                let (l, n) = (dist(u, v), (dist(u, v) / p.w).round().max(1.0));
                for k in 0..n as usize {
                    let m = mix(u, v, (k as f64 + 0.5) / n);
                    made.borrow_mut().push(Piece { part: p.name, at: spot(m[0], OUT + m[1], z), turn: way(dir), pitch: 0.0, roll: 0.0, size: [l / n / p.w, deep, h / p.h], colour });
                }
            }
        }
        // What stands upright.
        for o in list(&v["post"]) {
            let of = text(&o["of"]);
            let Some(p) = self.named(of, "metre").first().copied() else { continue };
            let (z0, z1) = (up(num(&o["from"], s.ground)).max(land((s.x0 + s.x1) / 2.0) - 0.4), up(num(&o["to"], s.ground + s.high)).min(s.high));
            if z1 - z0 < 0.6 { continue }
            let (n, wide) = (((z1 - z0) / p.h).round().max(1.0), num(&o["w"], p.w) / p.w);
            for x in list(&o["x"]).map(|x| num(x, -1.0) + s.shift) {
                if x < s.x0 - 0.3 || x > s.x1 + 0.3 { continue }
                let x = x.clamp(s.x0 + 0.1, s.x1 - 0.1);
                let colour = rgb(&o["colour"], if of == "pipe" { [0.35, 0.33, 0.30] } else { times(paint(x, (z0 + z1) / 2.0), 1.08) });
                // Columns stand in front of a gallery, pilasters are on its wall. A post goes up straight: its middle says where the wall is.
                let f = face(&bays, x, (z0 + z1) / 2.0);
                let f = if of == "column" && f.0 < 0.0 { (0.0, [1.0, 0.0]) } else { f };
                // Where a round column would stand on a lane, a flat one on the wall takes its place, or none.
                let lane = |out: f64, z: [f64; 2]| self.street.as_ref().is_some_and(|l| l.holds({ let q = spot(x, OUT + f.0 + out, 0.0); [q[0], q[1]] }, [s.foot + z[0], s.foot + z[1]]));
                let flat = self.named("pilaster", "metre").first().copied().filter(|_| matches!(of, "column" | "fluted"));
                let Some(p) = beside_lane(&[Some(p), flat], &|p| lane(p.out, [z0, z1])) else { continue };
                let stand = |name: &'static str, x: f64, z: f64, size: [f64; 3], colour: [f32; 3]| made.borrow_mut().push(Piece { part: name, at: spot(x, OUT + f.0, z), turn: way(f.1), pitch: 0.0, roll: 0.0, size, colour });
                let wide = if of == "quoin" && x > (s.x0 + s.x1) / 2.0 { -wide.clamp(0.5, 2.0) } else { wide.clamp(0.5, 2.0) };
                for k in 0..n as usize { stand(p.name, x, z0 + (z1 - z0) * k as f64 / n, [wide, 1.0, (z1 - z0) / n / p.h], colour) }
                if matches!(of, "pilaster" | "fluted" | "column") {
                    if let Some(c) = self.called(match text(&o["cap"]) { "ionic" => "CapIonic", "leaf" => "CapLeaf", _ => "CapPlain" }).filter(|c| !lane(c.out, [z1 - c.h, z1])) { stand(c.name, x, z1 - c.h * wide.abs().min(1.4), [wide, 1.0, wide.abs().min(1.4)], colour) }
                    if let Some(c) = self.called("PostFoot").filter(|c| !lane(c.out, [z0, z0 + c.h])) { stand(c.name, x, z0, [wide, 1.0, 1.0], colour) }
                }
            }
        }
        // What rises above the eave: towers with their domes, gables, teeth, a floor that stands back.
        let there = |x: f64, o: f64, z: f64| spot(x, OUT + o, z);
        for o in list(&v["crown"]) {
            let (of, w, h) = (text(&o["of"]), num(&o["w"], 3.0).clamp(0.8, 60.0), num(&o["h"], 2.0).clamp(0.3, 25.0));
            let x = num(&o["x"], -1e3) + s.shift;
            if x < s.x0 - 0.5 || x > s.x1 + 0.5 { continue }
            let z = s.high;
            let (kind, own) = (SKINS.iter().position(|q| q.0 == text(&o["skin"])).unwrap_or(skin(z - 0.1).0), rgb(&o["colour"], skin(z - 0.1).1));
            let here = spot(x, 0.0, 0.0);
            // Its window: the part, how wide and high, and how far up. A hole of the same size is cut for it.
            let v = &o["win"];
            let fit = |room: f64, h: f64| -> Option<(&Part, f64, f64, f64)> {
                if v.is_null() || room < 0.7 || h < 0.8 { return None }
                let (w, tall) = (num(&v["w"], 1.0).clamp(0.4, 4.0).min(room - 0.2), num(&v["h"], 1.6).clamp(0.4, h - 0.3));
                Some((self.find(text(&v["of"]), text(&v["frame"]), text(&v["top"]), w, tall, 0.0)?, w, tall, z + (h - tall) * 0.45))
            };
            let glass = |(p, w, tall, up): (&Part, f64, f64, f64), c: P, turn: f64| made.borrow_mut().push(Piece { part: p.name, at: there(c[0], c[1], up), turn, pitch: 0.0, roll: 0.0, size: [w / p.w, 1.0, tall / p.h], colour: own });
            match of {
                "tower" => {
                    let n = match text(&o["shape"]) { "round" => 16, "eight" => 8, _ => 4 };
                    let mid = [x, -w / 2.0 + bays.iter().find(|b| b.corner).map_or(0.0, |b| face(std::slice::from_ref(b), x, z - 0.2).0 * 0.6)];
                    let turn0 = std::f64::consts::PI / n as f64;
                    let r = w / 2.0 / turn0.cos();
                    let ring: Vec<P> = (0..n).map(|k| { let a = std::f64::consts::FRAC_PI_2 + turn0 - std::f64::consts::TAU * k as f64 / n as f64; [mid[0] + r * a.cos(), mid[1] + r * a.sin()] }).collect();
                    let m = t.of([here[0], here[1]], SKINS_AT + kind);
                    let mut panes = vec![];
                    for k in 0..n {
                        let (p, q) = (ring[k], ring[(k + 1) % n]);
                        let l = dist(p, q);
                        let dir = [(q[0] - p[0]) / l, (q[1] - p[1]) / l];
                        // A round one has a window on every fourth face, and none looks back over the roof.
                        let one = fit(l, h - 0.35).filter(|_| dir[0] > -0.3 && (n < 16 || k % 4 == 0));
                        pane(m, &there, (p, q), (z - 0.3, z + h), &one.iter().map(|f| [l / 2.0, f.1, f.3, f.3 + f.2]).collect::<Vec<_>>(), SKINS[kind].1);
                        if let Some(f) = one { panes.push((f, mix(p, q, 0.5), way(dir))) }
                    }
                    // A ledge under the roof of the tower.
                    let k = 1.0 + 0.5 / w;
                    block(m, &there, mid, &ring, (z + h - 0.35, z + h - 0.1), (1.0, k), SKINS[kind].1);
                    block(m, &there, mid, &ring, (z + h - 0.1, z + h), (k, k), SKINS[kind].1);
                    let wide: Vec<P> = ring.iter().map(|p| [mid[0] + (p[0] - mid[0]) * k, mid[1] + (p[1] - mid[1]) * k]).collect();
                    lid(m, &there, mid, &wide, z + h, SKINS[kind].1);
                    m.paint(own);
                    let (high, cap) = (num(&o["cap_h"], w * 0.6).clamp(0.3, 20.0), t.of([here[0], here[1]], SKINS_AT + 8));
                    let steps: &[(f64, f64)] = match text(&o["cap"]) { "dome" => &[(0.0, 1.0), (0.2, 0.98), (0.4, 0.92), (0.6, 0.8), (0.78, 0.63), (0.92, 0.38), (1.0, 0.0)], "cone" => &[(0.0, 1.0), (1.0, 0.0)],
                        "onion" => &[(0.0, 0.8), (0.1, 0.95), (0.25, 1.02), (0.42, 0.9), (0.58, 0.6), (0.72, 0.32), (0.85, 0.12), (1.0, 0.0)], _ => &[] };
                    for s in steps.windows(2) { block(cap, &there, mid, &ring, (z + h + high * s[0].0, z + h + high * s[1].0), (s[0].1, s[1].1), SKINS[8].1) }
                    cap.paint(rgb(&o["cap_colour"], [0.16, 0.20, 0.19]));
                    for (f, c, turn) in panes { glass(f, c, turn) }
                }
                "gable" => {
                    let half = w / 2.0;
                    let edge: Vec<P> = match text(&o["shape"]) {
                        "round" => (0..=12).map(|k| { let a = std::f64::consts::PI * k as f64 / 12.0; [x + half * a.cos(), h * a.sin()] }).collect(),
                        "step" => vec![[x + half, 0.0], [x + half, h * 0.35], [x + half * 0.62, h * 0.35], [x + half * 0.62, h * 0.7], [x + half * 0.3, h * 0.7], [x + half * 0.3, h], [x - half * 0.3, h], [x - half * 0.3, h * 0.7], [x - half * 0.62, h * 0.7], [x - half * 0.62, h * 0.35], [x - half, h * 0.35], [x - half, 0.0]],
                        _ => vec![[x + half, 0.0], [x, h], [x - half, 0.0]],
                    };
                    let m = t.of([here[0], here[1]], SKINS_AT + kind);
                    let one = fit(w * 0.6, h * 0.75);
                    let hole: Vec<Vec<P>> = one.iter().map(|f| { let (l, r, a, b) = (x - f.1 / 2.0, x + f.1 / 2.0, f.3 - z, f.3 - z + f.2); vec![[l, a], [r, a], [r, b], [l, b]] }).collect();
                    for (o, flip, holes) in [(0.0, false, &hole[..]), (-0.4, true, &[])] {
                        for mut c in crate::surface::triangles(&crate::poly(&edge, holes)) { if flip { c.swap(1, 2) } let c = [c[0], c[1], c[2], c[0]]; quad(m, c.map(|c| there(c[0], o, z + c[1])), c, SKINS[kind].1) }
                    }
                    for q in edge.windows(2) {
                        let (a, b) = (q[0], q[1]);
                        quad(m, [there(a[0], 0.0, z + a[1]), there(a[0], -0.4, z + a[1]), there(b[0], -0.4, z + b[1]), there(b[0], 0.0, z + b[1])], [[0.0, 0.0], [0.4, 0.0], [0.4, dist(a, b)], [0.0, dist(a, b)]], SKINS[kind].1);
                    }
                    m.paint(own);
                    if let Some(f) = one { glass(f, [x, 0.0], turn) }
                }
                "teeth" | "floor" => {
                    let (x0, x1) = ((x - w / 2.0).max(s.x0), (x + w / 2.0).min(s.x1));
                    let (front, deep) = if of == "floor" { (-num(&o["d"], 1.5).clamp(0.3, 8.0), 6.0) } else { (0.0, 0.4) };
                    let n = if of == "teeth" { ((x1 - x0) / 1.3).round().max(1.0) } else { 1.0 };
                    let m = t.of([here[0], here[1]], SKINS_AT + kind);
                    let wins = num(&v["n"], 0.0).clamp(0.0, 40.0) as usize;
                    for k in 0..n as usize {
                        let c = x0 + (x1 - x0) * (k as f64 + 0.5) / n;
                        let half = if of == "teeth" { 0.35 } else { (x1 - x0) / 2.0 };
                        let ring = [[c - half, front], [c + half, front], [c + half, front - deep], [c - half, front - deep]];
                        let one = fit((x1 - x0) / wins.max(1) as f64, h).filter(|_| of == "floor" && wins > 0);
                        for i in 0..4 {
                            let holes: Vec<[f64; 4]> = one.iter().filter(|_| i == 0).flat_map(|f| (0..wins).map(move |k| [(x1 - x0) * (k as f64 + 0.5) / wins as f64, f.1, f.3, f.3 + f.2])).collect();
                            pane(m, &there, (ring[i], ring[(i + 1) % 4]), (z - 0.2, z + h), &holes, SKINS[kind].1);
                            if let Some(f) = one { for q in &holes { glass(f, [x0 + q[0], front], turn) } }
                        }
                        lid(m, &there, [c, front - deep / 2.0], &ring, z + h, SKINS[kind].1);
                    }
                    m.paint(own);
                }
                _ => {}
            }
        }
        for o in list(&v["sign"]) {
            let (x, z, w, h) = (num(&o["x"], -1.0) + s.shift, up(num(&o["z"], 3.0)), num(&o["w"], 2.0).clamp(0.4, 24.0), num(&o["h"], 0.6).clamp(0.2, 3.0));
            if x - w / 2.0 < s.x0 - 1.0 || x + w / 2.0 > s.x1 + 1.0 || z < 0.3 || z > s.high + 2.0 { continue }
            let boxed = text(&o["back"]).len() >= 6;
            if boxed { if let Some(p) = self.called("SignBox") {
                let n = (w / p.w).round().max(1.0);
                for k in 0..n as usize { put(p.name, x - w / 2.0 + w * (k as f64 + 0.5) / n, OUT, z, [w / n / p.w, 1.0, h / p.h], rgb(&o["back"], [0.5; 3])) }
            } }
            let (at, flat) = (spot(x, 0.0, 0.0), face(&bays, x, z));
            self.letters(t.of([at[0], at[1]], LETTERS), &crate::names::plain(text(&o["text"])), w * 0.9, h * if boxed { 0.6 } else { 0.9 }, rgb(&o["ink"], if boxed { [0.9; 3] } else { [0.05; 3] }), &|u, q| { let p = on(x, OUT + if boxed { 0.14 } else { 0.03 }, flat); spot(p[0] + u * flat.1[0], p[1] + u * flat.1[1], z + h / 2.0 + q) });
        }
        for o in list(&v["awn"]) {
            let (x, z, w) = (num(&o["x"], -1.0) + s.shift, up(num(&o["z"], 2.6)), num(&o["w"], 2.0).clamp(0.6, 24.0));
            if x - w / 2.0 < s.x0 - 0.6 || x + w / 2.0 > s.x1 + 0.6 { continue }
            let of = if text(&o["of"]).is_empty() { "flat" } else { text(&o["of"]) };
            let colour = rgb(&o["colour"], [0.35, 0.05, 0.04]);
            let deep = |p: &Part| (num(&o["d"], p.out) / p.out.max(0.1)).clamp(0.4, 1.7);
            if let Some(p) = self.named(of, "metre").first() { let n = (w / p.w).round().max(1.0); for k in 0..n as usize { put(p.name, x - w / 2.0 + w * (k as f64 + 0.5) / n, OUT, z, [w / n / p.w, deep(p), 1.0], colour) } }
            if let Some(p) = self.named(of, "end").first() { put(p.name, x - w / 2.0, OUT, z, [1.0, deep(p), 1.0], colour); put(p.name, x + w / 2.0, OUT, z, [-1.0, deep(p), 1.0], colour) }
        }
        for o in list(&v["more"]) {
            let (of, x, z) = (text(&o[0]), num(&o[1], -1.0) + s.shift, up(num(&o[2], 2.0)));
            let all = self.named(of, "more");
            if all.is_empty() || x < s.x0 || x > s.x1 || z < 0.0 || z > s.high { continue }
            put(all[(luck(x, z, 307) * all.len() as f64) as usize % all.len()].name, x, OUT, z, [1.0; 3], if matches!(of, "medallion" | "mask" | "relief") { times(paint(x, z), 1.1) } else { [0.6; 3] });
        }

        out.append(&mut made.borrow_mut());
        // Two walls share one corner piece.
        for (name, at, turn, size, colour, of) in round {
            if turned.iter().any(|q| q.1 == of && dist(q.0, [at[0], at[1]]) < 0.3 && (q.2 - at[2]).abs() < 0.35) { continue }
            turned.push(([at[0], at[1]], of.to_string(), at[2]));
            out.push(Piece { part: name, at, turn, pitch: 0.0, roll: 0.0, size, colour });
        }

        // Where a passage runs through below the ground: on a slope the wall reaches down into it.
        let dug = |x: f64, z: f64| below.iter().any(|c| c.on(a, b).is_some_and(|q| x > q[0] && x < q[1]) && z > c.z0 - s.foot && z < c.z1 - s.foot);
        holes.extend(below.iter().filter_map(|c| { let [x0, x1] = c.on(a, b)?; Some(Hole { x0, x1, z0: c.z0 - s.foot, z1: c.z1 - s.foot }) }));

        // The wall itself: everything that is not a hole.
        let sorted = |mut v: Vec<f64>| { v.sort_by(f64::total_cmp); v.dedup_by(|a, b| (*a - *b).abs() < 1e-4); v };
        let zs = sorted([foot, s.high].into_iter().chain(holes.iter().flat_map(|h| [h.z0, h.z1])).chain(bays.iter().flat_map(|b| [b.z0, b.z1])).chain(skins.iter().map(|k| k.2)).filter(|z| *z >= foot && *z <= s.high).collect());
        let m = spot((s.x0 + s.x1) / 2.0, 0.0, 0.0);
        for r in zs.windows(2) {
            let mid = (r[0] + r[1]) / 2.0;
            let (kind, colour, _) = *skin(mid);
            for (p, q, b) in outline(&bays, s.x0, s.x1, mid) {
                let (kind, colour) = (b.and_then(|b| b.skin).unwrap_or(kind), b.and_then(|b| b.colour).unwrap_or(colour));
                let mesh = t.of([m[0], m[1]], SKINS_AT + kind);
                let w = q[0] - p[0];
                let o = |x: f64| if w < 1e-6 { p[1] } else { p[1] + (q[1] - p[1]) * (x - p[0]) / w };
                if w < 1e-6 {
                    let (u, v) = (p[0] + p[1].abs(), p[0] + q[1].abs());
                    quad(mesh, [spot(p[0], OUT + p[1], r[0]), spot(q[0], OUT + q[1], r[0]), spot(q[0], OUT + q[1], r[1]), spot(p[0], OUT + p[1], r[1])], [[u, r[0]], [v, r[0]], [v, r[1]], [u, r[1]]], SKINS[kind].1);
                } else {
                    let xs = sorted([p[0], q[0]].into_iter().chain(holes.iter().filter(|h| mid > h.z0 && mid < h.z1).flat_map(|h| [h.x0, h.x1])).filter(|x| *x >= p[0] && *x <= q[0]).collect());
                    for x in xs.windows(2) {
                        let at = (x[0] + x[1]) / 2.0;
                        if holes.iter().any(|h| at > h.x0 && at < h.x1 && mid > h.z0 && mid < h.z1) { continue }
                        quad(mesh, [spot(x[0], OUT + o(x[0]), r[0]), spot(x[1], OUT + o(x[1]), r[0]), spot(x[1], OUT + o(x[1]), r[1]), spot(x[0], OUT + o(x[0]), r[1])], [[x[0], r[0]], [x[1], r[0]], [x[1], r[1]], [x[0], r[1]]], SKINS[kind].1);
                    }
                }
                mesh.paint(colour);
            }
            let mesh = t.of([m[0], m[1]], SKINS_AT + kind);
            // Its two ends, back to the house, where no corner goes on.
            if !cut && !dug(s.x0 + 0.01, mid) { quad(mesh, [spot(s.x0, 0.0, r[0]), spot(s.x0, OUT, r[0]), spot(s.x0, OUT, r[1]), spot(s.x0, 0.0, r[1])], [[0.0, r[0]], [OUT, r[0]], [OUT, r[1]], [0.0, r[1]]], SKINS[kind].1) }
            if !bays.iter().any(|b| b.corner) && !dug(s.x1 - 0.01, mid) { quad(mesh, [spot(s.x1, OUT, r[0]), spot(s.x1, 0.0, r[0]), spot(s.x1, 0.0, r[1]), spot(s.x1, OUT, r[1])], [[0.0, r[0]], [OUT, r[0]], [OUT, r[1]], [0.0, r[1]]], SKINS[kind].1) }
            mesh.paint(colour);
        }
        // Below and above a bay, or the floor and the ceiling of a gallery.
        for b in bays.iter().filter(|b| !b.corner) { for (z, low) in [(b.z0, true), (b.z1, false)] {
            if low && z < foot + 0.01 { continue }
            let (kind, colour, _) = *skin((b.z0 + b.z1) / 2.0);
            let (kind, colour) = (b.skin.unwrap_or(kind), b.colour.unwrap_or(colour));
            let mesh = t.of([m[0], m[1]], SKINS_AT + kind);
            for s in b.line.windows(2).filter(|s| s[1][0] - s[0][0] > 1e-6) {
                let mut c = [[s[0][0], 0.0], s[0], s[1], [s[1][0], 0.0]];
                if low { c.reverse() }
                quad(mesh, c.map(|c| spot(c[0], OUT + c[1], z)), c, SKINS[kind].1);
            }
            mesh.paint(colour);
        } }
        let (kind, colour, _) = *skin(s.high - 0.1);
        let mesh = t.of([m[0], m[1]], SKINS_AT + kind);
        // The rim on top, up to the roof behind it. It goes round a cut corner.
        let rim = [([s.x0, 0.0], [bays.iter().find(|b| b.corner).map_or(s.x1, |b| b.x0), 0.0])].into_iter().chain(bays.iter().filter(|b| b.corner).flat_map(|b| b.line.windows(2).map(|w| (w[0], w[1]))));
        for (p, q) in rim {
            let l = dist(p, q).max(1e-6);
            let n = [(q[1] - p[1]) / l * 0.5, -(q[0] - p[0]) / l * 0.5];
            let c = [p, q, [q[0] + n[0], q[1] + n[1]], [p[0] + n[0], p[1] + n[1]]];
            quad(mesh, c.map(|c| spot(c[0], OUT + c[1], s.high)), c, SKINS[kind].1);
        }
        mesh.paint(colour);
    }

    /// Flat letters, as wide as fits, in the middle of `place(0, 0)`.
    fn letters(&self, m: &mut Mesh, text: &str, wide: f64, high: f64, ink: [f32; 3], place: &dyn Fn(f64, f64) -> [f64; 3]) {
        let Ok(face) = ttf_parser::Face::parse(&self.font, 0) else { return };
        let text: String = text.chars().take(48).collect();
        let glyph = |c: char| face.glyph_index(c).or_else(|| face.glyph_index(c.to_uppercase().next().unwrap_or(c)));
        let long: f64 = text.chars().filter_map(glyph).map(|g| face.glyph_hor_advance(g).unwrap_or(500) as f64).sum();
        if long < 1.0 { return }
        let cap = face.capital_height().unwrap_or(700) as f64;
        let k = (wide / long).min(high / cap);
        let mut x = -long * k / 2.0;
        for g in text.chars().filter_map(glyph) {
            let mut pen = Pen { rings: vec![], at: [0.0; 2] };
            face.outline_glyph(g, &mut pen);
            let rings: Vec<Vec<P>> = pen.rings.into_iter().filter(|r| r.len() > 2).collect();
            // Outer lines run one way, the holes in o and a the other way.
            let (outer, inner): (Vec<_>, Vec<_>) = rings.iter().partition(|r| crate::osm::area(r) < 0.0);
            for o in &outer {
                let own: Vec<_> = inner.iter().filter(|h| crate::osm::inside(h[0], o)).collect();
                let mut flat: Vec<f64> = o.iter().flatten().copied().collect();
                let mut at = vec![];
                for h in own { at.push(flat.len() / 2); flat.extend(h.iter().flatten()) }
                for c in earcutr::earcut(&flat, &at, 2).unwrap_or_default().chunks(3) {
                    let p = [c[0], c[1], c[2]].map(|i| [flat[i * 2] * k + x, (flat[i * 2 + 1] - cap / 2.0) * k]);
                    let ccw = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) > 0.0;
                    let q = p.map(|p| place(p[0], p[1]));
                    if ccw { m.tri(q[0], q[1], q[2]) } else { m.tri(q[0], q[2], q[1]) }
                }
            }
            x += face.glyph_hor_advance(g).unwrap_or(500) as f64 * k;
        }
        m.paint(ink);
    }
}

/// Collects the outline of a letter; curves become a few straight lines.
struct Pen { rings: Vec<Vec<P>>, at: P }
impl Pen { fn go(&mut self, p: P) { self.at = p; if let Some(r) = self.rings.last_mut() { r.push(p) } } }
impl ttf_parser::OutlineBuilder for Pen {
    fn move_to(&mut self, x: f32, y: f32) { self.rings.push(vec![]); self.go([x as f64, y as f64]) }
    fn line_to(&mut self, x: f32, y: f32) { self.go([x as f64, y as f64]) }
    fn quad_to(&mut self, a: f32, b: f32, x: f32, y: f32) {
        let (s, c, e) = (self.at, [a as f64, b as f64], [x as f64, y as f64]);
        for k in 1..=4 { let t = k as f64 / 4.0; self.go([0, 1].map(|i| s[i] * (1.0 - t).powi(2) + c[i] * 2.0 * t * (1.0 - t) + e[i] * t * t)) }
    }
    fn curve_to(&mut self, a: f32, b: f32, c: f32, d: f32, x: f32, y: f32) {
        let (s, p, q, e) = (self.at, [a as f64, b as f64], [c as f64, d as f64], [x as f64, y as f64]);
        for k in 1..=5 { let t = k as f64 / 5.0; let r = 1.0 - t; self.go([0, 1].map(|i| s[i] * r.powi(3) + p[i] * 3.0 * r * r * t + q[i] * 3.0 * r * t * t + e[i] * t.powi(3))) }
    }
    fn close(&mut self) { if let Some(r) = self.rings.last_mut() { if r.len() > 1 && r[0] == r[r.len() - 1] { r.pop(); } } }
}

/// A flat piece with four corners, against the clock seen from outside, with its place on the picture in metres.
pub fn quad(m: &mut Mesh, p: [[f64; 3]; 4], uv: [[f64; 2]; 4], size: f64) {
    for t in [[0, 1, 2], [0, 2, 3]] {
        let had = m.v.len();
        m.tri(p[t[0]], p[t[1]], p[t[2]]);
        if m.v.len() > had { m.uv.extend(t.map(|k| [(uv[k][0] / size) as f32, (-uv[k][1] / size) as f32])) }
    }
}

/// All heights of a reading made `k` times as high, measured from the pavement.
fn stretch(v: &Value, ground: f64, k: f64) -> Value {
    let mut v = v.clone();
    let z = |x: &mut Value| if let Some(n) = x.as_f64() { *x = (ground + (n - ground) * k).into() };
    for s in v["skin"].as_array_mut().into_iter().flatten() { z(&mut s[2]); z(&mut s[3]) }
    for key in ["open", "bal", "line", "sign", "awn"] { for o in v[key].as_array_mut().into_iter().flatten() { z(&mut o["z"]) } }
    for o in v["bay"].as_array_mut().into_iter().flatten() { z(&mut o["z"]); if let Some(h) = o["h"].as_f64() { o["h"] = (h * k).into() } }
    for o in v["post"].as_array_mut().into_iter().flatten() { z(&mut o["from"]); z(&mut o["to"]) }
    for o in v["more"].as_array_mut().into_iter().flatten() { z(&mut o[2]) }
    v
}

#[cfg(test)]
mod tests {
    #[test]
    fn a_loud_paint_is_not_lent() {
        let front = |kind: &str, colour: &str| serde_json::json!({ "skin": [[kind, colour, 99]] });
        assert!(super::loud(&front("plaster", "ef741b")) > 0.85);
        assert!(super::loud(&front("plaster", "d9c49a")) < 0.35);
        assert!(super::loud(&front("brick", "b4532b")) == 0.0);
    }
    #[test]
    fn a_glass_front_is_not_a_bare_wall() {
        // The glass tower on a stone foot at 40.3763 49.8586: twenty windows below, forty metres of glass above.
        let tower = |upper: &str| super::Strip { doc: serde_json::json!({ "see": "part", "skin": [["stone", "#c5bba7", 0.9, 16.5], [upper, "#638093", 16.5, 59.7]],
            "open": [{ "of": "win2", "x": [1, 4.4, 7.8, 14.8, 18.2, 21.6], "z": 7.1, "w": 1.6, "h": 2.3 }, { "of": "win2", "x": [1, 4.4, 7.8, 14.8, 18.2, 21.6], "z": 11.7, "w": 1.6, "h": 2.3 }, { "of": "wide", "x": [11.2], "z": 6.2, "w": 2.8, "h": 8.3 }] }),
            x0: 0.0, x1: 23.0, shift: 0.0, ground: 0.9, high: 58.8, foot: 0.0 };
        assert!(!tower("glass").bare(), "its windows are the glass");
        assert!(tower("plaster").bare(), "the same wall of plaster has far too few");
        // The shops in a glass drum at 40.3854 49.8231, and the blue office with white bands between its floors of glass.
        let banded = |skin: serde_json::Value, long: f64, high: f64| super::Strip { doc: serde_json::json!({ "see": "good", "skin": skin, "open": [{ "of": "shop", "x": [2.6], "z": 0.9, "w": 2.2, "h": 2.3 }] }), x0: 0.0, x1: long, shift: 0.0, ground: 0.0, high, foot: 0.0 };
        assert!(!banded(serde_json::json!([["stone", "#cbb29e", 0, 4.2], ["glass", "#6f8792", 4.2, 12.2], ["stone", "#cbb29e", 12.2, 13.6]]), 8.0, 13.6).bare(), "a drum of glass");
        assert!(!banded(serde_json::json!([["glass", "#2f6fa8", 0, 5.2], ["metal", "#d9dcda", 5.2, 6.4], ["glass", "#2f6fa8", 6.4, 9.6], ["metal", "#d9dcda", 9.6, 22.0]]), 44.0, 22.0).bare(), "bands of glass");
    }
    #[test]
    fn a_wall_that_became_shorter_keeps_its_part_of_the_photo() {
        // The nine floors of house 9000000905: read over 54.6 m, of which 30.9 m still stand today.
        let g = crate::ground::Ground { nx: 126, ny: 126, x0: 0.0, y0: 0.0, z: vec![5.0; 126 * 126], sea: vec![false; 126 * 126], sea_level: -29.0, region: crate::ground::Region::new(0.0, 0.0, 1, 1, &[]) };
        let own = super::Own { parts: vec![], font: vec![], gone: vec![], stands: Default::default(), street: None,
            sheets: [("c7_2".to_string(), super::Sheet { house: 7, a: [50.0, 50.0], b: [104.6, 50.0], from: 0.0 })].into(),
            read: [(7, vec![serde_json::json!({ "wall": "c7_2", "see": "good", "left": 0, "right": 54.6, "ground": 0, "eave": 27.0, "corner": [{ "side": "right", "of": "round" }] })])].into() };
        let on = |a: f64, b: f64, y: f64| own.strips(7, ([a, y], [b, y]), &g).iter().map(|s| ((s.x0 * 10.0).round() / 10.0, (s.x1 * 10.0).round() / 10.0, (s.shift * 10.0).round() / 10.0)).collect::<Vec<_>>();
        assert_eq!(on(50.0, 104.6, 50.0), [(0.0, 54.6, 0.0)]);
        assert_eq!(on(50.0, 80.9, 50.0), [(0.0, 30.9, 0.0)], "its first part");
        assert_eq!(on(73.7, 104.6, 50.0), [(0.0, 30.9, -23.7)], "its last part, and the ruler begins before the wall");
        assert!(on(120.0, 150.0, 50.0).is_empty(), "another wall in the same line");
        assert!(on(50.0, 80.9, 52.0).is_empty(), "a wall two metres behind it");
        assert_eq!(own.lost(7, &[([120.0, 50.0], [150.0, 50.0])], &g), (1, 54.6));
        assert_eq!(own.lost(7, &[([50.0, 50.0], [80.9, 50.0])], &g).0, 0);
    }
    #[test]
    fn hidden_upper_windows_go_on_in_the_rhythm_that_was_seen() {
        let strip = |see: &str, note: &str, xs: &[f64]| super::Strip { doc: serde_json::json!({ "see": see, "note": note, "open": [{ "of": "win2", "x": xs, "z": 4.6, "w": 1.3, "h": 1.7 }, { "of": "win1", "x": xs, "z": 7.9, "w": 1.0, "h": 1.7 }], "bal": [{ "of": "solid", "x": [xs[0]], "z": 7.6, "w": 2.6 }] }), x0: 0.0, x1: 30.0, shift: 0.0, ground: 0.0, high: 11.0, foot: 0.0 };
        let columns = |s: &super::Strip| { let mut x: Vec<f64> = super::list(&s.doc["open"][0]["x"]).map(|x| super::num(x, 0.0)).collect(); x.sort_by(f64::total_cmp); x };
        // The left half was hidden, then the middle.
        for xs in [vec![17.0, 20.0, 23.0, 26.0], vec![2.0, 5.0, 8.0, 23.0, 26.0]] {
            let mut s = strip("part", "", &xs);
            assert!(super::Own::go_on(&mut s) > 0);
            let x = columns(&s);
            assert!(x[0] < 3.0 && x.windows(2).all(|p| p[1] - p[0] > 2.4 && p[1] - p[0] < 3.6), "{x:?}");
            assert_eq!(super::list(&s.doc["open"][1]["x"]).count(), x.len(), "every floor gets them");
            assert_eq!(super::Own::go_on(&mut s), 0, "a second time there is nothing left to do");
        }
        for mut s in [strip("good", "", &[17.0, 20.0, 23.0, 26.0]), strip("part", "blind wall on the left", &[17.0, 20.0, 23.0, 26.0])] { assert_eq!(super::Own::go_on(&mut s), 0) }
    }
    #[test]
    fn a_hidden_ground_floor_gets_its_windows_but_a_seen_one_stays() {
        let strip = |see: &str, note: &str| super::Strip { doc: serde_json::json!({ "see": see, "note": note, "open": [{ "of": "win2", "x": [2.0, 5.0, 8.0, 11.0, 14.0, 17.0], "z": 4.6, "w": 1.3, "h": 1.7, "frame": "white" }] }), x0: 0.0, x1: 20.0, shift: 0.0, ground: 0.0, high: 9.0, foot: 0.0 };
        let below = |s: &super::Strip| super::list(&s.doc["open"]).filter(|o| super::num(&o["z"], 9.0) < 3.0).map(|o| super::list(&o["x"]).count()).sum::<usize>();
        let mut hidden = strip("part", "");
        assert_eq!(super::Own::furnish(&mut hidden, true, [3.0, 4.0], &|_| 0.0), 6);
        assert_eq!(below(&hidden), 6);
        assert_eq!(super::Own::furnish(&mut hidden, true, [3.0, 4.0], &|_| 0.0), 0, "a second time there is nothing left to do");
        // The street climbs along the wall: no door and no shop where it is far above or below the foot, and nothing where it reaches the floor above.
        let mut hill = strip("part", "");
        assert!(super::Own::furnish(&mut hill, true, [3.0, 4.0], &|x| x / 5.0 - 1.0) < 6);
        for o in super::list(&hill.doc["open"]).filter(|o| super::num(&o["z"], 9.0) < 3.0) { for x in super::list(&o["x"]) {
            let rise: f64 = super::num(x, 0.0) / 5.0 - 1.0;
            assert!(rise <= 2.2 && (super::text(&o["of"]) == "win2" || rise.abs() <= 0.6), "{o}");
        } }
        for mut s in [strip("good", ""), strip("part", "Blank stone end wall")] { assert_eq!(super::Own::furnish(&mut s, true, [3.0, 4.0], &|_| 0.0), 0) }
    }
    #[test]
    fn a_column_on_a_lane_becomes_a_flat_one_or_goes() {
        let part = |name: &'static str, out: f64| super::Part { name, of: String::new(), frame: String::new(), top: String::new(), role: String::new(), w: 0.5, h: 1.0, out };
        let (round, flat) = (part("OwnColumn", 0.43), part("OwnPilaster", 0.13));
        let pick = |kerb: f64| super::beside_lane(&[Some(&round), Some(&flat)], &|p| p.out > kerb).map(|p| p.name);
        assert_eq!([pick(0.5), pick(0.2), pick(0.1)], [Some("OwnColumn"), Some("OwnPilaster"), None]);
    }
    #[test]
    fn a_bay_over_a_lane_is_drawn_in() {
        let make = || super::Bay { x0: 0.0, x1: 3.0, z0: 0.0, z1: 3.0, line: vec![[0.0, 0.0], [0.0, 1.0], [3.0, 1.0], [3.0, 0.0]], skin: None, colour: None, corner: false };
        let b = super::drawn_in(make(), &|b| b.line.iter().any(|q| q[1] > 0.55)).expect("still a bay");
        assert!((b.line[1][1] - 0.5).abs() < 1e-6 && b.line[0][1] == 0.0);
        assert!(super::drawn_in(make(), &|_| true).is_none());
    }

    #[test]
    fn a_passage_opens_the_wall_it_runs_through_and_no_other() {
        let cut = super::Cut { a: [10.0, 0.0], b: [13.0, 0.0], z0: 1.0, z1: 4.0 };
        // The photographed front stands 0.3 m before the house; its wall across the corner does not run along the cut.
        assert_eq!(cut.on([0.0, 0.3], [40.0, 0.3]), Some([10.0, 13.0]));
        assert_eq!(cut.on([40.0, 0.0], [0.0, 0.0]), None, "the other way round is the other cut");
        assert_eq!(cut.on([10.0, 0.0], [10.0, 20.0]), None);
        assert_eq!(cut.on([0.0, 5.0], [40.0, 5.0]), None);
    }
}
