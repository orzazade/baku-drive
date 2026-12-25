//! Street photos that look at one place: picks them from the saved list, fetches them from Mapillary,
//! and writes a contact sheet and a credits list. The Mapillary token goes to curl through its input,
//! so it never shows in a process list, a log or a file of ours.
use serde_json::Value;
use std::fmt::Write as _;
use std::io::{Read, Write as _};
use std::path::Path;
use std::process::{Command, Stdio};

type Res<T> = Result<T, Box<dyn std::error::Error>>;

struct Photo {
    id: String,
    lat: f64,
    lon: f64,
    angle: f64,
    time: i64,
    quality: f64,
    sequence: i64,
    away: f64,
}

/// Runs curl with its settings on stdin.
fn curl(settings: &str) -> Res<Vec<u8>> {
    let mut child = Command::new("/usr/bin/curl")
        .args(["-sS", "--fail", "-m", "60", "-K", "-"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().ok_or("no stdin")?.write_all(settings.as_bytes())?;
    let out = child.wait_with_output()?;
    if !out.status.success() {
        return Err(format!("curl failed: {}", out.status).into());
    }
    Ok(out.stdout)
}

fn turn(a: f64, b: f64) -> f64 {
    let d = (a - b).rem_euclid(360.0);
    d.min(360.0 - d)
}

/// Year of a unix time, close enough for a label.
fn year(time: i64) -> i64 {
    1970 + (time as f64 / 31_556_952.0) as i64
}

fn main() -> Res<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() < 4 {
        return Err("usage: streetphotos <list.json.gz> <out folder> <lat> <lon> [metres 40] [how many 12] [oldest year]".into());
    }
    let (lat, lon): (f64, f64) = (args[2].parse()?, args[3].parse()?);
    let metres: f64 = args.get(4).map_or(Ok(40.0), |s| s.parse())?;
    let wanted: usize = args.get(5).map_or(Ok(12), |s| s.parse())?;
    let oldest: i64 = args.get(6).map_or(Ok(0), |s| s.parse())?;

    let mut text = String::new();
    flate2::read::GzDecoder::new(std::fs::File::open(&args[0])?).read_to_string(&mut text)?;
    let list: Value = serde_json::from_str(&text)?;
    let east = 111_320.0 * lat.to_radians().cos();
    let mut near: Vec<Photo> = list["photos"]
        .as_array()
        .ok_or("no photos in the list")?
        .iter()
        .filter_map(|p| {
            let (plat, plon) = (p[1].as_f64()?, p[2].as_f64()?);
            let (dx, dy) = ((lon - plon) * east, (lat - plat) * 110_900.0);
            let away = dx.hypot(dy);
            let photo = Photo {
                id: p[0].as_str()?.to_string(),
                lat: plat,
                lon: plon,
                angle: p[3].as_f64()?,
                time: p[4].as_i64()?,
                quality: p[5].as_f64()?,
                sequence: p[6].as_i64()?,
                away,
            };
            let looks = away < 6.0 || turn(photo.angle, dx.atan2(dy).to_degrees()) < 45.0;
            (away <= metres && looks && year(photo.time) >= oldest).then_some(photo)
        })
        .collect();
    let found = near.len();
    let score = |p: &Photo| p.quality + if year(p.time) >= 2019 { 0.5 } else { 0.0 } - (p.away - metres * 0.4).abs() / metres * 0.4;
    near.sort_by(|a, b| score(b).total_cmp(&score(a)));
    // Not the same view twice: one drive takes a photo every few metres.
    let mut chosen: Vec<Photo> = Vec::new();
    for p in near {
        let same = |q: &Photo| {
            let step = ((p.lon - q.lon) * east).hypot((p.lat - q.lat) * 110_900.0);
            step < if p.sequence == q.sequence { metres * 0.12 } else { 2.0 } && turn(p.angle, q.angle) < 40.0
        };
        if chosen.len() < wanted && !chosen.iter().any(same) {
            chosen.push(p);
        }
    }
    if chosen.is_empty() {
        println!("NO PHOTOS within {metres} m that look at {lat} {lon}");
        return Ok(());
    }

    let home = std::env::var("HOME")?;
    let token = std::fs::read_to_string(Path::new(&home).join(".secrets/mapillary.token"))?;
    let ids: Vec<&str> = chosen.iter().map(|p| p.id.as_str()).collect();
    let answer = curl(&format!(
        "header = \"Authorization: OAuth {}\"\nurl = \"https://graph.mapillary.com/images?image_ids={}&fields=id,thumb_2048_url,creator\"\n",
        token.trim(),
        ids.join(",")
    ))?;
    let answer: Value = serde_json::from_slice(&answer)?;
    let rows = answer["data"].as_array().ok_or("Mapillary gave no list")?;

    let out = Path::new(&args[1]);
    std::fs::create_dir_all(out)?;
    let mut credits = String::from("Photos from Mapillary, CC BY-SA 4.0. Faces and plates are blurred by Mapillary.\n\n");
    let mut settings = String::new();
    let mut sheet: Vec<String> = Vec::new();
    for (n, p) in chosen.iter().enumerate() {
        let Some(row) = rows.iter().find(|r| r["id"].as_str() == Some(&p.id)) else { continue };
        let url = row["thumb_2048_url"].as_str().ok_or("a photo without a link")?;
        if url.contains(['"', '\n', '\\']) || !url.starts_with("https://") {
            return Err("odd photo link".into());
        }
        let file = out.join(format!("{:02}_{}.jpg", n + 1, p.id));
        writeln!(settings, "url = \"{url}\"\noutput = \"{}\"", file.display())?;
        let by = row["creator"]["username"].as_str().unwrap_or("unknown");
        let line = format!("{:02}  {}  {:.0} m away, looks {:.0} deg", n + 1, year(p.time), p.away, p.angle);
        writeln!(credits, "{line}  by {by}  https://www.mapillary.com/app/?pKey={}", p.id)?;
        sheet.extend(["-label".into(), line, file.display().to_string()]);
    }
    curl(&settings)?;
    std::fs::write(out.join("CREDITS.txt"), credits)?;
    let done = Command::new("/opt/homebrew/bin/montage")
        .args(&sheet)
        .args(["-resize", "640x480", "-geometry", "+4+4", "-tile", "3x", "-quality", "85"])
        .arg(out.join("sheet.jpg"))
        .status()?;
    if !done.success() {
        return Err("the contact sheet failed".into());
    }
    println!("PHOTOS OK {} of {found} that look at {lat} {lon} -> {}", sheet.len() / 3, out.join("sheet.jpg").display());
    Ok(())
}
