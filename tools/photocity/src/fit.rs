//! Puts every photo in its right place. A phone's place is some metres wrong between houses, and a row of photos can be turned a little.
//! The 3D points show where walls stand and which way they face, so a stretch of photos is moved and turned until its walls lie on those of the map.
use crate::{city::{dist, City, P}, shots::{Cloud, Shot}};
use rayon::prelude::*;
use std::collections::HashMap;

const STEP: f64 = 0.5;
const REACH: f64 = 6.0;
/// Height of a camera over the road.
pub const EYE: f64 = 1.6;

/// For every spot of the map: how far the nearest wall is, and which way that wall faces. And whether the spot is inside a house.
pub struct Field { from: P, wide: usize, tall: usize, far: Vec<u8>, way: Vec<u8>, inside: Vec<bool> }
impl Field {
    pub fn new(city: &City) -> Field {
        // As big as the map. It was a fixed box once, and photos outside of it were never moved.
        let (lo, hi) = city.houses.iter().flat_map(|h| h.rings.iter().flatten()).fold(([f64::MAX; 2], [f64::MIN; 2]), |e, p| ([e.0[0].min(p[0]), e.0[1].min(p[1])], [e.1[0].max(p[0]), e.1[1].max(p[1])]));
        let (from, end) = (lo.map(|v| v.floor() - 60.0), hi.map(|v| v.ceil() + 60.0));
        let (wide, tall) = (((end[0] - from[0]) / STEP) as usize, ((end[1] - from[1]) / STEP) as usize);
        let (mut far, mut way, mut inside) = (vec![255u8; wide * tall], vec![0u8; wide * tall], vec![false; wide * tall]);
        let c = |v: f64, k: usize| ((v - from[k]) / STEP).max(0.0) as usize;
        let spot = |x: usize, y: usize| [from[0] + (x as f64 + 0.5) * STEP, from[1] + (y as f64 + 0.5) * STEP];
        for r in city.houses.iter().flat_map(|h| &h.rings) {
            let area: f64 = (0..r.len()).map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); a[0] * b[1] - b[0] * a[1] }).sum();
            for i in 0..r.len() {
                let (a, b) = (r[i], r[(i + 1) % r.len()]);
                let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
                let l2 = dx * dx + dy * dy;
                if l2 < 0.01 { continue }
                let out = (-dx * area.signum()).atan2(dy * area.signum());
                let out = ((out / std::f64::consts::TAU).rem_euclid(1.0) * 256.0) as u8;
                for y in c(a[1].min(b[1]) - REACH, 1)..=c(a[1].max(b[1]) + REACH, 1).min(tall - 1) { for x in c(a[0].min(b[0]) - REACH, 0)..=c(a[0].max(b[0]) + REACH, 0).min(wide - 1) {
                    let p = spot(x, y);
                    let t = (((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2).clamp(0.0, 1.0);
                    let n = ((p[0] - a[0] - dx * t).hypot(p[1] - a[1] - dy * t) / REACH * 254.0).min(255.0) as u8;
                    let k = y * wide + x;
                    if n < far[k] { far[k] = n; way[k] = out }
                } }
            }
            let (lo, hi) = r.iter().fold(([f64::MAX; 2], [f64::MIN; 2]), |e, p| ([e.0[0].min(p[0]), e.0[1].min(p[1])], [e.1[0].max(p[0]), e.1[1].max(p[1])]));
            for y in c(lo[1], 1)..=c(hi[1], 1).min(tall - 1) { for x in c(lo[0], 0)..=c(hi[0], 0).min(wide - 1) { if within(spot(x, y), r) { inside[y * wide + x] = true } } }
        }
        Field { from, wide, tall, far, way, inside }
    }
    fn spot(&self, p: P) -> Option<usize> {
        let (x, y) = ((p[0] - self.from[0]) / STEP, (p[1] - self.from[1]) / STEP);
        (x >= 0.0 && y >= 0.0 && x < self.wide as f64 && y < self.tall as f64).then(|| y as usize * self.wide + x as usize)
    }
}
pub fn within(p: P, r: &[P]) -> bool {
    (0..r.len()).filter(|i| { let (a, b) = (r[*i], r[(*i + 1) % r.len()]); (a[1] > p[1]) != (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] }).count() % 2 == 1
}

/// A bit of wall seen in the photos: where it is, which way it faces and how sure it is.
#[derive(Clone, Copy)]
pub struct Bit { pub at: P, pub face: f64, pub sure: f64 }

/// Finds the bits of upright wall in one group of points: small squares with points at many heights, next to more of the same in a line.
pub fn bits(cloud: &Cloud, eyes: &[(P, f64)]) -> Vec<Bit> {
    const S: f64 = 0.5;
    if eyes.is_empty() { return vec![] }
    let nearest = |p: P| *eyes.iter().min_by(|a, b| dist(a.0, p).total_cmp(&dist(b.0, p))).unwrap();
    let mut squares: HashMap<(i32, i32), Vec<[f64; 3]>> = HashMap::new();
    for p in &cloud.points { squares.entry(((p[0] as f64 / S).floor() as i32, (p[1] as f64 / S).floor() as i32)).or_default().push(p.map(|c| c as f64)) }
    let mut upright: HashMap<(i32, i32), (P, f64)> = HashMap::new();
    for (k, v) in &squares {
        let n = v.len() as f64;
        let mid = [v.iter().map(|p| p[0]).sum::<f64>() / n, v.iter().map(|p| p[1]).sum::<f64>() / n];
        let (_, z) = nearest(mid);
        let mut up: Vec<f64> = v.iter().map(|p| p[2] - z + EYE).filter(|u| *u > 1.0 && *u < 40.0).collect();
        up.sort_by(f64::total_cmp);
        if up.len() < 3 || up[up.len() - 1] - up[0] < 1.5 { continue }
        upright.insert(*k, (mid, (up.len() as f64).min(8.0)));
    }
    // Always in the same order, or every run would give a slightly different city.
    let mut keys: Vec<&(i32, i32)> = upright.keys().collect();
    keys.sort_unstable();
    keys.into_iter().filter_map(|k| {
        let (at, sure) = &upright[k];
        let own: Vec<&(P, f64)> = (-4..=4).flat_map(|i| (-4..=4).map(move |j| (k.0 + i, k.1 + j))).filter_map(|q| upright.get(&q)).collect();
        if own.len() < 4 { return None }
        let w: f64 = own.iter().map(|q| q.1).sum();
        let m = [0, 1].map(|c| own.iter().map(|q| q.0[c] * q.1).sum::<f64>() / w);
        let (mut xx, mut xy, mut yy) = (0.0, 0.0, 0.0);
        for q in &own { let d = [q.0[0] - m[0], q.0[1] - m[1]]; xx += d[0] * d[0] * q.1; xy += d[0] * d[1] * q.1; yy += d[1] * d[1] * q.1 }
        let (half, gap) = ((xx + yy) / 2.0, (((xx - yy) / 2.0).powi(2) + xy * xy).sqrt());
        // A tree is a heap, a wall is a line.
        if half + gap < 1e-6 || (half - gap) / (half + gap) > 0.22 { return None }
        let along = 0.5 * (2.0 * xy).atan2(xx - yy);
        let mut face = along + std::f64::consts::FRAC_PI_2;
        let e = nearest(*at).0;
        if (e[0] - at[0]) * face.cos() + (e[1] - at[1]) * face.sin() < 0.0 { face += std::f64::consts::PI }
        Some(Bit { at: *at, face, sure: *sure })
    }).collect()
}

/// How a photo has to move: turned around `about`, then shifted. `fit` is the part of the seen walls that then lies on walls of the map (0..1).
#[derive(Clone, Copy, Default, Debug)]
pub struct Move { pub about: P, pub x: f64, pub y: f64, pub turn: f64, pub size: f64, pub fit: f64, pub before: f64, pub bits: usize }
impl Move {
    pub fn place(&self, p: P) -> P {
        let (sn, cs) = self.turn.sin_cos();
        let d = [(p[0] - self.about[0]) * self.size, (p[1] - self.about[1]) * self.size];
        [self.about[0] + self.x + d[0] * cs - d[1] * sn, self.about[1] + self.y + d[0] * sn + d[1] * cs]
    }
}

struct Judge<'a> { field: &'a Field, bits: Vec<Bit>, eyes: Vec<P>, sum: f64, near: [f64; 256] }
impl<'a> Judge<'a> {
    fn new(field: &'a Field, bits: Vec<Bit>, eyes: Vec<P>, width: f64) -> Self {
        let sum = bits.iter().map(|b| b.sure).sum();
        let near = std::array::from_fn(|k| if k == 255 { 0.0 } else { (-(k as f64 / 254.0 * REACH / width).powi(2)).exp() });
        Judge { field, bits, eyes, sum, near }
    }
    fn walls(&self, m: &Move) -> f64 {
        self.bits.iter().map(|b| self.field.spot(m.place(b.at)).map_or(0.0, |k| {
            let n = self.near[self.field.far[k] as usize];
            if n < 0.01 { return 0.0 }
            let c = (b.face + m.turn - self.field.way[k] as f64 / 256.0 * std::f64::consts::TAU).cos();
            b.sure * n * c.max(0.0).powi(8)
        })).sum::<f64>() / self.sum
    }
    fn cost(&self, m: &Move) -> f64 {
        let lost = self.eyes.iter().filter(|e| self.field.spot(m.place(**e)).is_some_and(|k| self.field.inside[k])).count() as f64 / self.eyes.len().max(1) as f64;
        self.walls(m) - 0.4 * lost - 0.006 * m.x.hypot(m.y) - 0.25 * m.turn.abs() - 0.5 * (m.size - 1.0).abs()
    }
}

fn search(field: &Field, bits: &[Bit], eyes: &[P], about: P) -> Move {
    let still = Move { about, size: 1.0, bits: bits.len(), ..Default::default() };
    let before = Judge::new(field, bits.to_vec(), eyes.to_vec(), 0.8).walls(&still);
    let skip = bits.len().div_ceil(160).max(1);
    let few = eyes.len().div_ceil(12).max(1);
    let rough = Judge::new(field, bits.iter().step_by(skip).copied().collect(), eyes.iter().step_by(few).copied().collect(), 1.6);
    let mut found: Vec<(f64, Move)> = (-8..=8).map(|k| k as f64 * 0.04).flat_map(|turn| (-15..=15).map(move |i| (turn, i as f64))).map(|(turn, x)| {
        (-15..=15).map(|j| Move { x, y: j as f64, turn, ..still }).map(|m| (rough.cost(&m), m)).max_by(|a, b| a.0.total_cmp(&b.0)).unwrap()
    }).collect();
    found.sort_by(|a, b| b.0.total_cmp(&a.0));
    let skip = bits.len().div_ceil(500).max(1);
    let fine = Judge::new(field, bits.iter().step_by(skip).copied().collect(), eyes.to_vec(), 0.8);
    let best = found.iter().take(8).map(|(_, m)| {
        let mut best = (fine.cost(m), *m);
        for (step, bend, grow) in [(0.8, 0.02, 0.02), (0.4, 0.01, 0.01), (0.2, 0.005, 0.005), (0.1, 0.0025, 0.0025)] { for _ in 0..3 {
            let was = best;
            for (dx, dy) in [(0., 0.), (1., 0.), (-1., 0.), (0., 1.), (0., -1.), (1., 1.), (1., -1.), (-1., 1.), (-1., -1.)] { for t in [-1.0, 0.0, 1.0] { for g in [-1.0, 0.0, 1.0] {
                let n = Move { x: was.1.x + dx * step, y: was.1.y + dy * step, turn: was.1.turn + t * bend, size: (was.1.size + g * grow).clamp(0.92, 1.08), ..was.1 };
                let v = fine.cost(&n);
                if v > best.0 { best = (v, n) }
            } } }
            if best.0 == was.0 { break }
        } }
        best
    }).max_by(|a, b| a.0.total_cmp(&b.0)).unwrap().1;
    Move { fit: fine.walls(&best), before, ..best }
}

/// One move for every photo. Long rows of photos bend, so they are fitted in stretches of about 60 m.
pub fn run(field: &Field, shots: &[Shot], clouds: &[Cloud]) -> (Vec<Move>, Vec<Vec<Bit>>) {
    let mut groups: Vec<Vec<usize>> = vec![vec![]; clouds.len()];
    for (i, s) in shots.iter().enumerate() { groups[s.group].push(i) }
    let mut moves = vec![Move { size: 1.0, ..Default::default() }; shots.len()];
    let all: Vec<(Vec<(usize, Move)>, Vec<Bit>)> = groups.par_iter().enumerate().map(|(g, own)| {
        if own.is_empty() { return (vec![], vec![]) }
        let eyes: Vec<(P, f64)> = own.iter().map(|i| (shots[*i].at, shots[*i].z)).collect();
        let bits = bits(&clouds[g], &eyes);
        // The stretches: middles so that every photo is within 30 m of one.
        let mut mids: Vec<P> = vec![];
        for i in own { if mids.iter().all(|m| dist(*m, shots[*i].at) > 30.0) { mids.push(shots[*i].at) } }
        let found: Vec<Move> = mids.iter().map(|m| {
            let near: Vec<Bit> = bits.iter().filter(|b| dist(b.at, *m) < 60.0).copied().collect();
            let eyes: Vec<P> = own.iter().map(|i| shots[*i].at).filter(|p| dist(*p, *m) < 40.0).collect();
            if near.len() < 12 { return Move { about: *m, size: 1.0, bits: near.len(), ..Default::default() } }
            search(field, &near, &eyes, *m)
        }).collect();
        let each = own.iter().map(|i| {
            let k = (0..mids.len()).min_by(|a, b| dist(mids[*a], shots[*i].at).total_cmp(&dist(mids[*b], shots[*i].at))).unwrap();
            (*i, found[k])
        }).collect();
        (each, bits)
    }).collect();
    let mut walls = vec![];
    for (own, bits) in all { for (i, m) in own { moves[i] = m } walls.push(bits) }
    (moves, walls)
}

/// The photos moved to their right places.
pub fn apply(shots: &mut [Shot], moves: &[Move]) {
    for (s, m) in shots.iter_mut().zip(moves) {
        s.at = m.place(s.at);
        // Turning the world before the camera looks at it is the same as turning the camera back.
        let (sn, cs) = m.turn.sin_cos();
        for r in &mut s.turn { let (a, b) = (r[0], r[1]); r[0] = a * cs - b * sn; r[1] = a * sn + b * cs }
    }
}

/// How far in front of a map wall (or behind it, below zero) the wall really stands in one group of photos: where most of the seen
/// wall that faces the same way is. Without this, a door shows at another place in every photo.
pub fn front(shots: &[Shot], own: &[usize], moves: &[Move], bits: &[Bit], (a, b): (P, P)) -> f64 {
    let long = dist(a, b);
    let (d, out) = ([(b[0] - a[0]) / long, (b[1] - a[1]) / long], [(b[1] - a[1]) / long, -(b[0] - a[0]) / long]);
    // The photo that stands nearest tells how this stretch moves.
    let mid = crate::city::mix(a, b, 0.5);
    let Some(i) = own.iter().copied().min_by(|x, y| dist(shots[*x].at, mid).total_cmp(&dist(shots[*y].at, mid))) else { return 0.0 };
    let m = &moves[i];
    let near: Vec<(f64, f64)> = bits.iter().filter_map(|q| {
        let (at, face) = (m.place(q.at), q.face + m.turn);
        let r = [at[0] - a[0], at[1] - a[1]];
        let (x, o) = (r[0] * d[0] + r[1] * d[1], r[0] * out[0] + r[1] * out[1]);
        (x > -1.0 && x < long + 1.0 && o.abs() < 5.0 && face.cos() * out[0] + face.sin() * out[1] > 0.93).then_some((o, q.sure))
    }).collect();
    if near.iter().map(|n| n.1).sum::<f64>() < 25.0 { return 0.0 }
    let much = |o: f64| near.iter().map(|n| n.1 * (-((n.0 - o) / 0.4).powi(2)).exp()).sum::<f64>() * (1.0 - 0.09 * o.abs());
    (-45..=45).map(|k| k as f64 / 10.0).max_by(|x, y| much(*x).total_cmp(&much(*y))).unwrap()
}
