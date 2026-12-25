//! Lists the street photos Mapillary has in a box, or the things it recognised in them. Mapillary gives at most 2,000 photos for one square and no next page, so a full square is cut in four.
use crate::{fetch, Res};
use serde_json::{json, Value};
use std::{collections::HashMap, io::Write, path::Path};

const MOST: usize = 2000;
const FIELDS: &str = "id,computed_geometry,geometry,computed_compass_angle,compass_angle,captured_at,quality_score,sequence";

/// Everything of one sort in the box, by its number.
fn all_of(sort: &str, fields: &str, b: [f64; 4], out: &str) -> Res<HashMap<String, Value>> {
    let tmp = Path::new(out).with_extension("parts");
    std::fs::create_dir_all(&tmp)?;
    let side = 0.0025;
    let mut todo = vec![];
    let (rows, cols) = (((b[2] - b[0]) / side).ceil() as usize, ((b[3] - b[1]) / side).ceil() as usize);
    for i in 0..rows { for j in 0..cols {
        let (s, w) = (b[0] + side * i as f64, b[1] + side * j as f64);
        todo.push([s, w, (s + side).min(b[2]), (w + side).min(b[3])]);
    } }
    let mut found: HashMap<String, Value> = HashMap::new();
    while !todo.is_empty() {
        let file = |q: &[f64; 4]| tmp.join(format!("{:.6}_{:.6}_{:.6}.json", q[0], q[1], q[2] - q[0]));
        // Mapillary says "too many" now and then: what came stays, the rest is asked for again a little later.
        let read = |q: &[f64; 4]| serde_json::from_slice::<Value>(&std::fs::read(file(q)).ok()?).ok()?["data"].as_array().cloned();
        for wait in [0, 20, 60, 120, 240, 0] {
            let left: Vec<_> = todo.iter().filter(|q| read(q).is_none()).collect();
            if left.is_empty() { break }
            std::thread::sleep(std::time::Duration::from_secs(wait));
            let ask: String = left.iter().map(|q| format!("url = \"https://graph.mapillary.com/{sort}?bbox={:.6},{:.6},{:.6},{:.6}&fields={fields}&limit={MOST}\"\noutput = \"{}\"\n", q[1], q[0], q[3], q[2], file(q).display())).collect();
            if let Err(e) = fetch::curl(&format!("header = \"Authorization: OAuth {}\"\n{ask}", fetch::token()?)) { println!("{} squares asked, some did not come: {e}", left.len()) }
        }
        let mut more = vec![];
        for q in &todo {
            let l = read(q).ok_or("some squares did not come, run it again")?;
            if l.len() >= MOST {
                let (y, x) = ((q[0] + q[2]) / 2.0, (q[1] + q[3]) / 2.0);
                more.extend([[q[0], q[1], y, x], [q[0], x, y, q[3]], [y, q[1], q[2], x], [y, x, q[2], q[3]]]);
                continue;
            }
            for p in &l { if let Some(id) = p["id"].as_str() { found.insert(id.to_string(), p.clone()); } }
        }
        println!("{} squares asked, {} {sort}, {} squares were full", todo.len(), found.len(), more.len() / 4);
        todo = more;
    }
    Ok(found)
}

/// `photocity list <south> <west> <north> <east> <out.json.gz> <day>`
pub fn run(b: [f64; 4], out: &str, day: &str) -> Res<()> {
    let found = all_of("images", FIELDS, b, out)?;
    let mut all: Vec<&Value> = found.values().collect();
    all.sort_by_key(|p| (p["sequence"].as_str().unwrap_or("").to_string(), p["captured_at"].as_i64(), p["id"].as_str().unwrap_or("").to_string()));
    let mut runs: Vec<&str> = vec![];
    let photos: Vec<Value> = all.iter().filter_map(|p| {
        let c = [&p["computed_geometry"], &p["geometry"]].into_iter().find_map(|g| Some([g["coordinates"][0].as_f64()?, g["coordinates"][1].as_f64()?]))?;
        let turn = p["computed_compass_angle"].as_f64().or(p["compass_angle"].as_f64()).unwrap_or(0.0).round();
        let run = p["sequence"].as_str().unwrap_or("");
        if runs.last() != Some(&run) { runs.push(run) }
        let six = |v: f64| (v * 1e6).round() / 1e6;
        Some(json!([p["id"], six(c[1]), six(c[0]), turn as i64, p["captured_at"].as_i64().unwrap_or(0) / 1000, (p["quality_score"].as_f64().unwrap_or(0.0) * 100.0).round() / 100.0, runs.len() - 1]))
    }).collect();
    let doc = json!({"what": "Street photos known to Mapillary: id, lat, lon, compass angle, time (unix seconds), quality, sequence number", "box": b, "source": "https://www.mapillary.com",
        "licence": "CC BY-SA 4.0, Mapillary contributors", "fetched": day, "photos": photos});
    save(out, &doc)?;
    println!("LIST OK {} photos of {} drives", photos.len(), runs.len());
    Ok(())
}

/// `photocity things <south> <west> <north> <east> <out.json.gz> <day>`: lamps, benches, bins, signs and the like.
pub fn things(b: [f64; 4], out: &str, day: &str) -> Res<()> {
    let found = all_of("map_features", "id,object_value,geometry,aligned_direction,last_seen_at", b, out)?;
    let six = |v: f64| (v * 1e6).round() / 1e6;
    let mut all: Vec<(String, f64, f64, i64, String)> = found.values().filter_map(|t| {
        let c = &t["geometry"]["coordinates"];
        let turn = t["aligned_direction"].as_f64().map_or(-1, |a| a.rem_euclid(360.0).round() as i64);
        Some((t["object_value"].as_str()?.to_string(), six(c[1].as_f64()?), six(c[0].as_f64()?), turn, t["last_seen_at"].as_str().unwrap_or("").chars().take(10).collect()))
    }).collect();
    all.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    let doc = json!({"what": "Things Mapillary recognised in its street photos: kind, lat, lon, direction it faces (-1 unknown), last seen", "box": b, "source": "https://www.mapillary.com",
        "licence": "CC BY-SA 4.0, Mapillary contributors", "fetched": day, "things": all});
    save(out, &doc)?;
    println!("LIST OK {} things", all.len());
    Ok(())
}

fn save(out: &str, doc: &Value) -> Res<()> {
    let mut z = flate2::write::GzEncoder::new(std::fs::File::create(out)?, flate2::Compression::best());
    z.write_all(&serde_json::to_vec(doc)?)?;
    z.finish()?;
    Ok(())
}
