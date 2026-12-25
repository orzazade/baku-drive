//! Counts how many houses can be copied from photos: which part of every street wall some photo really shows.
use crate::{city::{dist, mix, City, P}, shots::Shot};
use rayon::prelude::*;
use std::collections::HashMap;

/// A photo shows a spot well enough when a metre of wall is at least this many dots wide.
const DOTS: f64 = 22.0;
const FAR: f64 = 60.0;

pub struct Eyes { grid: HashMap<(i32, i32), Vec<u32>> }
impl Eyes {
    pub fn new(shots: &[Shot]) -> Eyes {
        let mut grid: HashMap<(i32, i32), Vec<u32>> = HashMap::new();
        for (k, s) in shots.iter().enumerate() { grid.entry(((s.at[0] / 30.0).floor() as i32, (s.at[1] / 30.0).floor() as i32)).or_default().push(k as u32) }
        Eyes { grid }
    }
    pub fn near(&self, p: P, r: f64) -> impl Iterator<Item = usize> + '_ {
        let c = |v: f64| (v / 30.0).floor() as i32;
        let (x0, x1, y0, y1) = (c(p[0] - r), c(p[0] + r), c(p[1] - r), c(p[1] + r));
        (x0..=x1).flat_map(move |x| (y0..=y1).map(move |y| (x, y))).filter_map(|k| self.grid.get(&k)).flatten().map(|k| *k as usize)
    }
}

/// How many dots of the photo a metre of wall gets, or None when the photo does not show the spot.
pub fn dots(s: &Shot, at: P, z: f64, spot: P, up: f64, out: P) -> Option<(f64, [f64; 2])> { dots_to(s, at, z, spot, up, out, (FAR, DOTS)) }

/// The same with other limits: how far, and how few dots are enough.
pub fn dots_to(s: &Shot, at: P, z: f64, spot: P, up: f64, out: P, (far, least): (f64, f64)) -> Option<(f64, [f64; 2])> {
    let d = dist(at, spot);
    if d > far || d < 2.0 { return None }
    let face = ((at[0] - spot[0]) * out[0] + (at[1] - spot[1]) * out[1]) / d;
    if face < 0.26 { return None }
    let (uv, deep) = s.see(at, z, spot, up)?;
    if uv.iter().any(|c| !(0.01..=0.99).contains(c)) { return None }
    let n = s.lens[0] * s.size[0].max(s.size[1]) / deep * face;
    (n >= least).then_some((n, uv))
}

pub fn run(city: &City, shots: &[Shot]) {
    let eyes = Eyes::new(shots);
    // For every street wall: its length and the shown part near the ground, in the middle and at the top.
    let seen: Vec<Vec<(f64, [f64; 3])>> = city.houses.par_iter().map(|h| h.walls.iter().map(|(a, b)| {
        let long = dist(*a, *b);
        let out = [(b[1] - a[1]) / long, -(b[0] - a[0]) / long];
        let n = (long / 2.0).ceil().max(1.0) as usize;
        let mut sum = [0.0; 3];
        let near: Vec<usize> = eyes.near(mix(*a, *b, 0.5), FAR + long / 2.0).collect();
        for k in 0..n {
            let p = mix(*a, *b, (k as f64 + 0.5) / n as f64);
            let ups = [h.base + 2.0, (h.base + h.top) / 2.0, h.top - 0.5];
            let mut have = [false; 3];
            for s in near.iter().map(|i| &shots[*i]) {
                let z = city.at(s.at) + 1.6;
                let new: Vec<usize> = (0..3).filter(|j| !have[*j] && dots(s, s.at, z, p, ups[*j], out).is_some()).collect();
                if !new.is_empty() && !city.hidden(s.at, p, 1.5) { for j in new { have[j] = true } }
                if have == [true; 3] { break }
            }
            for j in 0..3 { sum[j] += have[j] as usize as f64 / n as f64 }
        }
        (long, sum)
    }).collect()).collect();
    let (mut good, mut some, mut none, mut back) = (0, 0, 0, 0);
    let (mut metres, mut shown) = (0.0, [0.0; 3]);
    let mut kits: std::collections::BTreeMap<&str, [usize; 3]> = Default::default();
    for (h, w) in city.houses.iter().zip(&seen) {
        let long: f64 = w.iter().map(|x| x.0).sum();
        if long == 0.0 { back += 1; continue }
        for (l, s) in w { metres += l; for j in 0..3 { shown[j] += l * s[j] } }
        // The low and the middle part tell how a house looks; the very top is often out of the picture.
        let part = w.iter().map(|(l, s)| l * (s[0] + s[1]) / 2.0).sum::<f64>() / long;
        let k = if part >= 0.6 { good += 1; 0 } else if part >= 0.15 { some += 1; 1 } else { none += 1; 2 };
        kits.entry(&h.kit).or_default()[k] += 1;
    }
    println!("{} houses: {good} well seen, {some} partly seen, {none} on a street but not seen, {back} not on a street", city.houses.len());
    println!("{:.1} km of street walls, shown near the ground {:.0}%, in the middle {:.0}%, at the top {:.0}%", metres / 1000.0, 100.0 * shown[0] / metres, 100.0 * shown[1] / metres, 100.0 * shown[2] / metres);
    for (k, n) in kits { println!("  {k}: {} well, {} partly, {} not", n[0], n[1], n[2]) }
}
