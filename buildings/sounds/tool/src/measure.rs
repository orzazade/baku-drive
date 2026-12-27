//! Loudness (ITU-R BS.1770-4), true peak, likeness of two sounds.
use crate::{dsp::{db, run, secs}, io::{Sound, RATE}};
use rustfft::{num_complex::Complex, FftPlanner};
use std::f64::consts::PI;

/// The two filters of BS.1770, worked out for 44.1 kHz from their analogue form.
fn k_weight(x: &[f64]) -> Vec<f64> {
    let mut y = x.to_vec();
    let (f0, g, q) = (1681.974450955533, 3.999843853973347, 0.7071752369554196);
    let k = (PI * f0 / RATE).tan();
    let vh = 10f64.powf(g / 20.0);
    let vb = vh.powf(0.4996667741545416);
    let a0 = 1.0 + k / q + k * k;
    run(&mut y, [(vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]);
    let (f0, q) = (38.13547087602444, 0.5003270373238773);
    let k = (PI * f0 / RATE).tan();
    let a0 = 1.0 + k / q + k * k;
    run(&mut y, [1.0, -2.0, 1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]);
    y
}

/// Integrated loudness in LUFS. A sound shorter than 0.4 s is measured as one block.
pub fn lufs(x: &Sound) -> f64 {
    let y: Vec<Vec<f64>> = x.iter().map(|c| k_weight(c)).collect();
    let n = y[0].len();
    let (b, h) = (secs(0.4).min(n), secs(0.1));
    let mut p: Vec<f64> = vec![];
    let mut i = 0;
    while i + b <= n {
        p.push(y.iter().map(|c| c[i..i + b].iter().map(|s| s * s).sum::<f64>() / b as f64).sum());
        i += h;
    }
    let l = |v: f64| -0.691 + 10.0 * v.max(1e-20).log10();
    let mean = |v: &[f64]| v.iter().sum::<f64>() / v.len().max(1) as f64;
    p.retain(|v| l(*v) > -70.0);
    let gate = l(mean(&p)) - 10.0;
    p.retain(|v| l(*v) > gate);
    l(mean(&p))
}

/// For every sample the highest value on it and on the three places up to the next one.
pub fn peaks4(x: &[f64]) -> Vec<f64> {
    const T: i64 = 16;
    let taps: Vec<Vec<f64>> = (1..4)
        .map(|p| {
            let d = p as f64 / 4.0;
            let mut v: Vec<f64> = (-T + 1..=T).map(|k| { let t = k as f64 - d; (PI * t).sin() / (PI * t) * (0.5 + 0.5 * (PI * t / (T as f64 + 0.5)).cos()) }).collect();
            let s: f64 = v.iter().sum();
            v.iter_mut().for_each(|a| *a /= s);
            v
        })
        .collect();
    let n = x.len() as i64;
    (0..n)
        .map(|i| {
            taps.iter().fold(x[i as usize].abs(), |m, t| {
                let s: f64 = t.iter().enumerate().map(|(j, a)| { let k = i + j as i64 - T + 1; if k >= 0 && k < n { a * x[k as usize] } else { 0.0 } }).sum();
                m.max(s.abs())
            })
        })
        .collect()
}

pub fn true_peak(x: &Sound) -> f64 {
    db(x.iter().map(|c| peaks4(c).into_iter().fold(0.0, f64::max)).fold(0.0, f64::max))
}

pub fn peak(x: &Sound) -> f64 {
    db(x.iter().flatten().fold(0.0, |m, s| m.max(s.abs())))
}

/// Highest likeness of two sounds over every shift: 1 is the same sound, louder or later.
pub fn likeness(a: &[f64], b: &[f64]) -> f64 {
    let n = (a.len() + b.len()).next_power_of_two();
    let mut pl = FftPlanner::new();
    let f = pl.plan_fft_forward(n);
    let go = |x: &[f64]| { let mut v: Vec<Complex<f64>> = x.iter().map(|s| Complex::new(*s, 0.0)).collect(); v.resize(n, Complex::default()); f.process(&mut v); v };
    let (fa, fb) = (go(a), go(b));
    let mut c: Vec<Complex<f64>> = fa.iter().zip(&fb).map(|(x, y)| x * y.conj()).collect();
    pl.plan_fft_inverse(n).process(&mut c);
    let e = |x: &[f64]| x.iter().map(|s| s * s).sum::<f64>().sqrt();
    c.iter().map(|v| v.re.abs()).fold(0.0, f64::max) / n as f64 / (e(a) * e(b)).max(1e-20)
}

/// How badly the first samples follow from the last ones, in a loop. Each sample is foretold from the 32 before it, with
/// weights learnt from the whole sound; returned is the worst miss over the seam against the miss that only one sample
/// in a thousand exceeds inside. A true loop stays near or below 1, a cut shows as 2 to 50.
pub fn seam_miss(x: &[f64]) -> f64 {
    const P: usize = 32;
    let n = x.len();
    let r: Vec<f64> = (0..=P).map(|k| (k..n).map(|i| x[i] * x[i - k]).sum::<f64>()).collect();
    let mut a = vec![0.0; P + 1];
    let mut e = r[0] * (1.0 + 1e-9);
    a[0] = 1.0;
    for i in 1..=P {
        let k = -(0..i).map(|j| a[j] * r[i - j]).sum::<f64>() / e;
        let b = a.clone();
        for j in 1..=i { a[j] = b[j] + k * b[i - j]; }
        e *= 1.0 - k * k;
    }
    let miss = |i: usize| (0..=P).map(|j| a[j] * x[(i + n - j) % n]).sum::<f64>().abs();
    let mut inside: Vec<f64> = (P..n).map(miss).collect();
    let at = inside.len() - inside.len() / 1000;
    let usual = *inside.select_nth_unstable_by(at, f64::total_cmp).1;
    (0..P).map(miss).fold(0.0, f64::max) / usual.max(1e-9)
}

/// Mean power per pitch over the whole sound, and the distance between two pitches in Hz.
pub fn mean_spectrum(x: &[f64]) -> (Vec<f64>, f64) {
    const N: usize = 16384;
    let f = FftPlanner::new().plan_fft_forward(N);
    let mut e = vec![0.0; N / 2];
    let mut p = 0;
    while p + N <= x.len() {
        let mut b: Vec<Complex<f64>> = (0..N).map(|i| Complex::new(x[p + i] * (0.5 - 0.5 * (2.0 * PI * i as f64 / N as f64).cos()), 0.0)).collect();
        f.process(&mut b);
        e.iter_mut().zip(&b).for_each(|(a, v)| *a += v.norm_sqr());
        p += N / 2;
    }
    (e, RATE / N as f64)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn sine(hz: f64, level: f64, ch: usize) -> Sound { vec![(0..secs(5.0)).map(|i| crate::dsp::lin(level) * (2.0 * PI * hz * i as f64 / RATE).sin()).collect(); ch] }

    /// Anchors of EBU Tech 3341: a stereo tone of 1 kHz at -23 dBFS is -23.0 LUFS, one channel alone is 3 dB less.
    #[test]
    fn loudness_of_known_tones() {
        assert!((lufs(&sine(1000.0, -23.0, 2)) + 23.0).abs() < 0.1);
        assert!((lufs(&sine(1000.0, -23.0, 1)) + 26.0).abs() < 0.1);
        // the gate: silence in between does not count
        let mut x = sine(1000.0, -23.0, 2);
        for c in x.iter_mut() { c.extend(vec![0.0; secs(5.0)]); }
        assert!((lufs(&x) + 23.0).abs() < 0.2);
    }

    /// A quarter of the sample rate, sampled beside its tops: the samples say -3 dB, the wave reaches 0.
    #[test]
    fn peak_between_samples() {
        let x: Sound = vec![(0..4000).map(|i| (PI / 2.0 * i as f64 + PI / 4.0).sin() * 0.5).collect()];
        assert!((peak(&x) + 9.03).abs() < 0.05);
        assert!((true_peak(&x) + 6.02).abs() < 0.2);
    }

    /// A tone in noise that fits its loop, and the same with the end cut off.
    #[test]
    fn a_cut_loop_is_seen() {
        let n = 44100;
        let mut r = crate::dsp::Rng::new(2);
        let mut noise: Vec<f64> = (0..n).map(|_| r.white()).collect();
        noise = [noise.clone(), noise].concat();
        run(&mut noise, crate::dsp::biquad(crate::dsp::F::Lp(900.0), RATE));
        let x = noise.split_off(n);
        assert!(seam_miss(&x) < 1.6);
        assert!(seam_miss(&x[..n - 5000]) > 3.0);
    }

    #[test]
    fn the_same_sound_later_is_the_same() {
        let mut r = crate::dsp::Rng::new(1);
        let a: Vec<f64> = (0..9000).map(|_| r.white()).collect();
        let b: Vec<f64> = (0..9000).map(|_| r.white()).collect();
        assert!(likeness(&a, &[vec![0.0; 700], a.iter().map(|s| s * 0.3).collect()].concat()) > 0.99);
        assert!(likeness(&a, &b) < 0.1);
    }
}
