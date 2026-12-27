//! Checks readings (mapdata/fronts/README.md) before the city is built from them: known sheets, known words, sizes that can be.
use crate::Res;
use serde_json::Value;
use std::collections::{BTreeMap, HashMap, HashSet};

const WORDS: [(&str, &str, &str); 19] = [
    ("", "see", "good part no gone"), ("", "style", "oilboom stalin soviet new yard oldcity glass other"),
    ("open", "of", "win1 win2 win3 wintall wide small cellar windoor door doorsteel doorglass gate garage passage shop shopdoor shut blind"),
    ("bay", "of", "square slant round back"), ("corner", "of", "round cut"), ("corner", "side", "left right"), ("crown", "of", "tower gable teeth floor"),
    ("crown", "shape", "square eight round point step"), ("crown", "cap", "dome onion cone flat"),
    ("open", "frame", "white brown dark green blue grey"), ("open", "top", "flat round segment point"), ("open", "trim", "none plain ears hood pediment arch key"),
    ("bal", "of", "iron stone solid glazed tin wood glass"), ("line", "of", "band cornice dentil bracket parapet balustrade canopy ledge"), ("post", "of", "pilaster fluted column quoin pipe"),
    ("post", "cap", "plain ionic leaf"), ("awn", "of", "flat barrel stripe"), ("more", "0", "cooler dish gas lamp flag meter cables medallion mask relief plaque camera statue mosaic mural flowers clock dormer"),
    ("front", "0", "tree palm cypress hedge bench lamp kiosk steps fence bollard planter cafe")];
const SKINS: &str = "stone rustic plaster brick tile granite panel glass metal wood";

/// What is wrong with a piece that sticks out or lies back, on a wall from `l` to `r`, from the ground `g` to the eave `e`.
fn bay(o: &Value, (l, r, g, e): (f64, f64, f64, f64)) -> Option<String> {
    let num = |x: &Value| x.as_f64();
    let xs: Vec<f64> = o["x"].as_array().into_iter().flatten().filter_map(num).collect();
    let [Some(w), Some(z), Some(h), Some(d)] = ["w", "z", "h", "d"].map(|k| num(&o[k])) else { return Some("a bay needs x as a list, and w, z, h, d".into()) };
    if xs.is_empty() || o["of"].is_null() || !(o["skin"].is_null() || o["skin"].as_str().is_some_and(|s| SKINS.split(' ').any(|k| k == s))) { return Some(format!("a bay needs x as a list, a word for of, and a skin from: {SKINS}")) }
    if !(0.6..60.0).contains(&w) || !(0.5..90.0).contains(&h) || !(0.15..6.0).contains(&d) || z < g - 1.0 || z + h > e + 4.0 { return Some(format!("a bay {w} x {h}, {d} deep at height {z} does not fit between ground {g} and eave {e}")) }
    xs.iter().any(|x| x - w / 2.0 < l - 0.6 || x + w / 2.0 > r + 0.6).then(|| format!("a bay {w} wide at {xs:?} lies outside {l} to {r}"))
}

/// What is wrong with a thing above the eave.
fn crown(o: &Value, (l, r): (f64, f64)) -> Option<String> {
    let [Some(x), Some(w), Some(h)] = ["x", "w", "h"].map(|k| o[k].as_f64()) else { return Some("a crown needs x, w and h as numbers".into()) };
    if o["of"].is_null() || !(0.6..80.0).contains(&w) || !(0.3..30.0).contains(&h) || x < l - 0.6 || x > r + 0.6 { return Some(format!("a crown {} {w} x {h} at {x} does not fit on {l} to {r}", o["of"])) }
    None
}

/// Checks the second look at walls (mapdata/fronts/SHAPES.md) against the first readings.
pub fn shapes(read: &str, files: &[String]) -> Res<()> {
    let mut walls: HashMap<String, Vec<[f64; 4]>> = HashMap::new();
    for f in std::fs::read_dir(read)? { for l in std::fs::read_to_string(f?.path())?.lines() {
        let Ok(v) = serde_json::from_str::<Value>(l) else { continue };
        if let [Some(l), Some(r), Some(g), Some(e)] = ["left", "right", "ground", "eave"].map(|k| v[k].as_f64()) { walls.entry(v["wall"].as_str().unwrap_or("").into()).or_default().push([l, r, g, e]) }
    } }
    let (mut bad, mut lines, mut bays, mut corners, mut crowns, mut things) = (0, 0, 0, 0, 0, 0);
    for f in files { for (n, l) in std::fs::read_to_string(f)?.lines().enumerate().filter(|l| !l.1.trim().is_empty()) {
        lines += 1;
        let mut say = |s: String| { bad += 1; if bad <= 40 { println!("{f}:{}: {s}", n + 1) } };
        let v: Value = match serde_json::from_str(l) { Ok(v) => v, Err(e) => { say(format!("not JSON: {e}")); continue } };
        let Some(on) = walls.get(v["wall"].as_str().unwrap_or("")) else { say(format!("no reading of a wall called {}", v["wall"])); continue };
        for (list, key, words) in WORDS.iter().filter(|w| matches!(w.0, "bay" | "corner" | "crown" | "more")) {
            for o in v[*list].as_array().into_iter().flatten() { let x = if *key == "0" { &o[0] } else { &o[*key] }; if !(x.is_null() && matches!(*key, "shape" | "cap")) && !x.as_str().is_some_and(|w| words.split(' ').any(|k| k == w)) { say(format!("{list}.{key}: {x} is not one of: {words}")) } }
        }
        for o in v["crown"].as_array().into_iter().flatten() { crowns += 1; let all: Vec<_> = on.iter().map(|w| crown(o, (w[0], w[1]))).collect(); if all.iter().all(|m| m.is_some()) { say(all[0].clone().unwrap()) } }
        for o in v["bay"].as_array().into_iter().flatten() { bays += o["x"].as_array().map_or(0, |x| x.len()); let all: Vec<_> = on.iter().map(|w| bay(o, (w[0], w[1], w[2], w[3]))).collect(); if all.iter().all(|m| m.is_some()) { say(all[0].clone().unwrap()) } }
        corners += v["corner"].as_array().map_or(0, |x| x.len());
        things += v["more"].as_array().map_or(0, |x| x.len());
    } }
    println!("{lines} walls looked at again: {bays} bays, {corners} corners, {crowns} towers and gables, {things} other things");
    println!("{}", if bad == 0 { "READINGS OK".into() } else { format!("READINGS FAILED: {bad} mistakes") });
    if bad == 0 { Ok(()) } else { Err("mistakes in the readings".into()) }
}

pub fn check(sheets: &str, files: &[String]) -> Res<()> {
    // The walls of houses from Wikimedia stand in a list of their own beside it.
    let more = std::fs::read_to_string(std::path::Path::new(sheets).with_file_name("commons.jsonl")).unwrap_or_default();
    let (mut known, mut place) = (HashMap::<String, (f64, f64)>::new(), HashMap::<String, [Value; 2]>::new());
    for s in (std::fs::read_to_string(sheets)? + &more).lines().filter_map(|l| serde_json::from_str::<Value>(l).ok()) {
        let name = s["sheet"].as_str().unwrap_or("").to_string();
        // Two walls of one name: the reading of one would lie on the other.
        if place.insert(name.clone(), [s["a"].clone(), s["b"].clone()]).is_some_and(|p| p != [s["a"].clone(), s["b"].clone()]) { return Err(format!("two walls are called {name}").into()) }
        known.insert(name, (s["from"].as_f64().unwrap_or(0.0), s["to"].as_f64().unwrap_or(0.0)));
    }
    let (mut bad, mut see, mut had) = (0, BTreeMap::<String, usize>::new(), HashSet::new());
    let (mut lines, mut openings) = (0, 0);
    for f in files { for (n, l) in std::fs::read_to_string(f)?.lines().enumerate().filter(|l| !l.1.trim().is_empty()) {
        lines += 1;
        let mut say = |s: String| { bad += 1; if bad <= 40 { println!("{f}:{}: {s}", n + 1) } };
        let v: Value = match serde_json::from_str(l) { Ok(v) => v, Err(e) => { say(format!("not JSON: {e}")); continue } };
        let name = v["wall"].as_str().unwrap_or("");
        let Some((from, to)) = known.get(name) else { say(format!("no sheet called '{name}'")); continue };
        had.insert(name.to_string());
        let what = v["see"].as_str().unwrap_or("");
        *see.entry(what.to_string()).or_default() += 1;
        let word = |x: &Value, words: &str| x.is_null() || x.as_str().is_some_and(|w| words.split(' ').any(|k| k == w));
        for (list, key, words) in WORDS {
            if list.is_empty() { if !word(&v[key], words) { say(format!("{key}: {} is not one of: {words}", v[key])) } continue }
            for o in v[list].as_array().into_iter().flatten() { let x = if key == "0" { &o[0] } else { &o[key] }; if !word(x, words) { say(format!("{list}.{key}: {x} is not one of: {words}")) } }
        }
        if matches!(what, "no" | "gone") { continue }
        let num = |x: &Value| x.as_f64();
        let (Some(l), Some(r), Some(g), Some(e)) = (num(&v["left"]), num(&v["right"]), num(&v["ground"]), num(&v["eave"])) else { say("left, right, ground and eave have to be numbers".into()); continue };
        if r - l < 1.0 || l < from - 3.0 || r > to + 3.0 { say(format!("left {l} and right {r} do not fit the piece {from:.1} to {to:.1}")) }
        if !(2.0..130.0).contains(&(e - g)) { say(format!("a wall {:.1} m high?", e - g)) }
        let skins: Vec<&Value> = v["skin"].as_array().into_iter().flatten().collect();
        if skins.is_empty() { say("no skin".into()) }
        for s in skins { if !word(&s[0], SKINS) || !s[1].as_str().is_some_and(|c| c.len() == 7 && c.starts_with('#')) || num(&s[2]).is_none() || num(&s[3]).is_none() { say(format!("skin {s} should be [word, \"#rrggbb\", from, to] with one of: {SKINS}")) } }
        for o in v["post"].as_array().into_iter().flatten() {
            if !o["x"].is_array() || !["from", "to", "w"].iter().all(|k| o[*k].is_number()) { say(format!("post {}: needs x as a list, and from, to (heights) and w", o["of"])) }
        }
        for o in v["corner"].as_array().into_iter().flatten() { if !o["w"].is_number() || !o["of"].is_string() || !o["side"].is_string() { say("corner: needs of, side and w".into()) } }
        for o in v["crown"].as_array().into_iter().flatten() { if let Some(m) = crown(o, (l, r)) { say(m) } }
        for o in v["bay"].as_array().into_iter().flatten() { if let Some(m) = bay(o, (l, r, g, e)) { say(m) } }
        let mut n = 0;
        for o in v["open"].as_array().into_iter().flatten() {
            let xs: Vec<f64> = o["x"].as_array().into_iter().flatten().filter_map(num).collect();
            n += xs.len();
            if xs.is_empty() || num(&o["z"]).is_none() || num(&o["w"]).is_none() || num(&o["h"]).is_none() { say(format!("{} needs x as a list, and z, w, h", o["of"])); continue }
            let (z, w, h) = (num(&o["z"]).unwrap(), num(&o["w"]).unwrap(), num(&o["h"]).unwrap());
            if !(0.3..14.0).contains(&w) || !(0.3..10.0).contains(&h) || z < g - 1.0 || z + h > e + 0.3 { say(format!("{} {w} x {h} at height {z} does not fit between ground {g} and eave {e}", o["of"])) }
            let mut s = xs.clone();
            s.sort_by(f64::total_cmp);
            if s.windows(2).any(|p| p[1] - p[0] < w * 0.98) { say(format!("{} {w} wide stand closer than that: {s:?}", o["of"])) }
            if s[0] < l - 0.6 || s[s.len() - 1] > r + 0.6 { say(format!("{} at {s:?} lies outside {l} to {r}", o["of"])) }
        }
        openings += n;
        if n == 0 && (e - g) * (r - l) > 60.0 && v["note"].as_str().unwrap_or("").is_empty() { say("a big wall without any window: say why in note".into()) }
    } }
    println!("{lines} readings of {} sheets, {openings} openings; {}", had.len(), see.iter().map(|(k, n)| format!("{k} {n}")).collect::<Vec<_>>().join(", "));
    println!("{}", if bad == 0 { "READINGS OK".into() } else { format!("READINGS FAILED: {bad} mistakes") });
    if bad == 0 { Ok(()) } else { Err("mistakes in the readings".into()) }
}

const ROADS: [(&str, &str, &str); 14] = [
    ("", "see", "good part no"), ("", "road_is", "asphalt setts slabs concrete earth"), ("lines", "of", "dash solid double edge"), ("lines", "colour", "white yellow"),
    ("zebra", "colour", "white yellow"), ("arrow", "of", "ahead left right aheadleft aheadright uturn bus bike text"), ("hatch", "colour", "white yellow"), ("lid", "0", "round square drain"),
    ("walk", "side", "left right"), ("walk", "of", "granite slab brick check waves hexagon setts tar earth concrete"), ("walk", "kerb_is", "flat low normal high"),
    ("strip", "of", "grass hedge earth flowers island tiles rail track wall"), ("parked", "how", "along slant across onwalk"),
    ("stand", "0", "tree palm pine bush lamp sign light post bin bench planter kiosk pole stop barrier")];

/// Checks readings of streets (mapdata/roads/README.md).
pub fn roads(sheets: &str, files: &[String]) -> Res<()> {
    let known: HashMap<String, (f64, f64)> = std::fs::read_to_string(sheets)?.lines().filter_map(|l| serde_json::from_str::<Value>(l).ok())
        .map(|s| (s["sheet"].as_str().unwrap_or("").to_string(), (s["long"].as_f64().unwrap_or(0.0), s["map_wide"].as_f64().unwrap_or(0.0)))).collect();
    let (mut bad, mut see, mut had, mut lines) = (0, BTreeMap::<String, usize>::new(), HashSet::new(), 0);
    let mut count = BTreeMap::<&str, usize>::new();
    // One number, or up to five spread evenly along the piece.
    let nums = |x: &Value| -> Option<Vec<f64>> { if let Some(n) = x.as_f64() { return Some(vec![n]) } x.as_array().filter(|a| (1..=5).contains(&a.len()))?.iter().map(|n| n.as_f64()).collect() };
    let pair = |x: &Value| -> Option<(f64, f64)> { let v = nums(x)?; (v.len() == 2 && v[1] > v[0]).then(|| (v[0], v[1])) };
    let colour = |x: &Value| x.is_null() || x.as_str().is_some_and(|c| c.len() == 7 && c.starts_with('#') && c[1..].chars().all(|c| c.is_ascii_hexdigit()));
    for f in files { for (n, l) in std::fs::read_to_string(f)?.lines().enumerate().filter(|l| !l.1.trim().is_empty()) {
        lines += 1;
        let mut say = |s: String| { bad += 1; if bad <= 40 { println!("{f}:{}: {s}", n + 1) } };
        let v: Value = match serde_json::from_str(l) { Ok(v) => v, Err(e) => { say(format!("not JSON: {e}")); continue } };
        let name = v["road"].as_str().unwrap_or("");
        let Some((long, wide)) = known.get(name) else { say(format!("no sheet called '{name}'")); continue };
        if !had.insert(name.to_string()) { say(format!("{name} is there twice")) }
        let what = v["see"].as_str().unwrap_or("");
        if what.is_empty() { say("see is missing".into()) }
        *see.entry(what.to_string()).or_default() += 1;
        let word = |x: &Value, words: &str| x.is_null() || x.as_str().is_some_and(|w| words.split(' ').any(|k| k == w));
        for (list, key, words) in ROADS {
            if list.is_empty() { if !word(&v[key], words) { say(format!("{key}: {} is not one of: {words}", v[key])) } continue }
            for o in v[list].as_array().into_iter().flatten() { let x = if key == "0" { &o[0] } else { &o[key] }; if !word(x, words) || (key != "colour" && key != "kerb_is" && x.is_null()) { say(format!("{list}.{key}: {x} is not one of: {words}")) } }
        }
        let side = wide / 2.0 + 9.0;
        let (on, beside) = (|s: f64| (-3.0..=long + 3.0).contains(&s), |o: f64| o.abs() <= side);
        let (left, right) = (nums(&v["left"]), nums(&v["right"]));
        for (k, x) in [("left", &left), ("right", &right)] { match x { None if !v[k].is_null() => say(format!("{k} should be a number or a list of two to five")), Some(x) if x.iter().any(|o| !beside(*o)) => say(format!("{k} {x:?} lies outside the sheet")), _ => {} } }
        if let (Some(a), Some(b)) = (&left, &right) {
            let at = |v: &Vec<f64>, t: f64| { let k = t * (v.len() - 1) as f64; let i = (k as usize).min(v.len().saturating_sub(2)); if v.len() == 1 { v[0] } else { v[i] + (v[i + 1] - v[i]) * (k - i as f64) } };
            for t in [0.0, 0.5, 1.0] { let w = at(b, t) - at(a, t); if !(2.2..34.0).contains(&w) { say(format!("the road is {w:.1} m wide?")) } }
            *count.entry("both kerbs").or_default() += 1;
        }
        if !colour(&v["tone"]) { say("tone should be \"#rrggbb\"".into()) }
        for o in v["lines"].as_array().into_iter().flatten() {
            *count.entry("lines").or_default() += 1;
            if nums(&o["o"]).is_none_or(|x| x.iter().any(|o| !beside(*o))) { say(format!("line at {} is not on the sheet", o["o"])) }
            if !o["dash"].is_null() && !nums(&o["dash"]).is_some_and(|d| d.len() == 2 && d.iter().all(|d| (0.2..16.0).contains(d))) { say(format!("dash {} should be [painted, gap]", o["dash"])) }
        }
        for (k, least, most) in [("zebra", 1.2, 12.0), ("hatch", 0.3, 40.0), ("patch", 0.3, 40.0)] { for o in v[k].as_array().into_iter().flatten() {
            *count.entry(k).or_default() += 1;
            match (pair(&o["s"]), pair(&o["o"])) { (Some(s), Some(p)) if (least..most).contains(&(s.1 - s.0)) && on(s.0) && on(s.1) && beside(p.0) && beside(p.1) => {}, _ => say(format!("{k} needs s and o as [from, to] on the sheet: {o}")) }
        } }
        for o in v["stop"].as_array().into_iter().flatten() { *count.entry("stop").or_default() += 1; if !o["s"].as_f64().is_some_and(on) || pair(&o["o"]).is_none() { say(format!("stop needs s, and o as [from, to]: {o}")) } }
        for o in v["arrow"].as_array().into_iter().flatten() { *count.entry("arrow").or_default() += 1; if !o["s"].as_f64().is_some_and(on) || !o["o"].as_f64().is_some_and(beside) || !matches!(o["way"].as_i64(), Some(1 | -1)) { say(format!("arrow needs s, o and way 1 or -1: {o}")) } }
        for o in v["hump"].as_array().into_iter().flatten() { if !o["s"].as_f64().is_some_and(on) { say(format!("hump needs s: {o}")) } }
        for k in ["lid", "stand"] { for o in v[k].as_array().into_iter().flatten() { *count.entry(k).or_default() += 1; if !o[1].as_f64().is_some_and(on) || !o[2].as_f64().is_some_and(beside) { say(format!("{k} should be [word, s, o] on the sheet: {o}")) } } }
        for o in v["walk"].as_array().into_iter().flatten() {
            *count.entry("walk").or_default() += 1;
            if !o["w"].is_null() && !o["w"].as_f64().is_some_and(|w| (0.3..25.0).contains(&w)) { say(format!("walk {} m wide?", o["w"])) }
            let c = &o["colour"];
            if !(colour(c) || c.as_array().is_some_and(|a| a.len() == 2 && a.iter().all(colour))) { say(format!("walk colour {c} should be \"#rrggbb\" or two of them")) }
        }
        for o in v["strip"].as_array().into_iter().flatten() { if pair(&o["o"]).is_none() { say(format!("strip needs o as [from, to]: {o}")) } }
    } }
    println!("{lines} readings of {} street pieces; {}; {}", had.len(), see.iter().map(|(k, n)| format!("{k} {n}")).collect::<Vec<_>>().join(", "), count.iter().map(|(k, n)| format!("{n} {k}")).collect::<Vec<_>>().join(", "));
    println!("{}", if bad == 0 { "READINGS OK".into() } else { format!("READINGS FAILED: {bad} mistakes") });
    if bad == 0 { Ok(()) } else { Err("mistakes in the readings".into()) }
}
