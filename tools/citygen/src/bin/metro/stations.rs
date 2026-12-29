//! The 27 stations: the ones that are built bring their own file, the others get a plain platform at the place and depth of the list.
use crate::plan::{add, left, P};
use serde_json::Value;

/// From the floor of the platform down to the top of the rail (metro/track.json).
pub const RAIL: f64 = 1.1;
/// The station whose hall stands in for the ones nobody has built yet.
pub const PLAIN: &str = "metro-genclik";
/// What of it says its name, or where its trains go.
const NAMED: [&str; 5] = ["GenclikName", "GenclikTrains", "GenclikTrains2", "GenclikExit", "LineMap"];
/// How far tunnel and rails go on behind each end of the platform.
const BEHIND: f64 = 21.0;
/// From the middle of the platform to the nose of a train of five cars that stands in its middle.
pub const NOSE: f64 = 50.633;

#[derive(Clone)]
pub struct Station {
    pub name: String,
    pub line: String,
    /// The folder of its own file, if somebody built it.
    pub built: Option<String>,
    /// In the open: where its stairs come down to the street.
    pub feet: Vec<P>,
    /// Where x = 0, y = 0 lies, and which way +x looks.
    pub at: P,
    pub x: P,
    pub length: f64,
    /// Half of the way between both tracks; 0: one track, the platform beside it.
    pub half: f64,
    /// Where the laid tracks stop, along x.
    pub ends: [f64; 2],
    /// The kind of tunnel its own ends have, and the kind the line goes on with.
    pub kind: String,
    pub tunnel: String,
    /// The floor of the platform.
    pub z: f64,
    /// The height is known, so the line has to come to it. A built station whose depth is a guess goes up or down as a whole.
    pub sure: bool,
    /// In the open: over the ground.
    pub open: bool,
    /// Its own file counts from here to the left of the line: a station with one track lies beside it. Metres.
    pub aside: f64,
    pub before: Option<String>,
    pub after: Option<String>,
    /// Shift of the platform that the line asked for.
    pub moved: f64,
}

fn heading(turn: f64) -> P { let t = turn.to_radians(); [t.sin(), t.cos()] }

impl Station {
    pub fn spot(&self, x: f64, y: f64) -> P { add(add(self.at, self.x, x), left(self.x), y) }
    pub fn turn(&self) -> f64 { self.x[0].atan2(self.x[1]).to_degrees().rem_euclid(360.0) }
}

pub fn read(repo: &str, to_m: &dyn Fn(f64, f64) -> P, ground: &dyn Fn(P) -> f64, has: &dyn Fn(P) -> bool) -> Vec<Station> {
    let load = |f: &std::path::Path| -> Value { serde_json::from_slice(&std::fs::read(f).unwrap_or_else(|e| panic!("{}: {e}", f.display()))).unwrap_or_else(|e| panic!("{}: {e}", f.display())) };
    let repo = std::path::Path::new(repo);
    let mut own: Vec<(String, Value)> = std::fs::read_dir(repo).expect("the repo of the buildings").map(|d| d.unwrap()).filter(|d| d.path().join("station.json").exists())
        .map(|d| (d.file_name().to_string_lossy().to_string(), load(&d.path().join("station.json")))).collect();
    own.sort_by(|a, b| a.0.cmp(&b.0));
    let list = load(&repo.join("metro-list/stations.json"));
    let f = |v: &Value, n: &str| v[n].as_f64().unwrap_or_else(|| panic!("{n} is no number: {v}"));
    let all: Vec<Station> = list["stations"].as_array().expect("stations").iter().map(|s| {
        let text = |n: &str| s[n].as_str().map(str::to_string);
        let (name, line) = (text("name").unwrap(), text("line").unwrap());
        let (before, after) = (text("before"), text("after"));
        let depth = f(&s["depth"], "value");
        // A house in the open needs ground under it, and a line that comes up to it: until then it lies below and looks like PLAIN.
        let there = |o: &Value| o["tracks"].as_array().is_none_or(|t| t.len() == 2) || !LATER.contains(&name.as_str()) && has(to_m(f(&o["map"], "lat"), f(&o["map"], "lon")));
        if let Some((folder, o)) = own.iter().find(|o| o.1["name"] == name.as_str() && there(&o.1)) {
            let m = &o["map"];
            let (at, x) = (to_m(f(m, "lat"), f(m, "lon")), heading(f(m, "turn")));
            let tracks = o["tracks"].as_array().expect("tracks");
            let y: Vec<f64> = tracks.iter().map(|t| f(t, "y")).collect();
            // Bakmil has one track, beside its platform in the open: there the line counts from the track.
            let single = y.len() == 1;
            assert!(single || y.len() == 2 && (y[0] + y[1]).abs() < 0.01, "{name}: its tracks do not lie on both sides of the middle: {y:?}");
            let aside = if single { -y[0] } else { 0.0 };
            let at = add(add(at, left(x), -aside), x, SLID.iter().find(|m| m.0 == name).map_or(0.0, |m| m.1));
            let e: Vec<f64> = tracks.iter().flat_map(|t| t["ends"].as_array().unwrap().iter().map(|e| f(e, "x"))).collect();
            let ends = [e.iter().copied().fold(f64::MAX, f64::min), e.iter().copied().fold(f64::MIN, f64::max)];
            assert!(e.iter().all(|x| (x - ends[0]).abs() < 0.001 || (x - ends[1]).abs() < 0.001), "{name}: the tracks do not end beside each other: {e:?}");
            let length = f(o, "length");
            let mut st = Station { name, line, built: Some(folder.clone()), feet: vec![], at, x, length, half: if single { 0.0 } else { y[0].abs() }, ends, kind: tracks[0]["ends"][0]["kind"].as_str().unwrap().into(), tunnel: tracks[0]["ends"][0]["kind"].as_str().unwrap().into(), z: 0.0, sure: s["depth"]["sure"] != "guess", open: single, aside, before, after, moved: 0.0 };
            // A hall that is level with the street hangs from its doors, one below it from the street over the platform.
            st.z = match m["street_over_platform"].as_f64() {
                Some(up) => {
                    // In the open the street is where its stairs end.
                    let feet: Vec<P> = o["street"]["stairs"].as_array().into_iter().flatten().map(|q| st.spot(q[0].as_f64().unwrap(), q[1].as_f64().unwrap() + aside)).collect();
                    let feet = if single && !feet.is_empty() { st.feet = feet.clone(); feet } else { vec![st.spot(length / 2.0, 0.0)] };
                    feet.iter().map(|&q| ground(q)).sum::<f64>() / feet.len() as f64 - up
                }
                None => {
                    let d: Vec<f64> = o["doors"].as_array().unwrap().iter().filter(|d| d["name"].as_str().unwrap().starts_with("street")).map(|d| ground(st.spot(f(d, "x"), f(d, "y"))) - f(d, "z")).collect();
                    assert!(!d.is_empty(), "{}: no door to the street", st.name);
                    d.iter().sum::<f64>() / d.len() as f64
                }
            };
            return st;
        }
        let m = &s["platform_middle"];
        let x = heading(f(m, "turn"));
        // Xocəsən stands in the open too, but past the edge of the ground: until the map grows it lies below, like the others.
        let open = depth < 0.0;
        let mid = to_m(f(m, "lat"), f(m, "lon"));
        let depth = if depth == 0.0 { 12.0 } else { depth };
        // Until somebody builds it, it looks like the station PLAIN from inside: same platform, same tracks.
        let length = 102.0;
        Station { name, built: None, feet: vec![], at: add(mid, x, -length / 2.0), x, length, half: if open { 0.0 } else { 5.65 }, ends: [-BEHIND, length + BEHIND],
            kind: if open { "open" } else { "box" }.into(), tunnel: if open { "open" } else if line == "purple" { "ribs" } else if depth > 20.0 { "round" } else { "box" }.into(),
            z: ground(mid) - depth, sure: s["depth"]["sure"] != "guess", open, aside: 0.0, before, after, moved: 0.0, line }
    }).collect();
    for (folder, o) in &own { 
        assert!(all.iter().any(|s| o["name"] == s.name.as_str()), "{folder}: no station of the list is called {}", o["name"]);
        if !all.iter().any(|s| s.built.as_ref() == Some(folder)) { println!("{} waits for the ground: it stands in the open, past the edge of the map", o["name"].as_str().unwrap()) }
    }
    all
}

/// What stands inside: the pieces, where people wait and sit, doors and escalators, in the axes of the station as its own file has them.
pub fn inside(repo: &str, s: &Station) -> Value {
    if s.open && s.built.is_none() { return serde_json::json!({"pieces": [], "waiting": [], "benches": [], "doors": [], "escalators": []}) }
    let folder = s.built.as_deref().unwrap_or(PLAIN);
    let file: Value = serde_json::from_slice(&std::fs::read(format!("{repo}/{folder}/station.json")).unwrap()).unwrap();
    let mut out = serde_json::Map::new();
    for k in ["waiting", "benches", "doors", "escalators", "lights"] { if let Some(v) = file.get(k) { out.insert(k.into(), v.clone()); } }
    // Every tunnel goes on now, so the black walls at the ends go. A piece is a name, a place and a turn.
    let list: Vec<Value> = file["pieces"].as_array().expect("pieces").iter().filter(|p| { let n = p["name"].as_str().unwrap(); !["TunnelEnd", "TunnelRibEnd", "TunnelBoxEnd"].contains(&n) && (s.built.is_some() || !NAMED.contains(&n)) })
        .map(|p| serde_json::json!([p["name"], p["x"], p["y"], p["z"], p["turn"]])).collect();
    out.insert("pieces".into(), Value::Array(list));
    if s.aside != 0.0 {
        let push = |v: &mut Value| *v = (v.as_f64().expect("a place") + s.aside).into();
        for p in out["pieces"].as_array_mut().unwrap() { push(&mut p[2]) }
        for k in ["waiting", "benches", "doors", "lights"] { for p in out.get_mut(k).and_then(Value::as_array_mut).into_iter().flatten() { if p["at"].is_array() { push(&mut p["at"][1]) } else { push(&mut p["y"]) } } }
    }
    Value::Object(out)
}

/// What the game has to know of every piece: size, what one bumps into, slopes one walks on, lamps.
/// A ticket gate is a post and beside it a leaf across the lane: the side of the leaf, 1 or -1.
fn leaf(p: &Value) -> Option<f64> {
    let name = p["name"].as_str()?;
    let hit = p["hit"].as_array()?;
    if !(name.contains("Turnstile") || name.contains("Gate")) || hit.len() != 2 { return None }
    let at = |k: usize| hit[k]["middle"][0].as_f64().unwrap();
    (at(0).abs() < 0.05 && at(1).abs() > 0.2).then(|| at(1).signum())
}

pub fn parts(repo: &str) -> serde_json::Map<String, Value> {
    let mut all = serde_json::Map::new();
    let mut folders: Vec<_> = std::fs::read_dir(repo).unwrap().map(|d| d.unwrap().file_name().to_string_lossy().to_string()).filter(|n| n == "metro" || n.starts_with("metro-")).collect();
    folders.sort();
    for d in folders {
        if !(std::path::Path::new(&format!("{repo}/{d}/station.json")).exists() || d == "metro-train") { continue }
        let list: Value = serde_json::from_slice(&std::fs::read(format!("{repo}/{d}/pieces.json")).unwrap()).unwrap();
        for p in list.as_array().expect("a list of pieces") {
            let mut o = serde_json::Map::new();
            for k in ["size", "hit", "ramps", "lights", "step", "path", "lanes"] { if let Some(v) = p.get(k) { if v.as_array().is_none_or(|a| !a.is_empty()) { o.insert(k.into(), v.clone()); } } }
            if let Some(side) = leaf(p) {
                // The post keeps a small core to bump into: the lanes are 48 to 60 cm wide, narrower where the gates stand in a bow, and he is 60. The leaf gives way.
                o["hit"].as_array_mut().unwrap().truncate(1);
                o["hit"][0]["size"][0] = 0.06.into();
                o["hit"][0]["size"][1] = 0.3.into();
                o.insert("leaf".into(), side.into());
            }
            assert!(all.insert(p["name"].as_str().unwrap().into(), Value::Object(o)).is_none(), "two pieces are called {}", p["name"]);
        }
    }
    all
}

/// Stations in the open to which no line can come up yet.
const LATER: [&str; 1] = ["Xocəsən"];
/// Stations put a few metres along their own track, because another one stands in the same place. Both places are guesses of the list. The hall in the south of Memar Əcəmi
/// lay across the upper stairs of Memar Əcəmi-2.
const SLID: [(&str, f64); 1] = [("Memar Əcəmi", 11.0)];

/// Do two stations stand in each other? Everything one bumps into of the one against that of the other.
pub fn apart(st: &[Station], insides: &[Value], parts: &serde_json::Map<String, Value>) -> Vec<String> {
    type Block = ([P; 4], [f64; 2], String);
    let n = |v: &Value| v.as_f64().unwrap_or(0.0);
    let blocks: Vec<Vec<Block>> = st.iter().zip(insides).map(|(s, inside)| {
        if s.built.is_none() { return vec![] }
        inside["pieces"].as_array().unwrap().iter().flat_map(|p| {
            let (name, a) = (p[0].as_str().unwrap(), n(&p[4]).to_radians());
            parts[name]["hit"].as_array().into_iter().flatten().map(move |h| {
                let (m, q) = (&h["middle"], &h["size"]);
                let ring = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)].map(|(i, j)| {
                    let (u, v) = (n(&m[0]) + i * n(&q[0]) / 2.0, n(&m[1]) + j * n(&q[1]) / 2.0);
                    s.spot(n(&p[1]) + u * a.cos() - v * a.sin(), n(&p[2]) + u * a.sin() + v * a.cos())
                });
                let z = s.z + n(&p[3]) + n(&m[2]);
                (ring, [z - n(&q[2]) / 2.0, z + n(&q[2]) / 2.0], name.to_string())
            }).collect::<Vec<_>>()
        }).collect()
    }).collect();
    let mut wrong = vec![];
    for i in 0..st.len() { for k in i + 1..st.len() {
        if crate::plan::dist(st[i].at, st[k].at) > 600.0 { continue }
        let met = blocks[i].iter().flat_map(|a| blocks[k].iter().map(move |b| (a, b))).find(|(a, b)| a.1[0] < b.1[1] - 0.05 && b.1[0] < a.1[1] - 0.05 && deep(&a.0, &b.0) > 0.05);
        if let Some((a, b)) = met { wrong.push(format!("{} stands in {}: {} in {}", st[i].name, st[k].name, a.2, b.2)) }
    } }
    wrong
}

/// How far two rectangles lie in each other, below zero when they are apart.
fn deep(a: &[P; 4], b: &[P; 4]) -> f64 {
    [a, b].iter().flat_map(|r| [0, 1].map(|k| [r[k + 1][0] - r[k][0], r[k + 1][1] - r[k][1]])).map(|d| {
        let l = d[0].hypot(d[1]).max(1e-9);
        let over = |r: &[P; 4]| r.iter().map(|p| (-p[0] * d[1] + p[1] * d[0]) / l).fold((f64::MAX, f64::MIN), |m, x| (m.0.min(x), m.1.max(x)));
        let (p, q) = (over(a), over(b));
        p.1.min(q.1) - p.0.max(q.0)
    }).fold(f64::MAX, f64::min)
}

/// Gates in the wall of a house built for it: the station, latitude, longitude, the bearing one walks in towards, and how far from its middle the row of doors reaches to each side. Sahil: `sahil-gate/README.md` of baku-buildings; the others: GATES in `metro-halls/halls.py`.
const STREET: [(&str, f64, f64, f64, f64); 12] = [("Sahil", 40.3717614, 49.8446500, 246.7, 1.6), ("Sahil", 40.3719809, 49.8440810, 156.7, 1.6), ("İçərişəhər", 40.3659201, 49.8315412, 63.1, 3.4),
    ("28 May", 40.3797049, 49.8486351, 339.5, 2.0), ("28 May", 40.3798308, 49.8490751, 339.5, 2.4), ("28 May", 40.3827314, 49.8467942, 341.8, 2.4),
    ("Şah İsmayıl Xətai", 40.3830576, 49.8719542, 350.2, 2.2), ("Şah İsmayıl Xətai", 40.3832673, 49.8720828, 260.2, 2.2),
    ("Nizami", 40.3791068, 49.8300382, 256.7, 1.6), ("Nizami", 40.3791541, 49.8300235, 256.7, 1.6),
    ("Nizami", 40.3792014, 49.8300088, 256.7, 1.6), ("Nizami", 40.3792490, 49.8299941, 256.7, 1.6)];

/// Where one goes in from the city and comes out again: the shut doors in the ways under the street, and for a station without such a way its entrances on the map.
/// Place, height, the way one looks when one goes in (a compass bearing), and which door of the station lies behind.
pub fn gates(repo: &str, st: &[Station], insides: &[Value], to_m: &dyn Fn(f64, f64) -> P, ground: &dyn Fn(P) -> f64, has: &dyn Fn(P) -> bool, houses: &[Vec<P>]) -> Vec<Value> {
    let load = |f: String| -> Value { serde_json::from_slice(&std::fs::read(&f).unwrap_or_else(|e| panic!("{f}: {e}"))).unwrap() };
    let nets = load(format!("{repo}/underpass/places.json"));
    let nets: Vec<&Value> = match &nets { Value::Array(a) => a.iter().collect(), o => o["nets"].as_array().expect("nets").iter().collect() };
    let list = load(format!("{repo}/metro-list/stations.json"));
    let f = |v: &Value| v.as_f64().expect("a number");
    let mut out = vec![];
    for (k, s) in st.iter().enumerate() {
        // In the open the stairs of the platform end in the street: no gate.
        if s.open { continue }
        let doors: Vec<(usize, P)> = insides[k]["doors"].as_array().unwrap().iter().enumerate().filter(|d| d.1["name"].as_str().unwrap().starts_with("street")).map(|(i, d)| (i, s.spot(f(&d["x"]), f(&d["y"])))).collect();
        assert!(!doors.is_empty(), "{}: no door to the street", s.name);
        let mut put = |at: P, z: f64, turn: Option<f64>, wide: f64, spare: bool| { let d = doors.iter().min_by(|a, b| crate::plan::dist(a.1, at).total_cmp(&crate::plan::dist(b.1, at))).unwrap().0; out.push(serde_json::json!({"station": k, "at": [at[0], at[1], z], "wide": wide, "shut": !has(at) || LATER.contains(&s.name.as_str()), "turn": turn, "door": d, "spare": spare})) };
        let mut any = false;
        for n in nets.iter().filter(|n| n["kind"] == "station" && n["name"] == s.name.as_str()) {
            let o = to_m(f(&n["lat"]), f(&n["lon"]));
            let rise: Vec<f64> = n["mouths"].as_array().unwrap().iter().map(|m| ground([o[0] + f(&m["at"][0]), o[1] + f(&m["at"][1])]) - m["z"].as_f64().unwrap_or(0.0)).collect();
            let base = rise.iter().sum::<f64>() / rise.len().max(1) as f64;
            // The hall lies towards +x of the doors.
            for p in n["pieces"].as_array().unwrap().iter().filter(|p| p[0].as_str().unwrap().ends_with("DoorToHall")) { put([o[0] + f(&p[1]), o[1] + f(&p[2])], base + f(&p[3]), Some((90.0 - f(&p[4])).rem_euclid(360.0)), 0.0, false); any = true }
        }
        // Stations whose house in the street is built: the gates of that house.
        for &(_, lat, lon, turn, wide) in STREET.iter().filter(|g| g.0 == s.name) {
            let at = to_m(lat, lon);
            put(at, ground(crate::plan::add(at, [turn.to_radians().sin(), turn.to_radians().cos()], -1.3)), Some(turn), wide, false);
            any = true;
        }
        // The map has no room for some of the ways under the street and leaves them out, and a house may not stand yet. Then the entrances of the map are used, which the game sees for itself.
        let spare = any;
        let own = list["stations"].as_array().unwrap().iter().find(|x| x["name"] == s.name.as_str()).unwrap();
        // Where a photo shows a door in a house, the map may still put the point on the pavement before it (Sahil).
        let before = if own["mouth"].as_str().is_some_and(|m| m.starts_with("a door in a house")) { 20.0 } else { 1.0 };
        for e in own["entrances"].as_array().unwrap() { 
            let drawn = to_m(f(&e["lat"]), f(&e["lon"]));
            let (at, turn) = crate::plan::doorstep(houses, drawn, before).map_or((drawn, None), |(p, turn)| (p, Some(turn)));
            // The ground where he stands, a step before the wall.
            let step = turn.map_or(at, |b: f64| crate::plan::add(at, [b.to_radians().sin(), b.to_radians().cos()], -1.3));
            put(at, ground(step), turn, 0.0, spare);
            any = true;
        }
        assert!(any, "{}: nobody can get in", s.name);
    }
    out
}

/// Where a person in the street finds the way in, for the signs and the marks on the map: the top of each stair, each house with doors, the stairs of a station in the open.
pub fn ways_in(repo: &str, st: &[Station], insides: &[Value], to_m: &dyn Fn(f64, f64) -> P, ground: &dyn Fn(P) -> f64, gates: &[Value]) -> Vec<Value> {
    let nets: Value = serde_json::from_slice(&std::fs::read(format!("{repo}/underpass/places.json")).expect("underpass/places.json")).unwrap();
    let nets: Vec<&Value> = match &nets { Value::Array(a) => a.iter().collect(), o => o["nets"].as_array().expect("nets").iter().collect() };
    let f = |v: &Value| v.as_f64().expect("a number");
    let mut out: Vec<Value> = vec![];
    for (k, s) in st.iter().enumerate() {
        let mut put = |at: P, kind: &str| out.push(serde_json::json!({"station": k, "at": [at[0], at[1], ground(at)], "kind": kind}));
        if s.open {
            // Not at its door: that lies between two stairs, a dozen metres beside both.
            if !s.feet.is_empty() { for q in &s.feet { put(*q, "steps") } continue }
            for d in insides[k]["doors"].as_array().unwrap().iter().filter(|d| d["name"].as_str().unwrap().starts_with("street")) { put(s.spot(f(&d["x"]), f(&d["y"]) + 3.2), "steps") }
            continue
        }
        for n in nets.iter().filter(|n| n["kind"] == "station" && n["name"] == s.name.as_str()) {
            let o = to_m(f(&n["lat"]), f(&n["lon"]));
            for m in n["mouths"].as_array().unwrap() { put([o[0] + f(&m["at"][0]), o[1] + f(&m["at"][1])], "stairs") }
        }
        // Doors side by side in one house are one way in.
        let mut rows: Vec<Vec<P>> = vec![];
        for g in gates.iter().filter(|g| g["station"] == k && f(&g["wide"]) > 0.0 && g["shut"] != true) {
            let at = [f(&g["at"][0]), f(&g["at"][1])];
            match rows.iter_mut().find(|r| r.iter().any(|p| crate::plan::dist(*p, at) < 8.0)) { Some(r) => r.push(at), None => rows.push(vec![at]) }
        }
        for r in rows { put([0, 1].map(|i| r.iter().map(|p| p[i]).sum::<f64>() / r.len() as f64), "doors") }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn a_box_in_a_box_and_one_beside_it() {
        let square = |x: f64| [[x, 0.0], [x + 2.0, 0.0], [x + 2.0, 2.0], [x, 2.0]];
        assert!((deep(&square(0.0), &square(1.5)) - 0.5).abs() < 1e-9);
        assert!(deep(&square(0.0), &square(2.5)) < 0.0);
    }
}
