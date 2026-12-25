//! Lays photos flat onto a wall, as if one stood right in front of it. Several photos together take away cars, trees and people:
//! those stand at another place in each photo, the wall does not.
use crate::{city::{dist, mix, City, P}, count::{dots, dots_to, Eyes}, fit::{Move, EYE}, shots::Shot, Res};
use image::{Rgb, RgbImage};
use rayon::prelude::*;
use serde_json::Value;
use std::path::{Path, PathBuf};

/// A wall, or a piece of a long one. `from` is where the piece begins on the whole wall, in metres.
#[derive(Clone)]
pub struct Wall { pub house: usize, pub nth: usize, pub a: P, pub b: P, pub low: f64, pub high: f64, pub from: f64 }
impl Wall {
    pub fn of(city: &City, house: usize, nth: usize) -> Wall {
        let h = &city.houses[house];
        let (a, b) = h.walls[nth];
        let low = [0.0, 0.5, 1.0].map(|t| city.at(mix(a, b, t))).into_iter().fold(f64::MAX, f64::min);
        Wall { house, nth, a, b, low, high: h.top + 1.5, from: 0.0 }
    }
    /// Long walls are many houses in a row: each piece gets its own photos.
    pub fn pieces(&self, most: f64) -> Vec<Wall> {
        let (l, n) = (self.long(), (self.long() / most).ceil().max(1.0) as usize);
        (0..n).map(|k| Wall { a: mix(self.a, self.b, k as f64 / n as f64), b: mix(self.a, self.b, (k + 1) as f64 / n as f64), from: l * k as f64 / n as f64, ..self.clone() }).collect()
    }
    /// The same wall with room around it.
    pub fn wider(&self, side: f64, down: f64, up: f64) -> Wall {
        let l = self.long();
        Wall { a: mix(self.a, self.b, -side / l), b: mix(self.a, self.b, 1.0 + side / l), low: self.low - down, high: self.high + up, from: self.from - side, ..self.clone() }
    }
    pub fn long(&self) -> f64 { dist(self.a, self.b) }
    pub fn out(&self) -> P { let l = self.long(); [(self.b[1] - self.a[1]) / l, -(self.b[0] - self.a[0]) / l] }
}

/// The photos that together show a wall best, best first, with the part of the wall (0..1) that is shown by at least one.
pub fn choose(city: &City, shots: &[Shot], moves: &[Move], eyes: &Eyes, w: &Wall, most: usize) -> (Vec<usize>, f64) {
    let (long, out) = (w.long(), w.out());
    let n = (long / 1.5).ceil().max(2.0) as usize;
    let ups: Vec<f64> = (0..5).map(|k| w.low + 0.8 + (w.high - 2.0 - w.low) * k as f64 / 4.0).collect();
    let cols: Vec<P> = (0..n).map(|k| mix(w.a, w.b, (k as f64 + 0.5) / n as f64)).collect();
    let mut seen: Vec<(usize, Vec<f64>)> = eyes.near(mix(w.a, w.b, 0.5), 60.0 + long / 2.0).filter_map(|i| {
        let (s, m) = (&shots[i], &moves[i]);
        let z = city.at(s.at) + EYE;
        // Newer photos and photos that sit well on the map count more.
        let trust = (0.3 + m.fit) * if s.time > 1_672_500_000 { 1.3 } else if s.time > 1_546_300_800 { 1.2 } else { 1.0 };
        let mut v = vec![0.0; n * ups.len()];
        for (k, p) in cols.iter().enumerate() {
            if ups.iter().all(|u| dots(s, s.at, z, *p, *u, out).is_none()) || city.hidden(s.at, *p, 1.0) { continue }
            for (j, u) in ups.iter().enumerate() { if let Some((d, _)) = dots(s, s.at, z, *p, *u, out) { v[k * ups.len() + j] = d.min(70.0) * trust } }
        }
        v.iter().any(|x| *x > 0.0).then_some((i, v))
    }).collect();
    let all = n * ups.len();
    let shown = (0..all).filter(|k| seen.iter().any(|s| s.1[*k] > 0.0)).count() as f64 / all as f64;
    // One after the other, always the photo that adds most: a second and third look at the same spot still help, less each time.
    let mut have: Vec<Vec<f64>> = vec![vec![]; all];
    let gain = |h: &Vec<f64>, x: f64| if x <= 0.0 { 0.0 } else { let best = h.iter().copied().fold(0.0, f64::max); (x - best).max(0.0) + 0.45 * x.min(best) / (1 << h.len().min(12)) as f64 * 2.0 };
    let mut picked = vec![];
    while picked.len() < most {
        let Some((k, v)) = seen.iter().enumerate().map(|(k, s)| (k, (0..all).map(|c| gain(&have[c], s.1[c])).sum::<f64>())).max_by(|a, b| a.1.total_cmp(&b.1)) else { break };
        if v / (all as f64) < 0.8 { break }
        let (i, s) = seen.swap_remove(k);
        for c in 0..all { if s[c] > 0.0 { have[c].push(s[c]) } }
        picked.push(i);
    }
    (picked, shown)
}

/// Fetches the photos that are not here yet.
pub fn get(shots: &[Shot], which: &[usize], folder: &Path) -> Res<()> { get_as(shots, which, folder, "thumb_2048_url") }

/// `size`: which copy, thumb_2048_url or thumb_original_url.
pub fn get_as(shots: &[Shot], which: &[usize], folder: &Path, size: &str) -> Res<()> {
    std::fs::create_dir_all(folder)?;
    let missing: Vec<&str> = which.iter().map(|i| shots[*i].id.as_str()).filter(|id| !folder.join(format!("{id}.jpg")).exists()).collect();
    if missing.is_empty() { return Ok(()) }
    let ask = folder.join("ask");
    std::fs::create_dir_all(&ask)?;
    for part in missing.chunks(800) {
        let files: Vec<PathBuf> = (0..part.len().div_ceil(50)).map(|k| ask.join(format!("{k}.json"))).collect();
        let text: String = part.chunks(50).zip(&files).map(|(c, f)| format!("url = \"https://graph.mapillary.com/images?image_ids={}&fields=id,{size}\"\noutput = \"{}\"\n", c.join(","), f.display())).collect();
        crate::fetch::curl(&format!("header = \"Authorization: OAuth {}\"\n{text}", crate::fetch::token()?))?;
        let mut text = String::new();
        for f in &files {
            let v: Value = serde_json::from_slice(&std::fs::read(f)?)?;
            for i in v["data"].as_array().into_iter().flatten() {
                if let (Some(id), Some(url)) = (i["id"].as_str(), i[size].as_str()) { text += &format!("url = \"{url}\"\noutput = \"{}\"\n", folder.join(format!("{id}.jpg")).display()) }
            }
        }
        crate::fetch::curl(&text)?;
    }
    Ok(())
}

/// Opens a photo the way the camera's chip saw it, which is what `Shot::turn` is about. Mapillary gives small copies already turned with the sky up
/// and without a mark; full ones keep a mark that says how to turn them.
pub fn open(photos: &Path, s: &Shot) -> Option<RgbImage> {
    use image::{metadata::Orientation, ImageDecoder};
    let file = std::io::BufReader::new(std::fs::File::open(photos.join(format!("{}.jpg", s.id))).ok()?);
    let mut d = image::codecs::jpeg::JpegDecoder::new(file).ok()?;
    let marked = d.exif_metadata().ok().flatten().is_some() && d.orientation().ok()? != Orientation::NoTransforms;
    let im = image::DynamicImage::from_decoder(d).ok()?.to_rgb8();
    let (x, y) = (s.turn[0][2], s.turn[1][2]);
    let swapped = (im.width() > im.height()) != (s.size[0] > s.size[1]);
    Some(if marked { im } else if y.abs() > x.abs() && y > 0.0 { image::imageops::rotate180(&im) } else if !swapped { im } else if x > 0.0 { image::imageops::rotate90(&im) } else { image::imageops::rotate270(&im) })
}

/// One photo laid flat on the wall: colour and how many dots a metre really has there (0: not shown).
pub struct Layer { pub dots: Vec<f32>, pub colour: Vec<[f32; 3]> }

pub fn lay(city: &City, s: &Shot, from: P, photo: &RgbImage, w: &Wall, fine: f64, (wide, tall): (usize, usize)) -> Layer {
    lay_over(city, s, photo, w, fine, (wide, tall), (60.0, 22.0), |p| if city.hidden(from, p, 1.0) { f64::MAX } else { f64::MIN })
}

/// The same for any distance. `lowest`: from which height on a column of the wall can be seen.
pub fn lay_over(city: &City, s: &Shot, photo: &RgbImage, w: &Wall, fine: f64, (wide, tall): (usize, usize), limits: (f64, f64), lowest: impl Fn(P) -> f64) -> Layer {
    let (long, out, z) = (w.long(), w.out(), city.at(s.at) + EYE);
    let free: Vec<f64> = (0..wide).map(|x| lowest(mix(w.a, w.b, (x as f64 + 0.5) / fine / long))).collect();
    let mut l = Layer { dots: vec![0.0; wide * tall], colour: vec![[0.0; 3]; wide * tall] };
    let (pw, ph) = (photo.width() as f64, photo.height() as f64);
    for y in 0..tall { for x in (0..wide).filter(|x| free[*x] < f64::MAX) {
        let p = mix(w.a, w.b, (x as f64 + 0.5) / fine / long);
        let up = w.high - (y as f64 + 0.5) / fine;
        if up < free[x] { continue }
        let Some((d, uv)) = dots_to(s, s.at, z, p, up, out, limits) else { continue };
        let (px, py) = ((uv[0] * pw - 0.5).clamp(0.0, pw - 1.001), (uv[1] * ph - 0.5).clamp(0.0, ph - 1.001));
        let (i, j, u, v) = (px as u32, py as u32, px.fract() as f32, py.fract() as f32);
        let g = |i, j| photo.get_pixel(i, j).0.map(|c| c as f32);
        let (a, b, c, e) = (g(i, j), g(i + 1, j), g(i, j + 1), g(i + 1, j + 1));
        l.colour[y * wide + x] = [0, 1, 2].map(|k| (a[k] * (1.0 - u) + b[k] * u) * (1.0 - v) + (c[k] * (1.0 - u) + e[k] * u) * v);
        // Near the edge of a photo it counts less, so the seams are soft.
        let edge = [uv[0], 1.0 - uv[0], uv[1], 1.0 - uv[1]].into_iter().fold(1.0, f64::min);
        l.dots[y * wide + x] = (d * (edge / 0.06).min(1.0)) as f32;
    } }
    l
}

/// Brings all photos to the same brightness and takes the middle colour of the sharpest ones at every spot.
pub fn blend(layers: &mut [Layer], (wide, tall): (usize, usize)) -> RgbImage {
    // Each photo is matched to what is there already, best photo first.
    let mut sum: Vec<([f32; 3], f32)> = vec![([0.0; 3], 0.0); wide * tall];
    for l in layers.iter_mut() {
        let (mut a, mut b, mut n) = ([0f64; 3], [0f64; 3], 0);
        for k in (0..wide * tall).step_by(7) { if l.dots[k] > 0.0 && sum[k].1 > 0.0 { n += 1; for c in 0..3 { a[c] += (sum[k].0[c] / sum[k].1) as f64; b[c] += l.colour[k][c] as f64 } } }
        if n > 200 { let g = [0, 1, 2].map(|c| (a[c] / b[c].max(1.0)).clamp(0.4, 2.5) as f32); for q in &mut l.colour { for c in 0..3 { q[c] *= g[c] } } }
        for k in 0..wide * tall { let d = l.dots[k]; if d > 0.0 { for c in 0..3 { sum[k].0[c] += l.colour[k][c] * d } sum[k].1 += d } }
    }
    let mut im = RgbImage::from_pixel(wide as u32, tall as u32, Rgb([255, 0, 255]));
    for y in 0..tall { for x in 0..wide {
        let k = y * wide + x;
        let mut v: Vec<(f32, [f32; 3], f32)> = layers.iter().filter(|l| l.dots[k] > 0.0).map(|l| { let c = l.colour[k]; (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11, c, l.dots[k] * l.dots[k]) }).collect();
        if v.is_empty() { continue }
        v.sort_by(|a, b| b.2.total_cmp(&a.2));
        v.truncate(5);
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let half = v.iter().map(|q| q.2).sum::<f32>() / 2.0;
        let mut run = 0.0;
        let c = v.iter().find(|q| { run += q.2; run >= half }).unwrap().1;
        im.put_pixel(x as u32, y as u32, Rgb(c.map(|c| c.clamp(0.0, 255.0) as u8)));
    } }
    im
}

pub fn run(city: &City, shots: &[Shot], moves: &[Move], walls: &[Wall], photos: &Path, out: &Path, fine: f64, sheets: bool) -> Res<()> {
    let eyes = Eyes::new(shots);
    let picked: Vec<(Vec<usize>, f64)> = walls.par_iter().map(|w| choose(city, shots, moves, &eyes, w, 9)).collect();
    let mut need: Vec<usize> = picked.iter().flat_map(|p| p.0.clone()).collect();
    need.sort_unstable();
    need.dedup();
    println!("{} walls need {} photos", walls.len(), need.len());
    get(shots, &need, photos)?;
    std::fs::create_dir_all(out)?;
    walls.par_iter().zip(&picked).for_each(|(w, (own, shown))| {
        let size = ((w.long() * fine).ceil() as usize, ((w.high - w.low) * fine).ceil() as usize);
        let mut layers: Vec<Layer> = own.iter().filter_map(|i| Some(lay(city, &shots[*i], shots[*i].at, &open(photos, &shots[*i])?, w, fine, size))).collect();
        let name = format!("{}_{}", city.houses[w.house].id, w.nth);
        if sheets { for (k, l) in layers.iter().enumerate() {
            let im = RgbImage::from_fn(size.0 as u32, size.1 as u32, |x, y| { let k = y as usize * size.0 + x as usize; Rgb(if l.dots[k] > 0.0 { l.colour[k].map(|c| c as u8) } else { [255, 0, 255] }) });
            im.save(out.join(format!("{name}_photo{k}.jpg"))).ok();
        } }
        let im = blend(&mut layers, size);
        im.save(out.join(format!("{name}.jpg"))).ok();
        println!("{name}: {:.0} m wide, {:.0} m high, {:.0}% shown, photos {}", w.long(), w.high - w.low, shown * 100.0, own.iter().map(|i| format!("{}({:.2})", shots[*i].id, moves[*i].fit)).collect::<Vec<_>>().join(" "));
    });
    Ok(())
}

/// The walls that photos show best, for a first look.
pub fn best(city: &City, shots: &[Shot], moves: &[Move], n: usize) -> Vec<Wall> {
    let eyes = Eyes::new(shots);
    let mut all: Vec<(f64, Wall)> = (0..city.houses.len()).into_par_iter().flat_map_iter(|h| (0..city.houses[h].walls.len()).map(move |k| (h, k))).filter_map(|(h, k)| {
        let w = Wall::of(city, h, k);
        if w.long() < 14.0 { return None }
        let (own, shown) = choose(city, shots, moves, &eyes, &w, 6);
        if own.len() < 4 { return None }
        Some((shown * own.iter().map(|i| moves[*i].fit).sum::<f64>() / own.len() as f64, w))
    }).collect();
    all.sort_by(|a, b| b.0.total_cmp(&a.0));
    // Not only the very best: every fifth, to see how it really goes.
    all.into_iter().step_by(5).take(n).map(|x| x.1).collect()
}
