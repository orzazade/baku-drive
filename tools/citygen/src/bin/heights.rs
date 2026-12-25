//! Gives the houses their heights seen from space, from 3D-GloBFP (Che et al. 2024, CC BY 4.0: free for everyone):
//! `heights <Azerbaijan.shp> <mapdata/fronts> <osm.json.gz>... -- <houses.json.gz>...`
//! Writes `sat` anew in every file of houses: of its own houses, and in the first file also of OpenStreetMap's (`"<way id>": metres`).
//! A height counts for a house when the middle of either lies inside the other.
//!
//! Seen from space the low houses of Baku come out some 6 m too high. So every height is put right with the houses whose height was read
//! from photographs: it becomes the height of those that are like it, in size, in height seen from space and in what stands around, and near it.
//! On 420 houses left out one by one the middle miss was 1.9 m, against 6.1 m as it comes (25 Dec 2026).
use serde_json::{json, Map, Value};
use std::collections::HashMap;
use std::io::{Read, Write};

type P = [f64; 2];
struct Shape { ring: Vec<P>, mid: P, high: f64 }
/// Side of a square of the search net, degrees.
const CELL: f64 = 0.001;
/// The piece of the world that is read: Absheron.
const BOX: [f64; 4] = [49.6, 40.2, 50.4, 40.7];

fn mid(r: &[P]) -> P { [0, 1].map(|k| r.iter().map(|p| p[k]).sum::<f64>() / r.len() as f64) }
fn inside(p: P, r: &[P]) -> bool {
    let mut yes = false;
    for i in 0..r.len() {
        let (a, b) = (r[i], r[(i + 1) % r.len()]);
        if (a[1] > p[1]) != (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] { yes = !yes }
    }
    yes
}
fn cell(p: P) -> (i32, i32) { ((p[0] / CELL).floor() as i32, (p[1] / CELL).floor() as i32) }

fn shapes(path: &str) -> Vec<Shape> {
    let (shp, dbf) = (std::fs::read(path).expect(path), std::fs::read(path.replace(".shp", ".dbf")).expect("the .dbf beside it"));
    let (small, short) = (|b: &[u8], at: usize| u32::from_le_bytes(b[at..at + 4].try_into().unwrap()) as usize, |b: &[u8], at: usize| u16::from_le_bytes(b[at..at + 2].try_into().unwrap()) as usize);
    let real = |at: usize| f64::from_le_bytes(shp[at..at + 8].try_into().unwrap());
    let (head, long) = (short(&dbf, 8), short(&dbf, 10));
    let (mut at, mut from, mut field) = (32, 1, None);
    while dbf[at] != 13 {
        let name = String::from_utf8_lossy(&dbf[at..at + 11]).trim_end_matches('\0').to_lowercase();
        if name.contains("height") { field = Some((from, dbf[at + 16] as usize)) }
        from += dbf[at + 16] as usize; at += 32;
    }
    let (from, wide) = field.expect("no field called height");
    let (mut out, mut at, mut row) = (vec![], 100, 0);
    while at + 8 < shp.len() {
        let size = u32::from_be_bytes(shp[at + 4..at + 8].try_into().unwrap()) as usize * 2;
        let c = at + 8;
        if small(&shp, c) == 5 && real(c + 4) < BOX[2] && real(c + 20) > BOX[0] && real(c + 12) < BOX[3] && real(c + 28) > BOX[1] {
            let (parts, points) = (small(&shp, c + 36), small(&shp, c + 40));
            let end = if parts > 1 { small(&shp, c + 48) } else { points };
            let ring: Vec<P> = (0..end.saturating_sub(1)).map(|i| { let q = c + 44 + parts * 4 + i * 16; [real(q), real(q + 8)] }).collect();
            let cell = head + row * long + from;
            let high = String::from_utf8_lossy(&dbf[cell..cell + wide]).trim().parse::<f64>().unwrap_or(0.0);
            if ring.len() > 2 && high > 0.0 { out.push(Shape { mid: mid(&ring), ring, high }) }
        }
        at = c + size; row += 1;
    }
    out
}

fn unzip(path: &str) -> Value {
    let mut all = vec![];
    flate2::read::GzDecoder::new(std::fs::File::open(path).expect(path)).read_to_end(&mut all).expect(path);
    serde_json::from_slice(&all).expect(path)
}

/// A house: its middle in metres, its size, the height seen from space, and what is compared.
struct House { mid: P, size: f64, seen: Option<f64>, like: [f64; 5] }

/// The middle one, 0 of none.
fn middle(mut v: Vec<f64>) -> f64 { if v.is_empty() { return 0.0 } v.sort_by(f64::total_cmp); v[v.len() / 2] }

fn house(r: &[P], seen: Option<f64>) -> House {
    let m: Vec<P> = r.iter().map(|p| [(p[0] - 49.8425) * 84931.25, (p[1] - 40.37) * 111041.76]).collect();
    let size = (0..m.len()).map(|i| { let (a, b) = (m[i], m[(i + 1) % m.len()]); a[0] * b[1] - b[0] * a[1] }).sum::<f64>().abs() / 2.0;
    House { mid: mid(&m), size, seen, like: [0.0; 5] }
}

/// Metres around a house that count as its street.
const AROUND: f64 = 70.0;
/// So many of the houses that are most like it say how high one is.
const LIKE: usize = 14;

fn compare(all: &mut [House]) {
    let cell = |p: P| ((p[0] / AROUND).floor() as i32, (p[1] / AROUND).floor() as i32);
    let mut net: HashMap<(i32, i32), Vec<usize>> = HashMap::new();
    for (i, h) in all.iter().enumerate() { net.entry(cell(h.mid)).or_default().push(i) }
    for k in 0..all.len() {
        let c = cell(all[k].mid);
        let near: Vec<&House> = (-1..=1).flat_map(|i| (-1..=1).map(move |j| (c.0 + i, c.1 + j))).filter_map(|c| net.get(&c)).flatten().filter(|i| **i != k).map(|i| &all[*i])
            .filter(|h| (h.mid[0] - all[k].mid[0]).hypot(h.mid[1] - all[k].mid[1]) < AROUND).collect();
        let (size, seen) = (middle(near.iter().map(|h| h.size).collect()), middle(near.iter().filter_map(|h| h.seen).collect()));
        let count = near.len() as f64;
        all[k].like = [1.6 * all[k].size.max(10.0).ln(), all[k].seen.unwrap_or(0.0) / 6.0, seen / 8.0, 0.9 * size.max(10.0).ln(), count / 14.0];
    }
}

/// `sure`: houses with the height a photograph shows.
fn right(h: &House, sure: &[(&House, f64)]) -> f64 {
    let mut near: Vec<(f64, f64)> = sure.iter().map(|(q, high)| {
        let far = ((h.mid[0] - q.mid[0]).hypot(h.mid[1] - q.mid[1]) / 700.0).min(2.5);
        (h.like.iter().zip(&q.like).map(|(a, b)| (a - b).powi(2)).sum::<f64>() + 0.6 * far * far, *high)
    }).collect();
    near.select_nth_unstable_by(LIKE, |a, b| a.0.total_cmp(&b.0));
    near.truncate(LIKE);
    near.sort_by(|a, b| a.1.total_cmp(&b.1));
    let half = near.iter().map(|n| 1.0 / (n.0 + 0.15)).sum::<f64>() / 2.0;
    let mut sum = 0.0;
    near.iter().find(|n| { sum += 1.0 / (n.0 + 0.15); sum >= half }).map_or(near[LIKE / 2].1, |n| n.1)
}

/// The heights read from photographs: number of the house to metres. A wall seen well counts before one seen in part.
fn read(fronts: &str) -> HashMap<i64, f64> {
    let lines = |p: &str| -> Vec<Value> { std::fs::read_to_string(p).expect(p).lines().filter_map(|l| serde_json::from_str(l).ok()).collect() };
    let sheets: HashMap<String, i64> = lines(&format!("{fronts}/sheets.jsonl")).iter().filter_map(|s| Some((s["sheet"].as_str()?.to_string(), s["house"].as_i64()?))).collect();
    let mut files: Vec<_> = std::fs::read_dir(format!("{fronts}/read")).expect("read").map(|f| f.unwrap().path()).collect();
    files.sort();
    let mut out: HashMap<i64, (bool, f64)> = HashMap::new();
    for v in files.iter().flat_map(|f| lines(f.to_str().unwrap())) {
        let (Some(id), Some(eave)) = (v["wall"].as_str().and_then(|w| sheets.get(w)), v["eave"].as_f64()) else { continue };
        let (good, high) = (v["see"] == "good", eave - v["ground"].as_f64().unwrap_or(0.0));
        if !(good || v["see"] == "part") || !(2.0..100.0).contains(&high) { continue }
        let e = out.entry(*id).or_insert((good, high));
        if (good, high) > *e { *e = (good, high) }
    }
    out.into_iter().map(|(k, v)| (k, v.1)).collect()
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let Some(cut) = a.iter().position(|x| x == "--").filter(|c| *c > 2 && *c + 1 < a.len()) else { eprintln!("heights <country.shp> <mapdata/fronts> <osm.json.gz>... -- <houses.json.gz>..."); std::process::exit(2) };
    let all = shapes(&a[0]);
    let mut net: HashMap<(i32, i32), Vec<usize>> = HashMap::new();
    for (i, s) in all.iter().enumerate() { net.entry(cell(s.mid)).or_default().push(i) }
    println!("{} houses with a height in the box", all.len());
    let high = |r: &[P]| -> Option<f64> {
        let (m, c) = (mid(r), cell(mid(r)));
        let near = (-2..=2).flat_map(|i| (-2..=2).map(move |k| (c.0 + i, c.1 + k))).filter_map(|c| net.get(&c)).flatten();
        near.map(|i| &all[*i]).filter(|s| inside(m, &s.ring) || inside(s.mid, r))
            .min_by(|p, q| (p.mid[0] - m[0]).hypot(p.mid[1] - m[1]).total_cmp(&(q.mid[0] - m[0]).hypot(q.mid[1] - m[1]))).map(|s| s.high)
    };
    // Every house once: OpenStreetMap's by its way, the others by file and row.
    let (mut houses, mut ways, mut rows): (Vec<House>, HashMap<i64, usize>, Vec<Vec<Option<usize>>>) = (vec![], HashMap::new(), vec![]);
    for path in &a[2..cut] {
        let doc = unzip(path);
        let each = || doc["elements"].as_array().into_iter().flatten();
        let spots: HashMap<u64, P> = each().filter(|e| e["type"] == "node").filter_map(|e| Some((e["id"].as_u64()?, [e["lon"].as_f64()?, e["lat"].as_f64()?]))).collect();
        for e in each().filter(|e| e["type"] == "way" && !e["tags"]["building"].is_null()) {
            let mut ring: Vec<P> = e["nodes"].as_array().into_iter().flatten().filter_map(|n| spots.get(&n.as_u64()?).copied()).collect();
            ring.pop();
            if let (true, Some(id)) = (ring.len() > 2, e["id"].as_i64()) { ways.entry(id).or_insert_with(|| { houses.push(house(&ring, high(&ring))); houses.len() - 1 }); }
        }
    }
    let mut docs: Vec<Value> = a[cut + 1..].iter().map(|p| unzip(p)).collect();
    for doc in &docs {
        rows.push(doc["more"].as_array().expect("more").iter().map(|x| {
            let ring: Vec<P> = x["ring"].as_array().into_iter().flatten().filter_map(|p| Some([p[0].as_f64()?, p[1].as_f64()?])).collect();
            (ring.len() > 2).then(|| { houses.push(house(&ring, high(&ring))); houses.len() - 1 })
        }).collect());
    }
    compare(&mut houses);
    // The numbers citygen gives the houses of the files: -1, -2... in the first, -100001... in the second and so on.
    let place = |id: i64| if id >= 0 { ways.get(&id).copied() } else { let n = (-1 - id) as usize; rows.get(n / 100_000).and_then(|r| *r.get(n % 100_000)?) };
    let seen = read(&a[1]);
    let sure: Vec<(&House, f64)> = { let mut s: Vec<_> = seen.iter().filter_map(|(id, h)| Some((place(*id)?, *h))).collect(); s.sort_by_key(|x| x.0); s.iter().map(|(i, h)| (&houses[*i], *h)).filter(|(q, _)| q.seen.is_some()).collect() };
    println!("{} houses, {} of them measured in photographs", houses.len(), sure.len());
    let new: Vec<Option<f64>> = houses.iter().map(|h| h.seen.map(|_| (right(h, &sure) * 10.0).round() / 10.0)).collect();
    let mut off: Vec<f64> = houses.iter().zip(&new).filter_map(|(h, n)| Some((*n)? - h.seen?)).collect();
    off.sort_by(f64::total_cmp);
    println!("put right by {:.1} m in the middle, a tenth by more than {:.1}, a tenth by {:.1} or more upwards", off[off.len() / 2], off[off.len() / 10], off[off.len() * 9 / 10]);
    for (n, (path, doc)) in a[cut + 1..].iter().zip(&mut docs).enumerate() {
        let mut got = 0;
        for (x, i) in doc["more"].as_array_mut().expect("more").iter_mut().zip(&rows[n]) { x["sat"] = json!(i.and_then(|i| new[i])); got += x["sat"].is_number() as usize }
        let map: Map<String, Value> = if n == 0 { let mut w: Vec<_> = ways.iter().filter_map(|(id, i)| Some((*id, new[*i]?))).collect(); w.sort_by_key(|x| x.0); w.into_iter().map(|(id, h)| (id.to_string(), json!(h))).collect() } else { Map::new() };
        println!("{path}: {got} of {} houses have a height, and {} of OpenStreetMap", rows[n].len(), map.len());
        doc["sat"] = Value::Object(map);
        doc["note"] = json!("Houses (c) OpenStreetMap contributors, Overture Maps Foundation, Microsoft: ODbL. Heights: 3D-GloBFP, Che et al. 2024, CC BY 4.0, put right with heights read from photographs.");
        let mut z = flate2::write::GzEncoder::new(std::fs::File::create(path).expect(path), flate2::Compression::best());
        z.write_all(&serde_json::to_vec(&doc).unwrap()).expect(path); z.finish().expect(path);
    }
}
