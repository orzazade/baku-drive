//! The metro of Baku: from the list of its stations and the lines on the open map to tracks, tunnels and stops.
//! metro <repo of the buildings> <folder of the city> <mapdata/source> <out>
mod check;
mod clock;
mod lay;
mod line;
mod own;
mod plan;
mod rise;
mod stations;
mod world;

use line::{station, Part};
use plan::{dist, dot, sub, unit, P};
use rise::Node;
use serde_json::json;
use stations::{Station, NOSE, RAIL};

pub struct Line { pub name: String, pub parts: Vec<Part> }

/// Where the drawn line cannot be kept. From, to, points in metres, reason in the text beside it.
const VIA: [(&str, &str, &[P]); 1] = [
    // The map joins the green line to the platforms of 28 May. To reach its own station Cəfər Cabbarlı, east of them, it has to pass below the red line.
    ("Cəfər Cabbarlı", "Nizami", &[[563.0, 1135.0], [545.0, 1040.0], [530.0, 900.0], [440.0, 770.0], [300.0, 770.0], [100.0, 860.0], [-100.0, 950.0], [-300.0, 1010.0], [-500.0, 1050.0], [-800.0, 1070.0], [-1000.0, 1045.0], [-1110.0, 1015.0]]),
];
/// Where the way to Bakmil leaves the red line: where both begin to part, on a piece without a bend.
const LEAVE: P = [3150.0, 4182.0];
/// Metres from the end of the platform to the point where both tracks are one.
fn fork(half: f64) -> f64 { (6.0 * half * 270.0).sqrt() }

fn smooth_way(a: &Part, b: &Part, guide: Vec<P>, half: Vec<(f64, f64)>, name: &str) -> Part {
    let (p, q) = (*a.mid.last().unwrap(), b.mid[0]);
    let most = half.iter().map(|h| h.1).fold(0.0, f64::max);
    let mid = plan::curve((p, a.to), (q, b.from), &guide, plan::RADIUS + most + 14.0).unwrap_or_else(|e| panic!("{name}: {e}"));
    let n = mid.len();
    Part { station: None, mid, from: a.to, to: b.from, half, kinds: [a.kinds[1].clone(), b.kinds[0].clone()], tail: false, drawn: guide, z: vec![0.0; n], slope: [0.0; 2] }
}
/// A dead end behind a station where a train turns back. `out`: at the end of the line, else at its start.
fn tail(s: &Part, out: bool) -> Part {
    let (p, d) = if out { (*s.mid.last().unwrap(), s.to) } else { (s.mid[0], s.from) };
    let half = s.half[0].1;
    let all = ((10.0 + fork(half) + 2.0 * NOSE + 35.0) / 10.0).ceil() * 10.0;
    let n = (all / 10.0) as usize;
    let k = if out { 1.0 } else { -1.0 };
    let mut mid: Vec<P> = (0..=n).map(|i| plan::add(p, d, k * i as f64 * 10.0)).collect();
    let mut h = vec![(0.0, half), (10.0, half), (10.0 + fork(half), 0.0)];
    if !out { mid.reverse(); h = h.iter().rev().map(|x| (all - x.0, x.1)).collect(); h.insert(0, (0.0, 0.0)) }
    Part { station: None, mid, from: d, to: d, half: h, kinds: [s.kinds[0].clone(), s.kinds[0].clone()], tail: true, drawn: vec![], z: vec![0.0; n + 1], slope: [0.0; 2] }
}

fn main() {
    let arg: Vec<String> = std::env::args().skip(1).collect();
    let [repo, city, maps, out] = &arg[..] else { panic!("metro <repo of the buildings> <folder of the city> <mapdata/source> <out>") };
    let w = world::World::read(city, repo);
    let to_m = world::to_m;
    let mut st = stations::read(repo, &to_m, &|p| w.ground(p), &|p| w.has(p));
    let drawn = plan::Drawn::read(maps, &to_m);
    if std::env::var("METRO_TELL").is_ok() { for s in &st { println!("TELL {} z {:.1} ground {:.1} sure {} open {} {}", s.name, s.z, w.ground(s.spot(s.length / 2.0, 0.0)), s.sure, s.open, s.tunnel) } }
    println!("{} stations, {} built, {:.1} km drawn", st.len(), st.iter().filter(|s| s.built.is_some()).count(), drawn.metres / 1000.0);

    // The plan.
    let mut lines: Vec<Line> = vec![];
    let find = |st: &[Station], n: &str| st.iter().position(|s| s.name == n).unwrap_or_else(|| panic!("no station {n}"));
    for name in ["red", "green", "purple"] {
        let mut k = st.iter().position(|s| s.line == name && s.before.is_none()).expect("a first station");
        let mut row = vec![k];
        while let Some(n) = st[k].after.clone() { k = find(&st, &n); row.push(k) }
        let seat: Vec<Part> = row.iter().enumerate().map(|(i, &k)| {
            let (a, b) = (st[row[i.max(1) - 1]].at, st[row[(i + 1).min(row.len() - 1)]].at);
            station(k, &st[k], if dot(sub(b, a), st[k].x) >= 0.0 { 1.0 } else { -1.0 })
        }).collect();
        let mut parts = vec![tail(&seat[0], false)];
        let last = seat.len() - 1;
        let mut end = None;
        for (i, s) in seat.into_iter().enumerate() {
            if i > 0 {
                let a: &Part = parts.last().unwrap();
                let (na, nb) = (&st[row[i - 1]].name, &st[row[i]].name);
                let guide = VIA.iter().find(|v| v.0 == na && v.1 == nb).map_or_else(|| drawn.way(a.mid[a.mid.len() / 2], s.mid[s.mid.len() / 2]), |v| v.2.to_vec());
                let mut leg = smooth_way(a, &s, guide, vec![(0.0, a.half[0].1), (1.0, s.half[0].1)], &format!("{na} to {nb}"));
                leg.half[1].0 = leg.length();
                parts.push(leg);
            }
            if i == last { end = Some(tail(&s, true)) }
            parts.push(s);
        }
        parts.push(end.unwrap());
        lines.push(Line { name: name.into(), parts });
    }
    // The branch to Bakmil begins on the red line, with both tracks where they lie there.
    let bak = find(&st, "Bakmil");
    let (leg, node) = lines[0].parts.iter().enumerate().filter(|p| p.1.station.is_none() && !p.1.tail).flat_map(|(k, p)| p.mid.iter().enumerate().map(move |(i, q)| (dist(*q, LEAVE), k, i))).min_by(|a, b| a.0.total_cmp(&b.0)).map(|b| (b.1, b.2)).unwrap();
    {
        let p = &lines[0].parts[leg];
        let at = p.mid[node];
        let dir = unit(sub(p.mid[node + 1], p.mid[node - 1]));
        let half = p.gap(node as f64 * p.step());
        let seat = station(bak, &st[bak], if dot(sub(st[bak].at, at), st[bak].x) > 0.0 { 1.0 } else { -1.0 });
        let start = Part { station: None, mid: vec![at, at], from: dir, to: dir, half: vec![(0.0, half)], kinds: ["round".into(), "round".into()], tail: false, drawn: vec![], z: vec![], slope: [0.0; 2] };
        let mut leg = smooth_way(&start, &seat, drawn.way(at, seat.mid[seat.mid.len() / 2]), vec![(0.0, half)], "the way to Bakmil");
        let l = leg.length();
        // The front of the two tunnels holds them nine metres apart; behind it, in the open, they become one.
        leg.half = vec![(0.0, half), (140.0, half), (l - 230.0, 4.5), (l - 100.0, 4.5), (l - 8.0, 0.0)];
        lines.push(Line { name: "bakmil".into(), parts: vec![leg, seat] });
    }

    // The heights.
    let mut rows: Vec<Row> = lines.iter().map(|l| row(l, &st, &w)).collect();
    let on_red = rows[0].first[leg] + node;
    let none = vec![(vec![], vec![]); 3];
    solve_all(&mut rows, &none, 6000);
    let mut meet = crossings(&rows, 3);
    for i in 0..16 { let ask: Vec<_> = (0..3).map(|k| limits(&meet, &rows, k)).collect(); solve_all(&mut rows, &ask, if i < 15 { 1500 } else { 12000 }) }
    // The branch keeps to the plane of the red line as long as both share a room.
    let red: Vec<Node> = rows[0].nodes.clone();
    for i in 0..rows[3].nodes.len() {
        let at = rows[3].nodes[i].at;
        if i as f64 * rows[3].step[0] > 130.0 { break }
        let k = (on_red..on_red + 30).min_by(|&a, &b| dist(red[a].at, at).total_cmp(&dist(red[b].at, at))).unwrap();
        rows[3].nodes[i].want = Some((red[k].z, 1e5));
    }
    let more = crossings(&rows, 4);
    meet.extend(more.into_iter().filter(|m| m.b == 3 && m.j as f64 * 10.0 > 300.0));
    for _ in 0..6 { let (b, a) = limits(&meet, &rows, 3); let r = &mut rows[3]; rise::solve(&mut r.nodes, &r.step, &b, &a, 12000) }

    for (l, r) in lines.iter_mut().zip(&rows) {
        for (p, &f) in l.parts.iter_mut().zip(&r.first) {
            for i in 0..p.z.len() { p.z[i] = r.nodes[f + i].z }
            if let Some(k) = p.station {
                let z = p.z.iter().sum::<f64>() / p.z.len() as f64;
                p.z.fill(z);
                st[k].moved = z + RAIL - st[k].z;
                st[k].z = z + RAIL;
            }
        }
        // A dead end goes on at the slope it has there.
        for p in l.parts.iter_mut().filter(|p| p.tail) { let (n, h) = (p.z.len() - 1, p.step()); if p.half[0].1 == 0.0 { p.slope[0] = (p.z[1] - p.z[0]) / h } else { p.slope[1] = (p.z[n] - p.z[n - 1]) / h } }
        // A way ends at the very height of its station.
        for k in 0..l.parts.len() { if l.parts[k].station.is_none() {
            if k > 0 && l.parts[k - 1].station.is_some() { l.parts[k].z[0] = l.parts[k - 1].z[0] }
            if k + 1 < l.parts.len() && l.parts[k + 1].station.is_some() { *l.parts[k].z.last_mut().unwrap() = l.parts[k + 1].z[0] }
        } }
    }
    let s = (red[on_red + 1].z - red[on_red - 1].z) / (rows[0].step[on_red - 1] + rows[0].step[on_red]);
    lines[3].parts[0].slope[0] = s;
    lines[3].parts[0].z[0] = red[on_red].z;
    for s in &st { if s.moved.abs() > 0.3 { println!("moved {:+.1} m: {} (its depth in the list is a guess: {})", s.moved, s.name, !s.sure) } }

    let mut laid = lay::lay(&lines, &st, &w);
    let services = clock::services(std::mem::take(&mut laid.runs));
    std::fs::create_dir_all(out).expect("the folder for the result");
    // The shapes that only these lines have.
    let mut models = vec![];
    let mut put = vec![];
    let mut parts = stations::parts(repo);
    for r in &laid.rooms { let name = r["piece"].as_str().unwrap(); let (m, at) = own::room(name, r); put.push(json!([name, at, 90.0])); models.push(m) }
    let mut plates: Vec<&str> = laid.joints.iter().map(|j| j["piece"].as_str().unwrap()).collect();
    plates.sort(); plates.dedup();
    for p in plates { let k: Vec<&str> = p.split('_').collect(); models.push(own::plate(k[1], k[2])) }
    let (m, at) = own::bank("Bank", &laid.bank, &|p| w.ground(p));
    put.push(json!(["Bank", at, 90.0]));
    models.push(m);
    let mut insides: Vec<serde_json::Value> = st.iter().map(|s| stations::inside(repo, s)).collect();
    for (s, inside) in st.iter().zip(&mut insides) { if s.open && s.built.is_none() {
        let foot = w.ground(s.spot(own::FOOT[0], own::FOOT[1]));
        models.push(own::platform("OpenPlatform", s.length, s.z - foot));
        inside["pieces"] = json!([["OpenPlatform", 0.0, 0.0, 0.0, 0]]);
        inside["waiting"] = (0..14).map(|i| json!({"at": [6.0 + i as f64 * 6.7, 3.2 + (i * 7 % 5) as f64 * 0.5, 0.0], "turn": 250 + i * 37 % 60})).collect();
        inside["doors"] = json!([{"name": "street", "x": own::FOOT[0], "y": own::FOOT[1], "z": foot - s.z, "turn": 180, "width": 2.0}]);
    } }
    for m in &models { assert!(parts.insert(m.name.clone(), m.told()).is_none(), "two pieces are called {}", m.name) }
    own::write(&format!("{out}/Own.glb"), &models);
    for i in &insides { for p in i["pieces"].as_array().unwrap() { let n = p[0].as_str().unwrap(); assert!(parts.contains_key(n), "no piece is called {n}") } }
    for p in &laid.pieces { for n in [&p[0], &p[1]] { let n = n.as_str().unwrap(); assert!(n.is_empty() || parts.contains_key(n), "no piece is called {n}") } }
    let gates = stations::gates(repo, &st, &insides, &to_m, &|p| w.ground(p), &|p| w.has(p), &drawn.houses);
    let ways_in = stations::ways_in(repo, &st, &insides, &to_m, &|p| w.ground(p), &gates);
    println!("{} gates, {} ways in from the street", gates.len(), ways_in.len());
    // Posts with the red M that stand behind a house: from the place the map gives them to one where a driver sees them. The game moves them.
    let moves: serde_json::Value = serde_json::from_slice(&std::fs::read(format!("{maps}/../metro-signs.json")).expect("metro-signs.json")).expect("metro-signs.json");
    let signs: Vec<serde_json::Value> = moves["moves"].as_array().expect("moves").iter().map(|x| {
        let at = |k: &str| { let p: Vec<f64> = x[k].as_array().unwrap().iter().map(|v| v.as_f64().unwrap()).collect(); [p[0], p[1], w.ground([p[0], p[1]])] };
        json!({"from": at("from"), "to": at("to")})
    }).collect();
    println!("{} posts with the red M go to a better place", signs.len());
    let places: serde_json::Value = serde_json::from_slice(&std::fs::read(format!("{repo}/metro-train/places.json")).expect("places.json of the train")).expect("places.json");
    let info = json!({
        "about": "The metro in metres: x east, y north from 40.37 N 49.8425 E, z over the zero of the city. Written by tools/citygen/src/bin/metro. z of tracks and pieces of the line: top of the rail; a piece has its zero rail_under_platform higher. Turns of the line are compass bearings, turns inside a station run against the clock from its +x.",
        "rail_under_platform": RAIL,
        "stations": st.iter().zip(&insides).map(|(s, i)| json!({"name": s.name, "line": s.line, "built": s.built, "at": [s.at[0], s.at[1], s.z], "turn": s.turn(), "length": s.length, "half": s.half, "open": s.open, "moved": s.moved, "ground": w.ground(s.spot(s.length / 2.0, 0.0)), "inside": i})).collect::<Vec<_>>(),
        "lines": laid.lines, "services": services.iter().map(|s| s.told()).collect::<Vec<_>>(), "pieces": laid.pieces, "own": put, "plates": laid.joints, "fronts": laid.fronts, "holes": laid.holes, "gates": gates, "ways_in": ways_in, "signs": signs, "rooms": laid.rooms, "parts": parts, "train": places,
    });
    std::fs::write(format!("{out}/metro.json"), serde_json::to_vec(&info).unwrap()).expect("write metro.json");
    let mut bad = check::check(&check::World { tracks: &laid.tracks, stations: &st, rooms: &laid.free, ground: &|p| w.ground(p), low: &w.low, pieces: &laid.lengths, ways: &laid.ways });
    let (told, wrong) = clock::check(&services, &st.iter().map(|s| s.name.clone()).collect::<Vec<_>>());
    bad.told.extend(told);
    bad.wrong.extend(wrong);
    bad.wrong.extend(stations::apart(&st, &insides, &parts));
    for l in &bad.told { println!("{l}") }
    for b in &bad.wrong { println!("WRONG {b}") }
    if bad.wrong.is_empty() { println!("METRO OK") } else { println!("METRO WRONG: {}", bad.wrong.len()); std::process::exit(1) }
}

/// All lines at once, each on its own core: what they ask of each other was written down before.
fn solve_all(rows: &mut [Row], ask: &[(Vec<(usize, f64)>, Vec<(usize, f64)>)], rounds: usize) {
    std::thread::scope(|s| for (r, (b, a)) in rows.iter_mut().zip(ask) { s.spawn(move || rise::solve(&mut r.nodes, &r.step, b, a, rounds)); });
}

/// The points of a whole line one after the other.
struct Row { nodes: Vec<Node>, step: Vec<f64>, first: Vec<usize> }
/// From the top of the rail to the top of the thickest tunnel.
pub const TOP: f64 = 4.5;

fn row(l: &Line, st: &[Station], w: &world::World) -> Row {
    let mut r = Row { nodes: vec![], step: vec![], first: vec![] };
    for p in &l.parts {
        let mut n = p.nodes(&|q| w.ground(q));
        // To the open air it climbs as late as it can: 12 m and the bends at foot and top take about 400 m.
        let climb = if p.kinds[1] == "open" { n.len().saturating_sub(40) } else { n.len() };
        for (i, x) in n.iter_mut().enumerate() { x.top = if i >= climb { f64::MAX } else { x.top - 5.0 - TOP - 0.1 } }
        if let Some(k) = p.station {
            for x in &mut n { x.level = true; x.want = Some((st[k].z - RAIL, if st[k].sure || st[k].open { 1e5 } else { 0.02 })); if st[k].sure || st[k].open { x.top = f64::MAX } }
        }
        // Two parts share the point where they meet, and a station decides about it.
        let h = p.step();
        r.first.push(r.nodes.len().max(1) - 1);
        if let Some(old) = r.nodes.last_mut() { let new = n.remove(0); if p.station.is_some() { *old = Node { level: false, ..new } } } else { n[0].level = false }
        r.nodes.extend(n);
        r.step.resize(r.nodes.len() - 1, h);
    }
    // Roads and ways that lie in the ground.
    let calm: Vec<P> = l.parts.iter().filter(|p| p.station.is_some()).flat_map(|p| p.mid.clone()).collect();
    for x in &mut r.nodes {
        let away = calm.iter().map(|c| dist(*c, x.at)).fold(f64::MAX, f64::min);
        if x.top == f64::MAX || away < 5.0 { continue }
        for q in w.low_near(x.at, x.half + 14.0) { x.top = x.top.min(q - TOP - (0.8 + away * 0.02).min(5.0)) }
    }
    let first = r.nodes.iter().find_map(|x| x.want).map_or(0.0, |v| v.0);
    let mut z = first;
    for x in &mut r.nodes { if let Some(v) = x.want { z = v.0 } x.z = z }
    r
}

/// Two tracks of different lines that come close: point i of line a, point j of line b, how much height has to lie between them, and whether a is the lower one.
struct Meet { a: usize, i: usize, b: usize, j: usize, need: f64, a_low: bool }

fn crossings(rows: &[Row], n: usize) -> Vec<Meet> {
    let mut all = vec![];
    for a in 0..n { for b in a + 1..n {
        let mut near: Vec<(f64, usize, usize)> = vec![];
        for (i, x) in rows[a].nodes.iter().enumerate() { for (j, y) in rows[b].nodes.iter().enumerate() {
            let d = dist(x.at, y.at) - x.half - y.half;
            if d < 15.0 { near.push((d, i, j)) }
        } }
        near.sort_by(|p, q| p.0.total_cmp(&q.0));
        // Who passes below is decided once for every place.
        let mut places: Vec<(P, bool)> = vec![];
        for (d, i, j) in near {
            let at = rows[a].nodes[i].at;
            let low = match places.iter().find(|p| dist(p.0, at) < 400.0) { Some(p) => p.1, None => { let l = rows[a].nodes[i].z < rows[b].nodes[j].z; places.push((at, l)); l } };
            let need = if d < 6.0 { 10.2 } else { (10.2f64.powi(2) - (d - 5.0).powi(2)).max(0.0).sqrt() };
            if need > 0.1 { all.push(Meet { a, i, b, j, need, a_low: low }) }
        }
    } }
    all
}

/// What the other lines ask of line k just now: heights to stay under, heights to stay over.
fn limits(meet: &[Meet], rows: &[Row], k: usize) -> (Vec<(usize, f64)>, Vec<(usize, f64)>) {
    let (mut below, mut above) = (vec![], vec![]);
    for m in meet.iter().filter(|m| m.a == k || m.b == k) {
        let (za, zb) = (rows[m.a].nodes[m.i].z, rows[m.b].nodes[m.j].z);
        let (own, other, low, i) = if m.a == k { (za, zb, m.a_low, m.i) } else { (zb, za, !m.a_low, m.j) };
        // Each gives half of what is missing.
        let miss = m.need - if low { other - own } else { own - other };
        let give = if miss > 0.0 { miss * 0.5 } else { miss };
        if low { below.push((i, own - give)) } else { above.push((i, own + give)) }
    }
    (below, above)
}
