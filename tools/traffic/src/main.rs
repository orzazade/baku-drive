//! Lanes for the moving cars: `traffic <folder with city.json and copies.bin> [out]`.
//! From every street the lanes that have room beside the parked cars, on the right-hand side, and at every crossing the curves from lane to lane.
//! A lane that leads nowhere is taken out, so a car never has to turn round. The game reads `traffic.bin` (`BakuTraffic.cpp`), its form is in `write`.
use std::collections::{BTreeMap, BTreeSet, HashMap};

type P = [f64; 3];
fn dist(a: P, b: P) -> f64 { (a[0] - b[0]).hypot(a[1] - b[1]) }
fn mix(a: P, b: P, t: f64) -> P { [0, 1, 2].map(|i| a[i] + (b[i] - a[i]) * t) }
fn way(a: P, b: P) -> [f64; 2] { let d = dist(a, b).max(1e-9); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] }
type Key = (i64, i64);
fn key(p: P) -> Key { ((p[0] * 10.0).round() as i64, (p[1] * 10.0).round() as i64) }

/// How a kind of street is driven: how big it is (the bigger goes first at a crossing) and how fast, in m/s.
/// Faster than the signs say, as Baku drives. Traffic that keeps to the signs stands in the way of a player.
fn rank(kind: &str) -> Option<(u8, f64)> {
    Some(match kind.trim_end_matches("_link") {
        "motorway" => (6, 32.0), "trunk" => (5, 27.0), "primary" => (4, 22.0), "secondary" => (3, 18.5), "tertiary" => (2, 15.5), "residential" | "unclassified" => (1, 10.5), _ => return None,
    })
}

/// A piece of street between two crossings, with half its width at each point. `way`: 1 along the line only, -1 against it only, 0 both.
struct Piece { street: usize, line: Vec<P>, half: Vec<f64>, lanes: usize, way: i64, rank: u8, speed: f64 }
/// Something a car can follow. `at`: the crossings it begins and ends at, `piece`: the street, `side`: its number from the middle of the road.
struct Lane { only: Option<usize>, line: Vec<P>, from: Key, to: Key, piece: usize, along: bool, side: usize, rank: u8, speed: f64 }
struct Turn { line: Vec<P>, from: usize, to: usize, speed: f64, weight: f64, at: Key }

/// The parked cars: middle, the way they stand, half length and half width.
struct Parked(HashMap<(i64, i64), Vec<(P, [f64; 2], f64, f64)>>);
impl Parked {
    fn cell(p: P) -> (i64, i64) { ((p[0] / 12.0).floor() as i64, (p[1] / 12.0).floor() as i64) }
    fn near(&self, p: P) -> impl Iterator<Item = &(P, [f64; 2], f64, f64)> { let c = Self::cell(p); (-1..=1).flat_map(move |x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| self.0.get(&c)).flatten() }
    /// How far a car that drives through p along u has to go to the left to pass the parked ones, `room` metres from its middle to its side and a hand's breadth.
    fn aside(&self, p: P, u: [f64; 2], room: f64) -> f64 {
        let mut most: f64 = 0.0;
        for (q, w, long, wide) in self.near(p) {
            let (dx, dy) = (q[0] - p[0], q[1] - p[1]);
            let (along, right) = (dx * u[0] + dy * u[1], dx * u[1] - dy * u[0]);
            let (c, s) = ((w[0] * u[0] + w[1] * u[1]).abs(), (w[0] * u[1] - w[1] * u[0]).abs());
            let (reach, thick) = (long * c + wide * s, long * s + wide * c);
            if along.abs() > reach + 2.6 || (q[2] - p[2]).abs() > 3.0 || right < -(thick + room) { continue }
            let over = thick + room - right;
            // One on the left side is somebody else's: only what stands to the right pushes to the left.
            if over > 0.0 { if right > -0.3 { most = most.max(over) } else { most = f64::MAX } }
        }
        most
    }
}

impl Parked {
    /// Does a car that drives through p along u pass all parked ones, on both sides?
    fn clear(&self, p: P, u: [f64; 2], room: f64) -> bool {
        !self.near(p).any(|(q, w, long, wide)| {
            let (dx, dy) = (q[0] - p[0], q[1] - p[1]);
            let (along, right) = (dx * u[0] + dy * u[1], dx * u[1] - dy * u[0]);
            let (c, s) = ((w[0] * u[0] + w[1] * u[1]).abs(), (w[0] * u[1] - w[1] * u[0]).abs());
            along.abs() < long * c + wide * s + 2.6 && (q[2] - p[2]).abs() < 3.0 && right.abs() < long * s + wide * c + room
        })
    }
}

/// The line moved to the right by `off`, square to it, and mitred at its bends.
fn beside(l: &[P], off: impl Fn(usize) -> f64) -> Vec<P> {
    (0..l.len()).map(|k| {
        let (a, b) = (way(l[k.saturating_sub(1)], l[if k == 0 { 1 } else { k }]), way(l[k.min(l.len() - 2)], l[(k + 1).min(l.len() - 1)]));
        let n = [(a[1] + b[1]) / 2.0, -(a[0] + b[0]) / 2.0];
        let s = off(k) / (n[0] * n[0] + n[1] * n[1]).max(0.4);
        [l[k][0] + n[0] * s, l[k][1] + n[1] * s, l[k][2]]
    }).collect()
}
fn long(l: &[P]) -> f64 { l.windows(2).map(|w| dist(w[0], w[1])).sum() }
/// The part of a line from `a` to `b` metres.
fn cut(l: &[P], a: f64, b: f64) -> Vec<P> {
    let (mut out, mut run) = (vec![], 0.0);
    for w in l.windows(2) {
        let d = dist(w[0], w[1]);
        if d < 1e-9 { continue }
        if out.is_empty() && run + d >= a { out.push(mix(w[0], w[1], ((a - run) / d).clamp(0.0, 1.0))) }
        if !out.is_empty() {
            if run + d >= b - 1e-9 { out.push(mix(w[0], w[1], ((b - run) / d).clamp(0.0, 1.0))); return out }
            if dist(*out.last().unwrap(), w[1]) > 0.05 { out.push(w[1]) }
        }
        run += d;
    }
    out
}
/// The radius of the circle through three points.
fn round(a: P, b: P, c: P) -> f64 {
    let (x, y, z) = (dist(a, b), dist(b, c), dist(a, c));
    let area = ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])).abs() / 2.0;
    if area < 1e-9 { 1e9 } else { x * y * z / (4.0 * area) }
}
/// A smooth way from the end of one lane to the start of the next.
fn curve(a: P, u: [f64; 2], b: P, v: [f64; 2]) -> Vec<P> {
    let d = dist(a, b);
    let turn = (u[0] * v[0] + u[1] * v[1]).clamp(-1.0, 1.0).acos();
    // The arms of a curve that comes close to a circle.
    let h = d * if turn < 0.05 { 0.33 } else { (4.0 / 3.0 * (turn / 4.0).tan() / (2.0 * (turn / 2.0).sin())).min(1.2) };
    let n = (d * 1.2 / 1.5).ceil().clamp(2.0, 24.0) as usize;
    let (p, q) = ([a[0] + u[0] * h, a[1] + u[1] * h], [b[0] - v[0] * h, b[1] - v[1] * h]);
    (0..=n).map(|k| {
        let t = k as f64 / n as f64; let s = 1.0 - t;
        let (w0, w1, w2, w3) = (s * s * s, 3.0 * s * s * t, 3.0 * s * t * t, t * t * t);
        [a[0] * w0 + p[0] * w1 + q[0] * w2 + b[0] * w3, a[1] * w0 + p[1] * w1 + q[1] * w2 + b[1] * w3, a[2] + (b[2] - a[2]) * t]
    }).collect()
}

/// Streets cut at every point that belongs to more than one of them.
fn pieces(doc: &serde_json::Value) -> Vec<Piece> {
    let mut all = vec![];
    for (street, s) in doc["streets"].as_array().expect("streets").iter().enumerate() {
        let Some((rank, speed)) = rank(s["kind"].as_str().unwrap_or("")) else { continue };
        let line: Vec<P> = s["line"].as_array().unwrap().iter().map(|p| [0, 1, 2].map(|i| p[i].as_f64().unwrap())).collect();
        if line.len() < 2 { continue }
        let wide = s["width"].as_f64().unwrap() / 2.0;
        let half: Vec<f64> = s["half"].as_array().map_or_else(|| vec![wide; line.len()], |h| h.iter().map(|v| v.as_f64().unwrap()).collect());
        assert_eq!(half.len(), line.len());
        all.push(Piece { street, line, half, lanes: s["lanes"].as_u64().unwrap_or(1).max(1) as usize, way: s["one_way"].as_i64().unwrap_or(0), rank, speed });
    }
    let mut uses: HashMap<Key, usize> = HashMap::new();
    for q in all.iter().flat_map(|p| &p.line) { *uses.entry(key(*q)).or_default() += 1 }
    let mut out = vec![];
    for p in all {
        let mut from = 0;
        for k in 1..p.line.len() {
            if k + 1 < p.line.len() && uses[&key(p.line[k])] < 2 { continue }
            out.push(Piece { line: p.line[from..=k].to_vec(), half: p.half[from..=k].to_vec(), ..p });
            from = k;
        }
    }
    out.retain(|p| long(&p.line) > 0.5);
    out.into_iter().map(fine).collect()
}
/// No step longer than 4 m, or a parked car between two points would not be seen.
fn fine(p: Piece) -> Piece {
    let (mut line, mut half) = (vec![p.line[0]], vec![p.half[0]]);
    for k in 1..p.line.len() {
        let n = (dist(p.line[k - 1], p.line[k]) / 4.0).ceil().max(1.0) as usize;
        for i in 1..=n { let t = i as f64 / n as f64; line.push(mix(p.line[k - 1], p.line[k], t)); half.push(p.half[k - 1] + (p.half[k] - p.half[k - 1]) * t) }
    }
    Piece { line, half, ..p }
}

const CAR: f64 = 1.0; // from its middle to its side
const LEAST: f64 = 2.75; // no lane is narrower

fn lanes(pieces: &[Piece], parked: &Parked) -> (Vec<Lane>, [usize; 3]) {
    // How far a lane stops before a crossing: where the roads that cross begin. Where one street only goes on it needs little room, more at a sharp bend.
    let mut arms: HashMap<Key, Vec<(usize, f64, [f64; 2])>> = HashMap::new();
    for (k, p) in pieces.iter().enumerate() {
        let n = p.line.len();
        arms.entry(key(p.line[0])).or_default().push((k, p.half[0], way(p.line[0], p.line[1])));
        arms.entry(key(p.line[n - 1])).or_default().push((k, p.half[n - 1], way(p.line[n - 1], p.line[n - 2])));
    }
    let stop = |at: Key, me: usize| {
        let a = &arms[&at];
        let mine = a.iter().find(|x| x.0 == me).unwrap().2;
        let bend = a.iter().filter(|x| x.0 != me).map(|x| (-mine[0] * x.2[0] - mine[1] * x.2[1]).clamp(-1.0, 1.0).acos()).fold(0.0, f64::max);
        if a.len() < 3 && bend < 0.6 { 2.5 } else { a.iter().filter(|x| x.0 != me).map(|x| x.1).fold(0.0, f64::max) + 2.0 }
    };
    let (mut out, mut lost) = (vec![], [0; 3]);
    for (k, p) in pieces.iter().enumerate() {
        let all = long(&p.line);
        let narrow = p.half.iter().copied().fold(f64::MAX, f64::min) * 2.0;
        let ways: &[bool] = match p.way { 0 => &[true, false], w if w > 0 => &[true], _ => &[false] };
        let most = narrow / ways.len() as f64;
        let of = (p.lanes / ways.len()).max(1).min((most / LEAST).floor() as usize);
        if of == 0 { lost[0] += ways.len(); continue }
        let before = out.len();
        for &along in ways {
            let (line, half): (Vec<P>, Vec<f64>) = if along { (p.line.clone(), p.half.clone()) } else { (p.line.iter().rev().copied().collect(), p.half.iter().rev().copied().collect()) };
            let (from, to) = (key(line[0]), key(*line.last().unwrap()));
            let (a, b) = (stop(from, k), stop(to, k));
            let room = (all - 1.0).max(0.4);
            let (a, b) = if a + b > room { (a * room / (a + b), b * room / (a + b)) } else { (a, b) };
            for side in 0..of {
                let place = |i: usize| { let w = (half[i] * 2.0 / ways.len() as f64 / of as f64).min(3.6); if p.way == 0 { (side as f64 + 0.5) * w } else { (side as f64 + 0.5 - of as f64 / 2.0) * w } };
                let first = cut(&beside(&line, place), a, long(&line) - b);
                if first.len() < 2 { continue }
                // One shift for the whole lane: cars do not wind around every parked one.
                let push = (0..first.len()).map(|i| parked.aside(first[i], way(first[i.min(first.len() - 2)], first[i.min(first.len() - 2) + 1]), CAR + 0.2)).fold(0.0, f64::max);
                let least = (0..half.len()).map(|i| place(i) - if p.way == 0 { CAR + 0.12 } else { CAR + 0.3 - half[i] }).fold(f64::MAX, f64::min);
                if push > least.min(1.3) || (push > 0.0 && of > 1 && side == 0) { lost[2] += 1; continue }
                let line = if push > 0.0 { cut(&beside(&line, |i| place(i) - push), a, long(&line) - b) } else { first };
                out.push(Lane { only: None, line, from, to, piece: k, along, side, rank: p.rank, speed: p.speed });
            }
        }
        // Between two rows of parked cars there is often room for one only. In life they wait for each other; here such a street goes one way from end to end. Both ways are made; `choose` takes one.
        if out.len() == before && p.way == 0 && narrow > 4.4 {
            let (from, to) = (key(p.line[0]), key(*p.line.last().unwrap()));
            let (a, b, room) = (stop(from, k), stop(to, k), (all - 1.0).max(0.4));
            let (a, b) = if a + b > room { (a * room / (a + b), b * room / (a + b)) } else { (a, b) };
            let way_on = [0.0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2].into_iter().filter(|o: &f64| o.abs() + CAR + 0.2 < narrow / 2.0).map(|o| cut(&beside(&p.line, |_| o), a, all - b))
                .find(|l| l.len() > 1 && (0..l.len()).all(|i| { let j = i.min(l.len() - 2); parked.clear(l[i], way(l[j], l[j + 1]), CAR + 0.2) }));
            if let Some(line) = way_on {
                lost[1] += 1;
                let speed = p.speed.min(8.0);
                out.push(Lane { only: Some(p.street), line: line.iter().rev().copied().collect(), from: to, to: from, piece: k, along: false, side: 0, rank: p.rank, speed });
                out.push(Lane { only: Some(p.street), line, from, to, piece: k, along: true, side: 0, rank: p.rank, speed });
            }
        }
    }
    (out, lost)
}

/// Where the map draws two roads side by side, a lane of one can lie on a lane of the other. The one of the smaller road goes, or the shorter one.
/// Lanes that part, join or run together the same way for a while stay: the cars look out for each other there. Against each other they could not.
fn apart(lanes: Vec<Lane>) -> (Vec<Lane>, usize) {
    let cell = |p: P| ((p[0] / 6.0).floor() as i64, (p[1] / 6.0).floor() as i64);
    let mut at: HashMap<(i64, i64), Vec<(usize, P, [f64; 2])>> = HashMap::new();
    for (k, l) in lanes.iter().enumerate() { for w in l.line.windows(2) { for h in [0.25, 0.75] { let p = mix(w[0], w[1], h); at.entry(cell(p)).or_default().push((k, p, way(w[0], w[1]))) } } }
    // Metres that two lanes lie on each other: the same way, any other way.
    let mut touch: BTreeMap<(usize, usize), [f64; 2]> = BTreeMap::new();
    for (c, here) in &at { for (k, p, u) in here {
        let mut seen: BTreeMap<usize, bool> = BTreeMap::new();
        for (o, q, v) in (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten() {
            if *o <= *k || lanes[*o].piece == lanes[*k].piece || dist(*p, *q) > 2.1 || (p[2] - q[2]).abs() > 3.0 { continue }
            *seen.entry(*o).or_default() |= u[0] * v[0] + u[1] * v[1] < 0.8;
        }
        for (o, other) in seen { touch.entry((*k, o)).or_default()[other as usize] += 2.0 }
    } }
    let mut gone = vec![false; lanes.len()];
    for ((a, b), [with, other]) in touch {
        let (x, y) = (&lanes[a], &lanes[b]);
        let meet = x.from == y.from || x.to == y.to || x.from == y.to || x.to == y.from;
        let (sx, sy) = (long(&x.line), long(&y.line));
        if gone[a] || gone[b] || with < 60.0 && other < if meet { 20.0 } else { 10.0_f64.min(sx.min(sy) * 0.6) } { continue }
        gone[if (x.rank, sx) >= (y.rank, sy) { b } else { a }] = true;
    }
    let n = gone.iter().filter(|g| **g).count();
    (lanes.into_iter().zip(gone).filter(|x| !x.1).map(|x| x.0).collect(), n)
}

/// Who waits at the end of a lane must not stand in the way of those who turn: a lane that another one's curve sweeps over ends earlier. Gives how many.
fn make_room(lanes: &mut [Lane]) -> usize {
    let mut short = BTreeSet::new();
    for _ in 0..6 {
        let all = turns(lanes);
        let mut at: HashMap<Key, Vec<&Turn>> = HashMap::new();
        for t in &all { at.entry(t.at).or_default().push(t) }
        let cramped: Vec<usize> = (0..lanes.len()).filter(|k| {
            let l = &lanes[*k];
            let end = *l.line.last().unwrap();
            long(&l.line) > 8.5 && at.get(&l.to).is_some_and(|a| a.iter().any(|t| t.from != *k && lanes[t.from].piece != l.piece && t.line.iter().any(|p| dist(*p, end) < 2.2 && (p[2] - end[2]).abs() < 3.0)))
        }).collect();
        if cramped.is_empty() { break }
        for k in cramped { let all = long(&lanes[k].line); lanes[k].line = cut(&lanes[k].line, 0.0, all - 1.5); short.insert(k); }
    }
    short.len()
}

/// Where a small street joins at a sharp angle, its cars would wait with the nose in the lane of the bigger one: its lanes end earlier. Gives how many.
fn step_back(lanes: &mut [Lane]) -> usize {
    let mut at: HashMap<Key, Vec<usize>> = HashMap::new();
    for (k, l) in lanes.iter().enumerate() { at.entry(l.to).or_default().push(k); at.entry(l.from).or_default().push(k) }
    let mut short = 0;
    for k in 0..lanes.len() {
        let l = &lanes[k];
        let others: Vec<usize> = at[&l.to].iter().copied().filter(|o| *o != k && lanes[*o].piece != l.piece && (lanes[*o].rank, *o) > (l.rank, k)).collect();
        let all = long(&l.line);
        let free = |p: P| others.iter().all(|o| lanes[*o].line.windows(2).all(|w| {
            let (u, d) = (way(w[0], w[1]), dist(w[0], w[1]));
            let s = ((p[0] - w[0][0]) * u[0] + (p[1] - w[0][1]) * u[1]).clamp(0.0, d);
            (p[2] - w[0][2]).abs() > 3.0 || (w[0][0] + u[0] * s - p[0]).hypot(w[0][1] + u[1] * s - p[1]) > 2.4
        }));
        if free(*l.line.last().unwrap()) { continue }
        let Some(back) = (1..=25).map(|b| b as f64).take_while(|b| all - b > 7.0).find(|b| free(*cut(&l.line, 0.0, all - b).last().unwrap())) else { continue };
        lanes[k].line = cut(&lanes[k].line, 0.0, all - back);
        short += 1;
    }
    short
}

fn turns(lanes: &[Lane]) -> Vec<Turn> {
    let mut start: BTreeMap<Key, Vec<usize>> = BTreeMap::new();
    for (k, l) in lanes.iter().enumerate() { start.entry(l.from).or_default().push(k) }
    let mut out = vec![];
    for (k, l) in lanes.iter().enumerate() {
        let (a, u) = (*l.line.last().unwrap(), way(l.line[l.line.len() - 2], *l.line.last().unwrap()));
        let Some(next) = start.get(&l.to) else { continue };
        let ways: BTreeSet<(usize, bool)> = next.iter().map(|n| (lanes[*n].piece, lanes[*n].along)).filter(|w| w.0 != l.piece).collect();
        for w in ways {
            let mut there: Vec<usize> = next.iter().copied().filter(|n| (lanes[*n].piece, lanes[*n].along) == w).collect();
            there.sort_by_key(|n| lanes[*n].side);
            let v = way(lanes[there[0]].line[0], lanes[there[0]].line[1]);
            let bend = (u[0] * v[1] - u[1] * v[0]).atan2(u[0] * v[0] + u[1] * v[1]).to_degrees();
            if bend.abs() > 140.0 { continue }
            // Left turns from the lane at the middle, right turns from the one at the kerb, straight on from any.
            let (first, last) = (!lanes.iter().skip(k.saturating_sub(6)).take(6).any(|x| x.piece == l.piece && x.along == l.along && x.side < l.side), !lanes.iter().skip(k + 1).take(6).any(|x| x.piece == l.piece && x.along == l.along && x.side > l.side));
            let to = if bend > 40.0 { if !first { continue } there[0] } else if bend < -40.0 { if !last { continue } *there.last().unwrap() }
                else { *there.iter().min_by_key(|n| (lanes[**n].side as i64 - l.side as i64).abs()).unwrap() };
            let b = lanes[to].line[0];
            if dist(a, b) < 0.05 { continue }
            let v = way(lanes[to].line[0], lanes[to].line[1]);
            let line = curve(a, u, b, v);
            let tight = line.windows(3).map(|w| round(w[0], w[1], w[2])).fold(1e9, f64::min);
            if tight < 3.2 { continue }
            let speed = (3.6 * tight).sqrt().min(l.speed.max(lanes[to].speed));
            let weight = (if bend.abs() < 40.0 { 6.0 } else if bend < 0.0 { 2.0 } else { 1.5 }) * 1.5f64.powi(lanes[to].rank as i32 - 1);
            out.push(Turn { line, from: k, to, speed, weight, at: l.to });
        }
    }
    untangle(lanes, out)
}

/// Two ways out of lanes that lie beside each other never cross: at a small square the two cars on them stood nose to nose for ever (x 2636, y 2830). The rarer one goes,
/// if its lane has another way on.
fn untangle(lanes: &[Lane], turns: Vec<Turn>) -> Vec<Turn> {
    let cross = |a: &[P], b: &[P]| a.windows(2).any(|p| b.windows(2).any(|q| {
        let side = |a: P, b: P, c: P| (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        side(p[0], p[1], q[0]) * side(p[0], p[1], q[1]) < 0.0 && side(q[0], q[1], p[0]) * side(q[0], q[1], p[1]) < 0.0
    }));
    let mut from: BTreeMap<(usize, bool), Vec<usize>> = BTreeMap::new();
    for (k, t) in turns.iter().enumerate() { from.entry((lanes[t.from].piece, lanes[t.from].along)).or_default().push(k) }
    let mut ways: HashMap<usize, usize> = HashMap::new();
    // A way that ends soon after is none.
    let good = alive(lanes, &turns, vec![true; lanes.len()]);
    let on = |t: &Turn| good[t.from] && good[t.to];
    for t in turns.iter().filter(|t| on(t)) { *ways.entry(t.from).or_default() += 1 }
    let mut gone = vec![false; turns.len()];
    for same in from.values() {
        for (n, &a) in same.iter().enumerate() {
            for &b in &same[n + 1..] {
                if gone[a] || gone[b] || turns[a].from == turns[b].from || !cross(&turns[a].line, &turns[b].line) { continue }
                let order = if turns[a].weight < turns[b].weight { [a, b] } else { [b, a] };
                if let Some(&k) = order.iter().find(|k| !on(&turns[**k]) || ways[&turns[**k].from] > 1) {
                    gone[k] = true;
                    if on(&turns[k]) { *ways.get_mut(&turns[k].from).unwrap() -= 1 }
                }
            }
        }
    }
    turns.into_iter().zip(gone).filter(|t| !t.1).map(|t| t.0).collect()
}

/// Which of the lanes in `use_` go on for ever: one without a way on goes, again and again, until all that are left have one.
fn alive(lanes: &[Lane], turns: &[Turn], mut good: Vec<bool>) -> Vec<bool> {
    loop {
        let mut on = vec![false; lanes.len()];
        for t in turns { if good[t.from] && good[t.to] { on[t.from] = true } }
        let mut all = true;
        for k in 0..lanes.len() { if good[k] && !on[k] { good[k] = false; all = false } }
        if all { return good }
    }
}
/// One way for every street with room for one lane only: the way that leaves the most road to drive on.
fn choose(lanes: &[Lane], turns: &[Turn]) -> Vec<bool> {
    let mut of: BTreeMap<usize, Vec<usize>> = BTreeMap::new();
    for (k, l) in lanes.iter().enumerate() { if let Some(s) = l.only { of.entry(s).or_default().push(k) } }
    let size: Vec<f64> = lanes.iter().map(|l| long(&l.line)).collect();
    let sum = |good: &[bool]| good.iter().zip(&size).filter(|x| *x.0).map(|x| x.1).sum::<f64>();
    let mut use_: Vec<bool> = lanes.iter().map(|l| l.only.is_none() || l.along).collect();
    let mut best = alive(lanes, turns, use_.clone());
    for _ in 0..3 {
        let before = sum(&best);
        for street in of.values() {
            for k in street { use_[*k] = !use_[*k] }
            let now = alive(lanes, turns, use_.clone());
            if sum(&now) > sum(&best) + 1.0 { best = now } else { for k in street { use_[*k] = !use_[*k] } }
        }
        if sum(&best) < before + 1.0 { break }
    }
    best
}
/// Only the good lanes and the turns between them, counted anew.
fn prune(lanes: Vec<Lane>, turns: Vec<Turn>) -> (Vec<Lane>, Vec<Turn>) {
    let good = choose(&lanes, &turns);
    let mut number = vec![usize::MAX; lanes.len()];
    let mut n = 0;
    for k in 0..lanes.len() { if good[k] { number[k] = n; n += 1 } }
    let turns = turns.into_iter().filter(|t| good[t.from] && good[t.to]).map(|t| Turn { from: number[t.from], to: number[t.to], ..t }).collect();
    (lanes.into_iter().enumerate().filter(|(k, _)| good[*k]).map(|x| x.1).collect(), turns)
}

/// Which turns of one crossing come in each other's way: their lines pass closer than a car is wide. Two from the same lane follow each other and don't count.
fn clashes(turns: &[Turn]) -> Vec<Vec<usize>> {
    let mut at: BTreeMap<Key, Vec<usize>> = BTreeMap::new();
    for (k, t) in turns.iter().enumerate() { at.entry(t.at).or_default().push(k) }
    let mut out = vec![vec![]; turns.len()];
    for all in at.values() { for (i, a) in all.iter().enumerate() { for b in &all[i + 1..] {
        let (x, y) = (&turns[*a], &turns[*b]);
        if x.from == y.from { continue }
        if x.line.iter().any(|p| y.line.iter().any(|q| dist(*p, *q) < 2.2 && (p[2] - q[2]).abs() < 3.0)) { out[*a].push(*b); out[*b].push(*a) }
    } } }
    out
}

/// Where a driver waits for a traffic light, from citygen: `line` is the middle of the street there, `way` how the driver looks, `cross` the crossing.
struct Light { line: P, way: [f64; 2], cross: [f64; 2], shift: f64, green: f64 }
fn lights(doc: &serde_json::Value) -> Vec<Light> {
    let n = |v: &serde_json::Value, i: usize| v[i].as_f64().expect("a number of a light");
    doc["lights"].as_array().map_or(vec![], |a| a.iter().map(|l| Light { line: [0, 1, 2].map(|i| n(&l["line"], i)), way: [0, 1].map(|i| n(&l["way"], i)), cross: [0, 1].map(|i| n(&l["cross"], i)),
        shift: l["shift"].as_f64().unwrap(), green: l["green"].as_f64().unwrap() }).collect())
}
/// How far along a lane its cars wait for a light, and when that light is green. None between the two halves of a crossing where a car would stand across the first.
fn waits(lane: &Lane, half: f64, lights: &[Light]) -> Option<(f64, f64, f64)> {
    let all = long(&lane.line);
    let apart = |k: Key, q: [f64; 2]| (k.0 as f64 / 10.0 - q[0]).hypot(k.1 as f64 / 10.0 - q[1]);
    let (starts, ends) = (lights.iter().any(|o| apart(lane.from, o.cross) < 0.2), lights.iter().any(|o| apart(lane.to, o.cross) < 0.2));
    let mut best: Option<(f64, f64, f64)> = None;
    for g in lights {
        // The line may lie a little behind the end of the lane, where the turn begins; but not behind another crossing.
        let behind = if !ends || apart(lane.to, g.cross) < 0.2 { 15.0 } else { 0.0 };
        // The nearest spot of the lane to the light. At a bend it can lie between two pieces: then it is their corner.
        let (mut s, mut near) = (0.0, (f64::MAX, 0.0, false));
        for (i, w) in lane.line.windows(2).enumerate() {
            let (u, d) = (way(w[0], w[1]), dist(w[0], w[1]));
            let along = (g.line[0] - w[0][0]) * u[0] + (g.line[1] - w[0][1]) * u[1];
            let on = along.clamp(0.0, if i + 2 == lane.line.len() { d + behind } else { d });
            let far = (w[0][0] + u[0] * on - g.line[0]).hypot(w[0][1] + u[1] * on - g.line[1]);
            let before = i > 0 || along > -0.5;
            if far < near.0 { near = (far, s + on, before && u[0] * g.way[0] + u[1] * g.way[1] > 0.8 && (w[0][2] - g.line[2]).abs() < 2.5) }
            s += d;
        }
        let at = near.1.min(all - 0.3);
        // From the middle of a crossing one drives out, unless there is room for a car to wait. Where there is none the city sets no lamp either.
        if starts && at < 7.0 && apart(lane.from, g.cross) < 40.0 { continue }
        if near.2 && near.0 < half + 1.5 && best.is_none_or(|b| at > b.0) { best = Some((at, g.shift, g.green)) }
    }
    best
}

/// Little endian: "BTRF", version 2, how many paths, points, links, clashes, how many of the paths are lanes, and as floats the seconds of one round of the lights and of amber; then for each path eleven numbers of four bytes
/// (first point, points, first link, links, first clash, clashes, big how the street is, and as floats the speed in m/s, how far along it the cars wait for a light or -1, and the `shift` and `green` of that light, see citygen's lights.rs); then the points as x, y, z in metres, the links
/// (which path, how likely as a float), and the clashes. The lanes come first, the turns after them.
fn write(lanes: &[Lane], turns: &[Turn], clash: &[Vec<usize>], wait: &[Option<(f64, f64, f64)>], clock: [f64; 2]) -> Vec<u8> {
    let (mut heads, mut points, mut links, mut crosses) = (vec![], vec![], vec![], vec![]);
    let mut of: Vec<Vec<usize>> = vec![vec![]; lanes.len()];
    for (k, t) in turns.iter().enumerate() { of[t.from].push(k) }
    let (mut np, mut nl, mut nc) = (0u32, 0u32, 0u32);
    let mut put = |line: &[P], next: Vec<(usize, f64)>, clash: &[usize], rank: u8, speed: f64, wait: Option<(f64, f64, f64)>| {
        for v in [np, line.len() as u32, nl, next.len() as u32, nc, clash.len() as u32, rank as u32] { heads.extend(v.to_le_bytes()) }
        let w = wait.unwrap_or((-1.0, 0.0, 1.0));
        for v in [speed, w.0, w.1, w.2] { heads.extend((v as f32).to_le_bytes()) }
        for p in line { for v in p { points.extend((*v as f32).to_le_bytes()) } }
        for (n, w) in &next { links.extend((*n as u32).to_le_bytes()); links.extend((*w as f32).to_le_bytes()) }
        for c in clash { crosses.extend(((c + lanes.len()) as u32).to_le_bytes()) }
        np += line.len() as u32; nl += next.len() as u32; nc += clash.len() as u32;
    };
    for (k, l) in lanes.iter().enumerate() { put(&l.line, of[k].iter().map(|t| (t + lanes.len(), turns[*t].weight)).collect(), &[], l.rank, l.speed, wait[k]) }
    for (k, t) in turns.iter().enumerate() { put(&t.line, vec![(t.to, 1.0)], &clash[k], lanes[t.from].rank, t.speed, None) }
    let mut out = b"BTRF".to_vec();
    for v in [2, (lanes.len() + turns.len()) as u32, np, nl, nc, lanes.len() as u32] { out.extend(v.to_le_bytes()) }
    for v in clock { out.extend((v as f32).to_le_bytes()) }
    for part in [heads, points, links, crosses] { out.extend(part) }
    out
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let from = std::path::Path::new(a.get(1).expect("traffic <folder of the city> [out]"));
    let out = a.get(2).map_or_else(|| from.join("traffic.bin"), Into::into);
    let doc: serde_json::Value = serde_json::from_slice(&std::fs::read(from.join("city.json")).expect("city.json")).expect("city.json");
    let cars: serde_json::Value = serde_json::from_slice(&std::fs::read(a.get(3).map_or("art/cars/cars.json", |s| s)).expect("cars.json")).expect("cars.json");
    let sizes = cars.as_object().and_then(|c| c.get("pieces").and_then(|c| c.as_object().cloned())).expect("cars by name");
    let raw = std::fs::read(from.join("copies.bin")).expect("copies.bin");
    let mut parked = Parked(HashMap::new());
    let mut stand = 0;
    for c in doc["copies"].as_array().expect("copies") {
        let Some(size) = sizes.get(c["part"].as_str().unwrap()) else { continue };
        let (length, width) = (size["length"].as_f64().expect("length"), size["width"].as_f64().expect("width"));
        for k in 0..c["count"].as_u64().unwrap() as usize {
            let o = (c["first"].as_u64().unwrap() as usize + k) * 48;
            let n: Vec<f64> = (0..9).map(|i| f32::from_le_bytes(raw[o + i * 4..o + i * 4 + 4].try_into().unwrap()) as f64).collect();
            // The turn is the way its right side looks, counted as Unreal does: to the south for a positive one. The car stands square to that.
            let t = n[3].to_radians();
            let p = [n[0], n[1], n[2]];
            parked.0.entry(Parked::cell(p)).or_default().push((p, [t.sin(), t.cos()], length / 2.0, width / 2.0));
            stand += 1;
        }
    }
    let pieces = pieces(&doc);
    let (all, lost) = lanes(&pieces, &parked);
    let made = all.len();
    let (mut all, double) = apart(all);
    println!("{} lanes end earlier, where they join at a sharp angle", step_back(&mut all));
    println!("{} lanes end earlier, or who waits there would stand in the way of the others", make_room(&mut all));
    let turned = turns(&all);
    let (lanes, turns) = prune(all, turned);
    let clash = clashes(&turns);
    let lit = lights(&doc);
    let wait: Vec<_> = lanes.iter().map(|l| waits(l, pieces[l.piece].half.iter().copied().fold(0.0, f64::max), &lit)).collect();
    println!("traffic lights: {} places to wait on the map, {} lanes wait at one", lit.len(), wait.iter().flatten().count());
    let km = |r: std::ops::RangeInclusive<u8>| lanes.iter().filter(|l| r.contains(&l.rank)).map(|l| long(&l.line)).sum::<f64>() / 1000.0;
    println!("{} pieces of street, {stand} parked cars; lanes {made}, {} of them the only one of a narrow street; left out: {} too narrow, {} for parked cars, {double} on another lane", pieces.len(), lost[1], lost[0], lost[2]);
    println!("lanes with a way on: {} ({:.0} km on big roads, {:.0} km on middle ones, {:.0} km on small ones), {} turns, {} pairs that cross", lanes.len(), km(4..=6), km(2..=3), km(1..=1), turns.len(), clash.iter().map(Vec::len).sum::<usize>() / 2);
    let bad = check(&lanes, &turns, &parked);
    for b in bad.iter().take(8) { println!("  {b}") }
    std::fs::write(&out, write(&lanes, &turns, &clash, &wait, ["light_round", "light_amber"].map(|k| doc[k].as_f64().unwrap_or(44.0)))).expect("write traffic.bin");
    if !bad.is_empty() { println!("TRAFFIC FAILED: {} faults", bad.len()); std::process::exit(1) }
    println!("TRAFFIC OK");
}

/// What must hold for every lane and turn, asked of the finished lines.
fn check(lanes: &[Lane], turns: &[Turn], parked: &Parked) -> Vec<String> {
    let mut bad = vec![];
    if lanes.len() < 1000 { bad.push(format!("only {} lanes", lanes.len())) }
    for t in turns {
        let (a, b) = (*lanes[t.from].line.last().unwrap(), lanes[t.to].line[0]);
        if dist(a, t.line[0]) > 0.02 || dist(b, *t.line.last().unwrap()) > 0.02 { bad.push(format!("a turn does not begin or end at its lanes at {:.0} {:.0}", a[0], a[1])) }
    }
    for l in lanes { for w in l.line.windows(2) {
        let m = mix(w[0], w[1], 0.5);
        for (q, v, long, wide) in parked.near(m) {
            let (dx, dy) = (m[0] - q[0], m[1] - q[1]);
            if (q[2] - m[2]).abs() < 3.0 && (dx * v[0] + dy * v[1]).abs() < *long && (dx * v[1] - dy * v[0]).abs() < wide + CAR * 0.9 { bad.push(format!("a parked car in the lane at {:.0} {:.0}", q[0], q[1])); }
        }
    } }
    bad
}

#[cfg(test)]
mod tests {
    use super::*;
    fn street(line: &[[f64; 2]], width: f64, lanes: usize, way: i64) -> Piece { fine(Piece { street: 0, line: line.iter().map(|p| [p[0], p[1], 0.0]).collect(), half: vec![width / 2.0; line.len()], lanes, way, rank: 3, speed: 13.0 }) }
    fn none() -> Parked { Parked(HashMap::new()) }
    #[test]
    fn cars_keep_to_the_right() {
        let (l, _) = lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 7.0, 2, 0)], &none());
        assert_eq!(l.len(), 2);
        let (there, back) = (l.iter().find(|x| x.along).unwrap(), l.iter().find(|x| !x.along).unwrap());
        assert!(there.line.iter().all(|p| (p[1] + 1.75).abs() < 0.01), "eastwards on the south side: {:?}", there.line);
        assert!(back.line.iter().all(|p| (p[1] - 1.75).abs() < 0.01) && back.line[0][0] > 90.0);
    }
    #[test]
    fn a_parked_car_pushes_the_lane_or_closes_it() {
        let mut p = none();
        p.0.entry(Parked::cell([50.0, -3.4, 0.0])).or_default().push(([50.0, -3.4, 0.0], [1.0, 0.0], 2.2, 0.9));
        let road = |w: f64| lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], w, 2, 0)], &p).0;
        let wide = road(9.0);
        assert_eq!(wide.len(), 2);
        let there = wide.iter().find(|x| x.along).unwrap();
        assert!((there.line[1][1] + 1.3).abs() < 0.02, "{:?}", there.line);
        let mut q = none();
        q.0.entry(Parked::cell([50.0, -2.4, 0.0])).or_default().push(([50.0, -2.4, 0.0], [1.0, 0.0], 2.2, 0.9));
        assert_eq!(lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 6.5, 2, 0)], &q).0.len(), 1, "no room between the car and the other direction");
    }
    #[test]
    fn between_two_rows_of_parked_cars_goes_one_lane_in_the_middle() {
        let mut p = none();
        for y in [-2.8, 2.8] { for x in 0..20 { let q = [x as f64 * 5.0, y, 0.0]; p.0.entry(Parked::cell(q)).or_default().push((q, [1.0, 0.0], 2.2, 0.9)) } }
        let (l, _) = lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 6.5, 2, 0)], &p);
        assert_eq!(l.len(), 2, "both ways, to choose from");
        assert!(l.iter().all(|x| x.only.is_some() && x.piece == 0) && l[0].line.iter().all(|q| q[1].abs() < 0.31), "{:?}", l[0].line);
    }
    #[test]
    fn two_roads_on_top_of_each_other_keep_the_bigger_one() {
        let mut small = street(&[[0.0, 1.0], [90.0, 1.0]], 4.0, 1, 1); small.rank = 1;
        let (l, _) = lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 4.0, 1, 1), small, street(&[[0.0, 8.0], [90.0, 8.0]], 4.0, 1, 1)], &none());
        let (l, n) = apart(l);
        assert_eq!((l.len(), n), (2, 1));
        assert!(l.iter().all(|x| x.rank == 3));
    }
    #[test]
    fn a_ring_goes_on_and_a_dead_end_goes() {
        let c = [[0.0, 0.0], [80.0, 0.0], [80.0, 80.0], [0.0, 80.0]];
        let mut p: Vec<Piece> = (0..4).map(|k| street(&[c[k], c[(k + 1) % 4]], 8.0, 1, 1)).collect();
        p.push(street(&[[80.0, 0.0], [160.0, 0.0]], 8.0, 1, 1));
        let (l, _) = lanes(&p, &none());
        assert_eq!(l.len(), 5);
        let t = turns(&l);
        let (l, t) = prune(l, t);
        assert_eq!((l.len(), t.len()), (4, 4));
        assert!(check(&l, &t, &none()).iter().all(|b| b.starts_with("only")));
    }
    #[test]
    fn cars_wait_at_the_light_and_not_in_the_middle_of_the_crossing() {
        // A street that first crosses one half of a wide road at x 100, then the other half at x 115.
        let (l, _) = lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 8.0, 1, 1), street(&[[100.0, 0.0], [115.0, 0.0]], 8.0, 1, 1), street(&[[115.0, 0.0], [200.0, 0.0]], 8.0, 1, 1)], &none());
        let light = |x: f64, way: f64, cross: f64| Light { line: [x, 0.0, 0.0], way: [way, 0.0], cross: [cross, 0.0], shift: 0.25, green: 0.5 };
        let g = [light(90.0, 1.0, 100.0), light(105.0, 1.0, 115.0), light(125.0, -1.0, 115.0)];
        let w: Vec<_> = l.iter().map(|l| waits(l, 4.0, &g)).collect();
        assert!(w[0].is_some_and(|w| (w.0 - 87.5).abs() < 0.6 && w.1 == 0.25 && w.2 == 0.5), "{w:?}");
        assert!(w[1].is_none() && w[2].is_none(), "{w:?}");
    }
    #[test]
    fn who_joins_at_a_sharp_angle_waits_beside_the_road_and_not_in_it() {
        let mut small = street(&[[0.0, -40.0], [100.0, 0.0]], 4.0, 1, 1); small.rank = 1;
        let (mut l, _) = lanes(&[street(&[[0.0, 0.0], [100.0, 0.0]], 4.0, 1, 1), small, street(&[[100.0, 0.0], [200.0, 0.0]], 4.0, 1, 1)], &none());
        let end = |l: &Lane| l.line.last().unwrap()[1].abs();
        assert!(end(&l[1]) < 2.0, "the test tests nothing: {:?}", l[1].line.last());
        assert_eq!(step_back(&mut l), 1);
        assert!(end(&l[1]) > 2.4 && end(&l[1]) < 3.2, "{:?}", l[1].line.last());
        assert!(turns(&l).iter().any(|t| t.from == 1), "it still gets on");
    }
    #[test]
    fn who_waits_leaves_room_for_those_who_turn() {
        // Two streets come close beside each other to one point, a third goes on: the curve of one goes past the nose of the other.
        let (mut l, _) = lanes(&[street(&[[-60.0, 60.0], [0.0, 0.0]], 6.0, 1, 1), street(&[[-80.0, 38.0], [0.0, 0.0]], 6.0, 1, 1), street(&[[0.0, 0.0], [-20.0, -80.0]], 6.0, 1, 1), street(&[[0.0, 0.0], [80.0, 0.0]], 6.0, 1, 1)], &none());
        let near = |l: &[Lane]| turns(l).iter().flat_map(|t| l.iter().enumerate().filter(|(k, o)| *k != t.from && o.to == t.at).flat_map(|(_, o)| t.line.iter().map(|p| dist(*p, *o.line.last().unwrap()))).collect::<Vec<_>>()).fold(1e9, f64::min);
        assert!(near(&l) < 2.2, "the test tests nothing: {}", near(&l));
        assert!(make_room(&mut l) > 0);
        assert!(near(&l) >= 2.2, "{}", near(&l));
        assert!(turns(&l).len() >= 3);
    }
    #[test]
    fn every_lane_of_a_road_that_bends_sees_its_light() {
        // The light stands just where the road bends: beside the corner no piece of the outer lanes is square to it.
        for bend in [-20.0f64, 20.0] {
            let (c, s) = (bend.to_radians().cos(), bend.to_radians().sin());
            let (l, _) = lanes(&[street(&[[0.0, 0.0], [90.0, 0.0], [90.0 + 14.0 * c, 14.0 * s]], 14.0, 4, 1), street(&[[90.0 + 14.0 * c, 14.0 * s], [200.0, 14.0 * s]], 14.0, 4, 1)], &none());
            let g = [Light { line: [90.0, 0.0, 0.0], way: [c, s], cross: [90.0 + 14.0 * c, 14.0 * s], shift: 0.0, green: 0.5 }];
            let first: Vec<_> = l.iter().filter(|l| l.piece == 0).map(|l| waits(l, 7.0, &g)).collect();
            assert!(first.len() == 4 && first.iter().all(|w| w.is_some_and(|w| (w.0 - 87.5).abs() < 4.0)), "{first:?}");
            assert!(l.iter().filter(|l| l.piece == 1).all(|l| waits(l, 7.0, &g).is_none()));
        }
    }
}
