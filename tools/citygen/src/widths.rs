//! How wide every street is, and that a car gets through all of them. The map rarely says a width, so it is the usual one for the kind of street and its lanes; where the houses
//! leave less room the street is narrower, down to what a street needs. Below that the houses give way, a famous one never. From piece to piece, and past a tight spot, a kerb
//! runs in or out by one metre in ten.
use crate::{dist, mix, osm::{self, Map, Road, P}, to_wall, Net};
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

/// Between its kerbs a street for both ways is never narrower, and a one-way street neither.
pub const TWO: f64 = 5.5;
pub const ONE: f64 = 3.5;
/// The least a lane has.
pub const LANE: f64 = 3.0;
/// From the kerb to a house wall.
const GAP: f64 = 0.4;
/// So far a kerb moves aside on a metre of street.
const TAPER: f64 = 0.1;

/// What a street needs. `lane`: a way between the walls of the Old City, or into a yard: there one car waits for the other.
pub fn least(r: &Road, lane: bool) -> f64 {
    if r.dir != 0 || r.kind == "service" || lane { ONE } else { TWO }
}
/// So many lanes fit.
pub fn lanes(r: &Road, wide: f64) -> u32 {
    let n = r.lanes.min(((wide - 0.3) / LANE) as u32).max(1);
    // Two lanes for two ways are a street and no luxury, and three are one for nobody.
    if r.dir != 0 { n } else if n < 2 && wide > TWO - 0.1 { r.lanes.min(2) } else if n == 3 && r.lanes > 3 { 2 } else { n }
}

/// The walls of the houses, in squares of 25 m, and which belong to a famous building.
pub struct Walls(HashMap<(i64, i64), Vec<(P, P, bool)>>);
fn key(p: P) -> (i64, i64) { ((p[0] / 25.0).floor() as i64, (p[1] / 25.0).floor() as i64) }
impl Walls {
    pub fn new(m: &Map, famous: &dyn Fn(i64) -> bool) -> Walls {
        let mut walls: HashMap<_, Vec<_>> = HashMap::new();
        for b in &m.buildings { let fame = famous(b.id); for i in 0..b.outer.len() {
            let (a, c) = (b.outer[i], b.outer[(i + 1) % b.outer.len()]);
            let (lo, hi) = osm::ends(&[a, c]);
            for x in key(lo).0..=key(hi).0 { for y in key(lo).1..=key(hi).1 { walls.entry((x, y)).or_default().push((a, c, fame)) } }
        } }
        Walls(walls)
    }
    /// Metres to the nearest wall, and to the nearest one of a famous building. More than 25 is all the same.
    pub fn room(&self, p: P) -> [f64; 2] {
        let k = key(p);
        (-1..=1).flat_map(|x| (-1..=1).map(move |y| (k.0 + x, k.1 + y))).filter_map(|c| self.0.get(&c)).flatten()
            .fold([25.0; 2], |e: [f64; 2], w| { let d = to_wall(p, w.0, w.1); [e[0].min(d), if w.2 { e[1].min(d) } else { e[1] }] })
    }
}

/// The width of each street as a whole, by the room it has nearly everywhere. Gives how many streets changed.
pub fn fit(m: &mut Map, walls: &Walls, lane: &dyn Fn(P) -> bool) -> usize {
    let mut changed = 0;
    for r in &mut m.roads {
        let mut free: Vec<f64> = r.nodes.windows(2).flat_map(|s| {
            let (a, b) = (m.pos[&s[0]], m.pos[&s[1]]);
            let n = (dist(a, b) / 3.0).ceil().max(1.0) as usize;
            (0..n).map(move |i| mix(a, b, i as f64 / n as f64))
        }).map(|p| walls.room(p)[0]).collect();
        if free.is_empty() { continue }
        free.sort_by(f64::total_cmp);
        // The tightest twentieth is left out: one odd corner does not make a whole street narrow, there it only runs in for a moment.
        let room = 2.0 * (free[free.len() / 20] - GAP);
        // The lanes of a big road are counted, they all stay.
        let big = matches!(r.kind.as_str(), "motorway" | "trunk" | "primary" | "secondary");
        let need = least(r, lane(m.pos[&r.nodes[0]])).max(if big { r.lanes as f64 * LANE + 0.3 } else { 0.0 });
        let new = room.min(r.width).max(need);
        if (new - r.width).abs() > 0.1 { changed += 1; r.width = new; r.lanes = lanes(r, new) }
    }
    changed
}

/// Two arms at a point where the same street goes on, as (street, place in its line).
pub fn goes_on(m: &Map, net: &Net) -> Vec<[(usize, usize); 2]> {
    let mut at: HashMap<usize, Vec<(usize, usize, P)>> = HashMap::new();
    let mut many = vec![0; net.p.len()];
    for l in &net.roads { for i in l { many[*i] += 1 } }
    for (r, l) in net.roads.iter().enumerate() { if l.len() < 2 { continue } for (k, i) in l.iter().enumerate() {
        if many[*i] < 2 { continue }
        for up in [false, true] {
            if up && k + 1 == l.len() || !up && k == 0 { continue }
            // The way it runs, over some 8 m.
            let mut e = k;
            while (if up { e + 1 < l.len() } else { e > 0 }) && dist(net.p[l[e]], net.p[*i]) < 8.0 { if up { e += 1 } else { e -= 1 } }
            let (p, q) = (net.p[*i], net.p[l[e]]);
            let d = dist(p, q).max(1e-6);
            at.entry(*i).or_default().push((r, k, [(q[0] - p[0]) / d, (q[1] - p[1]) / d]));
        }
    } }
    let mut out = vec![];
    for a in at.values() { for i in 0..a.len() { for j in i + 1..a.len() {
        let (x, y) = (&a[i], &a[j]);
        let (r, s) = (&m.roads[x.0], &m.roads[y.0]);
        if x.0 == y.0 || (r.dir == 0) != (s.dir == 0) { continue }
        let ahead = -(x.2[0] * y.2[0] + x.2[1] * y.2[1]);
        // Only two ends: it is one street, whatever it is called and however it bends. Else its name tells, or that it runs straight on as a street of the same kind.
        if a.len() == 2 && ahead > 0.0 || ahead > 0.94 && (r.name == s.name && !r.name.is_empty() || r.name.is_empty() && s.name.is_empty() && r.kind == s.kind) { out.push([(x.0, x.1), (y.0, y.1)]) }
    } } }
    out.sort_unstable();
    out
}

/// Between the kerbs of two streets that run side by side on one level, and where one of them climbs or sinks: there a wall with its rail has to stand.
const STRIP: f64 = 0.5;
const WALLED: f64 = 1.3;
/// Beside a wall with no room for that: the wall alone, and lanes as narrow as in an old underpass.
const WALLED_LEAST: f64 = 0.7;
const LANE_LEAST: f64 = 2.75;
/// From one road to the one over it: 4.4 m of room and the deck.
const OVER: f64 = 4.9;
/// Most a street goes up or down to lie level with the one beside it.
const LIFTED: f64 = 2.0;
/// Half of what a street needs with all its lanes.
fn needs(r: &Road, p: P, lane: &dyn Fn(P) -> bool) -> f64 {
    let big = !r.ramp && matches!(r.kind.as_str(), "motorway" | "trunk" | "primary" | "secondary" | "tertiary") || r.ramp && matches!(r.kind.as_str(), "motorway" | "trunk" | "primary" | "secondary");
    least(r, lane(p)).max(if big { r.lanes as f64 * LANE + 0.3 } else { 0.0 }) / 2.0
}
/// The same beside a wall.
fn needs_least(r: &Road, p: P, lane: &dyn Fn(P) -> bool) -> f64 { let n = needs(r, p, lane); if n > least(r, lane(p)) / 2.0 { (r.lanes as f64 * LANE_LEAST / 2.0).max(least(r, lane(p)) / 2.0) } else { n } }
/// Points of two streets on the ground that run along each other with no room for a wall between them, even if both give all they can: they have one height, whatever ramp one
/// of them is. At 4462 6441 a lane that climbs out of an underpass lay 1.1 m deep in the lanes of the street beside it.
pub fn one_height(m: &Map, net: &Net, lane: &dyn Fn(P) -> bool) -> Vec<(usize, usize)> {
    let mut at: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    let on: Vec<usize> = (0..net.roads.len()).filter(|r| m.roads[*r].level == 0 && m.roads[*r].kind != "service").collect();
    for &r in &on { for (k, i) in net.roads[r].iter().enumerate() { at.entry(key(net.p[*i])).or_default().push((r, k)) } }
    let way = |r: usize, k: usize| { let l = &net.roads[r]; let (a, b) = (net.p[l[k.saturating_sub(1)]], net.p[l[(k + 1).min(l.len() - 1)]]); let d = dist(a, b).max(1e-6); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] };
    let mut out = vec![];
    for &r in &on { for (k, &i) in net.roads[r].iter().enumerate() {
        let (p, u, c) = (net.p[i], way(r, k), key(net.p[i]));
        for &(o, j) in (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten() {
            let q = net.p[net.roads[o][j]];
            if o <= r || net.roads[o][j] == i || dist(p, q) > 20.0 { continue }
            let v = way(o, j);
            if (u[0] * v[0] + u[1] * v[1]).abs() < 0.94 { continue }
            let (along, across) = (((q[0] - p[0]) * u[0] + (q[1] - p[1]) * u[1]).abs(), ((q[0] - p[0]) * u[1] - (q[1] - p[1]) * u[0]).abs());
            if along < 3.0 && across < needs(&m.roads[r], p, lane) + needs(&m.roads[o], q, lane) + 0.2 { out.push((i, net.roads[o][j])) }
        }
    } }
    out
}
/// Where one street lies in the lanes of another at another height, too high to drive over and too low to drive under.
fn clashes(net: &Net, wide: &[Vec<f64>], up: &[f64]) -> Vec<P> {
    let mut at: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (r, l) in net.roads.iter().enumerate() { for k in 1..l.len() { let (a, b) = osm::ends(&[net.p[l[k - 1]], net.p[l[k]]]); for x in key(a).0..=key(b).0 { for y in key(a).1..=key(b).1 { at.entry((x, y)).or_default().push((r, k)) } } } }
    let high = |i: usize| net.z[i] + up[i];
    let mut out = vec![];
    for (r, l) in net.roads.iter().enumerate() { for (k, &i) in l.iter().enumerate() {
        let (p, c) = (net.p[i], key(net.p[i]));
        let hit = (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten().any(|&(o, j)| {
            let (a, b) = (net.roads[o][j - 1], net.roads[o][j]);
            if o == r || up[i] == 0.0 && up[a] == 0.0 && up[b] == 0.0 { return false }
            let (d, long) = (to_wall(p, net.p[a], net.p[b]), dist(net.p[a], net.p[b]).max(1e-6));
            if d > wide[r][k] + wide[o][j] - 0.5 { return false }
            let t = (dist(p, net.p[a]).powi(2) - d * d).max(0.0).sqrt() / long;
            let step = (high(i) - high(a) - (high(b) - high(a)) * t.min(1.0)).abs();
            step > 0.5 && step < 3.8
        });
        if hit { out.push(p) }
    } }
    out
}
/// Of the pairs that would get one height only those where it helps: a ramp that has to be deep at once takes the street beside it down with it, and that one then breaks off
/// from the next. Tried both ways, place by place. Gives also how many clashes there are without, with all, and with the chosen ones.
pub fn choose(m: &Map, net: &Net, wide: &[Vec<f64>], half: &[f64], one: Vec<(usize, usize)>) -> (Vec<(usize, usize)>, [usize; 3]) {
    let up = |one: &[(usize, usize)]| crate::level::heights(&m.roads, net, half, one);
    let tell = |up: &[f64]| clashes(net, wide, up);
    let (alone, glued) = (up(&[]), up(&one));
    let (without, with) = (tell(&alone), tell(&glued));
    // Pairs within 60 m of each other are one place.
    let mut place: Vec<usize> = (0..one.len()).collect();
    fn top(p: &mut [usize], mut i: usize) -> usize { while p[i] != i { p[i] = p[p[i]]; i = p[i] } i }
    let mut at: HashMap<(i64, i64), usize> = HashMap::new();
    for (n, x) in one.iter().enumerate() { let c = key(net.p[x.0]); for dx in -1..=1 { for dy in -1..=1 { if let Some(o) = at.get(&(c.0 + dx, c.1 + dy)) { let (a, b) = (top(&mut place, n), top(&mut place, *o)); place[a] = b } } } at.insert(c, n); }
    let near = |all: &[P]| { let mut at: HashMap<(i64, i64), usize> = HashMap::new(); for p in all { *at.entry(key(*p)).or_default() += 1 } at };
    let (a, b) = (near(&without), near(&with));
    let mut cells: HashMap<usize, std::collections::HashSet<(i64, i64)>> = HashMap::new();
    for n in 0..one.len() { let t = top(&mut place, n); let c = key(net.p[one[n].0]); for dx in -3..=3 { for dy in -3..=3 { cells.entry(t).or_default().insert((c.0 + dx, c.1 + dy)); } } }
    let good: HashMap<usize, bool> = cells.into_iter().map(|(t, c)| { let sum = |m: &HashMap<(i64, i64), usize>| c.iter().filter_map(|c| m.get(c)).sum::<usize>(); (t, sum(&b) < sum(&a)) }).collect();
    // A street that would come out more than this from where it lies belongs beside the other one, not onto it: at -2278 4032 the one under a flyover went up on it.
    let mut most: HashMap<usize, f64> = HashMap::new();
    for n in 0..one.len() { let far = [one[n].0, one[n].1].iter().map(|i| (alone[*i] - glued[*i]).abs()).fold(0.0, f64::max); let e = most.entry(top(&mut place, n)).or_default(); *e = e.max(far) }
    let kept: Vec<_> = (0..one.len()).filter(|n| { let t = top(&mut place, *n); good[&t] && most[&t] < LIFTED }).map(|n| one[n]).collect();
    let after = tell(&up(&kept)).len();
    (kept, [without.len(), with.len(), after])
}
/// Which of two streets gives way: the lower one.
fn rank(r: &Road) -> i32 { (match r.kind.as_str() { "motorway" | "trunk" => 5, "primary" => 4, "secondary" => 3, "tertiary" => 2, "service" => 0, _ => 1 }) - r.ramp as i32 }

/// A stretch of a street that went aside: which street, from which one, where, how far at most and over how many metres. `why`: it had to stay, and for what.
pub struct Aside { pub road: usize, pub from: usize, pub at: P, pub by: f64, pub long: f64, pub why: Option<&'static str> }
/// Most a street goes aside, metres.
const ASIDE: f64 = 2.0;
/// A street beside a flyover or a way down, so close that there is no room for the lanes of both and a wall between them, however narrow the lanes: the edge of the flyover hung
/// in its lane. The lesser of the two goes aside, by as little as sets it free, and never more than `ASIDE`. It starts and ends softly. It does not go into a house or
/// the pavement before it, nor into a third street: then it stays. The map keeps its lines, only the net moves.
pub fn aside(m: &Map, net: &mut Net, wide: &[Vec<f64>], walls: &Walls, lane: &dyn Fn(P) -> bool) -> Vec<Aside> {
    let high = |i: usize| net.z[i] + net.up[i];
    let mut at: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (r, l) in net.roads.iter().enumerate() { for k in 1..l.len() {
        let (lo, hi) = osm::ends(&[net.p[l[k - 1]], net.p[l[k]]]);
        for x in key(lo).0..=key(hi).0 { for y in key(lo).1..=key(hi).1 { at.entry((x, y)).or_default().push((r, k)) } }
    } }
    // Beside which pieces of other streets a spot of street `r` lies: street, piece, metres to its line, way off it, height over it.
    let beside = |r: usize, k: usize, p: P| {
        let l = &net.roads[r];
        let (a, b) = (net.p[l[k.saturating_sub(1)]], net.p[l[(k + 1).min(l.len() - 1)]]);
        let d = dist(a, b).max(1e-6);
        let (u, c, i) = ([(b[0] - a[0]) / d, (b[1] - a[1]) / d], key(p), l[k]);
        let mut out: Vec<(usize, usize, f64, P, f64)> = vec![];
        for &(o, j) in (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten() {
            if o == r { continue }
            let (i0, i1) = (net.roads[o][j - 1], net.roads[o][j]);
            let (a, b) = (net.p[i0], net.p[i1]);
            let long = dist(a, b).max(1e-6);
            let v = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
            let t = ((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / long;
            if !(-0.1..=1.1).contains(&t) || (u[0] * v[0] + u[1] * v[1]).abs() < 0.94 { continue }
            let off = (p[0] - a[0]) * v[1] - (p[1] - a[1]) * v[0];
            if off.abs() > 0.5 { out.push((o, j, off.abs(), [v[1] * off.signum(), -v[0] * off.signum()], high(i) - high(i0) * (1.0 - t) - high(i1) * t)) }
        }
        out
    };
    let least_of = |r: usize, k: usize| needs_least(&m.roads[r], net.p[net.roads[r][k]], lane).min(wide[r][k]);
    // How far each spot would have to go, by the pair of streets.
    let mut pairs: std::collections::BTreeMap<(usize, usize), Vec<(usize, P, f64)>> = Default::default();
    for (r, l) in net.roads.iter().enumerate() { if m.roads[r].level != 0 { continue } for k in 0..l.len() { for (o, j, far, way, step) in beside(r, k, net.p[l[k]]) {
        if step.abs() <= 0.35 || step.abs() > OVER { continue }
        let more = rank(&m.roads[r]).cmp(&rank(&m.roads[o])).then(net.up[net.roads[o][j]].abs().total_cmp(&net.up[l[k]].abs()).reverse()).then(r.cmp(&o));
        let by = least_of(r, k) + least_of(o, j).max(least_of(o, j - 1)) + WALLED_LEAST + 0.05 - far;
        if more.is_lt() && by > 0.05 { pairs.entry((r, o)).or_default().push((k, way, by)) }
    } } }
    let mut near = vec![vec![]; net.p.len()];
    for l in &net.roads { for s in l.windows(2) { let d = dist(net.p[s[0]], net.p[s[1]]); near[s[0]].push((s[1], d)); near[s[1]].push((s[0], d)) } }
    let mut on: Vec<Vec<(usize, usize)>> = vec![vec![]; net.p.len()];
    for (r, l) in net.roads.iter().enumerate() { for (k, i) in l.iter().enumerate() { on[*i].push((r, k)) } }
    // Metres along the streets from a point, as far as `most`, not through the points that stay.
    let walk = |from: &[usize], most: f64, stays: &dyn Fn(usize) -> bool| {
        let mut got: HashMap<usize, f64> = from.iter().map(|i| (*i, 0.0)).collect();
        let mut heap: BinaryHeap<(Reverse<u64>, usize)> = from.iter().map(|i| (Reverse(0), *i)).collect();
        while let Some((Reverse(v), i)) = heap.pop() {
            let d = got[&i];
            if v as f64 > d * 1e3 + 1.0 { continue }
            for &(k, s) in &near[i] { let to = d + s; if to < most && !stays(k) && got.get(&k).is_none_or(|g| to < g - 1e-6) { got.insert(k, to); heap.push((Reverse((to * 1e3) as u64), k)) } }
        }
        got
    };
    let soft = |t: f64| { let t = t.clamp(0.0, 1.0); t * t * (3.0 - 2.0 * t) };
    let (mut go, mut out): (HashMap<usize, P>, Vec<Aside>) = (HashMap::new(), vec![]);
    for ((r, o), spots) in &pairs {
        let mut spots: Vec<(usize, P, f64)> = spots.clone();
        spots.sort_by(|a, b| a.0.cmp(&b.0).then(b.2.total_cmp(&a.2)));
        spots.dedup_by_key(|s| s.0);
        let there: std::collections::HashSet<usize> = net.roads[*o].iter().copied().collect();
        // Where the two run into each other neither can go, and near there it goes less and less.
        let ends: Vec<usize> = net.roads[*r].iter().copied().filter(|i| there.contains(i)).collect();
        let to_end = walk(&ends, 40.0, &|_| false);
        for part in spots.chunk_by(|a, b| b.0 - a.0 <= 6) {
            let worst = part.iter().map(|s| s.2).fold(0.0, f64::max);
            let mid = net.p[net.roads[*r][part[part.len() / 2].0]];
            let free: Vec<_> = part.iter().filter(|s| s.2 <= ASIDE).collect();
            let mut tell = |by: f64, long: f64, why| out.push(Aside { road: *r, from: *o, at: mid, by, long, why });
            if free.is_empty() { tell(worst, 0.0, Some("too far")); continue }
            let mut mine: HashMap<usize, P> = HashMap::new();
            for (k, way, by) in free { for (i, d) in walk(&[net.roads[*r][*k]], 30.0 * by.max(0.5), &|i| there.contains(&i)) {
                let v = by * soft(1.0 - d / (30.0 * by.max(0.5))) * to_end.get(&i).map_or(1.0, |e| soft(e / 40.0));
                let old = mine.entry(i).or_insert([0.0; 2]);
                if v > old[0].hypot(old[1]) { *old = [way[0] * v, way[1] * v] }
            } }
            mine.retain(|_, v| v[0].hypot(v[1]) > 0.01);
            let mut why = None;
            for (i, v) in &mine {
                let (p, q) = (net.p[*i], [net.p[*i][0] + v[0], net.p[*i][1] + v[1]]);
                let half = on[*i].iter().map(|(r, k)| least_of(*r, *k)).fold(0.0, f64::max);
                let (was, is) = (walls.room(p), walls.room(q));
                if is[0] < was[0] - 0.01 && is[0] < half + GAP + 1.5 { why = Some("a house") }
                if is[1] < was[1] - 0.01 && is[1] < half + GAP + 3.0 { why = Some("a famous building") }
                for &(s, k) in &on[*i] { for (t, j, far, _, step) in beside(s, k, q) {
                    if t == *o || step.abs() > OVER || on[*i].iter().any(|x| x.0 == t) || net.roads[t].iter().any(|i| mine.contains_key(i)) { continue }
                    let before = beside(s, k, p).iter().filter(|b| b.0 == t).map(|b| b.2).fold(f64::MAX, f64::min);
                    if far < before - 0.01 && far < least_of(s, k) + least_of(t, j) + if step.abs() > 0.35 { WALLED_LEAST } else { STRIP } { why = Some("another street") }
                } }
            }
            let long = net.roads[*r].windows(2).filter(|s| mine.contains_key(&s[0]) && mine.contains_key(&s[1])).map(|s| dist(net.p[s[0]], net.p[s[1]])).sum();
            let by = mine.values().map(|v| v[0].hypot(v[1])).fold(0.0, f64::max);
            tell(if why.is_some() { worst } else { by }, long, why);
            if why.is_none() { for (i, v) in mine { let old = go.entry(i).or_insert([0.0; 2]); if v[0].hypot(v[1]) > old[0].hypot(old[1]) { *old = v } } }
        }
    }
    for (i, v) in go { net.p[i] = [net.p[i][0] + v[0], net.p[i][1] + v[1]] }
    out
}
/// Two streets side by side, as a motorway and the lane beside it, are two pieces of asphalt from the moment there is room for both. They lay over each other, and the rail
/// of the one that went down stood in a lane of the other. The lesser street gives way first, never below what it needs. Gives how many points got narrower.
pub fn apart(m: &Map, net: &Net, wide: &mut [Vec<f64>], lane: &dyn Fn(P) -> bool) -> usize {
    let need = |r: &Road, p: P| needs(r, p, lane);
    let high = |i: usize| net.z[i] + net.up[i];
    let mut at: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (r, l) in net.roads.iter().enumerate() { for k in 1..l.len() {
        let (lo, hi) = osm::ends(&[net.p[l[k - 1]], net.p[l[k]]]);
        for x in key(lo).0..=key(hi).0 { for y in key(lo).1..=key(hi).1 { at.entry((x, y)).or_default().push((r, k)) } }
    } }
    let old = wide.to_vec();
    let mut count = 0;
    for (r, l) in net.roads.iter().enumerate() { for k in 0..l.len() {
        if l.len() < 2 { continue }
        let (p, a, b) = (net.p[l[k]], net.p[l[k.saturating_sub(1)]], net.p[l[(k + 1).min(l.len() - 1)]]);
        let d = dist(a, b).max(1e-6);
        let (u, c) = ([(b[0] - a[0]) / d, (b[1] - a[1]) / d], key(p));
        let mut new = old[r][k];
        for &(o, j) in (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten() {
            if o == r { continue }
            let (i0, i1) = (net.roads[o][j - 1], net.roads[o][j]);
            let (a, b) = (net.p[i0], net.p[i1]);
            let long = dist(a, b).max(1e-6);
            let v = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
            let t = ((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / long;
            // Beside it, and running along with it.
            if !(-0.1..=1.1).contains(&t) || (u[0] * v[0] + u[1] * v[1]).abs() < 0.94 { continue }
            let far = ((p[0] - a[0]) * v[1] - (p[1] - a[1]) * v[0]).abs();
            let step = (high(l[k]) - high(i0) * (1.0 - t) - high(i1) * t).abs();
            // One over the other.
            if step > OVER { continue }
            // Two tunnels have a wall between them too.
            let walled = step > 0.35 || net.up[l[k]].max(net.up[i0]).max(net.up[i1]) < -2.0;
            let mut gap = if walled { WALLED } else { STRIP };
            let (mine, theirs) = (old[r][k], old[o][j].max(old[o][j - 1]));
            let (mut n, mut no) = (need(&m.roads[r], p).min(mine), need(&m.roads[o], p).min(theirs));
            if walled && far < n + no + gap { (n, no, gap) = (needs_least(&m.roads[r], p, lane).min(mine), needs_least(&m.roads[o], p, lane).min(theirs), (far - needs_least(&m.roads[r], p, lane) - needs_least(&m.roads[o], p, lane)).clamp(WALLED_LEAST, WALLED)) }
            let over = mine + theirs + gap - far;
            // Where they come together there is no room for both yet.
            if over <= 0.0 || far < n + no + gap { continue }
            let (give, other) = (mine - n, theirs - no);
            // Before it can stand on its own on what the lesser one gives, the lane is still a part of the big road.
            let lesser = match rank(&m.roads[r]).cmp(&rank(&m.roads[o])) { std::cmp::Ordering::Less => give, std::cmp::Ordering::Greater => other, std::cmp::Ordering::Equal => f64::MAX };
            if !walled && over > lesser { continue }
            let by = match rank(&m.roads[r]).cmp(&rank(&m.roads[o])) { std::cmp::Ordering::Less => over.min(give), std::cmp::Ordering::Greater => (over - other).max(0.0), std::cmp::Ordering::Equal => over * give / (give + other).max(1e-9) };
            new = new.min((mine - by).max(n));
        }
        if new < old[r][k] - 0.05 { wide[r][k] = new; count += 1 }
    } }
    count
}

/// Half the width at each point of every street. `wide`: what it should be there. It never gets less than the street needs, but beside a famous building.
pub fn ease(m: &Map, net: &Net, wide: &mut [Vec<f64>], walls: &Walls, lane: &dyn Fn(P) -> bool) {
    let mut first = vec![0; net.roads.len() + 1];
    for (r, l) in net.roads.iter().enumerate() { first[r + 1] = first[r] + l.len() }
    let mut next: Vec<Vec<(usize, f64)>> = vec![vec![]; first[net.roads.len()]];
    for (r, l) in net.roads.iter().enumerate() { for i in 1..l.len() { let (a, b, d) = (first[r] + i - 1, first[r] + i, dist(net.p[l[i - 1]], net.p[l[i]]) * TAPER); next[a].push((b, d)); next[b].push((a, d)) } }
    for [a, b] in goes_on(m, net) { let (a, b) = (first[a.0] + a.1, first[b.0] + b.1); next[a].push((b, 0.0)); next[b].push((a, 0.0)) }
    // What each point needs, running out into its neighbours: a yard way opens to the street that goes on in it.
    let mut need: Vec<f64> = vec![0.0; next.len()];
    let mut most = vec![f64::MAX; next.len()];
    for (r, l) in net.roads.iter().enumerate() { for (k, i) in l.iter().enumerate() {
        let c = first[r] + k;
        need[c] = least(&m.roads[r], lane(net.p[*i])) / 2.0;
        // A bridge or a tunnel is where no house is.
        if m.roads[r].level == 0 { let room = walls.room(net.p[*i]); most[c] = (room[1] - GAP).max(1.5); wide[r][k] = wide[r][k].min((room[0] - GAP).max(need[c])) }
        wide[r][k] = wide[r][k].max(need[c]);
    } }
    let mut heap: BinaryHeap<(u64, usize)> = need.iter().enumerate().map(|(i, v)| ((v * 1e4) as u64, i)).collect();
    while let Some((v, i)) = heap.pop() {
        if (v as f64) < need[i] * 1e4 - 2.0 { continue }
        for &(k, d) in &next[i] { let to = need[i] - d; if to > need[k] + 1e-3 { need[k] = to; heap.push(((to * 1e4) as u64, k)) } }
    }
    let mut h: Vec<f64> = wide.iter().flatten().zip(&need).zip(&most).map(|((w, n), m)| w.max(*n).min(*m)).collect();
    let mut heap: BinaryHeap<(Reverse<u64>, usize)> = h.iter().enumerate().map(|(i, v)| (Reverse((v * 1e4) as u64), i)).collect();
    while let Some((Reverse(v), i)) = heap.pop() {
        if v as f64 > h[i] * 1e4 + 2.0 { continue }
        for &(k, d) in &next[i] { let to = h[i] + d; if to < h[k] - 1e-3 { h[k] = to; heap.push((Reverse((to * 1e4) as u64), k)) } }
    }
    for (r, w) in wide.iter_mut().enumerate() { for (k, v) in w.iter_mut().enumerate() { *v = h[first[r] + k] } }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn town(ways: &[(&str, i32, f64, &[P])]) -> (Map, Net) {
        let mut m = Map::default();
        let (mut p, mut roads): (Vec<P>, Vec<Vec<usize>>) = (vec![], vec![]);
        for (kind, dir, width, line) in ways {
            let l: Vec<usize> = line.windows(2).flat_map(|s| { let n = (dist(s[0], s[1]) / 5.0).ceil() as usize; (0..=n).map(|k| mix(s[0], s[1], k as f64 / n as f64)).collect::<Vec<_>>() }).map(|q| p.iter().position(|o| dist(*o, q) < 0.01).unwrap_or_else(|| { p.push(q); p.len() - 1 })).collect();
            let mut l = l; l.dedup();
            m.roads.push(Road { kind: kind.to_string(), dir: *dir, width: *width, lanes: 2, nodes: l.iter().map(|i| *i as i64).collect(), ..Default::default() });
            roads.push(l);
        }
        m.pos = p.iter().enumerate().map(|(i, q)| (i as i64, *q)).collect();
        let n = p.len();
        (m, Net { p, z: vec![0.0; n], roads, up: vec![0.0; n] })
    }
    fn house(m: &mut Map, id: i64, lo: P, hi: P) { m.buildings.push(osm::Building { id, outer: vec![lo, [hi[0], lo[1]], hi, [lo[0], hi[1]]], holes: vec![], height: None, sat: None, flats: false }) }
    fn plan(m: &mut Map, net: &Net, famous: i64) -> Vec<Vec<f64>> {
        let w = Walls::new(m, &|i| i == famous);
        fit(m, &w, &|_| false);
        let mut wide: Vec<Vec<f64>> = m.roads.iter().zip(&net.roads).map(|(r, l)| vec![r.width / 2.0; l.len()]).collect();
        ease(m, net, &mut wide, &w, &|_| false);
        wide
    }

    #[test]
    fn a_street_between_near_houses_keeps_room_for_two_cars_and_a_one_way_street_for_one() {
        // Houses 2 m from the middle all along: the street was 3.6 m wide for both directions.
        let (mut m, net) = town(&[("residential", 0, 6.8, &[[0.0, 0.0], [100.0, 0.0]]), ("residential", 1, 5.6, &[[0.0, 200.0], [100.0, 200.0]])]);
        for (k, y) in [2.0, -12.0, 201.2, 188.8].into_iter().enumerate() { house(&mut m, k as i64, [0.0, y], [100.0, y + 10.0]) }
        let wide = plan(&mut m, &net, -1);
        assert!(wide[0].iter().all(|h| (h * 2.0 - TWO).abs() < 0.01), "{:?}", wide[0]);
        assert!(wide[1].iter().all(|h| (h * 2.0 - ONE).abs() < 0.01), "{:?}", wide[1]);
        assert_eq!(m.roads[0].lanes, 2);
        // A famous building gives nothing.
        let (mut m, net) = town(&[("residential", 0, 6.8, &[[0.0, 0.0], [100.0, 0.0]])]);
        house(&mut m, 7, [40.0, 2.2], [60.0, 12.0]);
        let wide = plan(&mut m, &net, 7);
        assert!(wide[0].iter().zip(&net.roads[0]).all(|(h, i)| to_wall(net.p[*i], [40.0, 2.2], [60.0, 2.2]) > h + GAP - 0.01), "{:?}", wide[0]);
        assert!(wide[0][0] > 2.7);
    }
    /// The bypass and the lane that leaves it, at 4463 6441: both kept their width until their middles were 11 m apart, and the rail of the lane stood on the bypass.
    #[test]
    fn a_lane_beside_the_bypass_is_asphalt_of_its_own_as_soon_as_there_is_room() {
        let (m, net) = town(&[("trunk", 1, 12.0, &[[0.0, 0.0], [400.0, 0.0]]), ("service", 1, 6.0, &[[0.0, 0.0], [100.0, 5.0], [200.0, 8.6], [400.0, 8.6]])]);
        let mut wide: Vec<Vec<f64>> = m.roads.iter().zip(&net.roads).map(|(r, l)| vec![r.width / 2.0; l.len()]).collect();
        assert!(apart(&m, &net, &mut wide, &|_| false) > 30);
        for (k, i) in net.roads[1].iter().enumerate() { let p = net.p[*i]; if p[0] > 205.0 { assert!(p[1] - wide[1][k] - 6.0 > STRIP - 0.05 && wide[1][k] > 1.74, "{:.2} m wide at {p:?}", 2.0 * wide[1][k]) } }
        assert!(wide[0].iter().all(|w| *w == 6.0), "the bypass gave way");
    }

    #[test]
    fn one_corner_does_not_make_a_street_narrow() {
        let (mut m, net) = town(&[("residential", 0, 6.8, &[[0.0, 0.0], [300.0, 0.0]])]);
        house(&mut m, 1, [150.0, 3.2], [154.0, 9.0]);
        let wide = plan(&mut m, &net, -1);
        assert!((wide[0][0] - 3.4).abs() < 0.01 && wide[0].iter().copied().fold(9.0, f64::min) < 2.85, "{:?}", wide[0]);
    }
    #[test]
    fn no_kerb_jumps_where_pieces_of_a_street_meet() {
        // Wide, a short piece, narrow, and a side street that comes in at the first joint.
        let (mut m, net) = town(&[("primary", 0, 14.2, &[[0.0, 0.0], [100.0, 0.0]]), ("primary", 0, 14.2, &[[100.0, 0.0], [110.0, 0.0]]), ("primary", 0, 7.0, &[[110.0, 0.0], [200.0, 0.0]]), ("residential", 0, 6.8, &[[100.0, 0.0], [100.0, 80.0]])]);
        for r in &mut m.roads { r.name = "One".into() }
        m.roads[3].name = "Two".into();
        let wide = plan(&mut m, &net, -1);
        let last = |r: usize| wide[r][wide[r].len() - 1];
        assert!((last(0) - wide[1][0]).abs() < 0.01 && (last(1) - wide[2][0]).abs() < 0.01, "{wide:?}");
        assert!((wide[0][0] - 7.1).abs() < 0.01 && (last(2) - 3.5).abs() < 0.01 && (wide[3][0] - 3.4).abs() < 0.01);
        for (l, w) in net.roads.iter().zip(&wide) { for i in 1..l.len() { assert!((w[i] - w[i - 1]).abs() <= TAPER * dist(net.p[l[i]], net.p[l[i - 1]]) + 0.01) } }
        // A yard way that goes on from a street opens to it, the street does not close.
        let (mut m, net) = town(&[("residential", 0, 6.8, &[[0.0, 0.0], [100.0, 0.0]]), ("service", 0, 3.5, &[[100.0, 0.0], [200.0, 0.0]])]);
        let wide = plan(&mut m, &net, -1);
        assert!(wide[0].iter().all(|h| *h >= TWO / 2.0 - 0.01) && wide[1][0] >= TWO / 2.0 - 0.01 && (wide[1][20] - 1.75).abs() < 0.01, "{wide:?}");
    }
    /// The bypass at 4462 6441 goes down into its tunnel while a lane lies right beside it: the lane stayed up, 1 m over the asphalt of the bypass and half on it.
    #[test]
    fn a_lane_right_beside_a_road_that_goes_down_goes_down_with_it() {
        let (mut m, net) = town(&[("trunk", 1, 11.0, &[[0.0, 0.0], [300.0, 0.0]]), ("trunk", 1, 11.0, &[[300.0, 0.0], [420.0, 0.0]]), ("secondary", 1, 6.0, &[[40.0, 40.0], [150.0, 5.5], [250.0, 5.5], [400.0, 50.0]])]);
        m.roads[1].level = -1;
        let wide: Vec<Vec<f64>> = m.roads.iter().zip(&net.roads).map(|(r, l)| vec![r.width / 2.0; l.len()]).collect();
        let mut half = vec![0f64; net.p.len()];
        for (l, w) in net.roads.iter().zip(&wide) { for (i, w) in l.iter().zip(w) { half[*i] = half[*i].max(*w) } }
        let one = one_height(&m, &net, &|_| false);
        assert!(!one.is_empty());
        let (kept, [without, with, after]) = choose(&m, &net, &wide, &half, one);
        assert!(without > 3 && !kept.is_empty() && after < without && after <= with, "{without} without, {with} with all, {after} with the chosen ones");
        // Where they do no good they are left out.
        let (kept, clash) = choose(&m, &net, &wide, &half, vec![(net.roads[0][2], net.roads[0][3])]);
        assert!(kept.is_empty() && clash[0] == clash[2], "{clash:?}");
    }
    /// -2278 4032 and 1628 5240: a street so close beside a flyover that the edge of the deck hung in its lane.
    #[test]
    fn a_street_beside_a_flyover_goes_aside_softly_and_not_into_a_house() {
        let make = || {
            let (mut m, mut net) = town(&[("primary", 1, 6.3, &[[0.0, 0.0], [300.0, 0.0]]), ("secondary", 1, 6.3, &[[-20.0, 40.0], [80.0, 5.0], [200.0, 5.0], [300.0, 40.0]])]);
            for i in net.roads[0].clone() { net.up[i] = 3.0 }
            house(&mut m, 1, [0.0, 80.0], [10.0, 90.0]);
            let wide: Vec<Vec<f64>> = m.roads.iter().zip(&net.roads).map(|(r, l)| vec![r.width / 2.0; l.len()]).collect();
            (m, net, wide)
        };
        let (m, mut net, wide) = make();
        let old = net.p.clone();
        let far = aside(&m, &mut net, &wide, &Walls::new(&m, &|_| false), &|_| false);
        assert!(far.len() == 1 && far[0].why.is_none() && far[0].road == 1 && far[0].by > 1.0 && far[0].by <= ASIDE + 0.01, "{} stretches", far.len());
        assert!(net.roads[0].iter().all(|i| net.p[*i] == old[*i]), "the flyover stays");
        let mid = net.roads[1].iter().map(|i| net.p[*i]).filter(|p| p[0] > 100.0 && p[0] < 180.0).map(|p| p[1]).fold(f64::MAX, f64::min);
        assert!(mid >= 2.0 * 2.75 + WALLED_LEAST, "{mid}");
        for s in net.roads[1].windows(2) { let d = |i: usize| net.p[i][1] - old[i][1]; assert!((d(s[1]) - d(s[0])).abs() < 0.08 * dist(old[s[0]], old[s[1]]) + 0.01, "a kink of {:.2} m", d(s[1]) - d(s[0])) }
        // With a house where it would go it stays, and says so.
        let (mut m, mut net, wide) = make();
        house(&mut m, 2, [120.0, 9.0], [140.0, 20.0]);
        let old = net.p.clone();
        let far = aside(&m, &mut net, &wide, &Walls::new(&m, &|_| false), &|_| false);
        assert!(far.len() == 1 && far[0].why == Some("a house") && net.p == old);
    }
}
