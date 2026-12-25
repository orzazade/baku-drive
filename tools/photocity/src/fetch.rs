//! Fetches where and how each photo was taken, and the 3D points Mapillary worked out from the photos.
//! Only what is missing is fetched. The Mapillary token goes to curl through its input, so it is never in a file or a process list.
use crate::Res;
use serde_json::Value;
use std::{collections::BTreeMap, io::{Read, Write}, path::Path, process::{Command, Stdio}};

const FIELDS: &str = "id,sequence,captured_at,width,height,camera_type,camera_parameters,computed_rotation,computed_geometry,computed_altitude,merge_cc,creator,sfm_cluster";

pub fn curl(settings: &str) -> Res<()> {
    let mut child = Command::new("/usr/bin/curl")
        .args(["-sS", "--fail", "--parallel", "--parallel-max", "8", "-m", "240", "--retry", "6", "--retry-delay", "15", "-K", "-"])
        .stdin(Stdio::piped()).stdout(Stdio::null()).spawn()?;
    child.stdin.take().ok_or("no way to talk to curl")?.write_all(settings.as_bytes())?;
    let end = child.wait()?;
    if end.success() { Ok(()) } else { Err(format!("curl failed: {end}").into()) }
}

pub fn token() -> Res<String> {
    Ok(std::fs::read_to_string(Path::new(&std::env::var("HOME")?).join(".secrets/mapillary.token"))?.trim().to_string())
}

pub fn list(path: &str) -> Res<Vec<Value>> {
    let mut text = String::new();
    flate2::read::GzDecoder::new(std::fs::File::open(path)?).read_to_string(&mut text)?;
    Ok(serde_json::from_str::<Value>(&text)?["photos"].as_array().ok_or("no photos in the list")?.clone())
}

/// The photos themselves, 1024 dots wide, by the numbers in a file, one on each line: `<out>/<number>.jpg`. To look at; what comes out of them is noted by hand.
pub fn pictures(ids: &str, out: &Path) -> Res<()> {
    std::fs::create_dir_all(out)?;
    let file = |id: &str| out.join(format!("{id}.jpg"));
    let text = std::fs::read_to_string(ids)?;
    let want: Vec<&str> = text.split_whitespace().filter(|id| !file(id).exists()).collect();
    let answer = |k: usize| out.join(format!("ask{k}.json"));
    let ask: String = want.chunks(50).enumerate().map(|(k, c)| format!("url = \"https://graph.mapillary.com/images?image_ids={}&fields=id,thumb_1024_url\"\noutput = \"{}\"\n", c.join(","), answer(k).display())).collect();
    if want.is_empty() { println!("all here"); return Ok(()) }
    curl(&format!("header = \"Authorization: OAuth {}\"\n{ask}", token()?))?;
    let mut load = String::new();
    for k in 0..want.len().div_ceil(50) {
        let v: Value = serde_json::from_slice(&std::fs::read(answer(k))?)?;
        for i in v["data"].as_array().ok_or("an answer without data")? {
            if let (Some(id), Some(url)) = (i["id"].as_str(), i["thumb_1024_url"].as_str()) { load += &format!("url = \"{url}\"\noutput = \"{}\"\n", file(id).display()); }
        }
        std::fs::remove_file(answer(k))?;
    }
    if let Err(e) = curl(&load) { println!("some did not come: {e}") }
    println!("{} of {} photos here", text.split_whitespace().filter(|id| file(id).exists()).count(), text.split_whitespace().count());
    Ok(())
}

pub fn run(photos: &str, out: &Path) -> Res<()> {
    let ids: Vec<String> = list(photos)?.iter().filter_map(|p| Some(p[0].as_str()?.to_string())).collect();
    let (meta, clouds) = (out.join("cameras"), out.join("clouds"));
    std::fs::create_dir_all(&meta)?;
    std::fs::create_dir_all(&clouds)?;
    // The addresses of the point files stop working after some days, so they are asked for again while points are missing.
    let whole = |c: &Path| std::fs::metadata(c).map(|m| m.len() > 0).unwrap_or(false);
    let ask: String = ids.chunks(100).enumerate().filter(|(k, _)| !whole(&meta.join(format!("{k:04}.json")))).map(|(k, c)| format!(
        "url = \"https://graph.mapillary.com/images?image_ids={}&fields={FIELDS}\"\noutput = \"{}\"\n", c.join(","), meta.join(format!("{k:04}.json")).display())).collect();
    if !ask.is_empty() { curl(&format!("header = \"Authorization: OAuth {}\"\n{ask}", token()?))? }
    let mut files = BTreeMap::new();
    let mut known = 0;
    for k in 0..ids.len().div_ceil(100) {
        let v: Value = serde_json::from_slice(&std::fs::read(meta.join(format!("{k:04}.json")))?)?;
        for i in v["data"].as_array().ok_or("an answer without data")? {
            known += 1;
            if let (Some(id), Some(url)) = (i["sfm_cluster"]["id"].as_str(), i["sfm_cluster"]["url"].as_str()) { files.insert(id.to_string(), url.to_string()); }
        }
    }
    let missing: Vec<_> = files.iter().filter(|(id, _)| !whole(&clouds.join(format!("{id}.z")))).collect();
    println!("{known} of {} photos known, {} groups of 3D points, {} to fetch", ids.len(), files.len(), missing.len());
    // In parts, so a stop in the middle loses little.
    for part in missing.chunks(400) {
        let ask: String = part.iter().map(|(id, url)| format!("url = \"{url}\"\noutput = \"{}\"\n", clouds.join(format!("{id}.z")).display())).collect();
        if let Err(e) = curl(&ask) { println!("some did not come: {e}") }
    }
    let have = files.keys().filter(|id| whole(&clouds.join(format!("{id}.z")))).count();
    println!("{} {have} of {} groups here", if have == files.len() { "FETCH OK" } else { "FETCH FAILED" }, files.len());
    if have == files.len() { Ok(()) } else { Err("some 3D points are missing, run it again".into()) }
}
