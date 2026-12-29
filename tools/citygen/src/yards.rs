//! Walls with iron gates in front of the yards of the low houses. No map has them, yet hardly a small street of Baku is without: stone blocks,
//! plaster or tin, a bit over a man high, another look at every plot. That a plot has one is our guess; where it stands is not: right behind the paving.
use crate::ground::Ground;
use crate::kit::Piece;
use crate::mesh::Mesh;
use crate::osm::{Map, P};
use crate::own::{quad, SKINS};
use crate::things::Taken;
use crate::{chance, dist, mix, to_wall, Net, Tiles, SKINS_AT};
use std::collections::{HashMap, HashSet};

/// Metres between two looks at the edge of the paving.
const STEP: f64 = 2.0;
/// How far the middle of a wall stands behind the paving, and how thick it is.
const BACK: f64 = 0.35;
const THICK: f64 = 0.3;
/// So much nearer than this the open end of a wall does not come to a street.
const OFF: f64 = 1.25;

/// Where the houses are, and which of them are too high to have a yard with a wall.
struct Low(HashMap<(i64, i64), Vec<(P, u32, bool)>>);
impl Low {
    fn key(p: P) -> (i64, i64) { ((p[0] / 25.0).floor() as i64, (p[1] / 25.0).floor() as i64) }
    fn new(m: &Map, heights: &[f64]) -> Low {
        let mut at: HashMap<_, Vec<_>> = HashMap::new();
        for (k, (b, h)) in m.buildings.iter().zip(heights).enumerate() {
            for i in 0..b.outer.len() {
                let (u, v) = (b.outer[i], b.outer[(i + 1) % b.outer.len()]);
                let n = (dist(u, v) / 8.0).ceil().max(1.0) as usize;
                for j in 0..n { let p = mix(u, v, j as f64 / n as f64); at.entry(Self::key(p)).or_default().push((p, k as u32, *h > 11.0)) }
            }
        }
        Low(at)
    }
    /// Two low houses or more close by and no block.
    fn yards(&self, p: P) -> bool {
        let (x, y) = Self::key(p);
        let mut seen = HashSet::new();
        for (q, k, high) in (-1..=1).flat_map(|i| (-1..=1).map(move |j| (x + i, y + j))).filter_map(|c| self.0.get(&c)).flatten() {
            if dist(*q, p) > 22.0 { continue }
            if *high { return false }
            seen.insert(*k);
        }
        seen.len() > 1
    }
}

/// Says of a spot whether it lies among low houses.
pub fn low(m: &Map, heights: &[f64]) -> impl Fn(P) -> bool { let l = Low::new(m, heights); move |p| l.yards(p) }

/// Leaves only the corners that matter: no point of the line is further off than `off`.
fn thin(l: &[P], off: f64) -> Vec<P> {
    if l.len() < 3 { return l.to_vec() }
    let (a, b) = (l[0], l[l.len() - 1]);
    let (k, far) = (1..l.len() - 1).map(|k| (k, to_wall(l[k], a, b))).max_by(|x, y| x.1.total_cmp(&y.1)).unwrap();
    if far <= off { return vec![a, b] }
    let mut r = thin(&l[..=k], off);
    r.pop();
    r.extend(thin(&l[k..], off));
    r
}

fn linear(c: u32) -> [f32; 3] { [16, 8, 0].map(|s| (((c >> s) & 255) as f32 / 255.0).powf(2.2)) }

/// A box from `a` to `b` on the ground, with the picture of its skin in real size. Its underside is there if it hangs over something.
fn beam(m: &mut Mesh, g: &Ground, a: P, b: P, thick: f64, lo: f64, hi: f64, from: f64, size: f64) {
    let d = dist(a, b);
    let out = [(b[1] - a[1]) / d * thick / 2.0, -(b[0] - a[0]) / d * thick / 2.0];
    let (za, zb) = (g.at(a), g.at(b));
    let c = |p: P, z: f64, k: f64, up: f64| [p[0] + out[0] * k, p[1] + out[1] * k, z + up];
    let uv = [[from, lo], [from + d, lo], [from + d, hi], [from, hi]];
    quad(m, [c(a, za, 1.0, lo), c(b, zb, 1.0, lo), c(b, zb, 1.0, hi), c(a, za, 1.0, hi)], uv, size);
    quad(m, [c(b, zb, -1.0, lo), c(a, za, -1.0, lo), c(a, za, -1.0, hi), c(b, zb, -1.0, hi)], uv, size);
    let across = |l: f64| [[from, 0.0], [from + l, 0.0], [from + l, thick], [from, thick]];
    quad(m, [c(a, za, 1.0, hi), c(b, zb, 1.0, hi), c(b, zb, -1.0, hi), c(a, za, -1.0, hi)], across(d), size);
    if lo > 0.5 { quad(m, [c(a, za, -1.0, lo), c(b, zb, -1.0, lo), c(b, zb, 1.0, lo), c(a, za, 1.0, lo)], across(d), size) }
    let end = [[0.0, lo], [thick, lo], [thick, hi], [0.0, hi]];
    quad(m, [c(a, za, -1.0, lo), c(a, za, 1.0, lo), c(a, za, 1.0, hi), c(a, za, -1.0, hi)], end, size);
    quad(m, [c(b, zb, 1.0, lo), c(b, zb, -1.0, lo), c(b, zb, -1.0, hi), c(b, zb, 1.0, hi)], end, size);
}

/// The wall between two yards: plain, in pieces of 12 m, with nothing at its ends.
pub fn fence(t: &mut Tiles, g: &Ground, a: P, b: P) {
    const LOOK: [(usize, u32); 8] = [(0, 0xC9B48A), (0, 0xBDA67C), (0, 0xB3A284), (2, 0xCFC3AC), (2, 0xC7B79A), (2, 0xBFC2BA), (8, 0x55606A), (8, 0x7C7F7E)];
    let (skin, colour) = LOOK[((chance(a, 841) * LOOK.len() as f64) as usize).min(LOOK.len() - 1)];
    let (thick, high) = (if skin == 8 { 0.08 } else { 0.22 }, 1.5 + 0.7 * chance(a, 842));
    let d = dist(a, b);
    let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
    let n = (d / 12.0).ceil() as usize;
    for i in 0..n {
        let (p, q) = (mix(a, b, i as f64 / n as f64), mix(a, b, (i + 1) as f64 / n as f64));
        let (zp, zq, s) = (g.at(p), g.at(q), dist(p, q));
        let from = d * i as f64 / n as f64;
        let c = |p: P, z: f64, k: f64, up: f64| [p[0] + u[1] * thick / 2.0 * k, p[1] - u[0] * thick / 2.0 * k, z + up];
        let m = t.of(mix(p, q, 0.5), SKINS_AT + skin);
        let uv = [[from, -0.5], [from + s, -0.5], [from + s, high], [from, high]];
        quad(m, [c(p, zp, 1.0, -0.5), c(q, zq, 1.0, -0.5), c(q, zq, 1.0, high), c(p, zp, 1.0, high)], uv, SKINS[skin].1);
        quad(m, [c(q, zq, -1.0, -0.5), c(p, zp, -1.0, -0.5), c(p, zp, -1.0, high), c(q, zq, -1.0, high)], uv, SKINS[skin].1);
        quad(m, [c(p, zp, 1.0, high), c(q, zq, 1.0, high), c(q, zq, -1.0, high), c(p, zp, -1.0, high)], [[from, 0.0], [from + s, 0.0], [from + s, thick], [from, thick]], SKINS[skin].1);
        m.paint(linear(colour));
    }
}

/// One plot: its wall from `a` to `b`, the street on the right. On the street's side it gets a gate if there is room, and the gas pipe.
fn plot(t: &mut Tiles, pieces: &mut Vec<Piece>, g: &Ground, a: P, b: P, street: bool) -> usize {
    let long = dist(a, b);
    let u = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
    let at = |x: f64| [a[0] + u[0] * x, a[1] + u[1] * x];
    let luck = |salt: u64| chance(a, salt);
    const STONE: [u32; 4] = [0xC9B48A, 0xBDA67C, 0xD2C3A0, 0xB3A284];
    const PAINT: [u32; 8] = [0xD8D2C4, 0xCFC3AC, 0xC7B79A, 0xBFC2BA, 0xD6BFAE, 0xB9C4B4, 0xE0DCD2, 0xA9A59B];
    const TIN: [u32; 4] = [0x3E5B46, 0x55606A, 0x6A4636, 0x7C7F7E];
    let one = |list: &[u32], salt: u64| linear(list[((luck(salt) * list.len() as f64) as usize).min(list.len() - 1)]);
    let (skin, colour) = match luck(401) { l if l < 0.46 => (0, one(&STONE, 402)), l if l < 0.84 => (2, one(&PAINT, 402)), l if l < 0.90 => (3, linear(0x9C6B52)), _ => (8, one(&TIN, 402)) };
    let size = SKINS[skin].1;
    let high = 1.95 + 0.75 * luck(403);
    let tin = skin == 8;
    let thick = if tin { 0.08 } else { THICK };
    // The gate is 2.8 m wide and stands between two pillars.
    let gate = (street && long > 7.0 && luck(404) < 0.62).then(|| 2.5 + (long - 5.0) * luck(405));
    let wall = |t: &mut Tiles, from: f64, to: f64| {
        if to - from < 0.15 { return }
        let n = ((to - from) / 4.0).ceil();
        for i in 0..n as usize {
            let (x, y) = (from + (to - from) * i as f64 / n, from + (to - from) * (i + 1) as f64 / n);
            let (p, q) = (at(x), at(y));
            let m = t.of(mix(p, q, 0.5), SKINS_AT + skin);
            beam(m, g, p, q, thick, -0.6, high, x, size);
            m.paint(colour);
            if tin { continue }
            let m = t.of(mix(p, q, 0.5), SKINS_AT + 2);
            beam(m, g, p, q, thick + 0.1, high, high + 0.09, x, SKINS[2].1);
            m.paint(linear(0xB9B2A2));
        }
    };
    // The yellow gas pipe of Baku runs above the walls of a whole quarter or of none, and climbs over the gates.
    let quarter = [(a[0] / 160.0).floor() * 160.0, (a[1] / 160.0).floor() * 160.0];
    if street && long > 3.0 && chance(quarter, 407) < 0.38 {
        let mut run = |from: f64, to: f64, part: &'static str, size: f64| {
            let n = ((to - from) / size).round();
            if n < 1.0 { return }
            for i in 0..n as usize {
                let (p, q) = (at(from + (to - from) * i as f64 / n), at(from + (to - from) * (i + 1) as f64 / n));
                let (zp, zq, d) = (g.at(p), g.at(q), dist(p, q));
                let mid = mix(p, q, 0.5);
                let mut pipe = Piece::new(part, [mid[0] + u[1] * 0.28, mid[1] - u[0] * 0.28, (zp + zq) / 2.0], (-u[1]).atan2(u[0]).to_degrees());
                pipe.size[0] = d / size;
                pipe.pitch = ((zq - zp) / d).atan().to_degrees();
                pieces.push(pipe);
            }
        };
        match gate {
            Some(x) => { run(x - 2.5, x + 2.5, "GasPipeGate", 5.0); run(0.0, x - 2.5, "GasPipeRun", 4.0); run(x + 2.5, long, "GasPipeRun", 4.0) }
            None => run(0.0, long, "GasPipeRun", 4.0),
        }
    }
    let Some(x) = gate else { wall(t, 0.0, long); return 0 };
    wall(t, 0.0, x - 1.62);
    wall(t, x + 1.62, long);
    for p in [x - 1.6, x + 1.6] {
        let m = t.of(at(p), SKINS_AT + if tin { 2 } else { skin });
        beam(m, g, at(p - 0.2), at(p + 0.2), 0.42, -0.6, high.max(2.45) + 0.2, 0.0, size);
        m.paint(if tin { linear(0xB9B2A2) } else { colour });
    }
    // Its front stands 2 cm behind the face of the wall.
    let off = |x: f64, o: f64| { let p = at(x); [p[0] + u[1] * o, p[1] - u[0] * o] };
    let mid = off(x, THICK / 2.0 - 0.02);
    let (za, zb) = (g.at(at(x - 1.4)), g.at(at(x + 1.4)));
    let mut p = Piece::new(["OwnGateGreen", "OwnGateBlue", "OwnGateBrown", "OwnGateDark"][((luck(406) * 4.0) as usize).min(3)], [mid[0], mid[1], za.min(zb) - 0.02], (-u[1]).atan2(u[0]).to_degrees());
    p.size[2] = 2.45 / 2.8;
    pieces.push(p);
    // Its back is open, and so is the strip under it on a slope.
    let m = t.of(mid, SKINS_AT + 8);
    beam(m, g, off(x - 1.4, -0.14), off(x + 1.4, -0.14), 0.05, -0.5, 2.4, 0.0, SKINS[8].1);
    m.paint(linear(0x4A4F50));
    1
}

/// `rows`: where the tall stone walls go that hide low houses from a big road; without it those roads have none. `hard`: road or pavement. `house`: in a house. `soft`: a park, a path, water. `known`: the walls the map has. Gives metres of wall and how many gates.
/// `lane`: how far a spot is from the nearest lane. Gives the metres of wall, the gates, and how many walls end in the open and how many of those within a metre of a lane.
pub fn build(t: &mut Tiles, pieces: &mut Vec<Piece>, standing: &mut Taken, mut rows: Option<&mut Vec<(&'static str, Vec<P>)>>, known: &Taken, g: &Ground, m: &Map, heights: &[f64], net: &Net, wide: &[Vec<f64>], hard: &dyn Fn(P) -> bool, house: &dyn Fn(P) -> bool, soft: &dyn Fn(P) -> bool, lane: &dyn Fn(P) -> f64) -> (f64, usize, [usize; 2]) {
    let low = Low::new(m, heights);
    let shut = |p: P| house(p) || soft(p);
    // How far on the next house stands, if the wall can go on up to it.
    let reach = |a: P, b: P| {
        let d = dist(a, b).max(1e-6);
        let on = |x: f64| [b[0] + (b[0] - a[0]) / d * x, b[1] + (b[1] - a[1]) / d * x];
        for k in 1..=12 { let q = on(k as f64 * 0.25); if house(q) { return Some(q) } if hard(q) || soft(q) { return None } }
        None
    };
    let (mut long, mut gates, mut mine) = (0.0, 0, Taken::default());
    let mut ends: Vec<P> = vec![];
    for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide) {
        // The wall of one road is of one kind.
        let luck = r.name.bytes().fold(7u32, |n, b| n.wrapping_mul(31).wrapping_add(b as u32)) % 100;
        let tall = match r.kind.as_str() {
            _ if rows.is_none() => None,
            "motorway" | "trunk" | "motorway_link" | "trunk_link" => Some(if luck < 65 { "WallPillar" } else { "WallDiamond" }),
            "primary" | "primary_link" => Some(["WallPillar", "WallDiamond", "WallFrame"][luck as usize % 3]),
            "secondary" if luck < 40 => Some(["WallFrame", "WallPillar"][luck as usize % 2]),
            _ => None,
        };
        if r.level != 0 || l.len() < 3 || tall.is_none() && !matches!(r.kind.as_str(), "residential" | "living_street" | "unclassified" | "tertiary" | "secondary" | "service") { continue }
        let mut spots: Vec<(P, P, f64)> = vec![];
        for k in 1..l.len() {
            let (a, b) = (net.p[l[k - 1]], net.p[l[k]]);
            let d = dist(a, b);
            if d < 0.05 { continue }
            let n = (d / STEP).round().max(1.0);
            for i in 0..n as usize { let f = i as f64 / n; spots.push((mix(a, b, f), [(b[0] - a[0]) / d, (b[1] - a[1]) / d], w[k - 1] + (w[k] - w[k - 1]) * f)) }
        }
        for side in [1.0, -1.0] {
            // Where the paving ends on this side, if a yard with low houses lies behind it.
            let edge = |(p, u, half): &(P, P, f64)| -> Option<P> {
                let at = |d: f64| [p[0] + u[1] * side * d, p[1] - u[0] * side * d];
                if !low.yards(at(half + 8.0)) { return None }
                let mut d = half * 0.9;
                while hard(at(d)) { d += 0.2; if d > half + 6.0 { return None } }
                let q = at(d + BACK);
                let fine = g.holds(q, 2.0) && !g.is_sea(q) && known.free(q, 1.2) && mine.free(q, 1.0) && [d + BACK - 0.2, d + BACK + 0.2, d + 1.3].iter().all(|k| !shut(at(*k))) && [0.7, 1.5, 2.5, 3.5, 5.0].iter().all(|k| !hard(at(d + k)));
                fine.then_some(q)
            };
            let mut line: Vec<Option<P>> = spots.iter().map(edge).collect();
            line.push(None);
            // Walls run with the street on their right.
            if side > 0.0 { line.reverse(); line.push(None) }
            let mut run: Vec<P> = vec![];
            let mut new: Vec<P> = vec![];
            for q in line {
                if let Some(q) = q { if run.last().is_none_or(|p| dist(*p, q) < STEP * 1.5) { run.push(q); continue } }
                let mut l = thin(&std::mem::take(&mut run), 0.3);
                run.extend(q);
                if l.len() < 2 { continue }
                // Its ends go up to the houses beside it. A short piece that leans on none is no wall of a yard.
                let (n, own) = (l.len(), l.windows(2).map(|s| dist(s[0], s[1])).sum::<f64>());
                let (first, last) = (reach(l[1], l[0]), reach(l[n - 2], l[n - 1]));
                if own < 1.5 || (own < 9.0 && first.is_none() && last.is_none()) { continue }
                l[0] = first.unwrap_or(l[0]);
                l[n - 1] = last.unwrap_or(l[n - 1]);
                // An end that leans on no house turns the corner and shuts the yard at its side, up to the next house or 11 m deep.
                for (free, at, to) in [(first.is_none(), l[0], l[1]), (last.is_none(), l[n - 1], l[n - 2])] {
                    let d = dist(at, to);
                    if !free { continue }
                    if d < 0.5 { ends.push(at); continue }
                    let start = at == l[0];
                    let u = [(to[0] - at[0]) / d, (to[1] - at[1]) / d];
                    // The yard lies on the left of the wall; seen from its far end that is the right.
                    let deep = if start { [-u[1], u[0]] } else { [u[1], -u[0]] };
                    let on = |x: f64| [at[0] + deep[0] * x, at[1] + deep[1] * x];
                    let (mut far, mut shut_by_house, mut open) = (0.0, false, false);
                    for k in 1..=44 {
                        let q = on(k as f64 * 0.25);
                        if house(q) { shut_by_house = true; far = k as f64 * 0.25; break }
                        // The wall is as wide as its cap: a way beside it stays free too.
                        let beside = |d: f64| [q[0] + u[0] * d, q[1] + u[1] * d];
                        if hard(q) || hard(beside(0.5)) || hard(beside(-0.5)) { open = true; break }
                        if soft(q) || !g.holds(q, 2.0) || g.is_sea(q) || !known.free(q, 0.6) || (k > 5 && !mine.free(q, 0.8)) || !low.yards(q) { break }
                        far = k as f64 * 0.25;
                    }
                    // It ran up to another street: there its end would stand like a post beside the lane. It stops well before.
                    if open { far -= OFF }
                    if far < 2.5 || (!shut_by_house && far < 5.0) { ends.push(at); continue }
                    let q = on(far);
                    if !shut_by_house { ends.push(q) }
                    if start { plot(t, pieces, g, q, at, false) } else { plot(t, pieces, g, at, q, false) };
                    long += far;
                    let k = (far / 0.8).ceil();
                    for j in 0..=k as usize { new.push(mix(at, q, j as f64 / k)) }
                }
                if let (Some(kind), Some(rows)) = (tall, rows.as_mut()) {
                    rows.push((kind, l.clone()));
                    for s in l.windows(2) { let k = (dist(s[0], s[1]) / 0.8).ceil().max(1.0); for j in 0..=k as usize { new.push(mix(s[0], s[1], j as f64 / k)) } long += dist(s[0], s[1]) }
                    for p in new { mine.add(p, 0.1); standing.add(p, 0.2) }
                    new = vec![];
                    continue;
                }
                for s in l.windows(2) {
                    let d = dist(s[0], s[1]);
                    if d < 0.3 { continue }
                    let n = (d / 15.0).round().max(1.0);
                    for i in 0..n as usize {
                        let (a, b) = (mix(s[0], s[1], i as f64 / n), mix(s[0], s[1], (i + 1) as f64 / n));
                        // A few plots stay open.
                        if chance(a, 407) < 0.12 && d > 8.0 { continue }
                        gates += plot(t, pieces, g, a, b, true);
                        long += dist(a, b);
                        let k = (dist(a, b) / 0.8).ceil();
                        for j in 0..=k as usize { new.push(mix(a, b, j as f64 / k)) }
                    }
                }
            }
            for p in new { mine.add(p, 0.1); standing.add(p, 0.2) }
        }
    }
    let near = ends.iter().filter(|p| lane(**p) < 1.0).count();
    (long, gates, [ends.len(), near])
}

/// What people put into the yards of the big blocks: front gardens behind a low fence, benches by the doors, washing lines, garages in a row, swings, a table
/// for domino. No map has them and hardly a photo shows them, so where they stand is our guess; that every such yard is full of them is not.
/// `blocks`: outline and height. `bare`: open ground that is nothing else. Gives gardens in metres, garages, lines, playgrounds, and the rest.
pub fn life(out: &mut Vec<Piece>, taken: &mut Taken, g: &Ground, blocks: &[(&[P], f64)], bare: &dyn Fn(P) -> bool) -> [usize; 5] {
    let mut sum = [0usize; 5];
    for (ring, high) in blocks {
        let ring = crate::kit::straight(ring);
        if *high < 10.0 || ring.len() < 4 { continue }
        let turn = if (0..ring.len()).map(|i| { let (a, b) = (ring[i], ring[(i + 1) % ring.len()]); a[0] * b[1] - b[0] * a[1] }).sum::<f64>() > 0.0 { 1.0 } else { -1.0 };
        for i in 0..ring.len() {
            let (a, b) = (ring[i], ring[(i + 1) % ring.len()]);
            let long = dist(a, b);
            if long < 14.0 { continue }
            let u = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
            let n = [u[1] * turn, -u[0] * turn];
            let at = |x: f64, y: f64| [a[0] + u[0] * x + n[0] * y, a[1] + u[1] * x + n[1] * y];
            let level = |x: f64, y: f64, w: f64, l: f64| { let z = [(-w, -l), (w, -l), (w, l), (-w, l)].map(|(p, q)| g.at(at(x + p, y + q))); z.iter().fold(f64::MIN, |m, v| m.max(*v)) - z.iter().fold(f64::MAX, |m, v| m.min(*v)) };
            // A spot for something `2w` along the wall and `2l` deep: open ground all over, level, and nothing there yet.
            let room = |taken: &Taken, x: f64, y: f64, w: f64, l: f64| {
                // Every metre: a way through a yard is three metres wide and would slip through a coarser net.
                let net = |half: f64| { let n = (half * 2.0).ceil() as usize; (0..=n).map(move |k| half * (2.0 * k as f64 / n as f64 - 1.0)) };
                net(w).all(|p| net(l).all(|q| bare(at(x + p, y + q)))) && level(x, y, w, l) < 0.12 * (w + l)
                    && { let r = w.min(l); let far = w.max(l) - r; [-1.0, 0.0, 1.0].iter().all(|k| taken.free(if w > l { at(x + k * far, y) } else { at(x, y + k * far) }, r)) }
            };
            let fill = |taken: &mut Taken, x: f64, y: f64, w: f64, l: f64| { let r = w.min(l); let far = w.max(l) - r; for k in [-1.0, -0.5, 0.0, 0.5, 1.0] { taken.add(if w > l { at(x + k * far, y) } else { at(x, y + k * far) }, r) } };
            // Its front to `look`, tilted along with the ground under its two ends.
            let put = |out: &mut Vec<Piece>, part: &'static str, x: f64, y: f64, look: P| { let p = at(x, y); out.push(crate::things::piece(part, p, g.at(p), look)) };
            let back = [-n[0], -n[1]];
            // The front garden: every fifth field is a door with its path.
            let field = 3.4;
            if chance(a, 501) < 0.62 {
                let fields = (long / field).floor();
                let from = (long - fields * field) / 2.0;
                let door = 2 + (chance(a, 502) * 3.0) as usize;
                for k in 0..fields as usize {
                    let x = from + (k as f64 + 0.5) * field;
                    if k % 5 == door {
                        if chance(at(x, 0.0), 503) < 0.6 && room(taken, x + 1.9, 4.6, 0.9, 0.35) { fill(taken, x + 1.9, 4.6, 0.9, 0.35); put(out, "YardBench", x + 1.9, 4.6, n); sum[4] += 1 }
                        continue;
                    }
                    if ![0.6, 1.8, 3.2, 4.2].iter().all(|y| [-0.45, 0.0, 0.45].iter().all(|w| bare(at(x + w * field, *y)))) || level(x, 1.8, field / 2.0, 1.4) > 1.0 || !taken.free(at(x, 2.0), 1.2) { continue }
                    let (p, q) = (at(x - field / 2.0, 3.2), at(x + field / 2.0, 3.2));
                    let mut fence = crate::things::piece("YardFenceLow", mix(p, q, 0.5), (g.at(p) + g.at(q)) / 2.0, n);
                    fence.size[0] = field / 2.0;
                    let along = [-n[1], n[0]];
                    let rise = if along[0] * u[0] + along[1] * u[1] > 0.0 { g.at(q) - g.at(p) } else { g.at(p) - g.at(q) };
                    fence.pitch = (rise / field).atan().to_degrees();
                    out.push(fence);
                    taken.add(at(x, 1.7), 1.6);
                    sum[0] += 1;
                    // A bush here and there; trees stay with the photos.
                    for (salt, w) in [(504, -0.8), (505, 0.8)] {
                        let c = at(x + w, 1.6);
                        let luck = chance(c, salt);
                        if luck > 0.42 { continue }
                        let mut bush = Piece::new(if luck < 0.18 { "BushRound" } else if luck < 0.32 { "BushCloud" } else { "Oleander" }, [c[0], c[1], g.at(c) - 0.03], chance(c, 506) * 360.0);
                        bush.size = [0.6 + 0.5 * chance(c, 507); 3];
                        out.push(bush);
                    }
                }
            }
            // The yard behind it, in rows that run with the house.
            for (row, y) in [10.0, 18.0, 27.0].iter().enumerate() {
                let mut x = 5.0 + 6.0 * chance(a, 510 + row as u64);
                while x < long - 3.0 {
                    let c = at(x, *y);
                    match chance(c, 520) {
                        l if l < 0.16 && room(taken, x, *y, 3.0, 1.0) => {
                            fill(taken, x, *y, 3.0, 1.0);
                            put(out, if chance(c, 521) < 0.72 { "YardLine" } else { "YardLineEmpty" }, x, *y, n);
                            sum[2] += 1;
                        }
                        // Garages stand with their backs to the open side, doors to the house; one row has one colour, but for a few.
                        l if l < 0.30 && row > 0 => {
                            let many = 3 + (chance(c, 522) * 6.0) as usize;
                            let kind = (chance(c, 523) * 3.0) as usize;
                            let mut stood = 0;
                            for k in 0..many {
                                let gx = x + k as f64 * 3.3;
                                if gx > long + 6.0 || !room(taken, gx, *y, 1.55, 3.1) { break }
                                let own = if chance(at(gx, *y), 524) < 0.25 { (kind + 1) % 3 } else { kind };
                                put(out, ["YardGarageA", "YardGarageB", "YardGarageC"][own.min(2)], gx, *y, back);
                                stood += 1;
                            }
                            for k in 0..stood { fill(taken, x + k as f64 * 3.3, *y, 1.55, 3.1) }
                            sum[1] += stood;
                            x += stood as f64 * 3.3;
                        }
                        l if l < 0.335 && room(taken, x, *y, 4.5, 2.6) => {
                            fill(taken, x, *y, 4.5, 2.6);
                            put(out, "YardSwing", x - 2.8, *y, n); put(out, if chance(c, 525) < 0.6 { "YardSlide" } else { "YardClimber" }, x + 0.9, *y, n); put(out, "YardSand", x + 3.6, *y, n);
                            sum[3] += 1;
                        }
                        l if l < 0.38 && room(taken, x, *y, 1.6, 1.6) => { fill(taken, x, *y, 1.6, 1.6); put(out, "YardGazebo", x, *y, n); sum[4] += 1 }
                        l if l < 0.41 && room(taken, x, *y, 1.4, 0.5) => { fill(taken, x, *y, 1.4, 0.5); put(out, "YardBeater", x, *y, n); sum[4] += 1 }
                        l if l < 0.42 && room(taken, x, *y, 2.3, 2.6) => { fill(taken, x, *y, 2.3, 2.6); put(out, "YardTransformer", x, *y, n); sum[4] += 1 }
                        l if l < 0.45 => for k in 0..4 {
                            let tx = x + k as f64 * 1.1;
                            if room(taken, tx, *y, 0.35, 0.35) { fill(taken, tx, *y, 0.35, 0.35); put(out, "YardTyre", tx, *y, n); sum[4] += 1 }
                        },
                        _ => {}
                    }
                    x += 11.0;
                }
            }
        }
    }
    sum
}
