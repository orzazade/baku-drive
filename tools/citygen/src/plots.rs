//! The yards of the low houses, each by itself. The map knows the houses and nothing between them: away from the centre they stood on one bare field, with a wall along the
//! street at most. In Baku every one has a yard with a wall round it. That a wall stands there is our guess; where it runs follows from the houses: half way between two
//! neighbours, and some metres behind the last one. Beside the big blocks: lawns, with ways to the doors between them.
use crate::osm::{self, Building, P};
use crate::{chance, dist, mix};
use std::collections::HashMap;

/// Houses higher than this stand in no yard of their own.
const LOW: f64 = 11.0;
/// Smaller ones are sheds in the yard of another.
const SHED: f64 = 35.0;
/// Shortest wall, metres.
const LEAST: f64 = 2.5;
const CELL: f64 = 30.0;

/// A convex yard. Of each edge, from its corner to the next: the house on the other side, or none.
pub struct Plot { pub house: usize, pub ring: Vec<P>, pub with: Vec<Option<usize>>, axis: P, mid: P, half: [f64; 2] }

/// Middle, direction of the long side and half the length and width of the box round a house.
fn frame(r: &[P]) -> (P, P, [f64; 2]) {
    let (a, b) = (0..r.len()).map(|i| (r[i], r[(i + 1) % r.len()])).max_by(|x, y| dist(x.0, x.1).total_cmp(&dist(y.0, y.1))).unwrap();
    let d = dist(a, b).max(1e-6);
    let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
    let span = |v: P| r.iter().map(|p| p[0] * v[0] + p[1] * v[1]).fold((f64::MAX, f64::MIN), |e, x| (e.0.min(x), e.1.max(x)));
    let (s, t) = (span(u), span([-u[1], u[0]]));
    let (x, y) = ((s.0 + s.1) / 2.0, (t.0 + t.1) / 2.0);
    let (mid, half) = ([u[0] * x - u[1] * y, u[1] * x + u[0] * y], [(s.1 - s.0) / 2.0, (t.1 - t.0) / 2.0]);
    if half[0] >= half[1] { (mid, u, half) } else { (mid, [-u[1], u[0]], [half[1], half[0]]) }
}
/// Cuts away what of a convex ring lies further along `n` than `at`.
fn cut(ring: &mut Vec<P>, with: &mut Vec<Option<usize>>, n: P, at: f64, by: Option<usize>) {
    let far = |p: P| p[0] * n[0] + p[1] * n[1] - at;
    let (mut r, mut w) = (vec![], vec![]);
    for i in 0..ring.len() {
        let (a, b) = (ring[i], ring[(i + 1) % ring.len()]);
        let (fa, fb) = (far(a), far(b));
        if fa <= 0.0 { r.push(a); w.push(with[i]) }
        if (fa <= 0.0) != (fb <= 0.0) { r.push(mix(a, b, fa / (fa - fb))); w.push(if fa <= 0.0 { by } else { with[i] }) }
    }
    (*ring, *with) = (r, w);
}
fn rect(mid: P, u: P, x: [f64; 2], y: [f64; 2]) -> Vec<P> { [[x[0], y[0]], [x[1], y[0]], [x[1], y[1]], [x[0], y[1]]].map(|q| [mid[0] + u[0] * q[0] - u[1] * q[1], mid[1] + u[1] * q[0] + u[0] * q[1]]).to_vec() }

/// The yard of every low house.
pub fn plots(houses: &[Building], heights: &[f64]) -> Vec<Plot> {
    let homes: Vec<usize> = (0..houses.len()).filter(|i| heights[*i] <= LOW && (SHED..900.0).contains(&osm::area(&houses[*i].outer).abs())).collect();
    let frames: Vec<_> = homes.iter().map(|i| frame(&houses[*i].outer)).collect();
    let key = |p: P| ((p[0] / CELL).floor() as i64, (p[1] / CELL).floor() as i64);
    let mut at: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (k, f) in frames.iter().enumerate() { at.entry(key(f.0)).or_default().push(k) }
    // How far a house reaches from its middle that way.
    let reach = |k: usize, n: P| houses[homes[k]].outer.iter().map(|p| (p[0] - frames[k].0[0]) * n[0] + (p[1] - frames[k].0[1]) * n[1]).fold(f64::MIN, f64::max);
    homes.iter().enumerate().map(|(k, &house)| {
        let (mid, u, half) = frames[k];
        let more = |salt: u64| 5.0 + 6.0 * chance(mid, salt);
        let (mut ring, mut with) = (rect(mid, u, [-half[0] - more(811), half[0] + more(812)], [-half[1] - more(813), half[1] + more(814)]), vec![None; 4]);
        let c = key(mid);
        let mut near: Vec<usize> = (-2..=2).flat_map(|x| (-2..=2).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten().copied().filter(|o| *o != k && dist(frames[*o].0, mid) < 55.0).collect();
        near.sort_unstable();
        for o in near {
            let d = dist(frames[o].0, mid);
            if d < 0.5 { continue }
            let n = [(frames[o].0[0] - mid[0]) / d, (frames[o].0[1] - mid[1]) / d];
            let (mine, theirs) = (reach(k, n), reach(o, [-n[0], -n[1]]));
            // Half way between the two walls that face each other, seen the same from both sides.
            cut(&mut ring, &mut with, n, mid[0] * n[0] + mid[1] * n[1] + mine + (d - mine - theirs) / 2.0, Some(homes[o]));
        }
        Plot { house, ring, with, axis: u, mid, half }
    }).filter(|p| p.ring.len() >= 3).collect()
}

/// Where the walls between the yards run. `free`: nothing stands or lies at a spot. `road`: metres to the next road or pavement from a spot, that way, `most` at most.
/// `leans`: a house or a wall that stands already is right there.
pub fn walls(plots: &[Plot], free: &dyn Fn(P) -> bool, leans: &dyn Fn(P) -> bool, road: &dyn Fn(P, P, f64) -> Option<f64>) -> Vec<(P, P, bool)> {
    let mut out = vec![];
    for q in plots {
        let turn = if osm::area(&q.ring) > 0.0 { 1.0 } else { -1.0 };
        for i in 0..q.ring.len() {
            let (a, b) = (q.ring[i], q.ring[(i + 1) % q.ring.len()]);
            let d = dist(a, b);
            // The wall between two yards is one wall.
            if d < LEAST || q.with[i].is_some_and(|o| o < q.house) { continue }
            let out_of = [(b[1] - a[1]) / d * turn, -(b[0] - a[0]) / d * turn];
            // A side to a street has its own wall, right behind the pavement.
            let open = |p: P| free(p) && (q.with[i].is_some() || road(p, out_of, 8.0).is_none());
            let n = (d / 0.5).round().max(1.0) as usize;
            let mut from: Option<usize> = None;
            for k in 0..=n + 1 {
                let good = k <= n && open(mix(a, b, k as f64 / n as f64));
                match (good, from) {
                    (true, None) => from = Some(k),
                    (false, Some(f)) => { let (x, y) = (mix(a, b, f as f64 / n as f64), mix(a, b, (k - 1) as f64 / n as f64)); if dist(x, y) >= LEAST { out.push((x, y, q.with[i].is_some())) } from = None }
                    _ => (),
                }
            }
        }
    }
    // A wall that goes from nothing to nothing shuts no yard.
    let key = |p: P| ((p[0] / 10.0).floor() as i64, (p[1] / 10.0).floor() as i64);
    loop {
        let mut at: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
        for (i, w) in out.iter().enumerate() { let (lo, hi) = osm::ends(&[w.0, w.1]); for x in key(lo).0 - 1..=key(hi).0 + 1 { for y in key(lo).1 - 1..=key(hi).1 + 1 { at.entry((x, y)).or_default().push(i) } } }
        let held = |i: usize, p: P| leans(p) || at.get(&key(p)).into_iter().flatten().any(|o| *o != i && crate::to_wall(p, out[*o].0, out[*o].1) < 1.6);
        let keep: Vec<bool> = (0..out.len()).map(|i| { let (a, b, _) = out[i]; match held(i, a) as usize + held(i, b) as usize { 2 => true, 1 => dist(a, b) >= 6.0, _ => false } }).collect();
        if keep.iter().all(|k| *k) { break }
        let mut k = keep.iter();
        out.retain(|_| *k.next().unwrap());
    }
    out
}

/// What lies in the yards: a paved court before the house, on the side of its street. Gardens behind the houses cost 1.5 million triangles in 8,800 yards, and the walls hide them from the street.
pub fn courts(plots: &[Plot], road: &dyn Fn(P, P, f64) -> Option<f64>) -> Vec<Vec<P>> {
    let mut paved = vec![];
    for q in plots {
        let (u, v) = (q.axis, [-q.axis[1], q.axis[0]]);
        let sides = [(v, 1usize), ([-v[0], -v[1]], 1), (u, 0), ([-u[0], -u[1]], 0)];
        let to = |k: usize| { let (n, h) = (sides[k].0, q.half[sides[k].1]); road([q.mid[0] + n[0] * h, q.mid[1] + n[1] * h], n, 14.0) };
        let far: Vec<Option<f64>> = (0..4).map(to).collect();
        let front = (0..4).filter(|k| far[*k].is_some()).min_by(|a, b| far[*a].unwrap().total_cmp(&far[*b].unwrap()));
        // A piece of the yard on side `k`, from so far off the wall to so far, and so much of its length.
        let part = |k: usize, near: f64, deep: f64, long: f64| {
            let (n, h, w) = (sides[k].0, q.half[sides[k].1], q.half[1 - sides[k].1] * long);
            // Seen along `n`: x away from the house, y along its wall.
            let (mut r, mut tags) = (rect(q.mid, n, [h + near, h + deep], [-w, w]), vec![None; 4]);
            let turn = if osm::area(&q.ring) > 0.0 { 1.0 } else { -1.0 };
            for i in 0..q.ring.len() {
                let (a, b) = (q.ring[i], q.ring[(i + 1) % q.ring.len()]);
                let d = dist(a, b);
                if d < 0.01 { continue }
                let o = [(b[1] - a[1]) / d * turn, -(b[0] - a[0]) / d * turn];
                cut(&mut r, &mut tags, o, a[0] * o[0] + a[1] * o[1] - 0.6, None);
                if r.len() < 3 { return None }
            }
            (osm::area(&r).abs() > 6.0).then_some(r)
        };
        if let Some(k) = front { if chance(q.mid, 821) < 0.12 { paved.extend(part(k, 0.0, (far[k].unwrap() - 2.2).min(6.0), 0.55 + 0.4 * chance(q.mid, 822))) } }
    }
    paved
}

/// What people have in such a yard, with half its length and depth: how often of a hundred.
const THINGS: [(&str, f64, f64, f64); 6] = [("LifeGrapeVine", 2.35, 1.85, 0.36), ("YardGarageA", 1.75, 3.2, 0.10), ("YardLine", 2.6, 0.75, 0.22), ("YardWoodpile", 1.55, 0.65, 0.14), ("YardBench", 0.95, 0.3, 0.2), ("LifeWaterTank", 0.85, 0.6, 0.1)];
/// Puts them along the walls of the house, inside its own yard. `free`: open ground so many metres round a spot. Gives the piece, its middle and its turn in degrees.
pub fn life(plots: &[Plot], free: &dyn Fn(P) -> bool) -> Vec<(&'static str, P, f64)> {
    let mut out = vec![];
    for q in plots {
        let (u, v) = (q.axis, [-q.axis[1], q.axis[0]]);
        let mut had: Vec<(P, f64)> = vec![];
        for (i, &(part, w, l, often)) in THINGS.iter().enumerate() {
            let luck = |salt: u64| chance(q.mid, 850 + 10 * i as u64 + salt);
            if luck(0) >= often { continue }
            let first = (luck(1) * 4.0) as usize;
            'sides: for k in 0..4 { for slide in [2.0 * luck(2) - 1.0, 0.0] {
                let k = (first + k) % 4;
                let (n, along, h, side) = match k { 0 => (v, u, q.half[1], q.half[0]), 1 => ([-v[0], -v[1]], u, q.half[1], q.half[0]), 2 => (u, v, q.half[0], q.half[1]), _ => ([-u[0], -u[1]], v, q.half[0], q.half[1]) };
                let (out_by, x) = (h + 0.5 + l, slide * (side - w).max(0.0));
                let at = |a: f64, b: f64| [q.mid[0] + n[0] * (out_by + b) + along[0] * (x + a), q.mid[1] + n[1] * (out_by + b) + along[1] * (x + a)];
                let (nx, ny) = (w.ceil() as i32, l.ceil() as i32);
                let room = (-nx..=nx).all(|i| (-ny..=ny).all(|j| { let p = at(1.15 * w * i as f64 / nx as f64, 1.15 * l * j as f64 / ny as f64); osm::inside(p, &q.ring) && free(p) }));
                let mid = at(0.0, 0.0);
                if !room || had.iter().any(|(p, r)| dist(*p, mid) < r + w.max(l)) { continue }
                had.push((mid, w.max(l)));
                out.push((part, mid, (-along[1]).atan2(along[0]).to_degrees()));
                break 'sides;
            } }
        }
    }
    out
}

/// Lawns along both long sides of the blocks, with a way through every 26 m or so. `free`: bare ground, no road or house near.
pub fn lawns(houses: &[Building], heights: &[f64], free: &dyn Fn(P) -> bool) -> Vec<Vec<P>> {
    let mut out = vec![];
    for (b, h) in houses.iter().zip(heights) {
        if *h <= LOW || osm::area(&b.outer).abs() < 150.0 { continue }
        let (mid, u, half) = frame(&b.outer);
        if half[0] < 9.0 || half[1] > 14.0 { continue }
        for side in [1.0, -1.0] {
            let n = (2.0 * half[0] / 26.0).round().max(1.0);
            for k in 0..n as usize {
                let (x0, x1) = (-half[0] + 2.0 * half[0] * k as f64 / n + 1.1, -half[0] + 2.0 * half[0] * (k + 1) as f64 / n - 1.1);
                // As deep as there is room, in steps.
                let deep = [12.0, 9.0, 7.0].into_iter().find(|d| {
                    let r = rect(mid, u, [x0 - 0.6, x1 + 0.6], if side > 0.0 { [half[1] + 3.4, half[1] + d + 0.6] } else { [-half[1] - d - 0.6, -half[1] - 3.4] });
                    let (nx, ny) = (((x1 - x0) / 2.0).ceil() as usize, (d / 2.0).ceil() as usize);
                    (0..=nx).all(|i| (0..=ny).all(|j| { let (s, t) = (i as f64 / nx as f64, j as f64 / ny as f64); free(mix(mix(r[0], r[1], s), mix(r[3], r[2], s), t)) }))
                });
                if let Some(d) = deep { out.push(rect(mid, u, [x0, x1], if side > 0.0 { [half[1] + 4.0, half[1] + d] } else { [-half[1] - d, -half[1] - 4.0] })) }
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    fn house(id: i64, x: f64, y: f64, w: f64, d: f64) -> Building { Building { id, outer: vec![[x, y], [x + w, y], [x + w, y + d], [x, y + d]], holes: vec![], height: None, sat: None, flats: false } }
    #[test]
    fn two_neighbours_have_one_wall_between_them_and_one_behind_but_none_on_the_street() {
        // The street runs along x at y 0 and ends at y 4 with its pavement. A big house and a small one, 6 m apart.
        let houses = [house(1, 0.0, 10.0, 18.0, 12.0), house(2, 24.0, 10.0, 8.0, 10.0)];
        let q = plots(&houses, &[4.0, 4.0]);
        assert_eq!(q.len(), 2);
        let inside = |p: P| houses.iter().any(|h| osm::inside(p, &h.outer));
        let road = |p: P, n: P, most: f64| (n[1] < -0.5 && (p[1] - 4.0) / -n[1] < most).then(|| (p[1] - 4.0) / -n[1]);
        let w = walls(&q, &|p| p[1] > 4.5 && !inside(p), &|p| p[1] < 6.0 || (0..8).any(|k| { let a = k as f64 * 0.785; inside([p[0] + 1.2 * a.cos(), p[1] + 1.2 * a.sin()]) }), &road);
        let between: Vec<_> = w.iter().filter(|w| w.2).collect();
        assert_eq!(between.len(), 1, "one wall between two yards");
        // Half way between the walls that face each other, not between the middles: that would run through the big house.
        assert!([between[0].0, between[0].1].iter().all(|p| p[0] > 18.0 && p[0] < 24.0), "{:?}", between[0]);
        assert!(w.iter().any(|w| !w.2 && w.0[1] > 22.0 && w.1[1] > 22.0), "nothing shuts the yard behind the house");
        assert!(!w.iter().any(|w| (w.0[1] - w.1[1]).abs() < 0.5 && w.0[1] < 10.0), "a second wall along the street");
        assert!(w.iter().all(|w| (0..=20).all(|k| !inside(mix(w.0, w.1, k as f64 / 20.0)))));
    }
    #[test]
    fn a_court_lies_in_its_own_yard_and_leaves_room_for_the_wall_at_the_street() {
        let houses: Vec<_> = (0..40).map(|i| house(i, i as f64 * 17.0, 12.0, 11.0, 9.0)).collect();
        let q = plots(&houses, &[4.0; 40]);
        let road = |p: P, n: P, most: f64| (n[1] < -0.5 && p[1] - 4.0 < most).then_some(p[1] - 4.0);
        let paved = courts(&q, &road);
        assert!(paved.len() > 2, "{} courts", paved.len());
        for r in &paved { for p in r { assert!(p[1] > 6.1 && q.iter().any(|q| osm::inside(*p, &q.ring)), "{p:?}") } }
    }
    #[test]
    fn what_stands_in_a_yard_stands_in_it_and_not_in_the_house() {
        let houses: Vec<_> = (0..60).map(|i| house(i, i as f64 * 19.0, 12.0, 11.0, 9.0)).collect();
        let q = plots(&houses, &[4.0; 60]);
        let all = life(&q, &|p| !houses.iter().any(|h| osm::inside(p, &h.outer)) && p[1] > 5.0);
        assert!(all.len() > 25, "{}", all.len());
        for (part, p, _) in &all { assert!(p[1] > 5.0 && q.iter().any(|q| osm::inside(*p, &q.ring)) && !houses.iter().any(|h| osm::inside(*p, &h.outer)), "{part} at {p:?}") }
    }
    #[test]
    fn lawns_lie_beside_a_block_and_not_on_what_is_there() {
        let lawns = lawns(&[house(1, 0.0, 0.0, 60.0, 12.0)], &[15.0], &|p| p[1] < 30.0 && p[1] > -6.0);
        assert!(lawns.len() >= 2, "{}", lawns.len());
        assert!(lawns.iter().flatten().all(|p| p[1] > 15.0 && p[1] < 30.0), "the other side is too narrow");
    }
}
