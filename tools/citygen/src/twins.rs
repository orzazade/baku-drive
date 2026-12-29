//! Big roads as a surveyor lays them out, not as somebody clicked them on a photo. In the map each half of an avenue is a line of its own with a corner every 30 to 100 m, and what lies between
//! the halves is only what the two leave over: on Mehdi Huseyn Street and Parlament Avenue the strip was 0.4 m wide here and 1.7 m there, and with it wobbled its kerb, its rails and the painted lines.
//! So first every big road gets soft bends. Then two halves that run side by side get one soft line between them, the strip gets one width from end to end, and each half lies along it.
use crate::{dist, mix, osm::{Map, P}, to_wall};
use std::collections::{HashMap, HashSet};

/// Metres from one point to the next.
const STEP: f64 = 5.0;
/// A road goes no further off its line in the map than this. The strips in the map are known to a metre or so.
const MOST: f64 = 1.5;
/// Between halves that lie this near or this far, `gap` from edge to edge, there is a strip. Wider ones are land, and run as they like.
const STRIP: std::ops::Range<f64> = -2.0..9.0;
/// Narrower than this no strip with two kerbs is built.
const LEAST: f64 = 0.8;
/// How much a road may get wider or narrower for each metre.
const TAPER: f64 = 0.1;

/// The softest line through `x`, held at each point as hard as `hold` says. `soft`: how much a bend counts. Bends shorter than about 31 m times the fourth root of it go.
pub fn softly(x: &[f64], hold: &[f64], soft: f64) -> Vec<f64> {
    let n = x.len();
    if n < 3 { return x.to_vec() }
    // Five bands of a symmetric matrix, and one sweep down and one up.
    let (mut a, mut b, mut c) = (hold.to_vec(), vec![0.0; n], vec![0.0; n]);
    for i in 1..n - 1 {
        a[i - 1] += soft; a[i] += 4.0 * soft; a[i + 1] += soft;
        b[i - 1] -= 2.0 * soft; b[i] -= 2.0 * soft;
        c[i - 1] += soft;
    }
    let mut y: Vec<f64> = x.iter().zip(hold).map(|(x, w)| x * w).collect();
    for i in 0..n {
        let d = a[i].max(1e-9);
        if i + 1 < n { let f = b[i] / d; a[i + 1] -= f * b[i]; if i + 2 < n { b[i + 1] -= f * c[i] } y[i + 1] -= f * y[i] }
        if i + 2 < n { let f = c[i] / d; a[i + 2] -= f * c[i]; y[i + 2] -= f * y[i] }
    }
    for i in (0..n).rev() {
        let mut v = y[i];
        if i + 1 < n { v -= b[i] * y[i + 1] }
        if i + 2 < n { v -= c[i] * y[i + 2] }
        y[i] = v / a[i].max(1e-9);
    }
    y
}
fn soft_line(l: &[P], hold: &[f64], soft: f64) -> Vec<P> {
    let [x, y] = [0, 1].map(|k| softly(&l.iter().map(|p| p[k] - l[0][k]).collect::<Vec<_>>(), hold, soft));
    x.into_iter().zip(y).map(|(x, y)| [x + l[0][0], y + l[0][1]]).collect()
}
fn way(l: &[P], i: usize) -> P {
    let (a, b) = (l[i.saturating_sub(1)], l[(i + 1).min(l.len() - 1)]);
    let d = dist(a, b).max(1e-6);
    [(b[0] - a[0]) / d, (b[1] - a[1]) / d]
}

/// A big road from where it begins to where it ends, over all the pieces it has in the map, in the way one drives there.
struct Chain { was: Vec<P>, now: Vec<P>, half: Vec<f64>, /// The point of the map here, if there is one.
    node: Vec<Option<i64>>, /// Bridges and tunnels stand where they are.
    still: Vec<bool>, one_way: bool, /// Its pieces: the road, whether it runs the other way, and its first and last point.
    pieces: Vec<(usize, bool, usize, usize)> }

/// One point of a road: its number, where it is, half the width of the road there, and whether it has to stay.
type Spot = (i64, P, f64, bool);

/// `line`: the points of a road, as the map has them.
fn chains(m: &Map, line: &dyn Fn(usize) -> Vec<Spot>) -> Vec<Chain> {
    let lines: Vec<Vec<Spot>> = m.roads.iter().enumerate().map(|(k, r)| if matches!(r.kind.trim_end_matches("_link"), "motorway" | "trunk" | "primary" | "secondary" | "tertiary") { line(k) } else { vec![] }).collect();
    let big = |r: usize| lines[r].len() > 1;
    // The nodes of a piece in the way one drives it.
    let nodes = |r: usize, back: bool| { let mut l = lines[r].clone(); if back { l.reverse() } l };
    let (mut from, mut to) = (HashMap::<i64, Vec<(usize, bool)>>::new(), HashMap::<i64, Vec<(usize, bool)>>::new());
    for r in (0..m.roads.len()).filter(|r| big(*r)) { for back in [false, true] {
        if m.roads[r].dir != 0 && back != (m.roads[r].dir < 0) { continue }
        let l = nodes(r, back);
        from.entry(l[0].0).or_default().push((r, back));
        to.entry(l[l.len() - 1].0).or_default().push((r, back));
    } }
    let ahead = |l: &[Spot], first: bool| { let k = if first { [0, 1] } else { [l.len() - 2, l.len() - 1] }; let (a, b) = (l[k[0]].1, l[k[1]].1); let d = dist(a, b).max(1e-6); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] };
    let mut used = HashSet::new();
    // How well one road goes on in the other: straight ahead, under the same name, as wide as before. At a fork the slip road does not take the big road along.
    let fits = |r: (usize, bool), o: (usize, bool)| -> f64 {
        if r.0 == o.0 || (m.roads[o.0].dir != 0) != (m.roads[r.0].dir != 0) { return -1.0 }
        let (u, v) = (ahead(&nodes(r.0, r.1), false), ahead(&nodes(o.0, o.1), true));
        let turn = u[0] * v[0] + u[1] * v[1];
        if turn < 0.9 { return -1.0 }
        turn + if m.roads[o.0].name == m.roads[r.0].name { 0.2 } else { 0.0 } - (m.roads[o.0].width - m.roads[r.0].width).abs() * 0.03
    };
    let best = |v: Vec<(f64, (usize, bool))>| v.into_iter().filter(|x| x.0 > 0.0).max_by(|a, b| a.0.total_cmp(&b.0).then(b.1.cmp(&a.1))).map(|x| x.1);
    let next = |r: usize, back: bool, used: &HashSet<usize>| -> Option<(usize, bool)> {
        let l = nodes(r, back);
        let on = best(from.get(&l[l.len() - 1].0)?.iter().map(|o| (fits((r, back), *o), *o)).collect())?;
        let came = best(to.get(&nodes(on.0, on.1)[0].0)?.iter().map(|o| (fits(*o, on), *o)).collect())?;
        (came == (r, back) && !used.contains(&on.0)).then_some(on)
    };
    let mut out = vec![];
    for r in 0..m.roads.len() {
        if !big(r) || used.contains(&r) { continue }
        used.insert(r);
        let mut all = vec![(r, m.roads[r].dir < 0)];
        while let Some(x) = next(all[all.len() - 1].0, all[all.len() - 1].1, &used) { used.insert(x.0); all.push(x) }
        // Against the way: what would go on into this one.
        loop {
            let (first, back) = all[0];
            let begin = nodes(first, back)[0].0;
            let without: HashSet<usize> = used.iter().copied().filter(|u| *u != first).collect();
            let Some(x) = to.get(&begin).into_iter().flatten().filter(|(o, _)| !used.contains(o)).copied().find(|(o, b)| next(*o, *b, &without) == Some((first, back))) else { break };
            used.insert(x.0);
            all.insert(0, x);
        }
        let mut c = Chain { was: vec![], now: vec![], half: vec![], node: vec![], still: vec![], one_way: m.roads[r].dir != 0, pieces: vec![] };
        for (r, back) in all {
            let begin = c.was.len().saturating_sub(1);
            for (n, p, half, still) in nodes(r, back) {
                if let Some(&a) = c.was.last() {
                    if c.node.last() == Some(&Some(n)) { *c.still.last_mut().unwrap() |= still; continue }
                    let k = (dist(a, p) / STEP - 0.02).ceil().max(1.0) as usize;
                    for i in 1..k { c.was.push(mix(a, p, i as f64 / k as f64)); c.node.push(None); c.half.push(half); c.still.push(still) }
                }
                c.was.push(p); c.node.push(Some(n)); c.half.push(half); c.still.push(still);
            }
            c.pieces.push((r, back, begin, c.was.len() - 1));
        }
        // The road gets wider and narrower as softly as it is built.
        for i in 1..c.half.len() { c.half[i] = c.half[i].min(c.half[i - 1] + TAPER * dist(c.was[i - 1], c.was[i])) }
        for i in (1..c.half.len()).rev() { c.half[i - 1] = c.half[i - 1].min(c.half[i] + TAPER * dist(c.was[i - 1], c.was[i])) }
        c.now = c.was.clone();
        out.push(c);
    }
    out
}

fn hold(all: &mut [Chain], held: &dyn Fn(P) -> bool) { for c in all { for (s, p) in c.still.iter_mut().zip(&c.was) { *s |= held(*p) } } }

/// What was done: the metres of road that got softer, the stretches of two halves with their metres, how far a point went at most, and how far 95 of 100.
#[derive(Default, Debug)]
pub struct Done { pub roads: f64, pub pairs: usize, pub pair_metres: f64, pub most: f64, pub nearly: f64 }

/// `held`: here the road stays where the map has it.
pub fn straighten(m: &mut Map, held: &dyn Fn(P) -> bool) -> Done {
    let mut all = chains(m, &|r| { let r = &m.roads[r]; r.nodes.iter().filter_map(|n| Some((*n, *m.pos.get(n)?, r.width / 2.0, r.level != 0))).collect() });
    hold(&mut all, held);
    let mut done = Done::default();
    for c in &mut all {
        done.roads += c.was.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>();
        let n = c.was.len();
        let mut hold: Vec<f64> = (0..n).map(|i| if i == 0 || i + 1 == n || c.still[i] { 1e4 } else { 1.0 }).collect();
        for _ in 0..6 {
            c.now = soft_line(&c.was, &hold, 30.0);
            let mut far = false;
            for i in 0..n { let d = dist(c.now[i], c.was[i]); if d > MOST * 0.6 { hold[i] *= (d / (MOST * 0.6)).powi(2) * 1.5; far = true } }
            if !far { break }
        }
    }
    pairs(&mut all, &mut done);
    meet(&mut all);
    cap(&mut all, 2.0);
    // Back into the map: its own points move, and between them come new ones.
    let mut moved: HashMap<[u64; 2], P> = HashMap::new();
    let mut far = vec![];
    let mut fresh = m.pos.keys().min().copied().unwrap_or(0).min(0) - 1;
    for c in &all {
        for i in 0..c.was.len() { far.push(dist(c.was[i], c.now[i])); if let Some(n) = c.node[i] { moved.insert(c.was[i].map(f64::to_bits), c.now[i]); m.pos.insert(n, c.now[i]); } }
        for &(r, back, a, b) in &c.pieces {
            let mut l: Vec<i64> = (a..=b).map(|i| c.node[i].unwrap_or_else(|| { fresh -= 1; m.pos.insert(fresh, c.now[i]); fresh })).collect();
            if back { l.reverse() }
            m.roads[r].nodes = l;
        }
    }
    for p in m.signals.iter_mut().chain(&mut m.crossings).chain(&mut m.bus_stops) { if let Some(q) = moved.get(&p.map(f64::to_bits)) { *p = *q } }
    far.sort_by(f64::total_cmp);
    done.most = far.last().copied().unwrap_or(0.0);
    done.nearly = far.get(far.len() * 95 / 100).copied().unwrap_or(0.0);
    done
}

/// Where two of them meet or cross, both go by the same.
fn meet(all: &mut [Chain]) {
    let mut at: HashMap<i64, Vec<(usize, usize)>> = HashMap::new();
    for (k, c) in all.iter().enumerate() { for (i, n) in c.node.iter().enumerate() { if let Some(n) = n { at.entry(*n).or_default().push((k, i)) } } }
    let mut fix: Vec<Vec<(usize, P)>> = vec![vec![]; all.len()];
    for v in at.values().filter(|v| v.len() > 1) {
        let by = |(k, i): &(usize, usize)| { let c = &all[*k]; [c.now[*i][0] - c.was[*i][0], c.now[*i][1] - c.was[*i][1]] };
        // A road that ends here follows the one that goes through.
        let weight = |(k, i): &(usize, usize)| if *i == 0 || *i + 1 == all[*k].was.len() { 0.01 } else if all[*k].still[*i] { 100.0 } else { all[*k].half[*i] };
        let sum: f64 = v.iter().map(weight).sum();
        let mean = [0, 1].map(|a| v.iter().map(|x| by(x)[a] * weight(x)).sum::<f64>() / sum);
        for x in v { let b = by(x); fix[x.0].push((x.1, [mean[0] - b[0], mean[1] - b[1]])) }
    }
    for (c, fix) in all.iter_mut().zip(&fix) {
        if fix.iter().all(|f| f.1[0].hypot(f.1[1]) < 0.01) { continue }
        let mut hold = vec![1.0; c.was.len()];
        let mut to = vec![[0.0; 2]; c.was.len()];
        for (i, d) in fix { hold[*i] = 1e4; to[*i] = *d }
        for a in 0..2 { for (i, d) in softly(&to.iter().map(|d| d[a]).collect::<Vec<_>>(), &hold, 30.0).into_iter().enumerate() { c.now[i][a] += d } }
    }
}

/// The width of a big road changes softly, over some 30 m: at a house or a ramp it had a dip with a corner in the kerb before, in and after it. Nowhere it gets wider than it was.
pub fn soft_widths(m: &Map, net: &crate::Net, wide: &mut [Vec<f64>]) {
    const FAR: usize = 3;
    let all = chains(m, &|r| net.roads[r].iter().zip(&wide[r]).map(|(i, w)| (*i as i64, net.p[*i], *w, false)).collect());
    for c in &all {
        let n = c.half.len();
        let round = |i: usize| i.saturating_sub(FAR)..=(i + FAR).min(n - 1);
        let least: Vec<f64> = (0..n).map(|i| round(i).map(|k| c.half[k]).fold(f64::MAX, f64::min)).collect();
        let soft: Vec<f64> = (0..n).map(|i| { let (s, w) = round(i).fold((0.0, 0.0), |(s, w), k| { let f = (FAR + 1 - k.abs_diff(i)) as f64; (s + f * least[k], w + f) }); s / w }).collect();
        for &(r, back, a, b) in &c.pieces {
            let mut k: Vec<usize> = (a..=b).filter(|i| c.node[*i].is_some()).collect();
            if back { k.reverse() }
            if k.len() == wide[r].len() { for (w, i) in wide[r].iter_mut().zip(k) { *w = w.min(soft[i]) } }
        }
    }
}

/// Again, when it is known how wide each half is at each point: where a house or a ramp makes one narrower it gives way on the outer side, and the strip stays as it is.
pub fn settle(m: &Map, net: &mut crate::Net, wide: &[Vec<f64>], held: &dyn Fn(P) -> bool) -> Done {
    let mut all = chains(m, &|r| net.roads[r].iter().zip(&wide[r]).map(|(i, w)| (*i as i64, net.p[*i], *w, m.roads[r].level != 0 || net.up[*i].abs() > 0.5)).collect());
    hold(&mut all, held);
    let mut done = Done::default();
    pairs(&mut all, &mut done);
    meet(&mut all);
    cap(&mut all, 1.0);
    let mut far = vec![];
    for c in &all { for i in 0..c.was.len() { if let Some(n) = c.node[i] { net.p[n as usize] = c.now[i]; far.push(dist(c.was[i], c.now[i])) } } }
    far.sort_by(f64::total_cmp);
    done.most = far.last().copied().unwrap_or(0.0);
    done.nearly = far.get(far.len() * 95 / 100).copied().unwrap_or(0.0);
    done
}

/// No further than `most` in all.
fn cap(all: &mut [Chain], most: f64) {
    // Points of two roads stay together.
    let mut seen = HashSet::new();
    let shared: HashSet<i64> = all.iter().flat_map(|c| c.node.iter().flatten()).filter(|n| !seen.insert(**n)).copied().collect();
    for c in all { for (p, q) in c.now.iter_mut().zip(&c.was) { let d = dist(*p, *q); if d > most { *p = mix(*q, *p, most / d) } }
    // Where it was cut off there is a corner: once more softly.
    let n = c.now.len();
    let mut hold: Vec<f64> = (0..n).map(|i| if c.still[i] || c.node[i].is_some_and(|k| shared.contains(&k)) || i == 0 || i + 1 == n { 1e4 } else { 1.0 }).collect();
    let to = c.now.clone();
    for _ in 0..8 {
        c.now = soft_line(&to, &hold, 4.0);
        let mut far = false;
        for i in 0..n { if dist(c.now[i], c.was[i]) > most + 0.05 { hold[i] *= 4.0; far = true } }
        if !far { break }
    }
} }

/// Two halves side by side get one line between them and a strip of one width.
fn pairs(all: &mut [Chain], done: &mut Done) {
    const CELL: f64 = 30.0;
    let key = |p: P| ((p[0] / CELL).floor() as i64, (p[1] / CELL).floor() as i64);
    let mut near: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, c) in all.iter().enumerate().filter(|x| x.1.one_way) { for i in 1..c.now.len() { near.entry(key(mix(c.now[i - 1], c.now[i], 0.5))).or_default().push((k, i)) } }
    // How far each point wants to go, and where it wants nothing.
    let mut want: Vec<Vec<Option<P>>> = all.iter().map(|c| vec![None; c.now.len()]).collect();
    for k in 0..all.len() {
        let c = &all[k];
        if !c.one_way { continue }
        // The other half at each point: which it is, the gap between the edges, and the side it lies on.
        let beside: Vec<Option<(usize, f64, f64)>> = (0..c.now.len()).map(|i| {
            let (p, u) = (c.now[i], way(&c.now, i));
            if c.still[i] { return None }
            let q = key(p);
            (-1..=1).flat_map(|x| (-1..=1).map(move |y| (q.0 + x, q.1 + y))).filter_map(|q| near.get(&q)).flatten().filter(|(o, _)| *o != k).filter_map(|&(o, j)| {
                let d = &all[o];
                let v = way(&d.now, j);
                let (a, b) = (d.now[j - 1], d.now[j]);
                let off = -(a[0] - p[0]) * u[1] + (a[1] - p[1]) * u[0];
                let far = to_wall(p, a, b);
                if u[0] * v[0] + u[1] * v[1] > -0.95 || far > off.abs() + 2.0 || d.still[j] { return None }
                Some((o, far - c.half[i] - d.half[j], off.signum()))
            }).min_by(|a, b| a.1.total_cmp(&b.1)).filter(|x| STRIP.contains(&x.1))
        }).collect();
        let mut i = 0;
        while i < beside.len() {
            let Some((o, _, side)) = beside[i] else { i += 1; continue };
            let from = i;
            let mut last = i;
            while i < beside.len() && i - last < 4 { if beside[i].is_some_and(|x| x.0 == o && x.2 == side) { last = i } i += 1 }
            i = last + 1;
            let n = last + 1 - from;
            // Each pair once, and only where it runs on for a while.
            if o < k || n < 6 { continue }
            let (a, b) = (&all[k], &all[o]);
            let known: Vec<(usize, f64)> = (from..=last).filter_map(|i| beside[i].filter(|x| x.0 == o && x.2 == side).map(|x| (i, x.1))).collect();
            let mut gaps: Vec<f64> = known.iter().map(|x| x.1).collect();
            gaps.sort_by(f64::total_cmp);
            let at = |t: f64| gaps[((gaps.len() - 1) as f64 * t) as usize];
            // One width where the map means one. Where the halves really come together it is one long even taper.
            let gap: Vec<f64> = if at(0.9) - at(0.1) < 2.0 { vec![at(0.5).max(LEAST); n] } else {
                let (mut x, mut w) = (vec![0.0; n], vec![0.0; n]);
                for (i, g) in &known { x[i - from] = g.max(LEAST); w[i - from] = 1.0 }
                softly(&x, &w, 4000.0).into_iter().map(|g| g.max(LEAST)).collect()
            };
            let (mut middle, mut hold) = (vec![[0.0; 2]; n], vec![0.0; n]);
            for (i, g) in &known {
                let (p, u) = (a.now[*i], way(&a.now, *i));
                let off = side * (a.half[*i] + g / 2.0);
                middle[i - from] = [p[0] - u[1] * off, p[1] + u[0] * off];
                hold[i - from] = 1.0;
            }
            let middle = soft_line(&middle, &hold, 60.0);
            let long: f64 = middle.windows(2).map(|w| dist(w[0], w[1])).sum();
            done.pairs += 1;
            done.pair_metres += long;
            let put = |p: P, half: f64, g: f64, spot: P, u: P, side: f64| -> P {
                let off = side * (half + g / 2.0);
                let (dx, dy) = (spot[0] - u[1] * off - p[0], spot[1] + u[0] * off - p[1]);
                // Only sideways: along the road nothing moves.
                let by = (-dx * u[1] + dy * u[0]).clamp(-MOST, MOST);
                [-u[1] * by, u[0] * by]
            };
            for i in from..=last { let j = i - from; want[k][i] = Some(put(a.now[i], a.half[i], gap[j], middle[j], way(&middle, j), -side)) }
            for i in 0..b.now.len() {
                let p = b.now[i];
                let Some((d, j, t)) = (1..n).filter(|j| (middle[*j][0] - p[0]).abs() < 40.0 && (middle[*j][1] - p[1]).abs() < 40.0).map(|j| {
                    let (a, b) = (middle[j - 1], middle[j]);
                    let l2 = (b[0] - a[0]).powi(2) + (b[1] - a[1]).powi(2);
                    (to_wall(p, a, b), j, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l2.max(1e-9))
                }).min_by(|a, b| a.0.total_cmp(&b.0)) else { continue };
                if d > 25.0 || !(-0.01..=1.01).contains(&t) || b.still[i] { continue }
                let (spot, u) = (mix(middle[j - 1], middle[j], t), { let (u, v) = (way(&middle, j - 1), way(&middle, j)); let w = [u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t]; let l = w[0].hypot(w[1]).max(1e-6); [w[0] / l, w[1] / l] });
                if d > b.half[i] + gap[j] + 3.0 { continue }
                want[o][i] = Some(put(p, b.half[i], gap[j - 1] + (gap[j] - gap[j - 1]) * t, spot, u, side));
            }
        }
    }
    // What lies before and behind such a stretch goes along, softly.
    for (c, w) in all.iter_mut().zip(&want) {
        if w.iter().all(|x| x.is_none()) { continue }
        let n = w.len();
        let hold: Vec<f64> = (0..n).map(|i| if c.still[i] { 1e4 } else if w[i].is_some() { 100.0 } else { 1.0 }).collect();
        for a in 0..2 { for (i, d) in softly(&w.iter().zip(&c.still).map(|(x, s)| if *s { 0.0 } else { x.map_or(0.0, |x| x[a]) }).collect::<Vec<_>>(), &hold, 30.0).into_iter().enumerate() { c.now[i][a] += d } }
        // Where the other half is another road from here on, there was a corner between the two lines.
        let hold: Vec<f64> = (0..n).map(|i| if c.still[i] || i == 0 || i + 1 == n { 1e4 } else { 1.0 }).collect();
        c.now = soft_line(&c.now, &hold, 4.0);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::osm::Road;
    fn map(ways: &[(&[P], i32, f64)]) -> Map {
        let mut m = Map::default();
        for (l, dir, width) in ways {
            let from = m.pos.len() as i64 + 1;
            for (i, p) in l.iter().enumerate() { m.pos.insert(from + i as i64, *p); }
            m.roads.push(Road { nodes: (0..l.len() as i64).map(|i| from + i).collect(), kind: "primary".into(), width: *width, dir: *dir as _, ..Default::default() });
        }
        m
    }
    #[test]
    fn a_line_stays_where_it_is_and_a_corner_gets_round() {
        let straight: Vec<f64> = (0..40).map(|i| 3.0 + 0.7 * i as f64).collect();
        assert!(softly(&straight, &[1.0; 40], 60.0).iter().zip(&straight).all(|(a, b)| (a - b).abs() < 1e-6));
        let corner: Vec<f64> = (0..40).map(|i| (i as f64 - 20.0).abs()).collect();
        let s = softly(&corner, &[1.0; 40], 60.0);
        assert!(s.windows(3).all(|w| (w[2] - 2.0 * w[1] + w[0]).abs() < 0.5), "{s:?}");
    }
    /// Mehdi Huseyn Street: the strip between its halves was 0.4 m wide here and 1.7 m there.
    #[test]
    fn the_strip_between_two_halves_gets_one_width_and_a_soft_line() {
        let off = [0.0, 0.6, -0.3, 0.5, 0.1, -0.5, 0.4, 0.0, 0.3];
        let up: Vec<P> = (0..9).map(|i| [40.0 * i as f64, off[i]]).collect();
        let down: Vec<P> = (0..9).rev().map(|i| [40.0 * i as f64 + 7.0, 8.2 - off[(i + 4) % 9]]).collect();
        let mut m = map(&[(&up, 1, 7.0), (&down, 1, 7.0)]);
        let done = straighten(&mut m, &|_| false);
        assert!(done.pairs == 1 && done.most <= 2.0 * MOST, "{done:?}");
        let line = |r: usize| m.roads[r].nodes.iter().map(|n| m.pos[n]).collect::<Vec<P>>();
        let (a, b) = (line(0), line(1));
        let gap: Vec<f64> = a.iter().filter(|p| p[0] > 20.0 && p[0] < 300.0).map(|p| b.windows(2).map(|w| to_wall(*p, w[0], w[1])).fold(f64::MAX, f64::min) - 7.0).collect();
        let (lo, hi) = (gap.iter().copied().fold(f64::MAX, f64::min), gap.iter().copied().fold(f64::MIN, f64::max));
        assert!(gap.len() > 40 && hi - lo < 0.06 && lo > 0.7, "{lo} {hi}");
        for w in a.windows(3) { let turn = ((w[1][1] - w[0][1]) / (w[1][0] - w[0][0])).atan() - ((w[2][1] - w[1][1]) / (w[2][0] - w[1][0])).atan(); assert!(turn.to_degrees().abs() < 1.0, "{} at {:?}", turn.to_degrees(), w[1]) }
    }
}
