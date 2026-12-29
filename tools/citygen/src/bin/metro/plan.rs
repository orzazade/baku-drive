//! The line on the map: a smooth curve from one station to the next that keeps near the drawn line.
use serde_json::Value;
use std::collections::{BTreeMap, BinaryHeap, HashMap};
use std::io::Read;

pub type P = [f64; 2];
/// The tightest curve of a track: with it the train keeps 20 cm to every wall (metro/track.json).
pub const RADIUS: f64 = 200.0;

pub fn sub(a: P, b: P) -> P { [a[0] - b[0], a[1] - b[1]] }
pub fn add(a: P, b: P, k: f64) -> P { [a[0] + b[0] * k, a[1] + b[1] * k] }
pub fn len(a: P) -> f64 { a[0].hypot(a[1]) }
pub fn dist(a: P, b: P) -> f64 { len(sub(a, b)) }
pub fn unit(a: P) -> P { let l = len(a).max(1e-12); [a[0] / l, a[1] / l] }
pub fn cross(a: P, b: P) -> f64 { a[0] * b[1] - a[1] * b[0] }
pub fn dot(a: P, b: P) -> f64 { a[0] * b[0] + a[1] * b[1] }
pub fn left(a: P) -> P { [-a[1], a[0]] }

/// The nearest point of a line, and how far it is.
pub fn nearest(line: &[P], q: P) -> (P, f64) {
    line.windows(2).map(|w| { let d = sub(w[1], w[0]); let t = (dot(sub(q, w[0]), d) / dot(d, d).max(1e-12)).clamp(0.0, 1.0); let c = add(w[0], d, t); (c, dist(c, q)) })
        .min_by(|a, b| a.1.total_cmp(&b.1)).expect("a line of two points")
}

/// All tracks of the metro on the open map.
#[derive(Default)]
pub struct Drawn {
    /// The outlines of the houses.
    pub houses: Vec<Vec<P>>, at: Vec<P>, next: Vec<Vec<(usize, f64)>>, pub metres: f64 }

/// An entrance that the map puts on the wall of a house, behind it or at most `before` metres in front of it: the place in the wall, and the bearing in which one goes in. None in the open.
pub fn doorstep(houses: &[Vec<P>], at: P, before: f64) -> Option<(P, f64)> {
    let mut best: Option<(f64, P, P)> = None;
    for h in houses {
        let sides = || h.iter().zip(h.iter().cycle().skip(1));
        let within = |q: P| sides().filter(|(a, b)| (a[1] > q[1]) != (b[1] > q[1]) && q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]).count() % 2 == 1;
        let deep = within(at);
        for (&a, &b) in sides() {
            let (l, way) = (dist(a, b), sub(b, a));
            if l < 0.3 { continue }
            let t = (((at[0] - a[0]) * way[0] + (at[1] - a[1]) * way[1]) / (l * l)).clamp(0.0, 1.0);
            let on = add(a, way, t);
            let far = dist(on, at);
            if far > if deep { 12.0 } else { before } { continue }
            let side = [-way[1] / l, way[0] / l];
            let side = if within(add(add(a, way, 0.5), side, 0.05)) { side } else { [-side[0], -side[1]] };
            // At a corner two walls are as near: the one that looks at the place counts, and the door keeps off the corner.
            let looks = if deep || far < 0.05 { 1.0 } else { ((on[0] - at[0]) * side[0] + (on[1] - at[1]) * side[1]) / far };
            let far = far + 5.0 * (1.0 - looks);
            if best.is_some_and(|b| b.0 <= far) { continue }
            let off = if before > 1.0 { (2.5 / l).min(0.5) } else { 0.0 };
            best = Some((far, add(a, way, t.clamp(off, 1.0 - off)), side));
        }
    }
    best.map(|(_, on, inward)| (on, inward[0].atan2(inward[1]).to_degrees().rem_euclid(360.0)))
}

impl Drawn {
    pub fn read(folder: &str, to_m: &dyn Fn(f64, f64) -> P) -> Drawn {
        // A file cuts a line off at its edge but still names the next node, and another file knows where that is.
        let mut ways: BTreeMap<i64, (Vec<i64>, bool)> = BTreeMap::new();
        let mut spots: HashMap<i64, P> = HashMap::new();
        let mut houses: BTreeMap<i64, Vec<P>> = BTreeMap::new();
        let mut files: Vec<_> = std::fs::read_dir(folder).expect("the folder of the map").map(|f| f.unwrap().path()).filter(|p| { let n = p.file_name().unwrap().to_string_lossy().to_string(); n.starts_with("osm-") && n.ends_with(".json.gz") }).collect();
        files.sort();
        assert!(!files.is_empty(), "no map in {folder}");
        for f in files {
            let mut text = Vec::new();
            flate2::read::GzDecoder::new(std::fs::File::open(&f).unwrap()).read_to_end(&mut text).expect("a packed map");
            let all: Value = serde_json::from_slice(&text).expect("a map");
            let all = all["elements"].as_array().expect("elements");
            let place = |q: &Value| Some(to_m(q["lat"].as_f64()?, q["lon"].as_f64()?));
            for e in all.iter().filter(|e| e["type"] == "node") { if let Some(p) = place(e) { spots.insert(e["id"].as_i64().unwrap(), p); } }
            for w in all.iter().filter(|e| e["type"] == "way" && !e["tags"]["building"].is_null()) {
                let round: Vec<P> = match w["geometry"].as_array() {
                    Some(g) => g.iter().filter_map(place).collect(),
                    None => w["nodes"].as_array().into_iter().flatten().filter_map(|n| spots.get(&n.as_i64()?).copied()).collect(),
                };
                houses.insert(w["id"].as_i64().unwrap(), round);
            }
            for w in all.iter().filter(|e| e["type"] == "way" && e["tags"]["railway"] == "subway") {
                let ids: Vec<i64> = w["nodes"].as_array().expect("the nodes of a way").iter().filter_map(Value::as_i64).collect();
                for (id, q) in ids.iter().zip(w["geometry"].as_array().into_iter().flatten()) { if let Some(p) = place(q) { spots.insert(*id, p); } }
                ways.insert(w["id"].as_i64().unwrap(), (ids, w["tags"]["service"] == "yard"));
            }
        }
        let mut d = Drawn { houses: houses.into_values().filter(|h| h.len() > 2).collect(), ..Drawn::default() };
        let mut known: HashMap<i64, usize> = HashMap::new();
        for (ids, yard) in ways.values() {
            let mut last: Option<usize> = None;
            for id in ids {
                let Some(&p) = spots.get(id) else { continue };
                let k = *known.entry(*id).or_insert_with(|| { d.at.push(p); d.next.push(vec![]); d.at.len() - 1 });
                if let Some(b) = last { let l: f64 = dist(p, d.at[b]); if !yard { d.metres += l } let l: f64 = l * if *yard { 2.0 } else { 1.0 }; d.next[b].push((k, l)); d.next[k].push((b, l)) }
                last = Some(k);
            }
        }
        // Lines that end beside each other belong together: the map leaves gaps at stations.
        for a in 0..d.at.len() { if d.next[a].len() == 1 { for b in 0..d.at.len() { let l = dist(d.at[a], d.at[b]); if b != a && l < 150.0 { d.next[a].push((b, l * 3.0 + 1.0)); d.next[b].push((a, l * 3.0 + 1.0)) } } } }
        d
    }
    fn near(&self, p: P) -> usize { (0..self.at.len()).min_by(|&a, &b| dist(self.at[a], p).total_cmp(&dist(self.at[b], p))).expect("a drawn line") }
    /// The shortest way along the drawn lines.
    pub fn way(&self, a: P, b: P) -> Vec<P> {
        let (a, b) = (self.near(a), self.near(b));
        let mut best = vec![f64::MAX; self.at.len()];
        let mut from = vec![usize::MAX; self.at.len()];
        let mut heap = BinaryHeap::from([(std::cmp::Reverse(0i64), a)]);
        best[a] = 0.0;
        while let Some((std::cmp::Reverse(l), k)) = heap.pop() {
            if k == b { break }
            if l as f64 / 1000.0 > best[k] + 0.01 { continue }
            for &(n, w) in &self.next[k] { let l = best[k] + w; if l < best[n] { best[n] = l; from[n] = k; heap.push((std::cmp::Reverse((l * 1000.0) as i64), n)) } }
        }
        assert!(best[b] < f64::MAX, "the drawn line is broken near {:?}", self.at[b]);
        let mut line = vec![self.at[b]];
        let mut k = b;
        while k != a { k = from[k]; line.push(self.at[k]) }
        line.reverse();
        line
    }
}

/// Takes a banded, symmetric, positive system apart: `a[i][k]` is the entry of row i, column i + k.
pub fn factor<const W: usize>(mut a: Vec<[f64; W]>) -> Vec<[f64; W]> {
    let n = a.len();
    for i in 0..n {
        let d = a[i][0];
        assert!(d > 0.0, "the system has no single answer");
        for k in (1..W.min(n - i)).rev() { let f = a[i][k] / d; for j in k..W { let v = a[i][j]; a[i + k][j - k] -= f * v } }
        for k in 1..W { a[i][k] /= d }
    }
    a
}
/// Its answer for one right side.
pub fn answer<const W: usize, const N: usize>(a: &[[f64; W]], mut b: Vec<[f64; N]>) -> Vec<[f64; N]> {
    let n = a.len();
    for i in 0..n { for k in 1..W.min(n - i) { for c in 0..N { let v = b[i][c]; b[i + k][c] -= a[i][k] * v } } }
    for i in (0..n).rev() { for c in 0..N { let mut v = b[i][c] / a[i][0]; for k in 1..W.min(n - i) { v -= a[i][k] * b[i + k][c] } b[i][c] = v } }
    b
}

/// Points at even steps along a line.
pub fn even(line: &[P], n: usize) -> Vec<P> {
    let mut far = vec![0.0];
    for w in line.windows(2) { far.push(far[far.len() - 1] + dist(w[0], w[1])) }
    let all = far[far.len() - 1];
    let mut k = 0;
    (0..=n).map(|i| { let s = all * i as f64 / n as f64; while k + 2 < far.len() && far[k + 1] < s { k += 1 } let t = ((s - far[k]) / (far[k + 1] - far[k]).max(1e-9)).clamp(0.0, 1.0); add(line[k], sub(line[k + 1], line[k]), t) }).collect()
}

/// How tight a line bends at each inner point.
pub fn bend(a: P, b: P, c: P) -> f64 { 2.0 * cross(sub(b, a), sub(c, b)).abs() / (dist(a, b) * dist(b, c) * dist(a, c)).max(1e-9) }

/// The same curve with its points at even steps along it.
fn settle(p: &[P], a: P, b: P) -> Vec<P> {
    let n = p.len() - 1;
    let ends = [dist(p[0], p[1]), dist(p[n - 1], p[n])];
    let s: Vec<Spline> = (0..2).map(|c| Spline::new(p.iter().map(|q| q[c]).collect(), a[c] * ends[0], b[c] * ends[1])).collect();
    even(&(0..=n * 40).map(|i| i as f64 / 40.0).map(|u| [s[0].at(u), s[1].at(u)]).collect::<Vec<_>>(), n)
}

/// A curve that leaves `a` and reaches `b` exactly, in their directions and without a bend there, and follows `guide` as well as `radius` lets it. About ten metres from point to point.
pub fn curve(a: (P, P), b: (P, P), guide: &[P], radius: f64) -> Result<Vec<P>, String> {
    // The map is right between the stations; at them the track of the station counts.
    let clear = 90.0f64.min(dist(a.0, b.0) * 0.2);
    let mut line = vec![a.0, add(a.0, a.1, clear * 0.5)];
    line.extend(guide.iter().filter(|g| dot(sub(**g, a.0), a.1) > -1e9 && dist(**g, a.0) > clear && dist(**g, b.0) > clear));
    line.extend([add(b.0, b.1, -clear * 0.5), b.0]);
    let mut n = (line.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>() / 10.0).round().max(8.0) as usize;
    let mut p = even(&line, n);
    let guide = line;
    // How hard the drawn line pulls at a point, and how stiff the track is there: where it bends too much the first falls and the second grows.
    let mut pull = vec![1.0; n + 1];
    let mut stiff = vec![1.0; n + 1];
    let mut tight = f64::MAX;
    for round in 0..900 {
        let h = p.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>() / n as f64;
        if (h - 10.0).abs() > 0.6 && round < 600 {
            n = (h * n as f64 / 10.0).round() as usize;
            let old = pull; pull = (0..=n).map(|i| old[(i * (old.len() - 1)) / n]).collect();
            let old = stiff; stiff = (0..=n).map(|i| old[(i * (old.len() - 1)) / n]).collect();
            p = even(&p, n);
            continue;
        }
        p = even(&p, n);
        let fixed = |i: i64| -> Option<P> { let m = n as i64; if i <= 1 { Some(add(a.0, a.1, h * i as f64)) } else if i >= m - 1 { Some(add(b.0, b.1, h * (i - m) as f64)) } else { None } };
        let m = n - 3; // points 2 ..= n - 2 are free
        let mut s = vec![[0.0; 4]; m];
        let mut r = vec![[0.0; 2]; m];
        let mut row = |i0: i64, c: &[f64], w: f64, want: P| {
            for (x, &cx) in c.iter().enumerate() {
                let i = i0 + x as i64;
                if fixed(i).is_some() { continue }
                let u = (i - 2) as usize;
                for d in 0..2 { r[u][d] += w * cx * want[d] }
                for (y, &cy) in c.iter().enumerate() {
                    let j = i0 + y as i64;
                    match fixed(j) { Some(q) => for d in 0..2 { r[u][d] -= w * cx * cy * q[d] }, None if j >= i => s[u][(j - i) as usize] += w * cx * cy, None => {} }
                }
            }
        };
        for i in 0..=n as i64 { row(i - 1, &[1.0, -2.0, 1.0], 60.0 * stiff[i as usize], [0.0; 2]) }
        for i in -1..n as i64 { row(i - 1, &[-1.0, 3.0, -3.0, 1.0], 150.0, [0.0; 2]) }
        for i in 2..=n - 2 { row(i as i64, &[1.0], pull[i], nearest(&guide, p[i]).0) }
        let got = answer(&factor(s), r);
        p = (0..=n as i64).map(|i| fixed(i).unwrap_or_else(|| got[(i - 2) as usize])).collect();
        let sharp: Vec<usize> = (1..n).filter(|&i| bend(p[i - 1], p[i], p[i + 1]) > 1.0 / (radius * 1.04)).collect();
        tight = 1.0 / (1..n).map(|i| bend(p[i - 1], p[i], p[i + 1])).fold(1e-9, f64::max);
        if sharp.is_empty() && round > 30 { return Ok(settle(&p, a.1, b.1)) }
        if round > 10 { for i in sharp { stiff[i] = f64::min(stiff[i] * 1.12, 1e6); for j in i.saturating_sub(7)..=(i + 7).min(n) { pull[j] = (pull[j] * 0.97).max(1e-7) } } }
    }
    if tight > radius * 1.01 { return Ok(settle(&p, a.1, b.1)) }
    Err(format!("no curve of {radius:.0} m from {:.0?} to {:.0?}: {tight:.0} m", a.0, b.0))
}

/// A smooth function through values at even steps, with the slope given at both ends (per step).
pub struct Spline { y: Vec<f64>, m: Vec<f64> }
impl Spline {
    pub fn new(y: Vec<f64>, a: f64, b: f64) -> Spline {
        let n = y.len() - 1;
        // Slopes at the points: m[i-1] + 4 m[i] + m[i+1] = 3 (y[i+1] - y[i-1]).
        let (mut c, mut m) = (vec![0.0; n + 1], vec![0.0; n + 1]);
        m[0] = a;
        for i in 1..n { let d = 4.0 - c[i - 1]; c[i] = 1.0 / d; m[i] = (3.0 * (y[i + 1] - y[i - 1]) - m[i - 1]) / d }
        m[n] = b;
        for i in (1..n).rev() { m[i] -= c[i] * m[i + 1] }
        Spline { y, m }
    }
    pub fn at(&self, u: f64) -> f64 {
        let i = (u.max(0.0) as usize).min(self.y.len() - 2);
        let t = u - i as f64;
        let (a, b, ma, mb) = (self.y[i], self.y[i + 1], self.m[i], self.m[i + 1]);
        let (t2, t3) = (t * t, t * t * t);
        a * (2.0 * t3 - 3.0 * t2 + 1.0) + ma * (t3 - 2.0 * t2 + t) + b * (3.0 * t2 - 2.0 * t3) + mb * (t3 - t2)
    }
}

#[cfg(test)]
mod doors {
    use super::*;
    const HOUSE: [P; 4] = [[0.0, 0.0], [20.0, 0.0], [20.0, 10.0], [0.0, 10.0]];
    #[test] fn a_door_inside_a_house_comes_to_its_wall() { let (p, turn) = doorstep(&[HOUSE.to_vec()], [5.0, 3.0], 1.0).unwrap(); assert!(dist(p, [5.0, 0.0]) < 1e-9 && turn.abs() < 1e-9, "{p:?} {turn}") }
    #[test] fn one_goes_in_and_not_out() { let turn = doorstep(&[HOUSE.to_vec()], [20.3, 5.0], 1.0).unwrap().1; assert!((turn - 270.0).abs() < 1e-9, "{turn}") }
    #[test] fn at_a_corner_the_wall_that_faces_the_place() { let (p, turn) = doorstep(&[HOUSE.to_vec()], [32.0, -1.0], 20.0).unwrap(); assert!(dist(p, [20.0, 2.5]) < 1e-9 && (turn - 270.0).abs() < 1e-9, "{p:?} {turn}") }
    #[test] fn stairs_in_the_open_stay() { assert!(doorstep(&[HOUSE.to_vec()], [5.0, -4.0], 1.0).is_none()) }
    #[test] fn a_door_in_a_house_is_looked_for_farther() { let (p, turn) = doorstep(&[HOUSE.to_vec()], [5.0, -15.0], 20.0).unwrap(); assert!(dist(p, [5.0, 0.0]) < 1e-9 && turn.abs() < 1e-9, "{p:?} {turn}") }
}
