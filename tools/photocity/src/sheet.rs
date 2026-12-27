//! Reading sheets: one picture per wall with a ruler in metres, so a reader can write down where every window, door and sign is.
use crate::{city::{mix, City}, count::Eyes, fit::{front, Bit, Move, EYE}, flat::{choose, get, lay, open, Layer, Wall}, shots::Shot, Res};
use image::{imageops, Rgb, RgbImage};
use rayon::prelude::*;
use std::path::Path;

/// Small digits, 3 wide and 5 high, one number per row of dots.
const DIGITS: [[u8; 5]; 11] = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 7, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 1, 1], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7], [0, 0, 7, 0, 0]];
pub fn write(im: &mut RgbImage, x: i64, y: i64, n: i64) {
    for (k, c) in n.to_string().chars().enumerate() {
        let d = DIGITS[c.to_digit(10).unwrap_or(10) as usize];
        for (j, row) in d.iter().enumerate() { for i in 0..3 { if row >> (2 - i) & 1 == 1 { for u in 0..3 { for v in 0..3 {
            let (px, py) = (x + (k as i64 * 4 + i) * 3 + u, y + j as i64 * 3 + v);
            if px >= 0 && py >= 0 && px < im.width() as i64 && py < im.height() as i64 { im.put_pixel(px as u32, py as u32, Rgb([255, 255, 0])) }
        } } } } }
    }
}

/// Tints one dot.
pub fn line(im: &mut RgbImage, x: i64, y: i64, a: f64, c: [u8; 3]) {
    if x >= 0 && y >= 0 && x < im.width() as i64 && y < im.height() as i64 { let p = im.get_pixel_mut(x as u32, y as u32); for k in 0..3 { p.0[k] = (p.0[k] as f64 * (1.0 - a) + c[k] as f64 * a) as u8 } }
}

/// Pictures side by side.
pub fn row(v: &[RgbImage]) -> RgbImage {
    let mut im = RgbImage::from_pixel(v.iter().map(|p| p.width() + 8).sum(), v.iter().map(|p| p.height()).max().unwrap_or(1), Rgb([0, 0, 0]));
    let mut x = 0;
    for p in v { imageops::replace(&mut im, p, x, 0); x += p.width() as i64 + 8 }
    im
}

/// Pictures in rows of `n`.
pub fn stack(v: &[RgbImage], n: usize) -> RgbImage {
    let rows: Vec<RgbImage> = v.chunks(n).map(row).collect();
    let mut im = RgbImage::from_pixel(rows.iter().map(|p| p.width()).max().unwrap_or(1), rows.iter().map(|p| p.height() + 8).sum(), Rgb([0, 0, 0]));
    let mut y = 0;
    for p in &rows { imageops::replace(&mut im, p, 0, y); y += p.height() as i64 + 8 }
    im
}

pub const EDGE: u32 = 34;
/// How much is shown below the foot of the wall, above its top and beside it. The map's ground and heights are guesses.
const BELOW: f64 = 3.0;
const ABOVE: f64 = 5.0;
const SIDE: f64 = 2.5;

/// How sharp a flat photo is: how strongly neighbouring dots differ, on the part of the wall that it shows. And how much of the wall that is.
fn sharp(l: &Layer, wide: usize) -> (f64, f64) {
    let grey = |k: usize| (l.colour[k][0] + l.colour[k][1] + l.colour[k][2]) as f64 / 3.0;
    let (mut sum, mut light, mut n) = (0.0, 0.0, 0);
    for k in 0..l.dots.len().saturating_sub(wide + 1) { if l.dots[k] > 0.0 && l.dots[k + 1] > 0.0 && l.dots[k + wide] > 0.0 { let g = grey(k); sum += (g - grey(k + 1)).abs() + (g - grey(k + wide)).abs(); light += g; n += 1 } }
    if n < 200 { return (0.0, 0.0) }
    // White sky in the lens or a dark tunnel: nothing to read.
    let light = light / n as f64;
    (sum / n as f64 / (light + 20.0) * if (35.0..225.0).contains(&light) { 1.0 } else { 0.3 }, n as f64 / l.dots.len() as f64)
}

/// One flat photo with its ruler: metres from the left end of the whole wall below it, metres above the foot of the wall beside it.
pub fn panel(l: &Layer, w: &Wall, fine: f64, (wide, tall): (usize, usize)) -> RgbImage {
    let mut im = RgbImage::from_pixel(wide as u32 + EDGE, tall as u32 + EDGE, Rgb([24, 24, 28]));
    for y in 0..tall { for x in 0..wide { let k = y * wide + x; if l.dots[k] > 0.0 { im.put_pixel(x as u32 + EDGE, y as u32, Rgb(l.colour[k].map(|c| c.clamp(0.0, 255.0) as u8))) } } }
    let mut line = |x: i64, y: i64, a: f64| if x >= 0 && y >= 0 && x < im.width() as i64 && y < im.height() as i64 { let p = im.get_pixel_mut(x as u32, y as u32); for c in 0..3 { p.0[c] = (p.0[c] as f64 * (1.0 - a) + [255.0, 255.0, 0.0][c] * a) as u8 } };
    let (x_of, y_of) = (|m: i64| EDGE as i64 + ((m as f64 - w.from) * fine) as i64, |m: i64| ((w.high - w.low - (m as f64 + BELOW)) * fine) as i64);
    let ms = |from: f64, long: f64| from.ceil() as i64..=(from + long).floor() as i64;
    for m in ms(w.from, w.long()) { for y in 0..tall as i64 + 7 { if m % 5 == 0 { line(x_of(m), y, 0.22) } else if y > tall as i64 { line(x_of(m), y, 0.6) } } }
    for m in ms(-BELOW, w.high - w.low) { for x in EDGE as i64 - 7..EDGE as i64 + wide as i64 { if m % 5 == 0 { line(x, y_of(m), if m == 0 { 0.4 } else { 0.22 }) } else if x < EDGE as i64 { line(x, y_of(m), 0.6) } } }
    for m in ms(w.from, w.long()).filter(|m| m % 5 == 0) { write(&mut im, x_of(m) - 4, tall as i64 + 10, m) }
    for m in ms(-BELOW, w.high - w.low).filter(|m| m % 5 == 0) { write(&mut im, 2, y_of(m) - 8, m) }
    im
}

/// The photo as it is, with the wall drawn on it in red.
pub fn whole(city: &City, s: &Shot, photo: &RgbImage, w: &Wall, tall: u32) -> RgbImage {
    let mut im = photo.clone();
    let (z, thick) = (city.at(s.at) + EYE, (photo.width() / 500).max(2) as i64);
    let mut edge = |from: (f64, f64), to: (f64, f64)| for k in 0..=800 {
        let t = k as f64 / 800.0;
        let p = mix(w.a, w.b, from.0 + (to.0 - from.0) * t);
        let Some((uv, _)) = s.see(s.at, z, p, from.1 + (to.1 - from.1) * t) else { continue };
        let (x, y) = ((uv[0] * photo.width() as f64) as i64, (uv[1] * photo.height() as f64) as i64);
        for i in -thick..=thick { for j in -thick..=thick { if x + i >= 0 && y + j >= 0 && x + i < photo.width() as i64 && y + j < photo.height() as i64 { im.put_pixel((x + i) as u32, (y + j) as u32, Rgb([255, 0, 0])) } } }
    };
    let top = w.high - 1.5;
    edge((0.0, w.low), (1.0, w.low));
    edge((0.0, top), (1.0, top));
    edge((0.0, w.low), (0.0, top));
    edge((1.0, w.low), (1.0, top));
    // Many phones were fixed upside down or on their side: turn the photo so that the sky is up.
    let (x, y) = (s.turn[0][2], s.turn[1][2]);
    let im = if y.abs() > x.abs() { if y > 0.0 { imageops::rotate180(&im) } else { im } } else if x > 0.0 { imageops::rotate270(&im) } else { imageops::rotate90(&im) };
    let wide = im.width() * tall / im.height();
    imageops::resize(&im, wide, tall, imageops::FilterType::Triangle)
}

pub struct Sheet { pub text: String }

/// Writes a sheet for every wall that has photos. `most` flat photos each.
pub fn run(city: &City, shots: &[Shot], moves: &[Move], bits: &[Vec<Bit>], walls: &[Wall], photos: &Path, out: &Path, most: usize) -> Res<Vec<Sheet>> {
    let eyes = Eyes::new(shots);
    let mut groups: Vec<Vec<usize>> = vec![vec![]; bits.len()];
    for (i, s) in shots.iter().enumerate() { groups[s.group].push(i) }
    let picked: Vec<Vec<usize>> = walls.par_iter().map(|w| choose(city, shots, moves, &eyes, w, most * 2 + 1).0).collect();
    let mut need: Vec<usize> = picked.iter().flatten().copied().collect();
    need.sort_unstable();
    need.dedup();
    get(shots, &need, photos)?;
    std::fs::create_dir_all(out)?;
    let done: Vec<Option<Sheet>> = walls.par_iter().zip(&picked).map(|(w, own)| {
        let name = name(city, w);
        let big = w.wider(SIDE, BELOW, ABOVE);
        let (long, tall) = (big.long(), big.high - big.low);
        // Each photo steps back or forward until the wall in it stands where the map has it.
        let step: Vec<Shot> = own.iter().map(|i| {
            let mut s = shots[*i].clone();
            let o = front(shots, &groups[s.group], moves, &bits[s.group], (w.a, w.b));
            let out = w.out();
            s.at = [s.at[0] - out[0] * o, s.at[1] - out[1] * o];
            s
        }).collect();
        let shown: Vec<RgbImage> = step.iter().map(|s| open(photos, s).unwrap_or_default()).collect();
        // Of all the photos the few best stay: sharp, big, not too dark. A rough look is enough to tell.
        let rough = 24.0;
        let small = ((w.long() * rough).ceil() as usize, ((w.high - w.low) * rough).ceil() as usize);
        let seen: Vec<(Vec<bool>, f64)> = step.iter().zip(&shown).enumerate().map(|(k, (s, p))| {
            if p.width() < 10 { return (vec![], 0.0) }
            let l = lay(city, s, shots[own[k]].at, p, w, rough, small);
            let (edge, _) = sharp(&l, small.0);
            let fresh = if s.time > 1_672_500_000 { 1.15 } else if s.time > 1_546_300_800 { 1.15 } else { 1.0 };
            (l.dots.iter().map(|d| *d > 0.0).collect(), edge * fresh * (0.4 + moves[own[k]].fit))
        }).collect();
        let mut have = vec![0u8; small.0 * small.1];
        let mut best: Vec<usize> = vec![];
        while best.len() < most {
            let worth = |k: usize| seen[k].0.iter().zip(&have).map(|(s, h)| if *s { [1.0, 0.35, 0.15, 0.1][*h as usize % 4] } else { 0.0 }).sum::<f64>() * seen[k].1;
            let Some(k) = (0..seen.len()).filter(|k| !best.contains(k)).max_by(|a, b| worth(*a).total_cmp(&worth(*b))) else { break };
            if worth(k) <= 0.0 { break }
            for (h, s) in have.iter_mut().zip(&seen[k].0) { if *s { *h = (*h + 1).min(3) } }
            best.push(k);
        }
        if best.is_empty() { return None }
        // The rows and columns that give the biggest pictures.
        let n = best.len();
        let (cols, fine) = (1..=n).map(|c| (c, ((1850.0 / c as f64 - EDGE as f64 - 8.0) / long).min((1250.0 / n.div_ceil(c) as f64 - EDGE as f64 - 8.0) / tall).min(60.0))).max_by(|a, b| a.1.total_cmp(&b.1)).unwrap();
        let size = ((long * fine).ceil() as usize, (tall * fine).ceil() as usize);
        let mut parts: Vec<RgbImage> = best.iter().map(|k| panel(&lay(city, &step[*k], shots[own[*k]].at, &shown[*k], &big, fine, size), &big, fine, size)).collect();
        let raw: Vec<RgbImage> = best.iter().take(3).map(|k| whole(city, &step[*k], &shown[*k], w, 440)).collect();
        parts = parts.chunks(cols).map(&row).collect();
        parts.push(row(&raw));
        let mut im = RgbImage::from_pixel(parts.iter().map(|p| p.width()).max().unwrap(), parts.iter().map(|p| p.height() + 8).sum(), Rgb([0, 0, 0]));
        let mut y = 0; for p in &parts { imageops::replace(&mut im, p, 0, y); y += p.height() as i64 + 8 }
        let mut file = std::io::BufWriter::new(std::fs::File::create(out.join(format!("{name}.jpg"))).ok()?);
        image::codecs::jpeg::JpegEncoder::new_with_quality(&mut file, 88).encode_image(&im).ok()?;
        let text = serde_json::json!({"sheet": name, "wall": format!("{}_{}", city.houses[w.house].id, w.nth), "from": w.from, "to": w.from + w.long(), "map_high": w.high - 1.5 - w.low,
            "house": city.houses[w.house].id, "a": w.a, "b": w.b, "middle": crate::city::to_deg(mix(w.a, w.b, 0.5)), "fit": best.iter().map(|k| moves[own[*k]].fit).fold(0.0, f64::max),
            "photos": best.iter().map(|k| serde_json::json!([step[*k].id, step[*k].who, 1970 + step[*k].time / 31_556_952])).collect::<Vec<_>>()}).to_string();
        Some(Sheet { text })
    }).collect();
    Ok(done.into_iter().flatten().collect())
}

/// What a sheet is called: house, wall, where the piece begins.
pub fn name(city: &City, w: &Wall) -> String { format!("{}_{}_{}", city.houses[w.house].id, w.nth, w.from.round()) }

/// Every street wall that is long enough to matter and shown well enough to read, best first.
pub fn walls(city: &City, shots: &[Shot], moves: &[Move]) -> Vec<(Wall, f64)> {
    let eyes = Eyes::new(shots);
    let mut all: Vec<(Wall, f64)> = (0..city.houses.len()).into_par_iter().flat_map_iter(|h| (0..city.houses[h].walls.len()).flat_map(move |k| Wall::of(city, h, k).pieces(24.0))).filter_map(|w| {
        if w.long() < 3.0 { return None }
        let (own, shown) = choose(city, shots, moves, &eyes, &w, 4);
        let fit = own.iter().map(|i| moves[*i].fit).fold(0.0, f64::max);
        (shown >= 0.4).then_some((w, shown * (0.2 + fit)))
    }).collect();
    all.sort_by(|a, b| b.1.total_cmp(&a.1));
    all
}
