//! Streets seen from straight above: the street photos laid flat on the ground, so a reader can write down where the real lines, crossings,
//! kerbs and paving are. The 3D points say how high each camera hung over the road and how the road leans.
use crate::{city::{dist, mix, City, P}, count::Eyes, fit::Move, flat::{blend, get, open, Layer}, sheet::{line, row, write}, shots::{Cloud, Shot}, Res};
use image::{imageops, Rgb, RgbImage};
use rayon::prelude::*;
use serde_json::Value;
use std::{collections::HashMap, path::Path};

pub struct Street { pub id: i64, pub name: String, pub width: f64, pub level: i64, pub line: Vec<P> }
/// A stretch of a street, straightened: `s` metres along it, `o` metres to its right.
pub struct Piece { pub street: usize, pub nth: usize, pub line: Vec<P>, pub from: f64, pub long: f64, pub half: f64 }

pub fn streets(folder: &Path) -> Res<Vec<Street>> {
    let v: Value = serde_json::from_slice(&std::fs::read(folder.join("roads.json"))?)?;
    let n = |v: &Value| v.as_f64().unwrap_or(0.0);
    Ok(v.as_array().into_iter().flatten().map(|r| Street { id: r["id"].as_i64().unwrap_or(0), name: r["name"].as_str().unwrap_or("").into(), width: n(&r["width"]), level: r["level"].as_i64().unwrap_or(0),
        line: r["line"].as_array().into_iter().flatten().map(|p| [n(&p[0]), n(&p[1])]).collect() }).collect())
}

fn length(l: &[P]) -> f64 { l.windows(2).map(|w| dist(w[0], w[1])).sum() }
fn along(l: &[P], mut s: f64) -> P {
    for (k, w) in l.windows(2).enumerate() { let d = dist(w[0], w[1]); if s <= d || k + 2 == l.len() { return mix(w[0], w[1], s / d.max(1e-6)) } s -= d }
    l[0]
}

pub fn pieces(all: &[Street], most: f64) -> Vec<Piece> {
    all.iter().enumerate().filter(|(_, r)| r.level == 0 && r.line.len() > 1).flat_map(|(i, r)| {
        let long = length(&r.line);
        let n = (long / most).round().max(1.0) as usize;
        (0..n).map(move |k| Piece { street: i, nth: k, line: r.line.clone(), from: long * k as f64 / n as f64, long: long / n as f64, half: r.width / 2.0 + 7.0 })
    }).filter(|p| p.long > 9.0).collect()
}
impl Piece {
    /// The spot on the map, and the way the street goes there.
    pub fn at(&self, s: f64, o: f64) -> (P, P) {
        let s = self.from + s;
        let (a, b, p) = (along(&self.line, s - 2.0), along(&self.line, s + 2.0), along(&self.line, s));
        let l = dist(a, b).max(1e-6);
        let d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
        ([p[0] + d[1] * o, p[1] - d[0] * o], d)
    }
    /// The other way round: where a spot lies along the street and beside it.
    fn of(&self, q: P) -> (f64, f64) {
        let (mut best, mut run) = ((f64::MAX, 0.0, 0.0), 0.0);
        for w in self.line.windows(2) {
            let l = dist(w[0], w[1]).max(1e-6);
            let d = [(w[1][0] - w[0][0]) / l, (w[1][1] - w[0][1]) / l];
            let v = [q[0] - w[0][0], q[1] - w[0][1]];
            let t = v[0] * d[0] + v[1] * d[1];
            // Before the first and after the last point the street goes straight on.
            let far = (t - t.clamp(0.0, l)).abs().hypot(v[0] * d[1] - v[1] * d[0]);
            if far < best.0 { best = (far, run + t, v[0] * d[1] - v[1] * d[0]) }
            run += l;
        }
        (best.1 - self.from, best.2)
    }
}

/// So many drives are laid down before the clearest is taken.
const TRIED: usize = 4;

/// The road under a camera: how far below it, and how it leans to the east and the north.
#[derive(Clone, Copy)]
pub struct Floor { pub down: f64, pub lean: P }

/// Finds the road under every camera among the 3D points of its group. To be asked before the photos are moved onto the map.
pub fn floors(shots: &[Shot], clouds: &[Cloud]) -> Vec<Option<Floor>> {
    let found = raw(shots, clouds);
    // A camera hangs at the same height all along a drive: where one photo says something else, the drive is right.
    let mut drives: HashMap<&str, Vec<f64>> = HashMap::new();
    for (s, f) in shots.iter().zip(&found) { if let Some(f) = f { drives.entry(&s.seq).or_default().push(f.down) } }
    for v in drives.values_mut() { v.sort_by(f64::total_cmp) }
    shots.iter().zip(&found).map(|(s, f)| {
        let v = drives.get(s.seq.as_str())?;
        let usual = v[v.len() / 2];
        match f { Some(f) if (f.down - usual).abs() < 0.25 => Some(*f), _ if v.len() > 4 => Some(Floor { down: usual, lean: f.map_or([0.0; 2], |f| f.lean) }), _ => None }
    }).collect()
}

pub fn raw(shots: &[Shot], clouds: &[Cloud]) -> Vec<Option<Floor>> {
    shots.par_iter().enumerate().map(|(i, s)| {
        let near: Vec<[f64; 3]> = clouds.get(s.group)?.points.iter().filter_map(|p| {
            let d = [p[0] as f64 - s.at[0], p[1] as f64 - s.at[1], p[2] as f64 - s.z];
            (d[0].hypot(d[1]) < 22.0 && d[2] < -0.7 && d[2] > -6.0).then_some(d)
        }).collect();
        if near.len() < 40 { return None }
        let few: Vec<[f64; 3]> = near.iter().step_by((near.len() / 350).max(1)).copied().collect();
        let mut seed = i as u64 * 7919 + 17;
        let mut any = || { seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); few[(seed >> 33) as usize % few.len()] };
        let mut best = (0.0, None);
        for _ in 0..160 {
            let (a, b, c) = (any(), any(), any());
            let (u, v) = ([b[0] - a[0], b[1] - a[1], b[2] - a[2]], [c[0] - a[0], c[1] - a[1], c[2] - a[2]]);
            let n = u[0] * v[1] - u[1] * v[0];
            if n.abs() < 4.0 { continue }
            let lean = [(u[2] * v[1] - v[2] * u[1]) / n, (u[0] * v[2] - v[0] * u[2]) / n];
            if lean[0].hypot(lean[1]) > 0.16 { continue }
            let down = -(a[2] - lean[0] * a[0] - lean[1] * a[1]);
            if !(0.9..4.5).contains(&down) { continue }
            // Nothing is under a road: points below it speak against it.
            let score: f64 = few.iter().map(|p| { let e = p[2] + down - lean[0] * p[0] - lean[1] * p[1]; if e.abs() < 0.07 { 1.0 } else if e < -0.2 { -0.7 } else { 0.0 } }).sum();
            if score > best.0 { best = (score, Some(Floor { down, lean })) }
        }
        best.1.filter(|_| best.0 > 14.0)
    }).collect()
}

/// Floors after the photos were moved: turned and sized with them.
pub fn moved(floors: &[Option<Floor>], moves: &[Move]) -> Vec<Option<Floor>> {
    floors.iter().zip(moves).map(|(f, m)| f.map(|f| { let (s, c) = m.turn.sin_cos(); Floor { down: f.down * m.size, lean: [f.lean[0] * c - f.lean[1] * s, f.lean[0] * s + f.lean[1] * c] } })).collect()
}

/// Where a spot on the road shows in a photo, and how many dots a metre has there in the small copy.
fn spot(s: &Shot, f: &Floor, p: P, d: P) -> Option<(f64, [f64; 2])> {
    let up = |p: P| -f.down + f.lean[0] * (p[0] - s.at[0]) + f.lean[1] * (p[1] - s.at[1]);
    let far = dist(p, s.at);
    if far > 30.0 { return None }
    let one = |p: P| s.see(s.at, 0.0, p, up(p)).map(|x| x.0).filter(|q| q[0] > 0.004 && q[0] < 0.996 && q[1] > 0.004 && q[1] < 0.985);
    let (q, a, b) = (one(p)?, one([p[0] + d[0] * 0.2, p[1] + d[1] * 0.2])?, one([p[0] + d[1] * 0.2, p[1] - d[0] * 0.2])?);
    let k = 2048.0 / s.size[0].max(s.size[1]) / 0.2;
    let px = |r: [f64; 2]| ((r[0] - q[0]) * s.size[0] * k).hypot((r[1] - q[1]) * s.size[1] * k);
    // Right under the camera is often the car that carries it.
    let dots = px(a).min(px(b)).min(45.0) * if far < 3.5 { 0.4 } else { 1.0 };
    (dots > 6.0).then_some((dots, q))
}

/// The drives that show a piece, best first: per drive its photos. Two drives never mix, they may stand half a metre apart.
fn choose(shots: &[Shot], moves: &[Move], floors: &[Option<Floor>], eyes: &Eyes, p: &Piece) -> Vec<(f64, Vec<usize>)> {
    let (cols, rows) = ((p.long / 1.5).ceil() as usize, (p.half * 2.0 / 1.5).ceil() as usize);
    let grid: Vec<(P, P)> = (0..cols * rows).map(|k| p.at((k % cols) as f64 * 1.5 + 0.75, (k / cols) as f64 * 1.5 + 0.75 - p.half)).collect();
    let road: Vec<bool> = (0..cols * rows).map(|k| ((k / cols) as f64 * 1.5 + 0.75 - p.half).abs() < p.half - 5.0).collect();
    let mut drives: HashMap<&str, Vec<(usize, Vec<f64>)>> = HashMap::new();
    for i in eyes.near(p.at(p.long / 2.0, 0.0).0, 25.0 + p.long / 2.0) {
        let (s, Some(f)) = (&shots[i], &floors[i]) else { continue };
        // Only photos taken on this street and looking along it: from anywhere else the road lies behind parked cars.
        let (at, side) = p.of(s.at);
        let (d, look) = (p.at(at.clamp(0.0, p.long), 0.0).1, s.turn[2]);
        if side.abs() > p.half - 4.0 || !(-22.0..p.long + 22.0).contains(&at) || (look[0] * d[0] + look[1] * d[1]).abs() < 0.72 { continue }
        let v: Vec<f64> = grid.iter().zip(&road).map(|((q, d), r)| spot(s, f, *q, *d).map_or(0.0, |x| x.0.min(30.0) * if *r { 1.0 } else { 0.5 })).collect();
        if v.iter().sum::<f64>() > 100.0 { drives.entry(&s.seq).or_default().push((i, v)) }
    }
    let mut all: Vec<(f64, Vec<usize>)> = drives.into_values().map(|mut v| {
        v.sort_by_key(|q| shots[q.0].time);
        let mut have = vec![[0.0f64; 3]; grid.len()];
        let mut picked: Vec<usize> = vec![];
        while picked.len() < 12 {
            let gain = |x: &Vec<f64>| x.iter().zip(&have).map(|(x, h)| (x - h[0]).max(0.0) + (x.min(h[0]) - h[1]).max(0.0) * 0.5 + (x.min(h[1]) - h[2]).max(0.0) * 0.3).sum::<f64>();
            let Some((k, g)) = v.iter().enumerate().filter(|(_, q)| !picked.contains(&q.0)).map(|(k, q)| (k, gain(&q.1))).max_by(|a, b| a.1.total_cmp(&b.1).then(b.0.cmp(&a.0))) else { break };
            if g < 60.0 { break }
            for (h, x) in have.iter_mut().zip(&v[k].1) { let mut l = [h[0], h[1], h[2], *x]; l.sort_by(|a, b| b.total_cmp(a)); *h = [l[0], l[1], l[2]] }
            picked.push(v[k].0);
        }
        // How much of the road it shows, sharp and more than once; newer drives show the road as it is now.
        let worth = have.iter().zip(&road).filter(|q| *q.1).map(|(h, _)| h[0] + 0.4 * h[1]).sum::<f64>() / road.iter().filter(|r| **r).count().max(1) as f64;
        let (t, fit) = picked.first().map_or((0, 0.0), |i| (shots[*i].time, moves[*i].fit));
        let driven = picked.iter().filter(|i| p.of(shots[**i].at).1.abs() < p.half - 7.0).count() as f64 / picked.len().max(1) as f64;
        (worth * (0.45 + 0.75 * driven) * if t > 1_672_500_000 { 1.4 } else if t > 1_546_300_800 { 1.2 } else { 1.0 } * (0.5 + fit.min(0.6)), picked)
    }).filter(|q| !q.1.is_empty()).collect();
    all.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
    all
}

fn lay(s: &Shot, f: &Floor, photo: &RgbImage, p: &Piece, fine: f64, (wide, tall): (usize, usize)) -> Layer {
    let mut l = Layer { dots: vec![0.0; wide * tall], colour: vec![[0.0; 3]; wide * tall] };
    let (pw, ph) = (photo.width() as f64, photo.height() as f64);
    for x in 0..wide {
        let (mid, d) = p.at((x as f64 + 0.5) / fine, 0.0);
        for y in 0..tall {
            let o = (y as f64 + 0.5) / fine - p.half;
            let Some((dots, uv)) = spot(s, f, [mid[0] + d[1] * o, mid[1] - d[0] * o], d) else { continue };
            let (px, py) = ((uv[0] * pw - 0.5).clamp(0.0, pw - 1.001), (uv[1] * ph - 0.5).clamp(0.0, ph - 1.001));
            let (i, j, u, v) = (px as u32, py as u32, px.fract() as f32, py.fract() as f32);
            let g = |i, j| photo.get_pixel(i, j).0.map(|c| c as f32);
            let (a, b, c, e) = (g(i, j), g(i + 1, j), g(i, j + 1), g(i + 1, j + 1));
            l.colour[y * wide + x] = [0, 1, 2].map(|k| (a[k] * (1.0 - u) + b[k] * u) * (1.0 - v) + (c[k] * (1.0 - u) + e[k] * u) * v);
            l.dots[y * wide + x] = dots as f32;
        }
    }
    l
}

/// How much of the road looks the same in at least two photos: that part is really road, and not a car or a person in front of it.
fn agreed(layers: &[Layer], (wide, tall): (usize, usize), road: (usize, usize)) -> f64 {
    let (mut same, mut all) = (0, 0);
    for y in road.0..road.1.min(tall) { for x in 0..wide {
        all += 1;
        let v: Vec<&[f32; 3]> = layers.iter().filter(|l| l.dots[y * wide + x] > 0.0).map(|l| &l.colour[y * wide + x]).collect();
        // Cars hood to bumper are often black: too dark says nothing.
        if (0..v.len()).any(|i| (0..i).any(|j| (0..3).all(|c| (v[i][c] - v[j][c]).abs() < 13.0) && v[i].iter().sum::<f32>() > 135.0)) { same += 1 }
    } }
    same as f64 / all.max(1) as f64
}

/// What is drawn on the road, without how light or dark the whole photo is: each spot of 30 cm against its surroundings.
fn detail(l: &Layer, (wide, tall): (usize, usize), rows: (usize, usize)) -> Vec<f32> {
    let grey = |k: usize| l.colour[k][0] * 0.3 + l.colour[k][1] * 0.59 + l.colour[k][2] * 0.11;
    // Sums over rectangles, so the surroundings cost nothing extra.
    let mut sum = vec![(0f64, 0u32); (wide + 1) * (tall + 1)];
    for y in 0..tall { for x in 0..wide {
        let k = y * wide + x;
        let own = if l.dots[k] > 0.0 { (grey(k) as f64, 1) } else { (0.0, 0) };
        let (a, b, c) = (sum[y * (wide + 1) + x], sum[y * (wide + 1) + x + 1], sum[(y + 1) * (wide + 1) + x]);
        sum[(y + 1) * (wide + 1) + x + 1] = (own.0 + b.0 + c.0 - a.0, own.1 + b.1 + c.1 - a.1);
    } }
    let mut out = vec![f32::NAN; wide * tall];
    for y in rows.0..rows.1.min(tall) { for x in 0..wide {
        let k = y * wide + x;
        if l.dots[k] <= 0.0 { continue }
        let mean = |r: usize| {
            let (x0, x1, y0, y1) = (x.saturating_sub(r), (x + r + 1).min(wide), y.saturating_sub(r), (y + r + 1).min(tall));
            let at = |x: usize, y: usize| sum[y * (wide + 1) + x];
            let n = at(x1, y1).1 + at(x0, y0).1 - at(x0, y1).1 - at(x1, y0).1;
            ((at(x1, y1).0 + at(x0, y0).0 - at(x0, y1).0 - at(x1, y0).0) / n.max(1) as f64, n)
        };
        let (own, all) = (mean(1), mean(9));
        if all.1 >= 120 { out[k] = (own.0 - all.0).clamp(-30.0, 30.0) as f32 }
    } }
    out
}

/// The heights that are tried, as a share of what the 3D points say.
const TRIES: usize = 25;
fn share(k: usize) -> f64 { 0.62 * 1.05f64.powi(k as i32) }

/// How well the photos of a drive agree at each height: with the right one two photos put the same arrow, crack or patch on the same spot.
fn agree(shots: &[Shot], floors: &[Option<Floor>], open: &[(usize, RgbImage)], p: &Piece) -> Option<[f64; TRIES]> {
    const FINE: f64 = 9.0;
    let size = ((p.long * FINE) as usize, (p.half * 2.0 * FINE) as usize);
    let rows = ((6.5 * FINE) as usize, ((p.half * 2.0 - 6.5) * FINE) as usize);
    let mut out = [0.0; TRIES];
    for (t, o) in out.iter_mut().enumerate() {
        let f = share(t);
        let seen: Vec<Vec<f32>> = open.iter().map(|(i, ph)| { let o = floors[*i].unwrap(); detail(&lay(&shots[*i], &Floor { down: o.down * f, lean: o.lean }, ph, p, FINE, size), size, rows) }).collect();
        let (mut sum, mut all) = (0.0, 0.0);
        for i in 0..seen.len() { for j in 0..i {
            // From the same spot every height looks right.
            if !(2.0..24.0).contains(&dist(shots[open[i].0].at, shots[open[j].0].at)) { continue }
            let (mut ab, mut aa, mut bb, mut n) = (0f64, 0f64, 0f64, 0);
            for (a, b) in seen[i].iter().zip(&seen[j]) { if !a.is_nan() && !b.is_nan() { ab += (a * b) as f64; aa += (a * a) as f64; bb += (b * b) as f64; n += 1 } }
            if n < 700 { continue }
            let w = (n as f64).sqrt();
            sum += w * ab / (aa * bb).sqrt().max(1.0);
            all += w;
        } }
        if all == 0.0 { return None }
        *o = sum / all;
    }
    Some(out)
}

/// The photo with the sky up.
fn upright(s: &Shot, im: &RgbImage) -> RgbImage {
    let (x, y) = (s.turn[0][2], s.turn[1][2]);
    if y.abs() > x.abs() { if y > 0.0 { imageops::rotate180(im) } else { im.clone() } } else if x > 0.0 { imageops::rotate270(im) } else { imageops::rotate90(im) }
}

const EDGE: u32 = 40;

/// One street piece as a sheet: from above with a ruler, and below it two of the photos. Gives a line for the list of sheets.
fn sheet(city: &City, all: &[Street], shots: &[Shot], floors: &[Option<Floor>], p: &Piece, drives: &[(f64, Vec<usize>)], shares: &[(f64, f64)], photos: &Path, out: &Path) -> Option<String> {
    let r = &all[p.street];
    let fine = (1500.0 / p.long).min(900.0 / p.half / 2.0).min(42.0);
    let size = ((p.long * fine).ceil() as usize, (p.half * 2.0 * fine).ceil() as usize);
    let none = Rgb([255, 0, 255]);
    let mut im = RgbImage::from_pixel(size.0 as u32, size.1 as u32, none);
    let mut raw = vec![];
    // The drive with the clearest road gives the picture, the next one only fills what it does not show.
    let rough = ((p.long * 5.0) as usize, (p.half * 10.0) as usize);
    let mut seen: Vec<(f64, usize, Vec<(usize, RgbImage)>, Vec<Floor>, f64)> = drives.iter().take(TRIED).enumerate().map(|(k, (_, own))| {
        let open: Vec<(usize, RgbImage)> = own.iter().filter_map(|i| Some((*i, open(photos, &shots[*i])?))).collect();
        let (f, sure) = shares[k];
        let low: Vec<Floor> = open.iter().map(|(i, _)| { let o = floors[*i].unwrap(); Floor { down: o.down * f, lean: o.lean } }).collect();
        let layers: Vec<Layer> = open.iter().zip(&low).map(|((i, ph), o)| lay(&shots[*i], o, ph, p, 5.0, rough)).collect();
        (agreed(&layers, rough, (((7.0 - 1.0) * 5.0) as usize, ((p.half * 2.0 - 6.0) * 5.0) as usize)), k, open, low, sure)
    }).collect();
    seen.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
    let clear = seen.first()?.0;
    if clear < 0.3 { return None }
    seen.truncate(2);
    for (_, _, open, low, _) in &seen {
        let mut layers: Vec<Layer> = open.iter().zip(low).map(|((i, ph), o)| lay(&shots[*i], o, ph, p, fine, size)).collect();
        if layers.is_empty() { continue }
        let next = blend(&mut layers, size);
        for (a, b) in im.pixels_mut().zip(next.pixels()) { if *a == none { *a = *b } }
        // One look forward and one back.
        if raw.is_empty() {
            let d = p.at(p.long / 2.0, 0.0).1;
            let way = |i: usize| { let t = shots[i].turn[2]; t[0] * d[0] + t[1] * d[1] };
            for sign in [1.0, -1.0] {
                let start = p.at(if sign > 0.0 { -4.0 } else { p.long + 4.0 }, 0.0).0;
                if let Some((_, ref ph)) = open.iter().filter(|q| way(q.0) * sign > 0.3).min_by(|a, b| dist(shots[a.0].at, start).total_cmp(&dist(shots[b.0].at, start))).map(|q| (q.0, upright(&shots[q.0], &q.1))) { let k = 520.0 / ph.height() as f64; raw.push(imageops::thumbnail(ph, (ph.width() as f64 * k) as u32, 520)) }
            }
            if raw.is_empty() { let q = &open[open.len() / 2]; let ph = &upright(&shots[q.0], &q.1); raw.push(imageops::thumbnail(ph, ph.width() * 520 / ph.height(), 520)) }
        }
    }
    let shown = im.pixels().filter(|q| **q != none).count() as f64 / (size.0 * size.1) as f64;
    if shown < 0.25 { return None }
    let mut big = RgbImage::from_pixel(size.0 as u32 + EDGE, size.1 as u32 + EDGE, Rgb([24, 24, 28]));
    for (x, y, q) in im.enumerate_pixels() { if *q != none { big.put_pixel(x + EDGE, y, *q) } }
    let (x_of, y_of) = (|s: f64| EDGE as i64 + (s * fine) as i64, |o: f64| ((o + p.half) * fine) as i64);
    let (wide, tall) = (size.0 as i64, size.1 as i64);
    for m in 0..=p.long as i64 { for y in 0..tall + 8 { if m % 5 == 0 { line(&mut big, x_of(m as f64), y, 0.16, [255, 255, 0]) } else if y > tall { line(&mut big, x_of(m as f64), y, 0.7, [255, 255, 0]) } } if m % 5 == 0 { write(&mut big, x_of(m as f64) - 4, tall + 14, m) } }
    for m in -(p.half as i64)..=p.half as i64 { for x in EDGE as i64 - 8..EDGE as i64 + wide { if m % 5 == 0 { line(&mut big, x, y_of(m as f64), 0.16, [255, 255, 0]) } else if x < EDGE as i64 { line(&mut big, x, y_of(m as f64), 0.7, [255, 255, 0]) } } if m % 5 == 0 { write(&mut big, 2, y_of(m as f64) - 8, m) } }
    // Where the map has the edges of the road (blue) and the houses (red).
    for x in 0..wide { if x / 9 % 2 == 0 { for o in [-r.width / 2.0, r.width / 2.0] { line(&mut big, EDGE as i64 + x, y_of(o), 0.8, [0, 200, 255]) } } }
    let mid = p.at(p.long / 2.0, 0.0).0;
    let reach = p.long / 2.0 + p.half;
    for e in city.near([mid[0] - reach, mid[1] - reach], [mid[0] + reach, mid[1] + reach]) {
        let e = &city.edges[e as usize];
        let n = (dist(e.a, e.b) * fine).ceil() as usize;
        for k in 0..=n {
            // Only right for streets that hardly bend inside one piece, which is nearly all of them.
            let q = mix(e.a, e.b, k as f64 / n.max(1) as f64);
            let (_, d) = p.at(p.long / 2.0, 0.0);
            let v = [q[0] - mid[0], q[1] - mid[1]];
            let (s, o) = (v[0] * d[0] + v[1] * d[1] + p.long / 2.0, v[0] * d[1] - v[1] * d[0]);
            if s >= 0.0 && s < p.long && o.abs() < p.half { for t in 0..2 { line(&mut big, x_of(s), y_of(o) + t, 0.9, [255, 40, 40]) } }
        }
    }
    let name = format!("{}_{}", r.id, p.nth);
    let parts = [big, row(&raw)];
    let mut full = RgbImage::from_pixel(parts.iter().map(|q| q.width()).max().unwrap(), parts.iter().map(|q| q.height() + 8).sum(), Rgb([0, 0, 0]));
    let mut y = 0;
    for q in &parts { imageops::replace(&mut full, q, 0, y); y += q.height() as i64 + 8 }
    let mut file = std::io::BufWriter::new(std::fs::File::create(out.join(format!("{name}.jpg"))).ok()?);
    image::codecs::jpeg::JpegEncoder::new_with_quality(&mut file, 88).encode_image(&full).ok()?;
    let from: Vec<Value> = seen.iter().flat_map(|d| &d.2).map(|(i, _)| serde_json::json!([shots[*i].id, shots[*i].who])).collect();
    let (a, b) = (p.at(0.0, 0.0).0, p.at(p.long, 0.0).0);
    let r2 = |v: f64| (v * 100.0).round() / 100.0;
    Some(serde_json::json!({"sheet": name, "road": r.id, "name": r.name, "from": r2(p.from), "long": r2(p.long), "map_wide": r2(r.width), "a": a.map(r2), "b": b.map(r2), "seen": r2(shown), "clear": r2(clear), "sure": r2(seen[0].4), "high": r2(seen[0].3[0].down),
        "year": 1970 + shots[seen[0].2[0].0].time / 31_556_952, "photos": from}).to_string())
}

/// `only`: every so-many-th piece, or the names of some, for a trial. `least`: how well the best drive must show the road.
pub fn run(city: &City, folder: &Path, shots: &[Shot], moves: &[Move], floors: &[Option<Floor>], photos: &Path, out: &Path, only: &str, least: f64) -> Res<()> {
    let all = streets(folder)?;
    let mut cut = pieces(&all, 36.0);
    if only.contains('_') { cut.retain(|p| only.split(',').any(|n| n == format!("{}_{}", all[p.street].id, p.nth))) }
    let only: usize = only.parse().unwrap_or(1);
    let eyes = Eyes::new(shots);
    let drives: Vec<Vec<(f64, Vec<usize>)>> = cut.par_iter().map(|p| choose(shots, moves, floors, &eyes, p)).collect();
    let good: Vec<usize> = (0..cut.len()).filter(|k| drives[*k].first().is_some_and(|d| d.0 >= least)).collect();
    let km = |v: &mut dyn Iterator<Item = usize>| v.map(|k| cut[k].long).sum::<f64>() / 1000.0;
    println!("{} pieces of street, {:.1} km; {} pieces, {:.1} km, are shown by photos", cut.len(), km(&mut (0..cut.len())), good.len(), km(&mut good.iter().copied()));
    let good: Vec<usize> = good.into_iter().skip(only / 2).step_by(only).collect();
    std::fs::create_dir_all(out)?;
    let mut need: Vec<usize> = good.iter().flat_map(|k| drives[*k].iter().take(TRIED).flat_map(|d| d.1.clone())).collect();
    need.sort_unstable(); need.dedup();
    let new: Vec<usize> = need.iter().copied().filter(|i| !photos.join(format!("{}.jpg", shots[*i].id)).exists()).collect();
    println!("{} photos, {} of them to fetch", need.len(), new.len());
    get(shots, &need, photos)?;
    // First every drive says how high its camera hung. A single stretch can be wrong about it, a whole drive hardly.
    let jobs: Vec<(usize, usize)> = good.iter().flat_map(|k| (0..drives[*k].len().min(TRIED)).map(move |d| (*k, d))).collect();
    let curves: Vec<Option<[f64; TRIES]>> = jobs.par_iter().map(|(k, d)| {
        let open: Vec<(usize, RgbImage)> = drives[*k][*d].1.iter().filter_map(|i| Some((*i, open(photos, &shots[*i])?))).collect();
        agree(shots, floors, &open, &cut[*k])
    }).collect();
    let mut votes: HashMap<&str, ([f64; TRIES], f64)> = HashMap::new();
    let drive = |(k, d): (usize, usize)| shots[drives[k][d].1[0]].seq.as_str();
    for (j, c) in jobs.iter().zip(&curves) { if let Some(c) = c { let v = votes.entry(drive(*j)).or_insert(([0.0; TRIES], 0.0)); for t in 0..TRIES { v.0[t] += c[t] } v.1 += 1.0 } }
    let mut shares: HashMap<(usize, usize), (f64, f64)> = HashMap::new();
    for (j, c) in jobs.iter().zip(&curves) {
        let Some((v, n)) = votes.get(drive(*j)) else { shares.insert(*j, (1.0, 0.0)); continue };
        // The drive has the most to say, the stretch itself a little, and without a clear answer the 3D points stay right.
        let of = |t: usize| v[t] / n + c.map_or(0.0, |c| c[t]) * if *n < 3.0 { 0.0 } else { 0.35 } - 0.02 * (share(t).ln() / 0.3).powi(2);
        let t = (0..TRIES).max_by(|a, b| of(*a).total_cmp(&of(*b))).unwrap();
        // Between the steps: the top of the curve through three of them.
        let bend = if t > 0 && t + 1 < TRIES { let (a, b, c) = (of(t - 1), of(t), of(t + 1)); ((a - c) / (2.0 * (a - 2.0 * b + c)).min(-1e-9)).clamp(-0.5, 0.5) } else { 0.0 };
        let usual = (0..TRIES).map(|t| v[t] / n).sum::<f64>() / TRIES as f64;
        let sure = v[t] / n - usual;
        shares.insert(*j, if sure > 0.02 { (share(t) * 1.05f64.powf(bend), sure) } else { (1.0, 0.0) });
    }
    let mut all_f: Vec<f64> = shares.values().filter(|s| s.1 > 0.0).map(|s| s.0).collect();
    all_f.sort_by(f64::total_cmp);
    if !all_f.is_empty() { println!("{} of {} views found their height; the 3D points were {:.2} times too low (nine of ten between {:.2} and {:.2})", all_f.len(), jobs.len(), all_f[all_f.len() / 2], all_f[all_f.len() / 20], all_f[all_f.len() * 19 / 20]) }
    let lines: Vec<String> = good.par_iter().filter_map(|k| {
        let own: Vec<(f64, f64)> = (0..drives[*k].len().min(TRIED)).map(|d| shares[&(*k, d)]).collect();
        sheet(city, &all, shots, floors, &cut[*k], &drives[*k], &own, photos, out)
    }).collect();
    println!("{} sheets", lines.len());
    for i in new { let _ = std::fs::remove_file(photos.join(format!("{}.jpg", shots[i].id))); }
    std::fs::write(out.join("sheets.jsonl"), lines.join("\n") + "\n")?;
    Ok(())
}
