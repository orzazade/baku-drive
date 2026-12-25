//! High houses seen from far away, over the roofs of the low ones: which photos show the upper part of which wall, and reading sheets of them.
use crate::{city::{dist, mix, City}, count::{dots_to, Eyes}, fit::{Move, EYE}, flat::{get_as, lay_over, open, Wall}, sheet::{panel, row, EDGE}, shots::Shot, Res};
use image::{imageops, Rgb, RgbImage};
use rayon::prelude::*;
use std::{collections::{HashMap, HashSet}, path::Path};

/// Only houses at least this high, three floors, and photos up to this far.
const HIGH: f64 = 8.5;
const FAR: f64 = 220.0;
/// So many dots a metre of wall needs: a window of 1.4 m is then 14 dots wide.
const DOTS: f64 = 10.0;
/// The map's height of a high house is a guess: so much more is shown above it.
const ABOVE: f64 = 9.0;

/// A wall and the photos that show it, best first: which one, and the part of the wall above the first floors that it shows.
pub struct Side { pub wall: Wall, pub best: Vec<(usize, f64)>, pub worth: f64 }

/// The walls of a house: those at a street with their number, and the long ones behind, numbered from 100 on.
fn walls(city: &City, k: usize) -> Vec<Wall> {
    let h = &city.houses[k];
    let mut all: Vec<Wall> = (0..h.walls.len()).map(|n| Wall::of(city, k, n)).collect();
    let mut nth = 100;
    for r in &h.rings {
        let area: f64 = (0..r.len()).map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); a[0] * b[1] - b[0] * a[1] }).sum();
        for i in 0..r.len() {
            let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
            if area < 0.0 { (a, b) = (b, a) }
            let (mid, long) = (mix(a, b, 0.5), dist(a, b));
            let known = h.walls.iter().any(|(u, v)| { let l = dist(*u, *v).max(0.1); let d = [(v[0] - u[0]) / l, (v[1] - u[1]) / l]; let q = [mid[0] - u[0], mid[1] - u[1]];
                (-0.5..l + 0.5).contains(&(q[0] * d[0] + q[1] * d[1])) && (q[0] * d[1] - q[1] * d[0]).abs() < 0.5 });
            if long < 8.0 || known { continue }
            let low = [0.0, 0.5, 1.0].map(|t| city.at(mix(a, b, t))).into_iter().fold(f64::MAX, f64::min);
            all.push(Wall { house: k, nth, a, b, low, high: h.top + 1.5, from: 0.0 });
            nth += 1;
        }
    }
    all.into_iter().filter(|w| w.long() >= 8.0).flat_map(|w| w.pieces(36.0)).collect()
}

/// For every long wall of every high house: up to three photos from different places that show most of it.
pub fn sides(city: &City, shots: &[Shot], moves: &[Move], skip: &HashSet<i64>) -> Vec<Side> {
    let eyes = Eyes::new(shots);
    (0..city.houses.len()).into_par_iter().filter(|k| { let h = &city.houses[*k]; h.top - h.base >= HIGH && !skip.contains(&h.id) }).flat_map_iter(|k| walls(city, k)).filter_map(|w| {
        let (h, face, mid) = (&city.houses[w.house], w.out(), mix(w.a, w.b, 0.5));
        let (n, low) = ((w.long() / 4.0).ceil().max(2.0) as usize, h.base + 5.0);
        let ups: Vec<f64> = (0..6).map(|j| low + (h.top - 1.0 - low) * j as f64 / 5.0).collect();
        let mut all: Vec<(f64, usize, f64)> = eyes.near(mid, FAR).filter_map(|s| {
            let shot = &shots[s];
            let d = dist(shot.at, mid);
            if d > FAR || ((shot.at[0] - mid[0]) * face[0] + (shot.at[1] - mid[1]) * face[1]) / d < 0.3 { return None }
            let z = city.at(shot.at) + EYE;
            let (mut seen, mut sum) = (0, 0.0);
            for c in 0..n {
                let p = mix(w.a, w.b, (c as f64 + 0.5) / n as f64);
                let own: Vec<(f64, f64)> = ups.iter().filter_map(|u| Some((*u, dots_to(shot, shot.at, z, p, *u, face, (FAR, DOTS))?.0))).collect();
                if own.is_empty() { continue }
                let from = city.lowest(shot.at, z, p, w.house);
                for (u, dots) in own { if u >= from { seen += 1; sum += dots } }
            }
            let part = seen as f64 / (n * ups.len()) as f64;
            // Newer cameras are far better.
            let fresh = if shot.time > 1_546_300_800 { 1.25 } else { 1.0 };
            (seen > 0).then(|| (part * (sum / seen as f64).min(40.0).sqrt() * fresh * (0.5 + moves[s].fit), s, part))
        }).collect();
        all.sort_by(|a, b| b.0.total_cmp(&a.0));
        let mut best: Vec<(usize, f64)> = vec![];
        for (_, s, part) in &all { if best.len() < 3 && best.iter().all(|(o, _)| dist(shots[*o].at, shots[*s].at) > 9.0) { best.push((*s, *part)) } }
        (!best.is_empty()).then(|| Side { wall: w, worth: all[0].0, best })
    }).collect()
}

/// The part of a photo around the wall, as taken, with thin red marks at the wall's four corners.
fn cut(city: &City, s: &Shot, photo: &RgbImage, w: &Wall, tall: u32, most: u32) -> Option<RgbImage> {
    let z = city.at(s.at) + EYE;
    let (pw, ph) = (photo.width() as f64, photo.height() as f64);
    let at = |t: f64, up: f64| s.see(s.at, z, mix(w.a, w.b, t), up).map(|(uv, _)| [uv[0] * pw, uv[1] * ph]);
    let top = w.high - 1.5;
    let corner = [at(0.0, w.low)?, at(1.0, w.low)?, at(0.0, top)?, at(1.0, top)?];
    let (mut lo, mut hi) = ([f64::MAX; 2], [f64::MIN; 2]);
    for c in &corner { for k in 0..2 { lo[k] = lo[k].min(c[k]); hi[k] = hi[k].max(c[k]) } }
    let room = [(hi[0] - lo[0]).max(80.0) * 0.4, (hi[1] - lo[1]).max(80.0) * 0.4];
    let (x0, y0) = ((lo[0] - room[0]).max(0.0) as u32, (lo[1] - room[1]).max(0.0) as u32);
    let (x1, y1) = ((hi[0] + room[0]).min(pw) as u32, (hi[1] + room[1]).min(ph) as u32);
    if x1 < x0 + 40 || y1 < y0 + 40 { return None }
    let part = imageops::crop_imm(photo, x0, y0, x1 - x0, y1 - y0).to_image();
    let (x, y) = (s.turn[0][2], s.turn[1][2]);
    let turns = if y.abs() > x.abs() { if y > 0.0 { 2 } else { 0 } } else if x > 0.0 { 3 } else { 1 };
    let (cw, ch) = (part.width() as f64, part.height() as f64);
    let im = match turns { 2 => imageops::rotate180(&part), 3 => imageops::rotate270(&part), 1 => imageops::rotate90(&part), _ => part };
    let k = (tall as f64 / im.height() as f64).min(most as f64 / im.width() as f64).min(2.5);
    let mut im = imageops::resize(&im, (im.width() as f64 * k) as u32, (im.height() as f64 * k) as u32, imageops::FilterType::CatmullRom);
    for c in &corner {
        let p = [c[0] - x0 as f64, c[1] - y0 as f64];
        let p = match turns { 2 => [cw - p[0], ch - p[1]], 3 => [p[1], cw - p[0]], 1 => [ch - p[1], p[0]], _ => p };
        for i in -14i64..=14 { for (x, y) in [((p[0] * k) as i64 + i, (p[1] * k) as i64), ((p[0] * k) as i64, (p[1] * k) as i64 + i)] {
            if x >= 0 && y >= 0 && x < im.width() as i64 && y < im.height() as i64 { im.put_pixel(x as u32, y as u32, Rgb([255, 0, 0])) }
        } }
    }
    Some(im)
}

/// Writes the sheets, the best two walls of each house. The full photos are big, so they are fetched in portions and thrown away again.
pub fn run(city: &City, shots: &[Shot], moves: &[Move], skip: &HashSet<i64>, photos: &Path, out: &Path, need: f64, every: usize) -> Res<Vec<String>> {
    let mut all: Vec<Side> = sides(city, shots, moves, skip).into_iter().filter(|s| s.best[0].1 >= need).collect();
    all.sort_by(|a, b| b.worth.total_cmp(&a.worth));
    let mut own: HashMap<usize, usize> = HashMap::new();
    all.retain(|s| { let n = own.entry(s.wall.house).or_default(); *n += 1; *n <= 2 });
    println!("{} walls of {} high houses can be read from far", all.len(), own.len());
    let all: Vec<Side> = all.into_iter().step_by(every).collect();
    std::fs::create_dir_all(out)?;
    let mut lines = vec![];
    for part in all.chunks(120) {
        let mut ids: Vec<usize> = part.iter().flat_map(|s| s.best.iter().map(|b| b.0)).collect();
        ids.sort_unstable(); ids.dedup();
        get_as(shots, &ids, photos, "thumb_original_url")?;
        lines.extend(part.par_iter().filter_map(|side| {
            let w = &side.wall;
            let name = format!("{}_{}_{}_f", city.houses[w.house].id, w.nth, w.from.round());
            let big = w.wider(3.0, 3.0, ABOVE);
            let (long, tall) = (big.long(), big.high - big.low);
            let n = side.best.len();
            let fine = ((1850.0 / n as f64 - EDGE as f64 - 8.0) / long).min(700.0 / tall).min(40.0);
            let size = ((long * fine).ceil() as usize, (tall * fine).ceil() as usize);
            let (mut flat, mut raw) = (vec![], vec![]);
            for (i, _) in &side.best {
                let s = &shots[*i];
                let Some(photo) = open(photos, s) else { continue };
                let z = city.at(s.at) + EYE;
                flat.push(panel(&lay_over(city, s, &photo, &big, fine, size, (FAR + 40.0, DOTS * 0.7), |p| city.lowest(s.at, z, p, w.house) - 2.0), &big, fine, size));
                raw.extend(cut(city, s, &photo, w, 800, (1850 / n - 8) as u32));
            }
            if raw.is_empty() { return None }
            let parts = [row(&flat), row(&raw)];
            let mut im = RgbImage::from_pixel(parts.iter().map(|p| p.width()).max()?, parts.iter().map(|p| p.height() + 8).sum(), Rgb([0, 0, 0]));
            let mut y = 0; for p in &parts { imageops::replace(&mut im, p, 0, y); y += p.height() as i64 + 8 }
            let mut file = std::io::BufWriter::new(std::fs::File::create(out.join(format!("{name}.jpg"))).ok()?);
            image::codecs::jpeg::JpegEncoder::new_with_quality(&mut file, 88).encode_image(&im).ok()?;
            Some(serde_json::json!({"sheet": name, "wall": format!("{}_{}", city.houses[w.house].id, w.nth), "from": w.from, "to": w.from + w.long(), "map_high": w.high - 1.5 - w.low, "far": true,
                "house": city.houses[w.house].id, "a": w.a, "b": w.b, "middle": crate::city::to_deg(mix(w.a, w.b, 0.5)), "fit": side.best.iter().map(|b| moves[b.0].fit).fold(0.0, f64::max), "shown": side.best[0].1,
                "photos": side.best.iter().map(|(i, _)| serde_json::json!([shots[*i].id, shots[*i].who, 1970 + shots[*i].time / 31_556_952])).collect::<Vec<_>>()}).to_string())
        }).collect::<Vec<_>>());
        for i in &ids { let _ = std::fs::remove_file(photos.join(format!("{}.jpg", shots[*i].id))); }
        eprintln!("{} of {}", lines.len(), all.len());
    }
    Ok(lines)
}
