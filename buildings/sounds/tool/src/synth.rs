//! Sounds made by code: lamp hum, a far car going by, telephones in a pocket.
use crate::{dsp::{filter, lin, secs, Rng, F}, io::{Sound, RATE}};
use std::f64::consts::PI;

/// Hum of old tube lamps on 50 Hz mains: 100 Hz and what stands above it, each a little unsteady. Joins itself after `len`.
pub fn lamps(len: f64, seed: u64) -> Sound {
    let n = secs(len);
    let mut r = Rng::new(seed);
    let mut out = vec![vec![0.0; n]; 2];
    for (k, level) in [(1, 0.0), (2, -7.0), (3, -5.0), (4, -13.0), (5, -15.0), (6, -14.0), (8, -22.0), (10, -24.0), (13, -30.0), (17, -33.0), (24, -40.0)] {
        // whole turns in the loop, so that the end meets the beginning
        let hz = (100.0 * k as f64 * len).round() / len;
        for c in out.iter_mut() {
            let (p, sway, q) = (r.range(0.0, 2.0 * PI), r.range(2.0, 7.0).round(), r.range(0.0, 2.0 * PI));
            let g = lin(level + r.range(-2.0, 2.0));
            for (i, s) in c.iter_mut().enumerate() {
                let t = i as f64 / n as f64;
                *s += g * (1.0 + 0.25 * (2.0 * PI * sway * t + q).sin()) * (2.0 * PI * hz * t * len + p).sin();
            }
        }
    }
    out
}

/// One car far away: tyre noise that comes, passes from one side to the other and goes.
pub fn far_car(len: f64, close: f64, seed: u64, from_left: bool) -> Sound {
    let n = secs(len);
    let mut r = Rng::new(seed);
    let mut dull: Sound = vec![(0..n).map(|_| r.white()).collect()];
    let mut near: Sound = vec![(0..n).map(|_| r.white()).collect()];
    filter(&mut dull, &[F::Hp(70.0), F::Lp(260.0), F::Lp(420.0)]);
    filter(&mut near, &[F::Hp(300.0), F::Lp(750.0), F::Lp(1100.0)]);
    let mut out = vec![vec![0.0; n]; 2];
    for i in 0..n {
        let t = i as f64 / n as f64;
        let d = (t - 0.5) * len / close;
        let g = 1.0 / (1.0 + d * d);
        let e = (PI * t).sin().powi(2);
        let v = (dull[0][i] * g * 2.2 + near[0][i] * g * g * 0.8) * e;
        let side = 0.5 + 0.35 * d.atan() / (PI / 2.0) * if from_left { 1.0 } else { -1.0 };
        out[0][i] = v * (1.0 - side).sqrt();
        out[1][i] = v * side.sqrt();
    }
    out
}

/// A telephone heard through cloth. Three plain signals, no melody.
pub fn phone(kind: usize) -> Sound {
    let mut x: Sound = vec![vec![0.0; secs([2.95, 1.75, 2.0][kind])]];
    // start, length, frequency, second frequency for a trill (else the same)
    let tones: Vec<(f64, f64, f64, f64)> = match kind {
        0 => vec![(0.0, 0.42, 988.0, 1245.0), (0.6, 0.42, 988.0, 1245.0), (1.9, 0.42, 988.0, 1245.0), (2.5, 0.42, 988.0, 1245.0)],
        1 => (0..2).flat_map(|k| (0..4).map(move |j| (k as f64 * 1.05 + j as f64 * 0.14, 0.09, 1568.0, 1568.0))).collect(),
        _ => [0.0, 0.3, 1.1, 1.4].iter().map(|t| (*t, 0.5, 740.0, 740.0)).collect(),
    };
    for (at, len, a, b) in tones {
        let (s, n) = (secs(at), secs(len));
        let mut ph = 0.0;
        for i in 0..n {
            let t = i as f64 / RATE;
            let hz = if (t * 24.0) as usize % 2 == 0 { a } else { b };
            ph += 2.0 * PI * hz / RATE;
            let env = (t / 0.004).min(1.0) * ((len - t) / 0.02).clamp(0.0, 1.0) * if kind == 2 { (-t * 5.0).exp() } else { 1.0 };
            let v = ph.sin() + 0.35 * (2.0 * ph).sin() + 0.3 * (3.0 * ph).sin() + if kind == 2 { 0.4 * (4.0 * ph).sin() * (-t * 14.0).exp() } else { 0.0 };
            if s + i < x[0].len() { x[0][s + i] += v * env; }
        }
    }
    if kind == 2 {
        // it shakes too: 165 Hz against keys and cloth
        let mut r = Rng::new(3);
        let n = x[0].len();
        let mut buzz: Sound = vec![(0..n).map(|i| { let t = i as f64 / RATE; let on = if t % 1.1 < 0.65 { 1.0 } else { 0.0 }; let w = (2.0 * PI * 165.0 * t).sin(); on * (w + 0.5 * w.powi(3) + r.white() * 0.5 * w.max(0.0)) }).collect()];
        filter(&mut buzz, &[F::Hp(120.0), F::Lp(1400.0)]);
        for i in 0..n { x[0][i] += 0.5 * buzz[0][i]; }
    }
    filter(&mut x, &[F::Hp(250.0), F::Lp(3200.0), F::High(1500.0, -5.0)]);
    x
}
