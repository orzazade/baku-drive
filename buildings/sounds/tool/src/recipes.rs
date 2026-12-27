//! How every sound is made: which source, which stretch of it, which filters.
use crate::{dsp::*, io::{read, resample, Sound, RATE}, measure, synth};
use std::{f64::consts::PI, path::Path};

/// Steps of a loop: where the two ends lie over each other.
const FADE: f64 = 3.0;
pub const LOOP_LUFS: f64 = -23.0;
pub const LOOP_TOP: f64 = -3.5;
pub const SHORT_TOP: f64 = -3.0;

pub struct Made {
    pub name: String,
    pub looped: bool,
    pub x: Sound,
    /// names of the recordings in source/, empty when made by code alone
    pub from: Vec<&'static str>,
    /// what code added, empty for a pure recording
    pub code: &'static str,
}

pub struct Kit<'a>(pub &'a Path);
impl Kit<'_> {
    fn get(&self, key: &str) -> Sound {
        read(&self.0.join(format!("{key}.flac")))
    }
}

type Recipe = fn(&Kit) -> Vec<Made>;
pub const ALL: &[Recipe] = &[
    city_day, city_night, sea, winds, park, crickets, crowd, cafe, metro, passage, fountain, rain, steps, gulls, crows, dogs, cats, shouts, phones, doors, locks,
];

/// The same level for every layer before they are mixed.
fn even(mut x: Sound) -> Sound {
    let g = 0.1 / rms_all(&x).max(1e-9);
    gain(&mut x, g);
    x
}

/// Two channels out of two loops: one more to the left, one more to the right, `mix` of each on the other side.
fn pair(a: &Sound, b: &Sound, mix: f64) -> Sound {
    let (a, b) = (&a[0], &b[0]);
    vec![a.iter().zip(b).map(|(p, q)| p + mix * q).collect(), a.iter().zip(b).map(|(p, q)| mix * p + q).collect()]
}

/// The same for steady noise of which there is only one stretch: the right side gets it backwards and from another spot.
fn wide(x: &Sound, mix: f64) -> Sound {
    let mut far = turn(x, x[0].len() as f64 / RATE * 0.37);
    reverse(&mut far);
    pair(x, &far, mix)
}

struct Layer<'a> { key: &'a str, fs: &'a [F], over: f64, steady: f64, plain: f64 }

impl Layer<'_> {
    /// One layer of a loop from one stretch, or from pieces one after the other when the recording is shorter than the loop:
    /// filter, take single tones out (`plain`, 0 = leave them), calm, close.
    fn make(&self, k: &Kit, len: f64, pieces: &[(f64, f64)]) -> Sound {
        let mut x = k.get(self.key);
        // the recording was made on a cooler night: warm crickets sing faster and higher (3.8 to 4.3 kHz)
        if self.key == "crickets" { x = x.iter().map(|c| resample(c, 9, 8)).collect(); }
        // mains hum of the old tapes
        filter(&mut x, &[F::Bell(59.5, 6.0, -20.0)]);
        filter(&mut x, self.fs);
        if self.plain > 0.0 { plain(&mut x, self.plain); }
        calm(&mut x, self.over, 4.0, self.steady);
        even(close_loop(&chain(&x, pieces), len, FADE))
    }
}

/// A long stretch from a short recording: pieces (start in the source, length) one after the other, each 2 s over the next.
fn chain(x: &Sound, pieces: &[(f64, f64)]) -> Sound {
    let over = 2.0;
    let total: f64 = pieces.iter().map(|p| p.1 - over).sum::<f64>() + over;
    let mut out = vec![vec![0.0; secs(total)]; x.len()];
    let mut at = 0.0;
    for (i, (s, l)) in pieces.iter().enumerate() {
        let p = cut(x, *s, *l);
        assert!(p[0].len() >= secs(*l) - 2, "piece {s} + {l} s runs over the end of its recording");
        for (o, c) in out.iter_mut().zip(&p) {
            let (n, f, a) = (c.len(), secs(over), secs(at));
            for (j, v) in c.iter().enumerate() {
                let up = if i > 0 && j < f { (j as f64 / f as f64 * PI / 2.0).sin() } else { 1.0 };
                let down = if i + 1 < pieces.len() && n - j <= f { ((n - j) as f64 / f as f64 * PI / 2.0).sin() } else { 1.0 };
                if a + j < o.len() { o[a + j] += v * up * down; }
            }
        }
        at += l - over;
    }
    out
}

fn mix(parts: Vec<(Sound, f64)>) -> Sound {
    let n = parts[0].0[0].len();
    let mut out = vec![vec![0.0; n]; 2];
    for (p, d) in parts {
        assert_eq!(p[0].len(), n, "layers of one loop must be equally long");
        for (c, o) in out.iter_mut().enumerate() {
            let s = &p[c.min(p.len() - 1)];
            for i in 0..n { o[i] += s[i] * lin(d); }
        }
    }
    out
}

/// Slow swells that fit the loop whole: each (turns per loop, depth in dB, phase 0 to 1). The hiss above 900 Hz swells twice as much: a gust is brighter.
fn gusts(x: &mut Sound, waves: &[(f64, f64, f64)]) {
    let n = x[0].len() as f64;
    // the filter runs once round before it counts, so that it knows the end when it begins
    let mut low: Sound = x.iter().map(|c| [c.as_slice(), c.as_slice()].concat()).collect();
    for c in low.iter_mut() { run(c, one_pole(900.0)); *c = c.split_off(n as usize); }
    for (c, s) in x.iter_mut().enumerate() {
        for (i, v) in s.iter_mut().enumerate() {
            let t = i as f64 / n;
            // the right ear hears each gust a moment later
            let d: f64 = waves.iter().map(|(k, d, p)| d * (2.0 * PI * (k * t + p - 0.02 * c as f64)).sin()).sum();
            *v = low[c][i] * lin(d) + (*v - low[c][i]) * lin(2.0 * d);
        }
    }
}

fn done_loop(name: &str, mut x: Sound, from: Vec<&'static str>, code: &'static str) -> Made {
    for _ in 0..4 {
        let g = lin(LOOP_LUFS - measure::lufs(&x));
        gain(&mut x, g);
        limit(&mut x, LOOP_TOP, true);
    }
    Made { name: name.into(), looped: true, x, from, code }
}

fn city_day(k: &Kit) -> Vec<Made> {
    let l = 44.0;
    let near = Layer { key: "city_near", fs: &[F::Hp(45.0), F::Lp(3500.0), F::High(900.0, -3.0)], over: 3.0, steady: 0.6, plain: 5.0 };
    let (a, b) = (near.make(k, l, &[(0.0, 47.1)]), near.make(k, l, &[(50.0, 47.1)]));
    let air = Layer { key: "city_air", fs: &[F::Hp(300.0), F::Lp(7000.0), F::High(1500.0, -6.0)], over: 3.0, steady: 0.7, plain: 6.0 }.make(k, l, &[(0.0, 47.1)]);
    vec![done_loop("city_day", mix(vec![(pair(&a, &turn(&b, 11.0), 0.4), 0.0), (wide(&air, 0.3), -13.0)]), vec!["city_near", "city_air"], "")]
}

fn city_night(k: &Kit) -> Vec<Made> {
    let l = 46.0;
    let far = Layer { key: "city_far", fs: &[F::Hp(40.0), F::Bell(120.0, 1.0, -4.0), F::Lp(1600.0), F::High(500.0, -4.0)], over: 2.5, steady: 0.9, plain: 5.0 }.make(k, l, &[(0.0, 30.0), (13.0, 30.0)]);
    let air = Layer { key: "wind_dull", fs: &[F::Hp(150.0), F::Lp(2500.0)], over: 2.0, steady: 0.9, plain: 6.0 }.make(k, l, &[(0.0, 28.0), (8.0, 30.0)]);
    let mut x = mix(vec![(wide(&far, 0.3), 0.0), (wide(&air, 0.2), -11.0)]);
    let a = even(synth::far_car(17.0, 2.6, 21, true));
    let b = even(synth::far_car(14.0, 3.4, 22, false));
    add(&mut x, &a, 7.0, -1.0);
    add(&mut x, &b, 29.0, -5.0);
    vec![done_loop("city_night", x, vec!["city_far", "wind_dull"], "the two cars far away")]
}

fn sea(k: &Kit) -> Vec<Made> {
    let l = 42.0;
    let wall = Layer { key: "pier", fs: &[F::Hp(90.0), F::High(3000.0, 4.0), F::Lp(8000.0), F::Lp(11000.0)], over: 7.0, steady: 0.5, plain: 0.0 };
    let (a, b) = (wall.make(k, l, &[(0.0, 45.1)]), wall.make(k, l, &[(46.0, 45.1)]));
    let open = Layer { key: "caspian", fs: &[F::Hp(80.0), F::High(5000.0, -5.0), F::Lp(9000.0)], over: 3.0, steady: 0.8, plain: 8.0 }.make(k, l, &[(0.0, 45.1)]);
    // begins between two waves
    vec![done_loop("sea", turn(&mix(vec![(pair(&a, &b, 0.35), 0.0), (wide(&open, 0.3), -9.0)]), 6.0), vec!["pier", "caspian"], "")]
}

fn winds(k: &Kit) -> Vec<Made> {
    let l = 40.0;
    let soft = Layer { key: "wind_steady", fs: &[F::Hp(60.0), F::Bell(240.0, 6.0, -5.0), F::High(2500.0, -5.0), F::Lp(8000.0)], over: 4.0, steady: 0.3, plain: 7.0 }.make(k, l, &[(0.0, 43.1)]);
    let mut soft = wide(&soft, 0.25);
    gusts(&mut soft, &[(3.0, 2.2, 0.1), (5.0, 1.5, 0.55), (8.0, 0.9, 0.8)]);
    let one = done_loop("wind_1", soft, vec!["wind_steady"], "the slow gusts (only louder and softer)");
    let l = 42.0;
    let blow = Layer { key: "wind_blow", fs: &[F::Hp(50.0), F::Low(300.0, 4.0), F::High(3000.0, -4.0), F::Lp(8000.0)], over: 6.0, steady: 0.0, plain: 9.0 }.make(k, l, &[(0.0, 45.1)]);
    let mut blow = wide(&blow, 0.25);
    gusts(&mut blow, &[(4.0, 1.2, 0.3), (7.0, 1.0, 0.0)]);
    let howl = Layer { key: "wind_gusts", fs: &[F::Hp(300.0), F::Lp(5000.0)], over: 8.0, steady: 0.0, plain: 0.0 }.make(k, l, &[(0.0, 45.1)]);
    let two = done_loop("wind_2", mix(vec![(blow, 0.0), (wide(&howl, 0.3), -4.0)]), vec!["wind_blow", "wind_gusts"], "part of the gusts (only louder and softer)");
    vec![one, two]
}

fn park(k: &Kit) -> Vec<Made> {
    let l = 40.0;
    let leaves = Layer { key: "trees", fs: &[F::Hp(250.0), F::High(2500.0, 2.0), F::Lp(8000.0)], over: 4.0, steady: 0.35, plain: 9.0 }.make(k, l, &[(0.0, 43.1)]);
    let birds = Layer { key: "sparrows", fs: &[F::Hp(1900.0), F::Hp(1900.0), F::Hp(1500.0), F::Lp(10000.0), F::Lp(12000.0)], over: 14.0, steady: 0.0, plain: 0.0 };
    // two stretches of the same birds, one more to the left, one more to the right
    let (a, b) = (birds.make(k, l, &[(0.0, 43.1)]), turn(&birds.make(k, l, &[(9.0, 43.1)]), 14.0));
    let mut x = mix(vec![(wide(&leaves, 0.3), 0.0), (pair(&a, &b, 0.35), -2.0)]);
    let mut dove = k.get("pigeon");
    filter(&mut dove, &[F::Hp(200.0), F::Lp(1600.0)]);
    let mut say = |from: f64, len: f64, at: f64, d: f64| {
        let mut c = cut(&dove, from, len);
        ends(&mut c, 0.05, 0.15);
        add(&mut x, &even(c), at, d);
    };
    say(0.05, 2.1, 9.0, -7.0);
    say(2.6, 2.0, 11.6, -7.0);
    say(5.0, 2.0, 28.5, -10.0);
    vec![done_loop("park", x, vec!["trees", "sparrows", "pigeon"], "")]
}

fn crickets(k: &Kit) -> Vec<Made> {
    let l = 40.0;
    let x = Layer { key: "crickets", fs: &[F::Hp(400.0), F::Low(2200.0, -12.0), F::Hp(300.0), F::Bell(2900.0, 2.0, -7.0), F::Lp(9000.0), F::Lp(11000.0)], over: 4.0, steady: 0.6, plain: 0.0 }.make(k, l, &[(0.0, 43.1)]);
    let night = Layer { key: "wind_dull", fs: &[F::Hp(80.0), F::Lp(900.0)], over: 3.0, steady: 0.9, plain: 6.0 }.make(k, l, &[(0.0, 24.0), (10.0, 24.0)]);
    vec![done_loop("crickets", mix(vec![(wide(&x, 0.35), 0.0), (wide(&night, 0.2), -16.0)]), vec!["crickets", "wind_dull"], "crickets 1/8 faster and higher, as on a warm night")]
}

fn crowd(k: &Kit) -> Vec<Made> {
    let l = 42.0;
    let fs = [F::Hp(140.0), F::High(2500.0, 2.0), F::Lp(6500.0)];
    let out = Layer { key: "crowd_out", fs: &fs, over: 3.5, steady: 0.7, plain: 11.0 }.make(k, l, &[(0.0, 45.1)]);
    let pic = Layer { key: "crowd_picnic", fs: &fs, over: 3.0, steady: 0.8, plain: 10.0 }.make(k, l, &[(0.0, 24.0), (16.0, 24.0)]);
    // the same people once more, backwards: covers single words and stays a murmur
    let mut back = turn(&out, 23.0);
    reverse(&mut back);
    let mut back2 = turn(&pic, 11.0);
    reverse(&mut back2);
    let left = mix(vec![(out, 0.0), (back2, -2.0)]);
    let right = mix(vec![(pic, -2.0), (back, 0.0)]);
    vec![done_loop("crowd", pair(&left, &right, 0.45), vec!["crowd_out", "crowd_picnic"], "")]
}

fn cafe(k: &Kit) -> Vec<Made> {
    let l = 42.0;
    let talk = Layer { key: "cafe_walla", fs: &[F::Hp(130.0), F::High(2500.0, -2.0), F::Lp(7000.0)], over: 3.5, steady: 0.7, plain: 11.0 }.make(k, l, &[(0.0, 45.1)]);
    let mut back = turn(&talk, 19.0);
    reverse(&mut back);
    // of this one only the cups and plates: the talk lies lower
    let cups = Layer { key: "cafe_dishes", fs: &[F::Hp(1500.0), F::Hp(1200.0), F::Lp(8500.0), F::Lp(11000.0)], over: 9.0, steady: 0.5, plain: 0.0 };
    let (a, b) = (cups.make(k, l, &[(0.0, 24.0), (20.0, 24.0)]), cups.make(k, l, &[(10.0, 24.0), (0.0, 24.0)]));
    vec![done_loop("cafe", mix(vec![(even(pair(&talk, &back, 0.6)), 0.0), (pair(&a, &turn(&b, 15.0), 0.4), -7.0)]), vec!["cafe_walla", "cafe_dishes"], "")]
}

/// Echo of a long hard hall, as a ring of late copies that get duller. Works round the end of the loop.
fn hall(x: &Sound, seconds: f64, seed: u64) -> Sound {
    let n = x[0].len();
    let mut out = vec![vec![0.0; n]; 2];
    let mut r = Rng::new(seed);
    for (c, o) in out.iter_mut().enumerate() {
        let mut src = x[c.min(x.len() - 1)].clone();
        let mut t = 0.03;
        let mut i = 0;
        while t < seconds {
            let g = lin(-60.0 * t / seconds) * if r.unit() < 0.5 { 1.0 } else { -1.0 };
            let d = secs(t);
            for j in 0..n { o[(j + d) % n] += src[j] * g; }
            t += r.range(0.012, 0.045);
            i += 1;
            // one pole: the first and the last sample stay neighbours, as the filter has forgotten the start long before the end
            if i % 12 == 0 { let z = src[n - 4000..].to_vec(); let mut w = z; w.extend_from_slice(&src); run(&mut w, one_pole(5200.0)); src = w[4000..].to_vec(); }
        }
    }
    out
}

fn metro(k: &Kit) -> Vec<Made> {
    let l = 42.0;
    let real = Layer { key: "escalator_hall", fs: &[F::Hp(45.0), F::Lp(9000.0)], over: 3.0, steady: 0.7, plain: 8.0 }.make(k, l, &[(0.0, 45.1)]);
    let esc = Layer { key: "escalator", fs: &[F::Hp(60.0), F::High(5000.0, -8.0), F::Lp(8000.0)], over: 3.0, steady: 0.8, plain: 9.0 }.make(k, l, &[(0.0, 24.0), (12.0, 24.0)]);
    let people = Layer { key: "station_hall", fs: &[F::Hp(180.0), F::Lp(3500.0)], over: 3.0, steady: 0.7, plain: 9.0 }.make(k, l, &[(0.0, 45.1)]);
    let far = even(hall(&people, 2.6, 5));
    vec![done_loop("metro", mix(vec![(real, 0.0), (wide(&esc, 0.4), -7.0), (far, -7.0)]), vec!["escalator_hall", "escalator", "station_hall"], "more echo on the people")]
}

fn passage(k: &Kit) -> Vec<Made> {
    let l = 42.0;
    let room = Layer { key: "underpass", fs: &[F::Hp(70.0), F::Lp(6000.0)], over: 4.0, steady: 0.8, plain: 7.0 }.make(k, l, &[(0.0, 45.1)]);
    let echo = even(hall(&room, 1.1, 9));
    let lamps = even(synth::lamps(l, 4));
    vec![done_loop("passage", mix(vec![(room, 0.0), (echo, -5.0), (lamps, -7.0)]), vec!["underpass"], "hum of the lamps, more echo")]
}

fn fountain(k: &Kit) -> Vec<Made> {
    let l = 40.0;
    let yard = Layer { key: "fountain_yard", fs: &[F::Hp(120.0), F::Lp(8500.0)], over: 3.0, steady: 0.8, plain: 9.0 };
    let (a, b) = (yard.make(k, l, &[(0.0, 17.0), (6.0, 17.0), (1.5, 17.0)]), yard.make(k, l, &[(4.0, 17.0), (0.5, 17.0), (6.2, 17.0)]));
    vec![done_loop("fountain", pair(&a, &turn(&b, 9.0), 0.35), vec!["fountain_yard"], "")]
}

fn rain(k: &Kit) -> Vec<Made> {
    let l = 40.0;
    let heavy = Layer { key: "rain_heavy", fs: &[F::Hp(150.0), F::Bell(1100.0, 0.8, -4.0), F::High(3000.0, 2.0), F::Lp(8000.0)], over: 2.5, steady: 0.9, plain: 8.0 }.make(k, l, &[(0.0, 43.0)]);
    let drops = |key| Layer { key, fs: &[F::Hp(250.0), F::Lp(8000.0)], over: 6.0, steady: 0.8, plain: 0.0 }.make(k, l, &[(0.0, 22.8), (0.2, 22.3)]);
    let (a, b) = (drops("rain_hard"), drops("rain_hard_2"));
    vec![done_loop("rain", mix(vec![(pair(&a, &b, 0.4), 0.0), (wide(&heavy, 0.3), -4.0)]), vec!["rain_heavy", "rain_hard", "rain_hard_2"], "")]
}

/// Level in blocks of 1 ms.
fn ms(x: &[f64]) -> Vec<f64> {
    x.chunks(44).map(rms).collect()
}

/// Where the sound begins: the first millisecond that reaches a tenth of the loudest one.
pub fn onset(x: &[f64]) -> usize {
    let e = ms(x);
    let top = e.iter().copied().fold(0.0, f64::max);
    e.iter().position(|v| *v >= top * 0.1).unwrap_or(0) * 44
}

/// Recordings with wind, tape or a street behind the call: between and after the calls it goes away.
fn hushed(key: &str) -> bool {
    matches!(key, "crows" | "cats" | "yells" | "drover" | "gasps_1" | "gasps_2" | "gulls")
}

/// One short sound: look for its beginning in [from, from+len], keep 3 ms before it, fade out over `fade`.
fn shot(name: String, src: &Sound, from: f64, len: f64, fade: f64, key: &'static str, code: &'static str) -> Made {
    let w = cut(src, from, len);
    let a = onset(&w[0]);
    let mut x = vec![w[0][a.saturating_sub(132)..].to_vec()];
    if hushed(key) { hush(&mut x, if key == "crows" { 15.0 } else { 24.0 }); }
    ends(&mut x, 0.002, fade);
    let g = lin(SHORT_TOP) / x[0].iter().fold(1e-9, |m: f64, s| m.max(s.abs()));
    gain(&mut x, g);
    Made { name, looped: false, x, from: vec![key], code }
}

fn clean(k: &Kit, key: &str, fs: &[F], floor: (f64, f64), down: f64) -> Sound {
    let mut x = mono(&k.get(key));
    filter(&mut x, fs);
    if down > 0.0 { dehiss(&mut x, floor, down); }
    x
}

/// Beginnings of the loud spots: (time in seconds, level in dB), at least `gap` apart.
pub fn hits(x: &[f64], gap: f64, rise: f64) -> Vec<(f64, f64)> {
    let e = ms(x);
    let g = (gap * 1000.0) as usize;
    let mut v = vec![];
    let mut i = 0;
    while i < e.len() {
        let around = &e[i.saturating_sub(g / 2)..i.max(1)];
        let low = around.iter().copied().fold(f64::MAX, f64::min).max(1e-5);
        let top = e[i..(i + 30).min(e.len())].iter().copied().fold(0.0, f64::max);
        if top > low * lin(rise) && e[i] > top * 0.3 { v.push((i as f64 * 44.0 / RATE, db(top))); i += g; } else { i += 1; }
    }
    v
}

fn steps(k: &Kit) -> Vec<Made> {
    let mut out = vec![];
    let stone = clean(k, "steps_stone", &[F::Hp(90.0), F::High(2500.0, 4.0)], (0.0, 0.42), 24.0);
    for (i, t) in [0.42, 1.98, 2.74, 3.50, 5.12, 6.70, 8.98, 11.23].iter().enumerate() {
        out.push(shot(format!("step_stone_{}", i + 1), &stone, *t, 0.36, 0.22, "steps_stone", ""));
    }
    let grass = clean(k, "steps_ground", &[F::Hp(170.0), F::Hp(170.0), F::High(3500.0, -4.0)], (0.0, 0.0), 0.0);
    for (i, t) in [1.04, 2.05, 3.12, 3.63, 4.72, 5.22].iter().enumerate() {
        out.push(shot(format!("step_grass_{}", i + 1), &grass, *t, 0.40, 0.2, "steps_ground", ""));
    }
    let run = clean(k, "steps_run", &[F::Hp(80.0), F::High(1800.0, 6.0)], (0.0, 0.0), 0.0);
    for (i, t) in [0.55, 1.88, 2.55, 5.15, 8.05, 9.65, 10.60, 11.25].iter().enumerate() {
        out.push(shot(format!("step_run_{}", i + 1), &run, *t, 0.27, 0.14, "steps_run", ""));
    }
    out
}

fn gulls(k: &Kit) -> Vec<Made> {
    let x = clean(k, "gulls", &[F::Hp(650.0), F::Hp(500.0)], (1.05, 0.15), 14.0);
    [(2.05, 0.62), (2.8, 0.66), (3.62, 0.74), (5.42, 0.68), (0.5, 1.12)].iter().enumerate().map(|(i, (t, l))| shot(format!("gull_{}", i + 1), &x, *t, *l, 0.08, "gulls", "")).collect()
}

fn crows(k: &Kit) -> Vec<Made> {
    let x = clean(k, "crows", &[F::Hp(800.0), F::Hp(700.0)], (7.5, 8.0), 22.0);
    [(2.5, 0.45), (4.15, 2.2), (30.6, 0.45), (36.35, 0.5)].iter().enumerate().map(|(i, (t, l))| shot(format!("crow_{}", i + 1), &x, *t, *l, 0.1, "crows", "")).collect()
}

fn dogs(k: &Kit) -> Vec<Made> {
    let mut out = vec![];
    for (i, (key, t, l, floor)) in [("dog_large", 0.35, 0.95, (1.6, 1.4)), ("dog_single", 0.5, 2.2, (0.0, 0.3)), ("dog_medium", 0.0, 1.9, (0.0, 0.0)), ("dog_large", 8.35, 1.3, (6.7, 1.4))].into_iter().enumerate() {
        let x = clean(k, key, &[F::Hp(250.0)], floor, if floor.1 > 0.0 { 20.0 } else { 0.0 });
        let mut x = cut(&x, t, l);
        ends(&mut x, 0.01, 0.1);
        // far away: the high part is gone, houses send it back late and dull
        let mut far = vec![x[0].clone()];
        far[0].extend(vec![0.0; secs(0.7)]);
        filter(&mut x, &[F::Lp(900.0)]);
        for (d, g) in [(0.11, -11.0), (0.19, -13.0), (0.31, -15.0), (0.46, -20.0)] {
            for (j, s) in x[0].iter().enumerate() { let p = j + secs(d); if p < far[0].len() { far[0][p] += s * lin(g); } }
        }
        filter(&mut far, &[F::Lp(1700.0), F::High(900.0, -4.0)]);
        out.push(shot(format!("dog_{}", i + 1), &far, 0.0, 9.0, 0.35, key, "distance: duller, echo from houses"));
    }
    out
}

fn cats(k: &Kit) -> Vec<Made> {
    let x = clean(k, "cats", &[F::Hp(400.0), F::Hp(350.0)], (3.0, 1.0), 22.0);
    [(1.55, 0.75), (8.1, 1.4), (11.2, 0.95)].iter().enumerate().map(|(i, (t, l))| shot(format!("cat_{}", i + 1), &x, *t, *l, 0.1, "cats", "")).collect()
}

fn shouts(k: &Kit) -> Vec<Made> {
    let mut out = vec![];
    // floor: a quiet stretch of the same recording
    for (key, t, l, floor) in [
        ("yells", 1.25, 0.45, (5.5, 1.5)), ("gasps_1", 4.15, 0.5, (5.0, 2.5)), ("yells", 12.45, 0.5, (5.5, 1.5)),
        ("gasps_2", 0.33, 0.5, (1.2, 1.5)), ("drover", 7.82, 0.85, (2.0, 0.5)), ("gasps_2", 14.65, 0.65, (12.0, 1.5)),
    ] {
        let x = clean(k, key, &[F::Hp(130.0), F::Hp(130.0)], floor, 18.0);
        out.push(shot(format!("shout_{}", out.len() + 1), &x, t, l, 0.08, key, ""));
    }
    out
}

fn phones(_: &Kit) -> Vec<Made> {
    (0..3).map(|i| {
        let mut m = shot(format!("phone_{}", i + 1), &synth::phone(i), 0.0, 9.0, 0.1, "", "all of it");
        m.from.clear();
        m
    }).collect()
}

fn doors(k: &Kit) -> Vec<Made> {
    let a = clean(k, "car_door", &[F::Hp(35.0)], (0.0, 0.0), 0.0);
    let b = clean(k, "car_door_2", &[F::Hp(150.0)], (0.0, 0.6), 18.0);
    vec![
        shot("door_car_1".into(), &a, 0.45, 2.6, 0.4, "car_door", ""),
        shot("door_car_2".into(), &a, 7.0, 2.5, 0.4, "car_door", ""),
        shot("door_car_3".into(), &b, 0.6, 1.2, 0.3, "car_door_2", ""),
    ]
}

fn locks(k: &Kit) -> Vec<Made> {
    let x = clean(k, "lock", &[F::Hp(120.0)], (0.0, 0.0), 0.0);
    vec![shot("lock_1".into(), &x, 0.85, 0.95, 0.15, "lock", ""), shot("lock_2".into(), &x, 3.6, 1.0, 0.15, "lock", "")]
}
