//! Lays the pieces: tunnel and track every ten metres, rooms where tracks meet, fronts and holes where they come out of the ground.
use crate::clock::Way;
use crate::line::Part;
use crate::plan::{add, dist, left, sub, unit, P};
use crate::stations::{Station, NOSE, RAIL};
use crate::world::World;
use crate::{Line, TOP};
use geo::{unary_union, Coord, LineString, Polygon};
use serde_json::{json, Value};

/// Name of the bent piece and the width of the tunnel from outside to outside.
pub fn kind(k: &str) -> (&'static str, f64) { match k { "round" => ("TunnelBend", 5.5), "ribs" => ("TunnelRibBend", 5.6), "box" => ("TunnelBoxBend", 4.76), "open" => ("", 5.5), o => panic!("no tunnel of the kind {o}") } }

pub struct Track {
    pub name: String,
    pub line: usize,
    pub part: usize,
    pub side: usize,
    pub station: bool,
    pub pts: Vec<[f64; 3]>,
    /// Half of the width of the tunnel.
    pub wide: f64,
    pub drawn: Vec<P>,
    /// From this point on it climbs out of the ground.
    pub out: usize,
    /// Place and direction the track has to begin and end with.
    pub start: Option<([f64; 3], P)>,
    pub end: Option<([f64; 3], P)>,
}
/// Where tracks of one room meet: which tracks, and the points of the room.
pub struct Free { pub tracks: Vec<usize>, pub pts: Vec<P> }

#[derive(Default)]
pub struct Laid { pub lines: Vec<Value>, pub pieces: Vec<Value>, pub rooms: Vec<Value>, pub joints: Vec<Value>, pub fronts: Vec<Value>, pub holes: Vec<Value>, pub tracks: Vec<Track>, pub free: Vec<Free>,
    /// The middle of the tracks in the open: place, direction, half of the gap.
    pub bank: Vec<([f64; 3], P, f64)>,
    /// The way of the trains of every line, there and back, a point about every metre.
    pub ways: Vec<(String, Vec<[f64; 3]>)>,
    /// The same with metres and stops, for the timetable.
    pub runs: Vec<(String, [Way; 2])>,
    /// Of every laid piece: track, first and last point, and its length factor.
    pub lengths: Vec<(usize, [f64; 3], [f64; 3], f64)> }

/// Between the nose of a train in a dead end and the wall.
const BUFFER: f64 = 15.0;

fn flat(p: [f64; 3]) -> P { [p[0], p[1]] }
fn round(v: f64, k: f64) -> f64 { (v * k).round() / k }
fn three(p: [f64; 3]) -> Value { json!(p.map(|v| round(v, 1000.0))) }
/// Compass bearing.
fn turn(d: P) -> f64 { round(d[0].atan2(d[1]).to_degrees().rem_euclid(360.0), 1000.0) }

/// The plate between two kinds of tunnel; it has two sides alike, so the order of the names says nothing.
pub fn plate_name(a: &str, b: &str) -> String { let (a, b) = if a < b { (a, b) } else { (b, a) }; format!("Plate_{a}_{b}") }

/// The floor of a room: all ground within `half` of its tracks.
fn floor(tracks: &[&[[f64; 3]]], half: f64) -> Vec<Vec<[f64; 3]>> {
    let mut quads = vec![];
    for t in tracks { for w in t.windows(2) {
        let (a, b) = (flat(w[0]), flat(w[1]));
        let d = unit(sub(b, a));
        // A hair longer, so that the parts of a bend join.
        let (a, b, s) = (add(a, d, -0.02), add(b, d, 0.02), left(d));
        quads.push(Polygon::new(LineString::from([add(a, s, half), add(a, s, -half), add(b, s, -half), add(b, s, half)].map(|p| Coord { x: p[0], y: p[1] }).to_vec()), vec![]));
    } }
    let high = |p: P| tracks.iter().flat_map(|t| t.iter()).map(|q| (dist(flat(*q), p), q[2])).min_by(|a, b| a.0.total_cmp(&b.0)).unwrap().1;
    unary_union(&quads).0.iter().flat_map(|p| std::iter::once(p.exterior()).chain(p.interiors())).map(|r| r.0.iter().skip(1).map(|c| [c.x, c.y, high([c.x, c.y])]).collect::<Vec<_>>()).collect()
}

pub fn lay(lines: &[Line], st: &[Station], w: &World) -> Laid {
    let mut o = Laid::default();
    // All tracks first, then what stands on them.
    let mut at = vec![];
    for (l, line) in lines.iter().enumerate() { let mut row = vec![]; for (k, p) in line.parts.iter().enumerate() {
        let name = match p.station { Some(s) => st[s].name.clone(), None => {
            let n = |q: Option<&Part>| q.and_then(|q| q.station).map(|s| st[s].name.clone());
            format!("{} - {}", n(k.checked_sub(1).and_then(|k| line.parts.get(k))).unwrap_or("…".into()), n(line.parts.get(k + 1)).unwrap_or("…".into()))
        } };
        let ends = |q: Option<&Part>, last: bool, side: usize| q.and_then(|q| { let s = &st[q.station?]; let way = if crate::plan::dot(q.from, s.x) > 0.0 { 1.0 } else { -1.0 };
            let x = if (way > 0.0) == last { s.ends[1] } else { s.ends[0] };
            let c = s.spot(x, s.half * way * if side == 0 { -1.0 } else { 1.0 });
            Some(([c[0], c[1], s.z - RAIL], q.from)) });
        let mut ids = [0; 2];
        for (side, pts) in p.tracks().into_iter().enumerate() {
            ids[side] = o.tracks.len();
            let inside = p.kinds.iter().find(|k| *k != "open").map_or("open", |k| k);
            o.tracks.push(Track { name: format!("{name} {}", ["right", "left"][side]), line: l, part: k, side, station: p.station.is_some(), out: if p.station.is_some_and(|s| st[s].open) { 0 } else { pts.len() }, pts, wide: kind(inside).1 / 2.0,
                drawn: if p.tail { vec![] } else { p.drawn.clone() },
                start: if p.station.is_some() { None } else { ends(k.checked_sub(1).map(|k| &line.parts[k]), true, side) }, end: if p.station.is_some() { None } else { ends(line.parts.get(k + 1), false, side) } });
        }
        row.push(ids);
    } at.push(row) }

    // The room where the way to Bakmil leaves the red line.
    let branch = at[3][0];
    let wide = |o: &Laid, a: usize, b: usize| o.tracks[a].wide + o.tracks[b].wide + 0.6;
    let start = flat(o.tracks[branch[0]].pts[0]);
    let (home, _) = (0..lines[0].parts.len()).filter(|k| lines[0].parts[*k].station.is_none()).map(|k| (k, plan_dist(&o.tracks[at[0][k][0]].pts, start))).min_by(|a, b| a.1.total_cmp(&b.1)).unwrap();
    let trunk = at[0][home];
    let near = |o: &Laid, a: usize, i: usize, b: usize| plan_dist(&o.tracks[b].pts, flat(o.tracks[a].pts[i])) < wide(o, a, b);
    let mut far = 0;
    while branch.iter().any(|&b| trunk.iter().any(|&t| near(&o, b, far, t))) { far += 1 }
    let begin = o.tracks[trunk[0]].pts.iter().enumerate().min_by(|a, b| dist(flat(*a.1), start).total_cmp(&dist(flat(*b.1), start))).unwrap().0;
    let mut stop = begin;
    let long = |o: &Laid, a: usize, i: usize, b: usize| o.tracks[b].pts[..far + 1].iter().map(|q| dist(flat(*q), flat(o.tracks[a].pts[i]))).fold(f64::MAX, f64::min) < wide(o, a, b);
    for i in begin..o.tracks[trunk[0]].pts.len() { if trunk.iter().any(|&t| branch.iter().any(|&b| long(&o, t, i, b))) { stop = i } }

    let mut fallback = vec![];
    for (l, line) in lines.iter().enumerate() { for (k, p) in line.parts.iter().enumerate() {
        if p.station.is_some_and(|s| !st[s].open || st[s].built.is_some()) { continue }
        let ids = at[l][k];
        if p.station.is_some() {
            // In the open a station brings no track of its own: twelve pieces and a last one, on one line.
            let q = &o.tracks[ids[0]].pts;
            let (a, b) = (q[0], q[q.len() - 1]);
            let all = dist(flat(a), flat(b));
            let (n, d) = ((all / 10.0).round() as usize, unit(sub(flat(b), flat(a))));
            for i in 0..n { let s = all * i as f64 / n as f64; o.pieces.push(json!(["", "TrackOpenBend", round(a[0] + d[0] * s, 1000.0), round(a[1] + d[1] * s, 1000.0), round(a[2], 1000.0), turn(d), 0.0, round(all / n as f64 / 10.0, 1e5), l, ids[0]])) }
            continue
        }
        let n = o.tracks[ids[0]].pts.len();
        let m = n - 1;
        // Stretches of this part that are no tunnel: rooms.
        let mut rooms: Vec<(usize, usize, Vec<(usize, usize, usize)>)> = vec![];
        if l == 3 { rooms.push((0, far, vec![])) }
        if (l, k) == (0, home) { rooms.push((begin, stop, vec![(branch[0], 0, far), (branch[1], 0, far)])) }
        let tight: Vec<usize> = (0..n).filter(|&i| dist(flat(o.tracks[ids[0]].pts[i]), flat(o.tracks[ids[1]].pts[i])) < wide(&o, ids[0], ids[1])).collect();
        let mid = n / 2;
        // Where the line leaves the ground.
        let front = (p.kinds[1] == "open").then(|| (far..n).find(|&i| { let q = o.tracks[ids[0]].pts[i]; q[2] > w.ground(flat(q)) + 0.25 }).unwrap_or_else(|| panic!("{} never comes out of the ground", o.tracks[ids[0]].name)));
        if let (Some(&a), Some(&b), None) = (tight.first(), tight.last(), front) {
            assert!(b - a + 1 == tight.len() && (a == 0 || b == m), "{}: its tracks meet in the middle of the way", o.tracks[ids[0]].name);
            rooms.push((a, b, vec![]));
        }
        for (a, b, more) in &rooms {
            if l == 3 { continue } // its room is the one of the red line
            let mut own: Vec<(usize, usize, usize)> = ids.iter().map(|&t| (t, *a, *b)).collect();
            own.extend(more);
            let parts: Vec<Vec<[f64; 3]>> = own.iter().map(|&(t, a, b)| o.tracks[t].pts[a..=b].to_vec()).collect();
            let rings = floor(&parts.iter().map(|p| &p[..]).collect::<Vec<_>>(), 2.4);
            o.free.push(Free { tracks: own.iter().map(|x| x.0).collect(), pts: parts.iter().flatten().map(|q| flat(*q)).collect() });
            let rails = parts.iter().map(|p| p.iter().step_by(2).chain((p.len() % 2 == 0).then(|| p.last().unwrap())).map(|q| three(*q)).collect::<Vec<_>>()).collect::<Vec<_>>();
            o.rooms.push(json!({"piece": format!("Room_{}", o.rooms.len()), "what": if more.is_empty() { "dead end" } else { "junction" }, "kind": p.kinds[0], "rings": rings.iter().map(|r| r.iter().map(|q| three(*q)).collect::<Vec<_>>()).collect::<Vec<_>>(), "tracks": rails}));
        }
        if let Some(f) = front {
            let c = p.dense();
            let (q, d, z, half) = c[f.min(c.len() - 1)];
            o.fronts.push(json!({"at": three([q[0], q[1], z]), "turn": turn(d), "half": round(half, 1000.0), "piece": "PortalPair"}));
            // The ground goes where it would cut through the inside of the tunnels.
            let hit: Vec<usize> = (far..=f).filter(|&i| { let g = w.ground(c[i].0); g > c[i].2 - 1.3 && g < c[i].2 + TOP + 0.3 }).collect();
            if let (Some(&a), Some(&b)) = (hit.first(), hit.last()) {
                let side = |k: f64, i: usize| { let (q, d, z, h) = c[i]; let e = add(q, left(d), k * (h + 2.6)); three([e[0], e[1], z]) };
                let walk: Vec<usize> = (a..=b).step_by(5).chain([b]).collect();
                o.holes.push(json!({"why": "the tunnels to Bakmil come out of the ground", "ring": walk.iter().map(|&i| side(-1.0, i)).chain(walk.iter().rev().map(|&i| side(1.0, i))).collect::<Vec<_>>()}));
            }
            // From the front to the end of the station the tracks lie on a bank.
            let mut row: Vec<([f64; 3], P, f64)> = (f..c.len()).step_by(5).map(|i| ([c[i].0[0], c[i].0[1], c[i].2], c[i].1, c[i].3)).collect();
            let seat = &line.parts[k + 1];
            row.extend(seat.dense().iter().skip(5).step_by(5).map(|(p, d, z, h)| ([p[0], p[1], *z], *d, *h)));
            o.bank = row;
            for t in ids { let q = &o.tracks[t].pts; let i = (far..n).find(|&i| w.ground(flat(q[i])) - q[i][2] - TOP < 5.0).unwrap_or(f); o.tracks[t].out = i }
        }
        for (side, &t) in ids.iter().enumerate() {
            // Where the two tracks are one, one is laid.
            let two = |i: usize| side == 0 || dist(flat(o.tracks[ids[0]].pts[i]), flat(o.tracks[ids[1]].pts[i])) > 0.02;
            let mut cuts = vec![0, m];
            if let Some(f) = front { cuts.push(f) } else if p.kinds[0] != p.kinds[1] { cuts.push(mid) }
            for r in &rooms { cuts.extend([r.0, r.1]) }
            cuts.sort(); cuts.dedup();
            for c in cuts.windows(2) {
                let (a, b) = (c[0], c[1]);
                if rooms.iter().any(|r| r.0 <= a && b <= r.1) || !two((a + b) / 2) { continue }
                let what = match front { Some(f) => if a >= f { "open" } else { &p.kinds[0] }, None => if a >= mid && p.kinds[0] != p.kinds[1] { &p.kinds[1] } else { &p.kinds[0] } };
                let pts = &o.tracks[t].pts;
                let s: Vec<f64> = pts[a..=b].windows(2).scan(0.0, |s, w| { *s += dist(flat(w[0]), flat(w[1])); Some(*s) }).collect();
                let all = *s.last().unwrap();
                let count = (all / 10.0).round().max(1.0) as usize;
                let spot = |d: f64| -> [f64; 3] { let k = s.partition_point(|x| *x < d).min(s.len() - 1); let from = if k == 0 { 0.0 } else { s[k - 1] }; let u = ((d - from) / (s[k] - from).max(1e-9)).clamp(0.0, 1.0); [0, 1, 2].map(|c| pts[a + k][c] + (pts[a + k + 1][c] - pts[a + k][c]) * u) };
                let e: Vec<[f64; 3]> = (0..=count).map(|i| spot(all * i as f64 / count as f64)).collect();
                let dirs: Vec<P> = e.windows(2).map(|w| unit(sub(flat(w[1]), flat(w[0])))).collect();
                let line_name = &line.name;
                for i in 0..count {
                    // The wedge that opens at the outside of a bend: each of the two pieces gives half.
                    let open = |j: Option<usize>| j.and_then(|j| dirs.get(j)).map_or(0.0, |d| kind(what).1 / 2.0 * (crate::plan::cross(dirs[i], *d).abs() / 2.0).tan());
                    let (x, y) = (open(i.checked_sub(1)), open(Some(i + 1)));
                    let (p0, p1) = (e[i], e[i + 1]);
                    let l3 = dist(flat(p0), flat(p1)).hypot(p1[2] - p0[2]);
                    let dir = [0, 1, 2].map(|c| (p1[c] - p0[c]) / l3);
                    let (p0, p1) = ([0, 1, 2].map(|c| p0[c] - dir[c] * x), [0, 1, 2].map(|c| p1[c] + dir[c] * y));
                    let k = (l3 + x + y) / 10.0;
                    let up = round(dir[2].asin().to_degrees(), 1000.0);
                    o.lengths.push((t, p0, p1, k));
                    // The third rail of a piece lies on its left; away from the platform is on the right of the train, on the left track as on the right one: so a piece looks against the way of the train.
                    let back = side == 0;
                    let (from, d, up) = if back { (p1, [-dir[0], -dir[1]], -up) } else { (p0, [dir[0], dir[1]], up) };
                    let track = if what == "open" { "TrackOpenBend" } else if line_name == "purple" { "TrackNewBend" } else { "TrackBend" };
                    o.pieces.push(json!([kind(what).0, track, round(from[0], 1000.0), round(from[1], 1000.0), round(from[2], 1000.0), turn(d), up, round(k, 1e5), l, t]));
                }
            }
            // Walls that close the step where the shape of the tunnel changes.
            let mut joint = |i: usize, a: &str, b: &str| { let q = &o.tracks[t].pts; let d = unit(sub(flat(q[(i + 1).min(m)]), flat(q[i.max(1) - 1]))); o.joints.push(json!({"at": three(q[i]), "turn": turn(d), "piece": plate_name(a, b)})) };
            if front.is_none() && p.kinds[0] != p.kinds[1] { joint(mid, &p.kinds[0], &p.kinds[1]) }
            // A station may end in another kind of tunnel than the line goes on with.
            for (i, q, k) in [(0, k.checked_sub(1).and_then(|k| line.parts.get(k)), 0), (m, line.parts.get(k + 1), 1)] { if let Some(s) = q.and_then(|q| q.station) { if !st[s].open && st[s].kind != p.kinds[k] { joint(i, &st[s].kind, &p.kinds[k]) } } }
            for r in &rooms { if r.0 > 0 { joint(r.0, &p.kinds[0], "room") } if r.1 < m { joint(r.1, "room", if r.1 > mid { &p.kinds[1] } else { &p.kinds[0] }) } }
        }
        if p.tail { fallback.push(l) }
    } }

    // The ways of the trains, there and back, with every stop: metres from the start of the way to the nose.
    for (l, line) in lines.iter().enumerate() {
        let mut both = vec![];
        let mut runs = vec![];
        for side in 0..2 {
            let mut ids: Vec<usize> = vec![];
            if l == 3 { for k in 0..home { ids.push(at[0][k][side]) } }
            let mut row: Vec<([f64; 3], Option<usize>)> = vec![];
            for t in ids { row.extend(o.tracks[t].pts.iter().map(|p| (*p, (o.tracks[t].station).then_some(t)))) }
            if l == 3 { row.extend(o.tracks[trunk[side]].pts[..begin].iter().map(|p| (*p, None))) }
            for k in 0..line.parts.len() { let t = at[l][k][side]; row.extend(o.tracks[t].pts.iter().map(|p| (*p, (o.tracks[t].station).then_some(t)))) }
            let mut clean: Vec<([f64; 3], Option<usize>)> = vec![];
            for r in row { match clean.last_mut() { Some(b) if dist(flat(b.0), flat(r.0)) < 0.3 => { if b.1.is_none() { b.1 = r.1 } } _ => clean.push(r) } }
            if side == 1 { clean.reverse() }
            o.ways.push((format!("{} {}", line.name, ["there", "back"][side]), clean.iter().map(|c| c.0).collect()));
            let mut s = vec![0.0];
            for q in clean.windows(2) { s.push(s[s.len() - 1] + dist(flat(q[0].0), flat(q[1].0)).hypot(q[1].0[2] - q[0].0[2])) }
            let mut stops: Vec<Value> = vec![];
            let mut marks = vec![];
            let mut i = 0;
            while i < clean.len() {
                let Some(t) = clean[i].1 else { i += 1; continue };
                let from = i;
                while i < clean.len() && clean[i].1 == Some(t) { i += 1 }
                let part = &lines[o.tracks[t].line].parts[o.tracks[t].part];
                let k = part.station.unwrap();
                let middle = st[k].spot(st[k].length / 2.0, 0.0);
                let dir = unit(sub(flat(clean[i - 1].0), flat(clean[from].0)));
                let nose = s[from] + crate::plan::dot(sub(middle, flat(clean[from].0)), dir) + NOSE;
                // Trains run on the right: a platform between the tracks is on their left. At a single track it lies on the left of +x.
                let doors = if st[k].half > 0.0 || crate::plan::dot(dir, st[k].x) > 0.0 { "left" } else { "right" };
                stops.push(json!([k, round(nose, 1000.0), doors]));
                marks.push((k, nose, doors.to_string()));
            }
            let keep: Vec<Value> = (0..clean.len()).filter(|i| i % 4 == 0 || *i + 1 == clean.len()).map(|i| json!([round(clean[i].0[0], 1000.0), round(clean[i].0[1], 1000.0), round(clean[i].0[2], 1000.0), round(s[i], 1000.0)])).collect();
            let whole = *s.last().unwrap();
            // In a dead end the nose stops BUFFER metres before the wall; at a platform in the open the train turns back where it stands.
            let open = |k: usize| st[marks[k].0].open;
            let start = if open(0) { marks[0].1 } else { BUFFER + 2.0 * NOSE };
            let end = if open(marks.len() - 1) { marks[marks.len() - 1].1 } else { whole - BUFFER };
            runs.push(Way { at: clean.iter().map(|c| c.0).collect(), far: s.clone(), stops: marks, start, end });
            both.push(json!({"length": round(*s.last().unwrap(), 1000.0), "stops": stops, "points": keep}));
        }
        let back = both.pop().unwrap();
        let second = runs.pop().unwrap();
        o.runs.push((line.name.clone(), [runs.pop().unwrap(), second]));
        o.lines.push(json!({"name": line.name, "there": both.pop().unwrap(), "back": back}));
    }
    o
}

/// How far a point lies from a track, on the map.
fn plan_dist(t: &[[f64; 3]], p: P) -> f64 { t.iter().map(|q| dist(flat(*q), p)).fold(f64::MAX, f64::min) }
