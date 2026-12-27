//! Sheets for houses whose photos do not lie flat on their wall: the camera's place or the map's house is some metres off. The photos stay as they were taken, a small map shows
//! the house, its numbered walls and where each photo was taken, and the reader finds the house by eye and measures by the length of its walls, as with the photos from Wikimedia.
use crate::{city::{dist, mix, City, P}, commons::{facts, picture}, count::Eyes, fit::Move, flat::{choose, get, open, Wall}, over::Street, sheet::{line, stack, whole, write}, shots::Shot, Res};
use image::RgbImage;
use rayon::prelude::*;
use serde_json::{json, Value};
use std::{collections::HashSet, path::Path};

/// The famous buildings of the map, by the names of their models.
pub fn known(folder: &Path) -> Res<Vec<(String, P)>> {
    let v: Value = serde_json::from_slice(&std::fs::read(folder.join("landmarks.json"))?)?;
    Ok(v.as_array().into_iter().flatten().filter_map(|l| Some((l["name"].as_str()?.to_string(), [l["at"][0].as_f64()?, l["at"][1].as_f64()?]))).collect())
}

pub fn run(city: &City, streets: &[Street], shots: &[Shot], moves: &[Move], wanted: &HashSet<i64>, known: &[(String, P)], photos: &Path, out: &Path) -> Res<()> {
    const MOST: usize = 5;
    let eyes = Eyes::new(shots);
    let all: Vec<(usize, Vec<(usize, usize)>)> = (0..city.houses.len()).into_par_iter().filter(|h| wanted.contains(&city.houses[*h].id)).filter_map(|h| {
        let mut walls: Vec<Wall> = (0..city.houses[h].walls.len()).map(|k| Wall::of(city, h, k)).filter(|w| w.long() > 4.0).collect();
        walls.sort_by(|a, b| b.long().total_cmp(&a.long()));
        let by: Vec<(usize, Vec<usize>)> = walls.iter().map(|w| (w.nth, choose(city, shots, moves, &eyes, w, MOST).0)).collect();
        // The best photo of every wall first, then the second ones.
        let mut own: Vec<(usize, usize)> = vec![];
        for round in 0..MOST { for (nth, v) in &by { if let Some(i) = v.get(round) { if own.len() < MOST && !own.iter().any(|o| o.0 == *i) { own.push((*i, *nth)) } } } }
        (!own.is_empty()).then_some((h, own))
    }).collect();
    let mut need: Vec<usize> = all.iter().flat_map(|a| a.1.iter().map(|o| o.0)).collect();
    need.sort_unstable();
    need.dedup();
    println!("{} photos of {} houses, {} were asked for", need.len(), all.len(), wanted.len());
    get(shots, &need, photos)?;
    std::fs::create_dir_all(out)?;
    let done: Vec<(String, Vec<Value>)> = all.par_iter().filter_map(|(h, own)| {
        let own: Vec<(usize, usize, RgbImage)> = own.iter().filter_map(|(i, k)| Some((*i, *k, open(photos, &shots[*i])?))).collect();
        if own.is_empty() { return None }
        let (mut plan, dot) = picture(city, *h, 60.0);
        for (n, (i, k, _)) in own.iter().enumerate() {
            let (s, w) = (&shots[*i], Wall::of(city, *h, *k));
            let (a, b) = (dot(s.at), dot(mix(w.a, w.b, 0.5)));
            for t in 0..200 { if t % 8 < 4 { line(&mut plan, a.0 + (b.0 - a.0) * t / 200, a.1 + (b.1 - a.1) * t / 200, 0.8, [255, 200, 60]) } }
            for x in -4..=4 { for y in -4..=4 { line(&mut plan, a.0 + x, a.1 + y, 1.0, [255, 200, 60]) } }
            write(&mut plan, a.0 + 8, a.1 - 7, n as i64 + 1);
        }
        let mut shown: Vec<RgbImage> = own.iter().map(|(i, k, p)| whole(city, &shots[*i], p, &Wall::of(city, *h, *k), 660)).collect();
        for (n, p) in shown.iter_mut().enumerate() { for x in 0..34 { for y in 0..30 { line(p, x, y, 1.0, [0, 0, 0]) } } write(p, 10, 8, n as i64 + 1) }
        shown.push(plan);
        let name = format!("c{}", city.houses[*h].id);
        let mut file = std::io::BufWriter::new(std::fs::File::create(out.join(format!("{name}.jpg"))).ok()?);
        image::codecs::jpeg::JpegEncoder::new_with_quality(&mut file, 86).encode_image(&stack(&shown, if shown.len() > 4 { 3 } else { 2 })).ok()?;
        let year = |s: &Shot| 1970 + s.time / 31_556_952;
        let from: Vec<Value> = own.iter().map(|(i, ..)| json!([shots[*i].id, shots[*i].who, year(&shots[*i])])).collect();
        let (mut task, sheets) = facts(city, streets, *h, &from);
        task["photos"] = own.iter().enumerate().map(|(n, (i, k, _))| json!({"nth": n + 1, "year": year(&shots[*i]), "fit": (moves[*i].fit * 100.0).round() / 100.0, "red": format!("c{}_{}", city.houses[*h].id, city.houses[*h].nth[*k])})).collect();
        // A whole drive can lie 100 m off along its street, and then every photo shows the wrong house: a famous building in the photo gives it away.
        let r = &city.houses[*h].rings[0];
        let mid = r.iter().fold([0.0; 2], |s, p| [s[0] + p[0] / r.len() as f64, s[1] + p[1] / r.len() as f64]);
        let mut by: Vec<(f64, &(String, P))> = known.iter().map(|k| (dist(k.1, mid), k)).filter(|k| k.0 < 220.0).collect();
        by.sort_by(|a, b| a.0.total_cmp(&b.0));
        task["known"] = by.iter().take(5).map(|(_, k)| json!({"name": k.0, "metres_east": (k.1[0] - mid[0]).round(), "metres_north": (k.1[1] - mid[1]).round()})).collect();
        Some((task.to_string(), sheets))
    }).collect();
    std::fs::write(out.join("tasks.jsonl"), done.iter().map(|l| l.0.clone() + "\n").collect::<String>())?;
    std::fs::write(out.join("sheets.jsonl"), done.iter().flat_map(|l| &l.1).map(|l| l.to_string() + "\n").collect::<String>())?;
    println!("{} sheets", done.len());
    Ok(())
}
