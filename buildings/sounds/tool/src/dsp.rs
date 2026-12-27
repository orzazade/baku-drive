//! Filters, seams, levels and random numbers.
use crate::io::{Sound, RATE};
use std::f64::consts::PI;

pub struct Rng(u64);
impl Rng {
    pub fn new(seed: u64) -> Self {
        Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ 0xD1B5_4A32_D192_ED03)
    }
    pub fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    /// 0 up to 1
    pub fn unit(&mut self) -> f64 {
        (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }
    pub fn range(&mut self, a: f64, b: f64) -> f64 {
        a + (b - a) * self.unit()
    }
    pub fn white(&mut self) -> f64 {
        self.unit() * 2.0 - 1.0
    }
}

pub fn db(x: f64) -> f64 {
    20.0 * x.max(1e-12).log10()
}
pub fn lin(d: f64) -> f64 {
    10f64.powf(d / 20.0)
}
pub fn secs(s: f64) -> usize {
    (s * RATE).round() as usize
}

#[derive(Clone, Copy)]
pub enum F {
    /// high pass, 12 dB per octave
    Hp(f64),
    /// low pass, 12 dB per octave
    Lp(f64),
    /// bell: frequency, width q, dB
    Bell(f64, f64, f64),
    /// everything above: frequency, dB
    High(f64, f64),
    /// everything below: frequency, dB
    Low(f64, f64),
}

pub fn biquad(f: F, rate: f64) -> [f64; 5] {
    let (hz, q, g) = match f {
        F::Hp(h) | F::Lp(h) => (h, std::f64::consts::FRAC_1_SQRT_2, 0.0),
        F::Bell(h, q, g) => (h, q, g),
        F::High(h, g) | F::Low(h, g) => (h, std::f64::consts::FRAC_1_SQRT_2, g),
    };
    let w = 2.0 * PI * hz / rate;
    let (s, c) = w.sin_cos();
    let al = s / (2.0 * q);
    let a = 10f64.powf(g / 40.0);
    let r = 2.0 * a.sqrt() * al;
    let (b0, b1, b2, a0, a1, a2) = match f {
        F::Hp(_) => ((1.0 + c) / 2.0, -(1.0 + c), (1.0 + c) / 2.0, 1.0 + al, -2.0 * c, 1.0 - al),
        F::Lp(_) => ((1.0 - c) / 2.0, 1.0 - c, (1.0 - c) / 2.0, 1.0 + al, -2.0 * c, 1.0 - al),
        F::Bell(..) => (1.0 + al * a, -2.0 * c, 1.0 - al * a, 1.0 + al / a, -2.0 * c, 1.0 - al / a),
        F::High(..) => (
            a * ((a + 1.0) + (a - 1.0) * c + r),
            -2.0 * a * ((a - 1.0) + (a + 1.0) * c),
            a * ((a + 1.0) + (a - 1.0) * c - r),
            (a + 1.0) - (a - 1.0) * c + r,
            2.0 * ((a - 1.0) - (a + 1.0) * c),
            (a + 1.0) - (a - 1.0) * c - r,
        ),
        F::Low(..) => (
            a * ((a + 1.0) - (a - 1.0) * c + r),
            2.0 * a * ((a - 1.0) - (a + 1.0) * c),
            a * ((a + 1.0) - (a - 1.0) * c - r),
            (a + 1.0) + (a - 1.0) * c + r,
            -2.0 * ((a - 1.0) + (a + 1.0) * c),
            (a + 1.0) + (a - 1.0) * c - r,
        ),
    };
    [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0]
}

pub fn run(x: &mut [f64], k: [f64; 5]) {
    let (mut z1, mut z2) = (0.0, 0.0);
    for s in x {
        let y = k[0] * *s + z1;
        z1 = k[1] * *s - k[3] * y + z2;
        z2 = k[2] * *s - k[4] * y;
        *s = y;
    }
}

pub fn filter(x: &mut Sound, fs: &[F]) {
    for c in x {
        for f in fs {
            run(c, biquad(*f, RATE));
        }
    }
}

pub fn gain(x: &mut Sound, g: f64) {
    x.iter_mut().flatten().for_each(|s| *s *= g);
}

pub fn rms(x: &[f64]) -> f64 {
    (x.iter().map(|s| s * s).sum::<f64>() / x.len().max(1) as f64).sqrt()
}
pub fn rms_all(x: &Sound) -> f64 {
    (x.iter().map(|c| rms(c).powi(2)).sum::<f64>() / x.len() as f64).sqrt()
}

/// Loudness of all channels together in steps of `step` seconds.
pub fn blocks(x: &Sound, step: f64) -> Vec<f64> {
    let n = secs(step);
    (0..x[0].len() / n).map(|i| (x.iter().map(|c| rms(&c[i * n..(i + 1) * n]).powi(2)).sum::<f64>() / x.len() as f64).sqrt()).collect()
}

fn median(v: &[f64]) -> f64 {
    let mut s = v.to_vec();
    s.sort_by(f64::total_cmp);
    s[s.len() / 2]
}

/// Turn down what sticks out by more than `over` dB from the usual level of the `around` seconds near it,
/// and with `steady` (0 to 1) pull the slow rise and fall towards the middle.
pub fn calm(x: &mut Sound, over: f64, around: f64, steady: f64) {
    let step = 0.02;
    let b: Vec<f64> = blocks(x, step).iter().map(|v| db(*v)).collect();
    let (all, w) = (median(&b), (around / step / 2.0) as usize);
    let mut g: Vec<f64> = (0..b.len())
        .map(|i| {
            let m = median(&b[i.saturating_sub(w)..(i + w).min(b.len())]);
            (m + over - b[i]).min(0.0) + (all - m) * steady
        })
        .collect();
    // hold the lowest gain near each spot, then smooth: the turn down starts before the event
    let h = 4;
    let low: Vec<f64> = (0..g.len()).map(|i| g[i.saturating_sub(h)..(i + h + 1).min(g.len())].iter().copied().fold(f64::MAX, f64::min)).collect();
    for i in 0..g.len() {
        let r = &low[i.saturating_sub(h)..(i + h + 1).min(low.len())];
        g[i] = r.iter().sum::<f64>() / r.len() as f64;
    }
    let n = secs(step) as f64;
    for c in x.iter_mut() {
        for (i, s) in c.iter_mut().enumerate() {
            let p = (i as f64 / n - 0.5).clamp(0.0, (g.len() - 1) as f64);
            let (a, t) = (p as usize, p.fract());
            *s *= lin(g[a] * (1.0 - t) + g[(a + 1).min(g.len() - 1)] * t);
        }
    }
}

/// Put the last `fade` seconds over the first ones: what comes after the end is what stood at the beginning.
pub fn close_loop(x: &Sound, len: f64, fade: f64) -> Sound {
    let (n, f) = (secs(len), secs(fade));
    assert!(x[0].len() >= n + f, "too short for a loop: {} s", x[0].len() as f64 / RATE);
    x.iter()
        .map(|c| {
            (0..n)
                .map(|i| {
                    if i >= f {
                        return c[i];
                    }
                    let t = i as f64 / f as f64 * PI / 2.0;
                    c[i] * t.sin() + c[n + i] * t.cos()
                })
                .collect()
        })
        .collect()
}

/// Turn the wheel: the same loop, starting somewhere else.
pub fn turn(x: &Sound, s: f64) -> Sound {
    x.iter().map(|c| { let mut c = c.clone(); let n = c.len(); c.rotate_left(secs(s) % n); c }).collect()
}

/// Lay `y` over `x` from `at` seconds on, `d` dB; runs round the end, as `x` is a loop. One channel goes to both sides.
pub fn add(x: &mut Sound, y: &Sound, at: f64, d: f64) {
    let (n, a, g) = (x[0].len(), secs(at), lin(d));
    for (k, c) in x.iter_mut().enumerate() {
        for (i, s) in y[k.min(y.len() - 1)].iter().enumerate() {
            c[(a + i) % n] += s * g;
        }
    }
}

/// Soft low pass, 6 dB per octave.
pub fn one_pole(hz: f64) -> [f64; 5] {
    let k = (-2.0 * PI * hz / RATE).exp();
    [1.0 - k, 0.0, 0.0, -k, 0.0]
}

pub fn reverse(x: &mut Sound) {
    x.iter_mut().for_each(|c| c.reverse());
}

pub fn mono(x: &Sound) -> Sound {
    vec![(0..x[0].len()).map(|i| x.iter().map(|c| c[i]).sum::<f64>() / x.len() as f64).collect()]
}

pub fn cut(x: &Sound, from: f64, len: f64) -> Sound {
    x.iter().map(|c| { let a = secs(from).min(c.len()); c[a..(a + secs(len)).min(c.len())].to_vec() }).collect()
}

/// Fade both ends.
pub fn ends(x: &mut Sound, up: f64, down: f64) {
    for c in x {
        let n = c.len();
        let (u, d) = (secs(up).min(n), secs(down).min(n));
        for i in 0..u {
            c[i] *= 0.5 - 0.5 * (PI * i as f64 / u as f64).cos();
        }
        for i in 0..d {
            c[n - 1 - i] *= 0.5 - 0.5 * (PI * i as f64 / d as f64).cos();
        }
    }
}

/// Take steady hiss out: per frequency, everything near the usual noise floor goes down by `down` dB.
/// `floor` is a stretch (start, length in seconds) with nothing but noise.
pub fn dehiss(x: &mut Sound, floor: (f64, f64), down: f64) {
    use rustfft::{num_complex::Complex, FftPlanner};
    const N: usize = 1024;
    const H: usize = N / 4;
    let mut pl = FftPlanner::new();
    let (fw, bw) = (pl.plan_fft_forward(N), pl.plan_fft_inverse(N));
    let win: Vec<f64> = (0..N).map(|i| (0.5 - 0.5 * (2.0 * PI * i as f64 / N as f64).cos()).sqrt()).collect();
    for c in x.iter_mut() {
        let mut pad = vec![0.0; N];
        pad.extend_from_slice(c);
        pad.extend(vec![0.0; 2 * N]);
        let frame = |p: &[f64]| { let mut b: Vec<Complex<f64>> = p.iter().zip(&win).map(|(s, w)| Complex::new(s * w, 0.0)).collect(); fw.process(&mut b); b };
        let (a, l) = (N + secs(floor.0), secs(floor.1).max(N * 2));
        let mut noise = vec![0.0; N];
        let mut cnt = 0.0;
        let mut p = a;
        while p + N < (a + l).min(pad.len()) {
            frame(&pad[p..p + N]).iter().zip(noise.iter_mut()).for_each(|(v, n)| *n += v.norm_sqr());
            cnt += 1.0;
            p += H;
        }
        noise.iter_mut().for_each(|n| *n /= f64::max(cnt, 1.0));
        let mut out = vec![0.0; pad.len()];
        let mut last = vec![1.0; N];
        let low = lin(-down);
        p = 0;
        while p + N < pad.len() {
            let mut b = frame(&pad[p..p + N]);
            let e: Vec<f64> = b.iter().map(|v| v.norm_sqr()).collect();
            for k in 0..N {
                // look at neighbours too, so that single bins do not twinkle
                let s: f64 = (0..5).map(|d| e[(k + N + d - 2) % N]).sum::<f64>() / 5.0;
                let q: f64 = (0..5).map(|d| noise[(k + N + d - 2) % N]).sum::<f64>() / 5.0;
                let g = (1.0 - 2.5 * q / s.max(1e-20)).max(low * low).sqrt();
                let g = g.max(last[k] * 0.6);
                last[k] = g;
                b[k] *= g;
            }
            bw.process(&mut b);
            for i in 0..N {
                out[p + i] += b[i].re * win[i] / N as f64 / 2.0;
            }
            p += H;
        }
        let n = c.len();
        c.copy_from_slice(&out[N..N + n]);
    }
}

/// Keep every peak between samples under `top` (dB). For loops the start knows what the end did.
pub fn limit(x: &mut Sound, top: f64, looped: bool) {
    let n = x[0].len();
    let t = lin(top);
    let up: Vec<Vec<f64>> = x.iter().map(|c| crate::measure::peaks4(c)).collect();
    let need: Vec<f64> = (0..n).map(|i| { let p = up.iter().map(|c| c[i]).fold(0.0, f64::max); if p > t { t / p } else { 1.0 } }).collect();
    if need.iter().all(|g| *g >= 1.0) {
        return;
    }
    let w = secs(0.004);
    let at = |v: &Vec<f64>, i: i64| -> f64 { if looped { v[i.rem_euclid(n as i64) as usize] } else { v[i.clamp(0, n as i64 - 1) as usize] } };
    // lowest gain in the window (monotone queue), then a mean over the same window
    let mut low = vec![1.0; n];
    let mut q: std::collections::VecDeque<(i64, f64)> = Default::default();
    for i in -(w as i64)..(n + w) as i64 {
        let g = at(&need, i);
        while q.back().is_some_and(|b| b.1 >= g) { q.pop_back(); }
        q.push_back((i, g));
        while q.front().is_some_and(|f| f.0 < i - 2 * w as i64) { q.pop_front(); }
        let o = i - w as i64;
        if o >= 0 && (o as usize) < n { low[o as usize] = q.front().unwrap().1; }
    }
    // slow way back up, 80 ms
    let k = (-1.0 / (0.08 * RATE)).exp();
    let mut slow = low.clone();
    let mut g = 1.0f64;
    for pass in 0..2 {
        for i in 0..n {
            g = low[i].min(1.0 - (1.0 - g) * k);
            slow[i] = g;
        }
        if !looped || pass == 1 { break; }
    }
    let mut sum: f64 = (-(w as i64)..=w as i64).map(|i| at(&slow, i)).sum();
    let m = (2 * w + 1) as f64;
    let mut smooth = vec![1.0; n];
    for i in 0..n {
        smooth[i] = sum / m;
        sum += at(&slow, i as i64 + w as i64 + 1) - at(&slow, i as i64 - w as i64);
    }
    for c in x.iter_mut() {
        for i in 0..n { c[i] *= smooth[i]; }
    }
}

/// Single tones, voices, squeaks: whatever stands more than `over` dB above the usual level of its own pitch goes down to that line.
pub fn plain(x: &mut Sound, over: f64) {
    use rustfft::{num_complex::Complex, FftPlanner};
    const N: usize = 2048;
    const H: usize = N / 4;
    let mut pl = FftPlanner::new();
    let (fw, bw) = (pl.plan_fft_forward(N), pl.plan_fft_inverse(N));
    let win: Vec<f64> = (0..N).map(|i| (0.5 - 0.5 * (2.0 * PI * i as f64 / N as f64).cos()).sqrt()).collect();
    for c in x.iter_mut() {
        let mut pad = vec![0.0; N];
        pad.extend_from_slice(c);
        pad.extend(vec![0.0; 2 * N]);
        let mut fr: Vec<Vec<Complex<f64>>> = (0..(pad.len() - N) / H)
            .map(|i| { let mut b: Vec<Complex<f64>> = pad[i * H..i * H + N].iter().zip(&win).map(|(s, w)| Complex::new(s * w, 0.0)).collect(); fw.process(&mut b); b })
            .collect();
        // the usual level per pitch, over the whole stretch
        let usual: Vec<f64> = (0..=N / 2).map(|k| median(&fr.iter().map(|b| b[k].norm()).collect::<Vec<_>>())).collect();
        let g: Vec<Vec<f64>> = fr.iter().map(|b| (0..=N / 2).map(|k| (usual[k] * lin(over) / b[k].norm().max(1e-12)).min(1.0)).collect()).collect();
        for i in 0..fr.len() {
            for k in 0..=N / 2 {
                // a little softer in time, so that nothing chirps
                let v = (g[i.saturating_sub(1)][k] + g[i][k] * 2.0 + g[(i + 1).min(g.len() - 1)][k]) / 4.0;
                let v = v.min(g[i][k] * 1.5).min(1.0);
                fr[i][k] *= v;
                if k > 0 && k < N / 2 { fr[i][N - k] *= v; }
            }
        }
        let mut out = vec![0.0; pad.len()];
        for (i, b) in fr.iter_mut().enumerate() {
            bw.process(b);
            for j in 0..N { out[i * H + j] += b[j].re * win[j] / N as f64 / 2.0; }
        }
        let n = c.len();
        c.copy_from_slice(&out[N..N + n]);
    }
}

/// What lies more than `under` dB below the loudest spot goes down twice as fast: silence between two calls.
pub fn hush(x: &mut Sound, under: f64) {
    for c in x.iter_mut() {
        let n = secs(0.012);
        let e: Vec<f64> = c.chunks(n).map(rms).collect();
        let top = db(e.iter().copied().fold(0.0, f64::max));
        let g: Vec<f64> = (0..e.len()).map(|i| { let v = db(e[i.saturating_sub(1)..(i + 2).min(e.len())].iter().copied().fold(0.0, f64::max)); ((v - top + under) * 1.5).clamp(-60.0, 0.0) }).collect();
        for (i, s) in c.iter_mut().enumerate() {
            let p = (i as f64 / n as f64 - 0.5).clamp(0.0, (g.len() - 1) as f64);
            let (a, t) = (p as usize, p.fract());
            *s *= lin(g[a] * (1.0 - t) + g[(a + 1).min(g.len() - 1)] * t);
        }
    }
}
