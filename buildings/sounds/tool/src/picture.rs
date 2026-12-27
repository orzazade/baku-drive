//! Spectrograms: time to the right, 0 to 16 kHz upwards (square root, so that low sounds get room), bright is loud.
use crate::io::{Sound, RATE};
use rustfft::{num_complex::Complex, FftPlanner};
use std::{f64::consts::PI, fs, io::BufWriter, path::Path};

pub struct Img { pub w: usize, pub h: usize, pub px: Vec<u8> }
const TOP: f64 = 16000.0;

impl Img {
    pub fn new(w: usize, h: usize) -> Self { Img { w, h, px: vec![0; w * h] } }
    pub fn set(&mut self, x: usize, y: usize, v: u8) { if x < self.w && y < self.h { self.px[y * self.w + x] = v } }
    pub fn paste(&mut self, o: &Img, x: usize, y: usize) { for j in 0..o.h { for i in 0..o.w { self.set(x + i, y + j, o.px[j * o.w + i]) } } }
    pub fn text(&mut self, x: usize, y: usize, s: &str) {
        for (n, c) in s.to_uppercase().chars().enumerate() {
            let g = glyph(c);
            for r in 0..5 { for k in 0..3 { if g[r] >> (2 - k) & 1 == 1 {
                for (a, b) in [(0, 0), (1, 0), (0, 1), (1, 1)] { self.set(x + n * 8 + k * 2 + a, y + r * 2 + b, 255) } } } }
        }
    }
    pub fn save(&self, p: &Path) {
        let mut e = png::Encoder::new(BufWriter::new(fs::File::create(p).unwrap()), self.w as u32, self.h as u32);
        // black, blue, red, yellow, white
        let stops = [[0, 0, 0], [40, 20, 110], [190, 40, 90], [250, 170, 40], [255, 255, 235]];
        let pal: Vec<u8> = (0..256).flat_map(|i| { let t = i as f64 / 64.0; let a = (t as usize).min(3); (0..3).map(move |c| (stops[a][c] as f64 + (stops[a + 1][c] as f64 - stops[a][c] as f64) * (t - a as f64)) as u8) }).collect();
        e.set_color(png::ColorType::Indexed);
        e.set_palette(pal);
        e.set_compression(png::Compression::Best);
        e.write_header().unwrap().write_image_data(&self.px).unwrap();
    }
}

fn glyph(c: char) -> [u8; 5] {
    match c {
        '0' => [7, 5, 5, 5, 7], '1' => [2, 6, 2, 2, 7], '2' => [7, 1, 7, 4, 7], '3' => [7, 1, 7, 1, 7], '4' => [5, 5, 7, 1, 1],
        '5' => [7, 4, 7, 1, 7], '6' => [7, 4, 7, 5, 7], '7' => [7, 1, 1, 2, 2], '8' => [7, 5, 7, 5, 7], '9' => [7, 5, 7, 1, 7],
        'A' => [2, 5, 7, 5, 5], 'B' => [6, 5, 6, 5, 6], 'C' => [3, 4, 4, 4, 3], 'D' => [6, 5, 5, 5, 6], 'E' => [7, 4, 6, 4, 7],
        'F' => [7, 4, 6, 4, 4], 'G' => [3, 4, 5, 5, 3], 'H' => [5, 5, 7, 5, 5], 'I' => [7, 2, 2, 2, 7], 'J' => [1, 1, 1, 5, 2],
        'K' => [5, 5, 6, 5, 5], 'L' => [4, 4, 4, 4, 7], 'M' => [5, 7, 7, 5, 5], 'N' => [6, 5, 5, 5, 5], 'O' => [2, 5, 5, 5, 2],
        'P' => [6, 5, 6, 4, 4], 'Q' => [2, 5, 5, 6, 3], 'R' => [6, 5, 6, 5, 5], 'S' => [3, 4, 2, 1, 6], 'T' => [7, 2, 2, 2, 2],
        'U' => [5, 5, 5, 5, 7], 'V' => [5, 5, 5, 5, 2], 'W' => [5, 5, 7, 7, 5], 'X' => [5, 5, 2, 5, 5], 'Y' => [5, 5, 2, 2, 2],
        'Z' => [7, 1, 2, 4, 7], '.' => [0, 0, 0, 0, 2], '-' => [0, 0, 7, 0, 0], '_' => [0, 0, 0, 0, 7], ':' => [0, 2, 0, 2, 0],
        _ => [0; 5],
    }
}

/// Below the picture a strip with the loudness over time.
pub fn spectrogram(x: &Sound, w: usize, h: usize) -> Img {
    let m = crate::dsp::mono(x).remove(0);
    let strip = h / 5;
    let sh = h - strip;
    let hop = m.len() as f64 / w as f64;
    let n: usize = if m.len() > 400_000 { 4096 } else if m.len() > 60_000 { 1024 } else { 512 };
    let fft = FftPlanner::new().plan_fft_forward(n);
    let win: Vec<f64> = (0..n).map(|i| 0.5 - 0.5 * (2.0 * PI * i as f64 / n as f64).cos()).collect();
    let mut img = Img::new(w, h);
    let mut cols = vec![];
    for i in 0..w {
        let mut e = vec![0.0; n / 2];
        let k = ((hop / n as f64 * 2.0).ceil() as usize).clamp(1, 8);
        for j in 0..k {
            let c = ((i as f64 + (j as f64 + 0.5) / k as f64) * hop) as i64 - n as i64 / 2;
            let mut b: Vec<Complex<f64>> = (0..n).map(|t| { let p = c + t as i64; Complex::new(if p >= 0 && (p as usize) < m.len() { m[p as usize] * win[t] } else { 0.0 }, 0.0) }).collect();
            fft.process(&mut b);
            for q in 0..n / 2 { e[q] += b[q].norm_sqr() / k as f64; }
        }
        cols.push(e);
    }
    let val = |e: f64| 10.0 * (e / (n * n) as f64).max(1e-14).log10();
    let top = cols.iter().flatten().fold(-140.0, |a: f64, e| a.max(val(*e)));
    for (i, e) in cols.iter().enumerate() {
        for y in 0..sh {
            let f = |y: usize| ((1.0 - y as f64 / sh as f64).powi(2) * TOP / RATE * n as f64) as usize;
            let (a, b) = (f(y + 1), f(y).max(f(y + 1) + 1).min(n / 2));
            let v = e[a..b].iter().fold(0.0, |p: f64, q| p.max(*q));
            img.set(i, y, ((val(v) - top + 75.0) / 75.0 * 255.0).clamp(0.0, 255.0) as u8);
        }
        let (a, b) = ((i as f64 * hop) as usize, (((i + 1) as f64 * hop) as usize).min(m.len()));
        let l = crate::dsp::db(crate::dsp::rms(&m[a..b.max(a + 1).min(m.len())]));
        let t = ((l + 70.0) / 70.0 * strip as f64).clamp(0.0, strip as f64 - 2.0) as usize;
        for y in 0..t { img.set(i, h - 1 - y, 150); }
    }
    // small marks at 1, 2, 4, 8 kHz
    for k in [1000.0, 2000.0, 4000.0, 8000.0f64] { let y = ((1.0 - (k / TOP).sqrt()) * sh as f64) as usize; for x in 0..5 { img.set(x, y, 255); } }
    let len = m.len() as f64 / RATE;
    let every = if len > 100.0 { 10.0 } else { 1.0 };
    let mut t = 0.0;
    while t < len { let x = (t / len * w as f64) as usize; for y in 0..5 { img.set(x, sh + y, 255); } t += every; }
    img
}

/// Many pictures with their names on one sheet.
pub fn sheet(items: &[(String, Sound)], cols: usize, w: usize, h: usize, out: &Path) {
    let rows = items.len().div_ceil(cols);
    let mut img = Img::new(cols * (w + 6), rows * (h + 18));
    let parts: Vec<Img> = std::thread::scope(|s| { let t: Vec<_> = items.iter().map(|(_, x)| s.spawn(move || spectrogram(x, w, h))).collect(); t.into_iter().map(|t| t.join().unwrap()).collect() });
    for (i, ((name, _), p)) in items.iter().zip(&parts).enumerate() {
        let (x, y) = (i % cols * (w + 6), i / cols * (h + 18));
        img.text(x + 2, y + 3, &name.chars().take(w / 8).collect::<String>());
        img.paste(p, x, y + 15);
    }
    img.save(out);
}
