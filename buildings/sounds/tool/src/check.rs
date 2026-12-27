//! Fails on what a listener would notice, as far as numbers can tell.
use crate::{dsp::{blocks, db, rms, secs}, io, measure, recipes, sources};
use serde_json::Value;
use std::{collections::BTreeMap, fs, path::Path};

/// name, how many
const WANT: &[(&str, usize)] = &[
    ("step_stone", 8), ("step_grass", 6), ("step_run", 8), ("gull", 5), ("crow", 4), ("dog", 4), ("cat", 3), ("shout", 6), ("phone", 3), ("door_car", 3), ("lock", 2),
];
const LOOPS: &[&str] = &["city_day", "city_night", "sea", "wind_1", "wind_2", "park", "crickets", "crowd", "cafe", "metro", "passage", "fountain", "rain"];

fn folder_mb(p: &Path) -> f64 {
    fs::read_dir(p).map(|d| d.flatten().filter_map(|e| e.metadata().ok()).filter(|m| m.is_file()).map(|m| m.len()).sum::<u64>() as f64 / 1e6).unwrap_or(0.0)
}

fn one(root: &Path, name: &str, looped: bool, said: &Value) -> (Vec<String>, String, Vec<f64>) {
    let mut bad = vec![];
    let raw = io::read_raw(&root.join(format!("{name}.flac")));
    let bytes = fs::read(root.join(format!("{name}.flac"))).unwrap();
    // sample size out of the head of the file
    let bits = (((bytes[20] & 1) << 4) | (bytes[21] >> 4)) + 1;
    if &bytes[..4] != b"fLaC" || raw.rate != 44100 || bits != 16 { bad.push(format!("not 44.1 kHz 16 bit FLAC ({} Hz, {bits} bit)", raw.rate)); }
    let x = raw.ch;
    let n = x[0].len();
    let len = n as f64 / io::RATE;
    let (lufs, peak, tp) = (measure::lufs(&x), measure::peak(&x), measure::true_peak(&x));
    let mut line = format!("{name:14} {len:6.2} s  {} ch  {lufs:6.1} LUFS  peak {peak:5.1}  true {tp:5.1}", x.len());
    for (k, v, tol) in [("seconds", len, 0.002), ("lufs", lufs, 0.11), ("peak_dbfs", peak, 0.11), ("channels", x.len() as f64, 0.0)] {
        if !said[k].as_f64().is_some_and(|s| (s - v).abs() <= tol) { bad.push(format!("sounds.json says {k} {}, the file {v:.2}", said[k])); }
    }
    if said["loop"].as_bool() != Some(looped) { bad.push("wrong loop in sounds.json".into()); }
    if looped {
        if x.len() != 2 { bad.push("not stereo".into()); }
        if !(40.0..=60.0).contains(&len) { bad.push(format!("length {len:.2} s, not 40 to 60")); }
        if (lufs + 23.0).abs() > 0.5 { bad.push(format!("loudness {lufs:.1}, not -23")); }
        if tp > -3.0 { bad.push(format!("true peak {tp:.1}, over -3")); }
        // level: last against first 10 ms, beside all other neighbours
        let e = blocks(&x, 0.01);
        let steps: Vec<f64> = e.windows(2).map(|w| (db(w[1]) - db(w[0])).abs()).collect();
        let w = secs(0.01);
        let end = (x.iter().map(|c| rms(&c[n - w..]).powi(2)).sum::<f64>() / x.len() as f64).sqrt();
        let seam = (db(e[0]) - db(end)).abs();
        let most = steps.iter().copied().fold(0.0, f64::max);
        if seam > most { bad.push(format!("level jumps {seam:.1} dB at the seam, {most:.1} at most inside")); }
        let mut worst_miss = 0.0f64;
        // a click: the step from the last sample to the first
        for c in &x {
            let click = (c[0] - c[n - 1]).abs();
            let most = c.windows(2).map(|w| (w[1] - w[0]).abs()).fold(0.0, f64::max);
            let miss = measure::seam_miss(c);
            worst_miss = worst_miss.max(miss);
            if miss > 1.6 { bad.push(format!("the end does not run on into the beginning: {miss:.1} times the usual miss")); }
            if click > most { bad.push(format!("click at the seam: {click:.4}, {most:.4} at most inside")); }
        }
        // slower: the last and the first two seconds beside every other pair of two seconds
        let s = blocks(&x, 2.0);
        let end2 = (x.iter().map(|c| rms(&c[n - secs(2.0)..]).powi(2)).sum::<f64>() / x.len() as f64).sqrt();
        let slow = (db(s[0]) - db(end2)).abs();
        let most2 = s.windows(2).map(|w| (db(w[1]) - db(w[0])).abs()).fold(0.0, f64::max);
        if slow > most2.max(1.0) { bad.push(format!("loudness differs {slow:.1} dB over the seam, {most2:.1} at most inside")); }
        // silence, also over the seam
        let (mut run, mut worst) = (0, 0);
        for v in e.iter().chain(&e) { if db(*v) < -60.0 { run += 1; worst = worst.max(run) } else { run = 0 } }
        if worst > 20 { bad.push(format!("silence of {:.2} s", worst.min(e.len()) as f64 * 0.01)); }
        // one spot far above the rest is heard again each round
        let q = blocks(&x, 0.05);
        let mut o = q.clone();
        o.sort_by(f64::total_cmp);
        let out = db(o[o.len() - 1]) - db(o[o.len() / 2]);
        if out > 12.0 { bad.push(format!("one spot is {out:.1} dB over the usual level")); }
        line += &format!("  seam {seam:4.1} of {most:4.1} dB, miss {worst_miss:3.1}, 2 s {slow:3.1} of {most2:3.1} dB, loudest spot +{out:4.1}");
    } else {
        if x.len() != 1 { bad.push("not mono".into()); }
        if !(-3.3..=-2.7).contains(&peak) { bad.push(format!("peak {peak:.1}, not -3")); }
        if !(0.1..=5.0).contains(&len) { bad.push(format!("length {len:.2} s")); }
        let a = recipes::onset(&x[0]) as f64 / io::RATE;
        if a > 0.005 { bad.push(format!("begins {:.0} ms late", a * 1000.0)); }
        let end = db(rms(&x[0][n - 220.min(n)..]));
        if end > -50.0 { bad.push(format!("ends at {end:.0} dB, not faded out")); }
        line += &format!("  starts {:3.1} ms  end {end:4.0} dB", a * 1000.0);
    }
    (bad, line, if looped { vec![] } else { x.into_iter().next().unwrap() })
}

pub fn run(root: &Path) -> i32 {
    let mut bad: Vec<String> = vec![];
    let text = |f: &str| fs::read_to_string(root.join(f)).unwrap_or_default();
    let said: Value = serde_json::from_str(&text("sounds.json")).unwrap_or(Value::Null);
    let table = text("SOURCES.md");
    let names: Vec<(String, bool)> = LOOPS.iter().map(|n| (n.to_string(), true)).chain(WANT.iter().flat_map(|(n, k)| (1..=*k).map(move |i| (format!("{n}_{i}"), false)))).collect();
    let res: Vec<_> = std::thread::scope(|s| {
        let t: Vec<_> = names.iter().map(|(n, l)| { let said = &said[n.as_str()]; s.spawn(move || if root.join(format!("{n}.flac")).exists() { one(root, n, *l, said) } else { (vec!["missing".into()], format!("{n:14} missing"), vec![]) }) }).collect();
        t.into_iter().zip(&names).map(|(t, n)| t.join().unwrap_or_else(|_| (vec!["cannot be read".into()], format!("{:14} cannot be read", n.0), vec![]))).collect()
    });
    let mut kinds: BTreeMap<&str, Vec<(&str, &Vec<f64>)>> = BTreeMap::new();
    for ((n, l), (b, line, x)) in names.iter().zip(&res) {
        println!("{line}");
        bad.extend(b.iter().map(|b| format!("{n}: {b}")));
        if !table.lines().any(|r| r.starts_with(&format!("| {n}.flac |")) && r.contains("| ")) { bad.push(format!("{n}: no line in SOURCES.md")); }
        if !l && !x.is_empty() { kinds.entry(n.rsplit_once('_').unwrap().0).or_default().push((n, x)); }
    }
    for (k, v) in &kinds {
        let mut most = (0.0, "", "");
        for i in 0..v.len() { for j in 0..i {
            let c = measure::likeness(v[i].1, v[j].1);
            if c > most.0 { most = (c, v[j].0, v[i].0); }
            if c >= 0.9 { bad.push(format!("{} and {} are the same sound ({c:.2})", v[j].0, v[i].0)); }
        } }
        println!("{k:14} most alike: {} and {}, {:.2}", most.1, most.2, most.0);
    }
    // nothing in the folder that the lists do not know
    for e in fs::read_dir(root).into_iter().flatten().flatten() {
        let f = e.file_name().to_string_lossy().to_string();
        if let Some(n) = f.strip_suffix(".flac") { if !names.iter().any(|(m, _)| m == n) { bad.push(format!("{f}: not in the list")); } }
    }
    for (k, s) in sources(root) {
        let l = s["licence_url"].as_str().unwrap_or("");
        if !(l.contains("publicdomain/zero") || l.contains("publicdomain/mark")) { bad.push(format!("source {k}: licence {l}")); }
        if !root.join(format!("source/{k}.flac")).exists() { bad.push(format!("source {k}: file missing")); }
    }
    let (a, b) = (folder_mb(root), folder_mb(&root.join("source")));
    println!("{} sounds, {a:.1} MB; sources {b:.1} MB", names.len());
    if a >= 40.0 { bad.push(format!("the sounds are {a:.1} MB, limit 40")); }
    if b >= 60.0 { bad.push(format!("the sources are {b:.1} MB, limit 60")); }
    if bad.is_empty() { println!("SOUNDS OK"); return 0; }
    for b in &bad { println!("WRONG {b}"); }
    println!("{} things wrong", bad.len());
    1
}
