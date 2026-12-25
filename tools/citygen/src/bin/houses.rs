//! Makes the file of extra houses and heights that citygen reads:
//! `houses <overture buildings.geojson> <GBA shapes in Baku, one house a line, id = key in lod1.json> <GBA lod1.json> <out.json.gz>`
//! Out: {"sat": {"<osm way id>": metres}, "more": [{"ring": [[lon, lat], ...], "sat": metres or null}]}
//! `sat` is a height seen from space, a first guess: `heights.rs` writes better ones over it (3D-GloBFP, free for all). Do not publish the output before that.
use serde_json::{json, Map, Value};
use std::io::{BufRead, Write};

fn ring(g: &Value) -> Option<Vec<[f64; 2]>> {
    let c = match g["type"].as_str()? { "Polygon" => &g["coordinates"][0], "MultiPolygon" => &g["coordinates"][0][0], _ => return None };
    let mut r: Vec<[f64; 2]> = c.as_array()?.iter().filter_map(|p| Some([p[0].as_f64()?, p[1].as_f64()?])).collect();
    if r.first() == r.last() { r.pop(); }
    (r.len() > 2).then_some(r)
}
fn mid(r: &[[f64; 2]]) -> [f64; 2] { [0, 1].map(|k| r.iter().map(|p| p[k]).sum::<f64>() / r.len() as f64) }

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.len() != 5 { eprintln!("houses <overture.geojson> <gba.ndjson> <lod1.json> <out.json.gz>"); std::process::exit(2) }
    let read = |p: &str| -> Value { serde_json::from_reader(std::io::BufReader::new(std::fs::File::open(p).expect(p))).expect(p) };
    let heights = read(&a[3]);
    let (mut sat, mut spots) = (Map::new(), vec![]);
    for line in std::io::BufReader::new(std::fs::File::open(&a[2]).expect("gba shapes")).lines() {
        let line = line.expect("line");
        let f: Value = serde_json::from_str(&line).expect("one house a line");
        let Some(h) = f["properties"]["id"].as_str().and_then(|id| heights.get(id)).and_then(|h| h["height"].as_f64()) else { continue };
        if let Some(r) = ring(&f["geometry"]) { spots.push((mid(&r), h)) }
    }
    for (id, h) in heights.as_object().expect("heights") {
        if let Some(n) = id.strip_prefix("osm").and_then(|x| x.strip_suffix("AZE")) { sat.insert(n.to_string(), json!((h["height"].as_f64().unwrap_or(0.0) * 10.0).round() / 10.0)); }
    }
    let mut more = vec![];
    let mut with = 0;
    for f in read(&a[1])["features"].as_array().expect("features") {
        // Overture hands properties out as plain values or as text, so look at the text of both.
        if !f["properties"]["sources"].to_string().contains("Microsoft") { continue }
        let Some(r) = ring(&f["geometry"]) else { continue };
        let c = mid(&r);
        // The same house in both files: middles less than about 6 m apart.
        let h = spots.iter().map(|(p, h)| (((p[0] - c[0]) * 0.762).hypot(p[1] - c[1]), h)).filter(|x| x.0 < 5.5e-5).min_by(|x, y| x.0.total_cmp(&y.0)).map(|x| *x.1);
        with += h.is_some() as usize;
        more.push(json!({"ring": r, "sat": h.map(|h| (h * 10.0).round() / 10.0)}));
    }
    println!("{} heights for known houses, {} more houses, {} of them with a height", sat.len(), more.len(), with);
    assert!(!more.is_empty() && !sat.is_empty(), "nothing found");
    let mut z = flate2::write::GzEncoder::new(std::fs::File::create(&a[4]).expect("out"), flate2::Compression::best());
    z.write_all(&serde_json::to_vec(&json!({"note": "Houses (c) OpenStreetMap contributors, Overture Maps Foundation, Microsoft: ODbL. Heights: GlobalBuildingAtlas, Zhu et al. 2025, CC BY-NC 4.0", "sat": sat, "more": more})).unwrap()).unwrap();
    z.finish().unwrap();
}
