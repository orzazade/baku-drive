//! sound-tool: makes the sounds of the city from the recordings in source/, measures them and draws them.
mod dsp; mod io; mod measure; mod picture; mod recipes; mod synth; mod check;
use serde_json::{json, Value};
use std::{fs, path::{Path, PathBuf}};

pub fn sources(root: &Path) -> serde_json::Map<String, Value> {
    let p = root.join("source/sources.json");
    serde_json::from_str::<Value>(&fs::read_to_string(&p).unwrap_or_else(|e| panic!("{}: {e}", p.display()))).expect("sources.json").as_object().unwrap().clone()
}

fn round(v: f64, n: i32) -> f64 { let k = 10f64.powi(n); (v * k).round() / k }

/// cut RAW_DIR: takes the stretches named in sources.json out of the downloaded recordings.
fn cut(root: &Path, raw: &Path) {
    let all: Vec<(String, Value)> = sources(root).into_iter().collect();
    std::thread::scope(|t| for part in all.chunks(all.len().div_ceil(4)) { t.spawn(move || for (key, s) in part {
        let id = s["page"].as_str().unwrap().rsplit('/').next().unwrap().replace(':', "_");
        let file: String = s["file"].as_str().unwrap().rsplit('/').next().unwrap().chars().map(|c| if c.is_ascii_alphanumeric() || c == '.' || c == '-' { c } else { '_' }).collect();
        let x = io::read(&raw.join(format!("{id}__{file}")));
        let mut x = dsp::cut(&x, s["from"].as_f64().unwrap(), s["seconds"].as_f64().unwrap());
        if s["mono"].as_bool() == Some(true) { x = dsp::mono(&x); }
        let top = measure::peak(&x);
        if top > -0.3 { dsp::gain(&mut x, dsp::lin(-0.3 - top)); }
        io::write_flac(&root.join(format!("source/{key}.flac")), &x, 44100);
        println!("{key}: {} s, {} ch", round(x[0].len() as f64 / io::RATE, 1), x.len());
    }); });
}

fn build(root: &Path) {
    let kit = root.join("source");
    let next = &std::sync::atomic::AtomicUsize::new(0);
    let kit = &kit;
    let made: Vec<recipes::Made> = std::thread::scope(|s| {
        // four at a time: other people work on this machine
        let t: Vec<_> = (0..4).map(|_| s.spawn(move || {
            let mut v = vec![];
            loop {
                let i = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                let Some(r) = recipes::ALL.get(i) else { break };
                for m in r(&recipes::Kit(kit)) { io::write_flac(&root.join(format!("{}.flac", m.name)), &m.x, 44100); v.push((i, m)); }
            }
            v
        })).collect();
        let mut v: Vec<_> = t.into_iter().flat_map(|t| t.join().expect("a recipe failed")).collect();
        v.sort_by_key(|(i, _)| *i);
        v.into_iter().map(|(_, m)| m).collect()
    });
    let src = sources(root);
    let mut list = serde_json::Map::new();
    let mut table = String::new();
    for m in &made {
        // measured on the finished file, not on what was meant to go into it
        let x = io::read(&root.join(format!("{}.flac", m.name)));
        let from: Vec<Value> = m.from.iter().map(|k| { let s = &src[*k]; json!({"source": k, "title": s["title"], "page": s["page"], "licence": s["licence"]}) }).collect();
        list.insert(m.name.clone(), json!({
            "file": format!("{}.flac", m.name), "seconds": round(x[0].len() as f64 / io::RATE, 3), "channels": x.len(), "loop": m.looped,
            "lufs": round(measure::lufs(&x), 1), "peak_dbfs": round(measure::peak(&x), 1), "true_peak_dbtp": round(measure::true_peak(&x), 1),
            "from": from, "made_by_code": m.code,
        }));
        if m.from.is_empty() { table += &format!("| {}.flac | made by code | the tool in this folder | tool/src/synth.rs | no recording in it | - |\n", m.name); }
        for k in &m.from {
            let s = &src[*k];
            let t = |f: &str| s[f].as_str().unwrap_or("").replace('|', "/");
            table += &format!("| {}.flac | {} (`{}`) | {} | {} | [{}]({}) | {} |\n", m.name, t("title"), t("file"), t("author"), t("page"), t("licence"), t("licence_url"), t("looked"));
        }
    }
    fs::write(root.join("sounds.json"), serde_json::to_string_pretty(&Value::Object(list)).unwrap() + "\n").unwrap();
    let head = fs::read_to_string(root.join("tool/sources-head.md")).unwrap();
    fs::write(root.join("SOURCES.md"), head + "\n| file | title (file at the source) | author | address | licence on the page | looked |\n|---|---|---|---|---|---|\n" + &table).unwrap();
    println!("{} sounds", made.len());
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let root = PathBuf::from(a.get(1).map(String::as_str).unwrap_or("."));
    match a.first().map(String::as_str) {
        Some("cut") => cut(&root, Path::new(&a[2])),
        Some("build") => build(&root),
        Some("check") => std::process::exit(check::run(&root)),
        // draw FOLDER OUT: one picture per sound into OUT, and sheet.png with all of them
        Some("draw") => {
            let names: Vec<String> = serde_json::from_str::<Value>(&fs::read_to_string(root.join("sounds.json")).unwrap()).unwrap().as_object().unwrap().keys().cloned().collect();
            let items: Vec<(String, io::Sound)> = names.into_iter().map(|n| { let x = io::read(&root.join(format!("{n}.flac"))); (n, x) }).collect();
            let out = Path::new(&a[2]);
            fs::create_dir_all(out).unwrap();
            for i in &items { picture::sheet(std::slice::from_ref(i), 1, 900, 300, &out.join(format!("{}.png", i.0))); }
            picture::sheet(&items, 6, 260, 110, &out.join("sheet.png"));
        }
        // lines FILE ...: steady tones, more than 9 dB over the pitches around them, and the loudest pitch above 1 kHz
        Some("lines") => for f in &a[1..] {
            let x = dsp::mono(&io::read(Path::new(f)));
            let (e, step) = measure::mean_spectrum(&x[0]);
            let near = |k: usize| { let mut v = e[k.saturating_sub(24)..(k + 25).min(e.len())].to_vec(); v.sort_by(f64::total_cmp); v[v.len() / 2] };
            print!("{f}: ");
            for k in 8..3000 { let d = 10.0 * (e[k] / near(k).max(1e-30)).log10(); if d > 9.0 && e[k] >= e[k - 1] && e[k] >= e[k + 1] { print!("{:.0} Hz +{d:.0}  ", k as f64 * step); } }
            let from = (1000.0 / step) as usize;
            let top = (from..e.len()).max_by(|a, b| e[*a].total_cmp(&e[*b])).unwrap();
            println!("| loudest over 1 kHz: {:.0} Hz", top as f64 * step);
        },
        // hits FILE GAP RISE: where single sounds begin
        Some("hits") => {
            let x = dsp::mono(&io::read(Path::new(&a[1])));
            for (t, l) in recipes::hits(&x[0], a[2].parse().unwrap(), a[3].parse().unwrap()) { print!("{t:.2}({l:.0}) "); }
            println!();
        }
        // zoom OUT FILE START LENGTH ...: strips of any recordings, a mark every second
        Some("zoom") => {
            let items: Vec<(String, io::Sound)> = a[2..].chunks(3).map(|q| {
                let (s, l): (f64, f64) = (q[1].parse().unwrap(), q[2].parse().unwrap());
                (format!("{} {}-{}", PathBuf::from(&q[0]).file_stem().unwrap().to_string_lossy().split("__").last().unwrap().chars().take(40).collect::<String>(), s, s + l), dsp::cut(&io::read(Path::new(&q[0])), s, l))
            }).collect();
            picture::sheet(&items, 1, 1400, 230, Path::new(&a[1]));
        }
        _ => { eprintln!("sound-tool cut|build|check|draw FOLDER ..."); std::process::exit(2) }
    }
}
