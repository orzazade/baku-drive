//! Photos of single houses from Wikimedia Commons: found by their place on the map, fetched with author and licence, and laid out as sheets.
//! They have no exact camera, so the sheet shows the house on a small map with a number at each wall, and the reader measures by the wall's length.
use crate::{city::{dist, mix, to_m, City, P}, fit::within, over::Street, sheet::{line, row, write}, Res};
use image::{imageops, Rgb, RgbImage};
use rayon::prelude::*;
use serde_json::{json, Value};
use std::{collections::{BTreeMap, HashSet}, io::Write as _, path::Path, process::{Command, Stdio}};

/// One thing after the other: Wikimedia asks for no more than that.
fn curl(settings: &str) -> Res<()> {
    let mut c = Command::new("/usr/bin/curl").args(["-sSL", "--fail", "--rate", "30/m", "--retry", "8", "--retry-delay", "30", "-A", "baku-map-hobby/1.0", "-K", "-"]).stdin(Stdio::piped()).spawn()?;
    c.stdin.take().unwrap().write_all(settings.as_bytes())?;
    if c.wait()?.success() { Ok(()) } else { Err("curl did not get everything".into()) }
}

fn far(p: P, r: &[P]) -> f64 {
    (0..r.len()).map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); let l = dist(a, b).max(1e-6); dist(p, mix(a, b, (((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l / l).clamp(0.0, 1.0))) }).fold(f64::MAX, f64::min)
}

/// The name without the running number at its end: `Building on Sabir Street 21 (3)` and `(4)` are the same house.
fn stem(name: &str) -> String {
    let mut s = name.trim_start_matches("File:").rsplit_once('.').map_or(name, |x| x.0).trim();
    while let Some(i) = s.rfind('(').filter(|i| s.ends_with(')') && s.len() - i < 9) { s = s[..i].trim() }
    if let Some((a, b)) = s.rsplit_once(' ') { if b.len() == 2 && b.chars().all(|c| c.is_ascii_digit()) && a.contains(')') { s = a.rsplit_once('(').map_or(a, |x| x.0).trim() } }
    s.to_string()
}

pub struct Found { pub house: usize, pub files: Vec<String> }
pub fn find(city: &City, list: &Path, not: &HashSet<i64>) -> Res<Vec<Found>> {
    let v: Value = serde_json::from_slice(&std::fs::read(list)?)?;
    let yes = ["building", "house", "residen", "evi", "palace", "mansion", "mülk", "bina"];
    let no = ["museum of", "interi", "interyer", "door", "balcon", "mosque", "məscid", "detail", "plaque", "lövhə", "statue", "inside", "protest", "parade", "old building in ichery"];
    let mut by: BTreeMap<usize, Vec<(f64, String, String)>> = BTreeMap::new();
    for (name, at) in v["files"].as_object().into_iter().flatten() {
        let low = name.to_lowercase();
        if !(low.ends_with(".jpg") || low.ends_with(".jpeg")) || !yes.iter().any(|w| low.contains(w)) || no.iter().any(|w| low.contains(w)) { continue }
        let p = to_m(at[0].as_f64().unwrap_or(0.0), at[1].as_f64().unwrap_or(0.0));
        let near: HashSet<usize> = city.near([p[0] - 40.0, p[1] - 40.0], [p[0] + 40.0, p[1] + 40.0]).into_iter().map(|e| city.edges[e as usize].house).collect();
        let best = near.into_iter().map(|h| { let r = &city.houses[h].rings[0]; (if within(p, r) { 0.0 } else { far(p, r) }, h) }).min_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
        if let Some((d, h)) = best.filter(|b| b.0 < 14.0) { by.entry(h).or_default().push((d, stem(name), name.clone())) }
    }
    Ok(by.into_iter().filter(|(h, _)| !not.contains(&city.houses[*h].id) && !city.houses[*h].walls.is_empty()).map(|(house, mut v)| {
        v.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)).then(a.2.cmp(&b.2)));
        // First one of each name, then the others: they show other sides of the same house.
        let mut seen: Vec<String> = vec![];
        let (mut first, mut rest) = (vec![], vec![]);
        for (_, s, n) in v { if seen.contains(&s) { rest.push(n) } else { seen.push(s); first.push(n) } }
        first.extend(rest);
        first.truncate(6);
        Found { house, files: first }
    }).collect())
}

/// Author, licence and address of the 1,280 dots wide copy of every file.
fn info(files: &[String], folder: &Path) -> Res<BTreeMap<String, Value>> {
    let folder = folder.join("info");
    std::fs::create_dir_all(&folder)?;
    let mut all = BTreeMap::new();
    let mut known: HashSet<String> = HashSet::new();
    let mut read = |f: &Path, known: &mut HashSet<String>| -> Res<()> {
        let v: Value = serde_json::from_slice(&std::fs::read(f)?)?;
        for p in v["query"]["pages"].as_array().into_iter().flatten() { let t = p["title"].as_str().unwrap_or("").to_string(); known.insert(t.clone()); if let Some(i) = p["imageinfo"].get(0) { all.insert(t, i.clone()); } }
        Ok(())
    };
    let mut n = 0;
    while folder.join(format!("{n}.json")).exists() { read(&folder.join(format!("{n}.json")), &mut known)?; n += 1 }
    let missing: Vec<&String> = files.iter().filter(|f| !known.contains(*f)).collect();
    for part in missing.chunks(40) {
        let f = folder.join(format!("{n}.json"));
        let titles = part.iter().map(|s| s.as_str()).collect::<Vec<_>>().join("|").replace('\\', "\\\\").replace('"', "\\\"");
        curl(&format!("url = \"https://commons.wikimedia.org/w/api.php\"\noutput = \"{}\"\ndata-urlencode = \"titles={titles}\"\ndata = \"action=query&prop=imageinfo&iiprop=url|extmetadata|size|user&iiurlwidth=1280&iiextmetadatafilter=LicenseShortName|Artist&format=json&formatversion=2&maxlag=5\"\n", f.display()))?;
        read(&f, &mut known)?;
        n += 1;
        std::thread::sleep(std::time::Duration::from_secs(8));
    }
    Ok(all)
}

/// The small map: the house in the middle, a number at each of its walls. North is up.
fn plan(city: &City, house: usize) -> RgbImage { picture(city, house, 22.0).0 }

/// The same with `room` metres round the house, and how a spot on the map becomes a dot in it.
pub fn picture(city: &City, house: usize, room: f64) -> (RgbImage, impl Fn(P) -> (i64, i64)) {
    const SIZE: i64 = 560;
    let h = &city.houses[house];
    let (lo, hi) = h.rings[0].iter().fold(([f64::MAX; 2], [f64::MIN; 2]), |(l, u), p| ([l[0].min(p[0]), l[1].min(p[1])], [u[0].max(p[0]), u[1].max(p[1])]));
    let (mid, reach) = (mix(lo, hi, 0.5), (hi[0] - lo[0]).max(hi[1] - lo[1]) / 2.0 + room);
    let fine = SIZE as f64 / 2.0 / reach;
    let mut im = RgbImage::from_pixel(SIZE as u32, SIZE as u32, Rgb([40, 42, 46]));
    let dot = move |p: P| ((SIZE as f64 / 2.0 + (p[0] - mid[0]) * fine) as i64, (SIZE as f64 / 2.0 - (p[1] - mid[1]) * fine) as i64);
    let mut stroke = |a: P, b: P, c: [u8; 3], thick: i64| { let n = (dist(a, b) * fine).ceil().max(1.0) as usize; for k in 0..=n { let (x, y) = dot(mix(a, b, k as f64 / n as f64)); for i in 0..thick { for j in 0..thick { line(&mut im, x + i, y + j, 1.0, c) } } } };
    for e in city.near([mid[0] - reach, mid[1] - reach], [mid[0] + reach, mid[1] + reach]) { let e = &city.edges[e as usize]; if e.house != house { stroke(e.a, e.b, [130, 130, 135], 1) } }
    for r in &h.rings { for i in 0..r.len() { stroke(r[i], r[(i + 1) % r.len()], [255, 90, 80], 2) } }
    for (a, b) in &h.walls { stroke(*a, *b, [90, 220, 120], 4) }
    for (k, (a, b)) in h.walls.iter().enumerate() {
        let l = dist(*a, *b);
        let out = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l];
        let (x, y) = dot([(a[0] + b[0]) / 2.0 + out[0] * 14.0 / fine, (a[1] + b[1]) / 2.0 + out[1] * 14.0 / fine]);
        write(&mut im, x - 5, y - 7, h.nth[k] as i64);
    }
    (im, dot)
}

/// What a reader has to know of a house, and one line for the map maker for each of its walls.
pub fn facts(city: &City, streets: &[Street], house: usize, from: &[Value]) -> (Value, Vec<Value>) {
    let h = &city.houses[house];
    let r2 = |v: f64| (v * 100.0).round() / 100.0;
    let walls: Vec<Value> = h.walls.iter().enumerate().map(|(k, (a, b))| {
        let m = mix(*a, *b, 0.5);
        let o = [b[1] - a[1], -(b[0] - a[0])];
        let sky = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][((o[0].atan2(o[1]).to_degrees() + 382.5) / 45.0) as usize % 8];
        let street = streets.iter().filter(|s| !s.name.is_empty()).map(|s| (s.line.windows(2).map(|w| far(m, w)).fold(f64::MAX, f64::min), &s.name)).filter(|s| s.0 < 30.0).min_by(|a, b| a.0.total_cmp(&b.0)).map_or("", |s| s.1);
        json!({"nth": h.nth[k], "wall": format!("c{}_{}", h.id, h.nth[k]), "long": r2(dist(*a, *b)), "looks": sky, "street": street})
    }).collect();
    let task = json!({"sheet": format!("c{}", h.id), "map_high": r2(h.top - h.base), "walls": walls});
    (task, h.walls.iter().enumerate().map(|(k, (a, b))| json!({"sheet": format!("c{}_{}", h.id, h.nth[k]), "wall": format!("c{}_{}", h.id, h.nth[k]), "house": h.id, "a": a.map(r2), "b": b.map(r2), "from": 0.0, "to": r2(dist(*a, *b)), "photos": from})).collect())
}

pub fn run(city: &City, streets: &[Street], folder: &Path, not: &HashSet<i64>, out: &Path) -> Res<()> {
    let found = find(city, &folder.join("list.json"), not)?;
    let files: Vec<String> = found.iter().flat_map(|f| f.files.clone()).collect();
    println!("{} photos of {} houses", files.len(), found.len());
    let all = info(&files, folder)?;
    let photos = folder.join("photos");
    std::fs::create_dir_all(&photos)?;
    std::fs::create_dir_all(out)?;
    let free = |v: &Value| { let l = v["extmetadata"]["LicenseShortName"]["value"].as_str().unwrap_or("").to_lowercase(); l.starts_with("cc") || l.contains("public domain") || l == "fal" };
    let place = |f: &str| photos.join(format!("{}.jpg", f.trim_start_matches("File:").chars().map(|c| if c.is_alphanumeric() { c } else { '_' }).take(90).collect::<String>()));
    let want: Vec<(&String, &Value)> = files.iter().filter_map(|f| Some((f, all.get(f)?))).filter(|(_, v)| free(v) && v["width"].as_f64().unwrap_or(0.0) >= 800.0).collect();
    println!("{} of them are free to use and big enough", want.len());
    let missing: Vec<String> = want.iter().filter(|(f, _)| !place(f).exists()).filter_map(|(f, v)| Some(format!("url = \"{}\"\noutput = \"{}\"\n", v["thumburl"].as_str()?, place(f).display()))).collect();
    for (k, part) in missing.chunks(60).enumerate() { curl(&part.concat())?; println!("{} fetched", (k * 60 + part.len())) }
    let plain = |s: &str| { let mut o = String::new(); let mut tag = false; for c in s.chars() { match c { '<' => tag = true, '>' => tag = false, c if !tag => o.push(c), _ => {} } } o.trim().chars().take(60).collect::<String>() };
    let lines: Vec<(String, Vec<String>)> = found.par_iter().filter_map(|f| {
        let h = &city.houses[f.house];
        let own: Vec<(&String, RgbImage)> = f.files.iter().filter(|n| want.iter().any(|w| w.0 == *n)).filter_map(|n| Some((n, image::ImageReader::open(place(n)).ok()?.with_guessed_format().ok()?.decode().ok()?.to_rgb8()))).take(5).collect();
        if own.is_empty() { return None }
        let shown: Vec<RgbImage> = own.iter().map(|(_, p)| { let k = (900.0 / p.width() as f64).min(860.0 / p.height() as f64); imageops::resize(p, (p.width() as f64 * k) as u32, (p.height() as f64 * k) as u32, imageops::FilterType::CatmullRom) }).chain([plan(city, f.house)]).collect();
        let parts: Vec<RgbImage> = shown.chunks(if shown.len() > 4 { 3 } else { 2 }).map(row).collect();
        let mut full = RgbImage::from_pixel(parts.iter().map(|p| p.width()).max()?, parts.iter().map(|p| p.height() + 8).sum(), Rgb([0, 0, 0]));
        let mut y = 0;
        for p in &parts { imageops::replace(&mut full, p, 0, y); y += p.height() as i64 + 8 }
        let mut file = std::io::BufWriter::new(std::fs::File::create(out.join(format!("c{}.jpg", h.id))).ok()?);
        image::codecs::jpeg::JpegEncoder::new_with_quality(&mut file, 88).encode_image(&full).ok()?;
        let from: Vec<Value> = own.iter().map(|(n, _)| json!([n.trim_start_matches("File:"), plain(all[*n]["extmetadata"]["Artist"]["value"].as_str().unwrap_or("")), all[*n]["extmetadata"]["LicenseShortName"]["value"]])).collect();
        let (mut task, sheets) = facts(city, streets, f.house, &from);
        task["photos"] = own.iter().map(|p| p.0.trim_start_matches("File:")).collect();
        Some((task.to_string(), sheets.iter().map(|l| l.to_string()).collect::<Vec<_>>()))
    }).collect();
    std::fs::write(out.join("tasks.jsonl"), lines.iter().map(|l| l.0.clone() + "\n").collect::<String>())?;
    std::fs::write(out.join("commons.jsonl"), lines.iter().flat_map(|l| &l.1).map(|l| l.clone() + "\n").collect::<String>())?;
    println!("{} sheets", lines.len());
    Ok(())
}
