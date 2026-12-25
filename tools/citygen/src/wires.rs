//! Wires over the small streets: from pole to pole, and from a pole to the houses beside it. Photos show them over nearly every lane of low houses (25 Dec 2026).
//! The poles come from photos or from the row of lamps; streets between low houses that nobody photographed get a row of our own. Measured on 25 Dec 2026 where photos
//! cover the whole street: between low houses a living street has a pole every 20 m and a residential one every 31 m, a service lane only every 288 m.
use crate::{chance, dist, kit::Piece, mix, osm::{Map, P}, things::Streets};
use std::collections::{HashMap, HashSet};

/// The shapes are 10 m long, begin at their pole and hang 0.5 m through. `TOP`: the upper arm of the pole, `ARM`: how far below it the lower one is, `BAND`: where the thick cables are tied on.
const LONG: f64 = 10.0;
const TOP: f64 = 7.88;
const ARM: f64 = 0.597;
const BAND: f64 = 6.75;

/// A wire of one of the shapes from a to b. It hangs through by about a sixtieth of its length.
fn hang(part: &'static str, a: [f64; 3], b: [f64; 3]) -> Piece {
    let (d, dz) = ((b[0] - a[0]).hypot(b[1] - a[1]), b[2] - a[2]);
    let mut w = Piece::new(part, a, (a[1] - b[1]).atan2(b[0] - a[0]).to_degrees());
    w.pitch = (dz / d).atan().to_degrees();
    w.size = [d.hypot(dz) / LONG, 1.0, (d / 30.0).clamp(0.3, 1.5)];
    w
}

struct Pole { at: [f64; 3], road: usize, u: P, side: f64 }

/// Which poles belong together: the next one along the street, on the same side if there is one.
fn pairs(poles: &[Pole], blocked: &dyn Fn(P, P) -> bool) -> Vec<(usize, usize)> {
    let key = |p: &[f64; 3]| ((p[0] / 60.0).floor() as i64, (p[1] / 60.0).floor() as i64);
    let mut near: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (k, p) in poles.iter().enumerate() { near.entry(key(&p.at)).or_default().push(k) }
    let mut made: HashSet<(usize, usize)> = HashSet::new();
    for (k, p) in poles.iter().enumerate() { for ahead in [1.0, -1.0] {
        let (x, y) = key(&p.at);
        let next = (-1..=1).flat_map(|i| (-1..=1).map(move |j| (x + i, y + j))).filter_map(|c| near.get(&c)).flatten().filter(|n| **n != k).filter_map(|n| {
            let q = &poles[*n];
            let (dx, dy) = (q.at[0] - p.at[0], q.at[1] - p.at[1]);
            let d = dx.hypot(dy);
            let along = (dx * p.u[0] + dy * p.u[1]) * ahead / d.max(0.1);
            // Beside each other on one street, or round its bend; a pole of a street that crosses is not the next one.
            let kin = q.road == p.road || (q.u[0] * p.u[0] + q.u[1] * p.u[1]).abs() > 0.8;
            (d > 9.0 && d < 58.0 && along > 0.86 && kin && (q.at[2] - p.at[2]).abs() < d * 0.3).then_some((d + if (q.u[0] * p.u[0] + q.u[1] * p.u[1]).signum() * q.side == p.side { 0.0 } else { 15.0 }, *n))
        }).min_by(|a, b| a.0.total_cmp(&b.0));
        if let Some((_, n)) = next { if !blocked([p.at[0], p.at[1]], [poles[n].at[0], poles[n].at[1]]) { made.insert((k.min(n), k.max(n))); } }
    } }
    let mut made: Vec<_> = made.into_iter().collect();
    made.sort_unstable();
    made
}

/// Rows of poles for streets between low houses that have none: one side, about every 28 m.
pub fn rows(m: &Map, lines: &[Vec<P>], low: &dyn Fn(P) -> bool, taken: &dyn Fn(P) -> bool, standing: &[P]) -> Vec<(P, P)> {
    let mut out = vec![];
    let key = |p: P| ((p[0] / 22.0).floor() as i64, (p[1] / 22.0).floor() as i64);
    let mut known: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    for p in standing { known.entry(key(*p)).or_default().push(*p) }
    for (r, l) in m.roads.iter().zip(lines) {
        if !matches!(r.kind.as_str(), "living_street" | "residential") || r.level != 0 || r.width > 7.5 { continue }
        let long: f64 = l.windows(2).map(|w| dist(w[0], w[1])).sum();
        if long < 45.0 { continue }
        let side = if chance(l[0], 81) < 0.5 { 1.0 } else { -1.0 };
        let (mut run, mut next) = (0.0, 6.0 + 12.0 * chance(l[0], 82));
        for w in l.windows(2) {
            let d = dist(w[0], w[1]);
            if d < 1e-6 { continue }
            let u = [(w[1][0] - w[0][0]) / d, (w[1][1] - w[0][1]) / d];
            while next <= run + d {
                let (q, o) = (mix(w[0], w[1], (next - run) / d), side * (r.width / 2.0 + 0.35));
                let p = [q[0] - u[1] * o, q[1] + u[0] * o];
                let (x, y) = key(p);
                let has = (-1..=1).flat_map(|i| (-1..=1).map(move |j| (x + i, y + j))).filter_map(|c| known.get(&c)).flatten().any(|o| dist(*o, p) < 22.0);
                if low(q) && !has && !taken(p) { out.push((p, [u[1] * side, -u[0] * side])); known.entry(key(p)).or_default().push(p); next += 24.0 + 9.0 * chance(p, 83) } else { next += 4.0 }
            }
            run += d;
        }
    }
    out
}

/// Hangs the wires. `heights`: of the houses of the map. `within`: in a house. Gives how many go from pole to pole and how many to a house.
pub fn build(out: &mut Vec<Piece>, m: &Map, heights: &[f64], s: &Streets, ground: &dyn Fn(P) -> f64, within: &dyn Fn(P) -> bool) -> [usize; 3] {
    let poles: Vec<Pole> = out.iter().filter(|p| p.part.starts_with("Pole")).filter_map(|p| {
        let at = [p.at[0], p.at[1]];
        let x = s.lane(at).filter(|x| x.off < 7.0)?;
        // The wires of the big streets lie in the ground.
        if matches!(m.roads[x.road].kind.as_str(), "motorway" | "trunk" | "primary" | "secondary") { return None }
        Some(Pole { at: p.at, road: x.road, u: x.u, side: ((at[0] - x.a[0]) * -x.u[1] + (at[1] - x.a[1]) * x.u[0]).signum() })
    }).collect();
    let blocked = |a: P, b: P| (1..8).any(|i| within(mix(a, b, i as f64 / 8.0)));
    let links = pairs(&poles, &blocked);
    let mut wired = vec![false; poles.len()];
    let up = |k: usize, z: f64| [poles[k].at[0], poles[k].at[1], poles[k].at[2] + z];
    let mut count = [poles.len(), 0, 0];
    for &(a, b) in &links {
        (wired[a], wired[b]) = (true, true);
        let luck = chance([poles[a].at[0], poles[b].at[1]], 84);
        if luck < 0.8 { out.push(hang("WireSpan", up(a, TOP), up(b, TOP))); count[1] += 1 }
        if luck < 0.35 { out.push(hang("WireSpan", up(a, TOP - ARM), up(b, TOP - ARM))); count[1] += 1 }
        if luck > 0.25 { out.push(hang("WireCable", up(a, BAND), up(b, BAND))); count[1] += 1 }
    }
    // Points along the walls of all houses, to find the ones a pole feeds.
    let key = |p: P| ((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64);
    let mut walls: HashMap<(i64, i64), Vec<(P, usize)>> = HashMap::new();
    for (k, b) in m.buildings.iter().enumerate() { for i in 0..b.outer.len() {
        let (u, v) = (b.outer[i], b.outer[(i + 1) % b.outer.len()]);
        let n = (dist(u, v) / 3.0).ceil().max(1.0) as usize;
        for j in 0..n { let p = mix(u, v, (j as f64 + 0.5) / n as f64); walls.entry(key(p)).or_default().push((p, k)) }
    } }
    for p in poles.iter().zip(&wired).filter(|x| *x.1).map(|x| x.0) {
        let at = [p.at[0], p.at[1]];
        let (x, y) = key(at);
        let mut best: HashMap<usize, (f64, P)> = HashMap::new();
        for (q, k) in (-1..=1).flat_map(|i| (-1..=1).map(move |j| (x + i, y + j))).filter_map(|c| walls.get(&c)).flatten() {
            let d = dist(*q, at);
            if d > 3.5 && d < 17.0 && best.get(k).is_none_or(|b| d < b.0) { best.insert(*k, (d, *q)); }
        }
        let mut to: Vec<(f64, P, usize)> = best.into_iter().map(|(k, (d, q))| (d, q, k)).collect();
        to.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.2.cmp(&b.2)));
        let most = 1 + (chance(at, 85) * 3.0) as usize;
        for (d, q, k) in to.into_iter().filter(|(d, q, _)| !(1..6).any(|i| within(mix(at, *q, i as f64 / 6.0 * (1.0 - 0.4 / d))))).take(most) {
            // Under the eaves, or between the first and the second floor of a higher house.
            let z = ground(q) + (heights[k] - 0.45).clamp(2.4, 5.8 + chance(q, 86));
            if (z - p.at[2] - BAND).abs() > d * 0.8 { continue }
            out.push(hang("WireDrop", [at[0], at[1], p.at[2] + BAND + 0.3], [q[0], q[1], z]));
            count[2] += 1;
        }
    }
    count
}

#[cfg(test)]
mod tests {
    use super::*;
    fn pole(x: f64, y: f64, side: f64) -> Pole { Pole { at: [x, y, 0.0], road: 0, u: [1.0, 0.0], side } }
    #[test]
    fn a_pole_is_tied_to_the_next_one_on_its_side() {
        let row = [pole(0.0, 4.0, 1.0), pole(30.0, 4.0, 1.0), pole(25.0, -4.0, -1.0), pole(61.0, 4.0, 1.0), pole(200.0, 4.0, 1.0)];
        // The third stands across the street: tied to the ones it sees, and no wire between two poles just opposite.
        assert_eq!(pairs(&row, &|_, _| false), [(0, 1), (0, 2), (1, 3), (2, 3)]);
        assert!(pairs(&row, &|_, _| true).is_empty(), "never through a house");
    }
    #[test]
    fn a_wire_ends_where_it_should() {
        let w = hang("WireSpan", [1.0, 2.0, 5.0], [31.0, 42.0, 11.0]);
        let (t, p, l) = (w.turn.to_radians(), w.pitch.to_radians(), w.size[0] * LONG);
        let end = [1.0 + l * p.cos() * t.cos(), 2.0 - l * p.cos() * t.sin(), 5.0 + l * p.sin()];
        assert!((end[0] - 31.0).abs() < 1e-9 && (end[1] - 42.0).abs() < 1e-9 && (end[2] - 11.0).abs() < 1e-9, "{end:?}");
    }
}
