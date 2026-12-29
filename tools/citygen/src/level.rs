//! Roads that leave the ground: underpasses go down, bridges go up. The ground itself stays as it is. A street that goes down gets
//! a cut with walls, and a roof where the map says tunnel. A street that goes up gets a deck, side walls and pillars.
use crate::ground::Ground;
use crate::osm::{self, Road, P};
use crate::spans::{Rim, Side, Spot, OPEN};
use crate::surface::{poly, rings, triangles, Layer};
use crate::{dist, drape_by, mix, Net, Tiles, HOUSES, ROADS};
use geo::{unary_union, Area, BooleanOps, Buffer};
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet, VecDeque};

/// One level: room for a truck, and the roof or deck.
const DEEP: f64 = 6.0;
pub const ROOF: f64 = 0.9;
/// Ramps climb this much. Real city ramps are 6 to 10%.
const RAMP: f64 = 0.09;
/// Hill and ramp together are not steeper than this, so where the hill falls too, the ramp gets longer.
const BOTH: f64 = 0.13;
/// The way down into a car park under a house has little room and is as steep as such ways are.
const STEEP: f64 = 0.15;
/// With the hill it is never steeper than this.
const STEEP_BOTH: f64 = 0.17;
/// Less than this counts as on the ground.
pub const FLAT: f64 = 0.02;
const CONCRETE: [f32; 3] = [0.36, 0.34, 0.31];

/// Two roads that touch are one surface as long as their heights differ by no more than this.
const SAME: f64 = 0.5;
/// Two roads this near each other, metres between their edges, cannot have different heights in one piece: there is no room for a wall.
const WALL: f64 = 1.2;

/// Streets that leave a point side by side share their asphalt until they are apart, so until there they have to be equally high. Without this a ramp
/// went down while it was still on the bridge. Gives pairs of points and how much they may differ.
fn side_by_side(net: &Net, near: &[Vec<(usize, f64)>], half: &[f64]) -> Vec<(usize, usize, f64)> {
    let mut out = vec![];
    // Near a place where one street goes over another they part as soon as they can: each of them needs the way for its climb.
    let over: Vec<P> = crossings(net).iter().map(|(a, _, t)| { let l = &net.roads[a[0]]; mix(net.p[l[a[1] - 1]], net.p[l[a[1]]], t[0]) }).collect();
    let parts = |u: usize| over.iter().any(|c| dist(*c, net.p[u]) < 100.0);
    for (j, arms) in near.iter().enumerate() {
        if arms.len() < 3 { continue }
        let from = |k: usize| dist(net.p[k], net.p[j]);
        let on = |k: usize| std::iter::once(k).chain(near[k].iter().map(|n| n.0).filter(move |n| from(*n) > from(k))).collect::<Vec<_>>();
        let (mut seen, mut next) = (HashSet::new(), vec![(j, j)]);
        while let Some((a, b)) = next.pop() {
            for u in on(a) { for v in on(b) {
                if u == v || u == j || v == j || !seen.insert((u.min(v), u.max(v))) { continue }
                let (o, p, q, du, dv) = (net.p[j], net.p[u], net.p[v], from(u), from(v));
                if du.max(dv) > 220.0 || du.max(dv) > 70.0 && parts(u) || (du - dv).abs() > 7.0 || (p[0] - o[0]) * (q[0] - o[0]) + (p[1] - o[1]) * (q[1] - o[1]) < 0.5 * du * dv { continue }
                let across = (dist(p, q).powi(2) - (du - dv).powi(2)).max(0.0).sqrt();
                if across > half[u] + half[v] + WALL / 2.0 { continue }
                out.push((u, v, RAMP * (du - dv).abs() + 0.01 * across));
                next.push((u, v));
            } }
        }
    }
    out
}

/// Where two streets cross on the map without a common point: (road, step) of both, and how far along each step.
type Cross = ([usize; 2], [usize; 2], [f64; 2]);
fn crossings(net: &Net) -> Vec<Cross> {
    let mut at: HashMap<(i64, i64), Vec<[usize; 2]>> = HashMap::new();
    let mut out = vec![];
    let k = |v: f64| (v / 25.0).floor() as i64;
    for (r, l) in net.roads.iter().enumerate() { for i in 1..l.len() {
        let (a, b) = (net.p[l[i - 1]], net.p[l[i]]);
        let mut known = HashSet::new();
        for x in k(a[0].min(b[0]))..=k(a[0].max(b[0])) { for y in k(a[1].min(b[1]))..=k(a[1].max(b[1])) {
            let here = at.entry((x, y)).or_default();
            for o in here.iter() {
                let s = &net.roads[o[0]][o[1] - 1..=o[1]];
                if s.contains(&l[i - 1]) || s.contains(&l[i]) || !known.insert(*o) { continue }
                if let Some(t) = cross(a, b, net.p[s[0]], net.p[s[1]]) { out.push(([r, i], *o, t)) }
            }
            here.push([r, i]);
        } }
    } }
    out
}
/// How far along `a`-`b` and `c`-`d` the two lines cross.
fn cross(a: P, b: P, c: P, d: P) -> Option<[f64; 2]> {
    let (u, v, w) = ([b[0] - a[0], b[1] - a[1]], [d[0] - c[0], d[1] - c[1]], [c[0] - a[0], c[1] - a[1]]);
    let den = u[0] * v[1] - u[1] * v[0];
    if den.abs() < 1e-9 { return None }
    let (s, t) = ((w[0] * v[1] - w[1] * v[0]) / den, (w[0] * u[1] - w[1] * u[0]) / den);
    ((0.0..=1.0).contains(&s) && (0.0..=1.0).contains(&t)).then_some([s, t])
}

/// A deck hangs over the ground by so many metres, so it copied every bump of the earth below it, and its edge waved up and down from far away. A real one is a
/// straight line with long bends. Short waves are smoothed out of the true heights; ramps meet the ground where they did.
/// Gives how far neighbours are off a straight line, before and after, in metres: the middle of all and the worst hundredth.
pub fn straighten(roads: &[Road], net: &mut Net, g: &Ground, half: &[f64], one: &[(usize, usize)]) -> [f64; 4] {
    let mut near = vec![vec![]; net.p.len()];
    for l in &net.roads {
        for s in l.windows(2) { let d = dist(net.p[s[0]], net.p[s[1]]).max(0.5); near[s[0]].push((s[1], d)); near[s[1]].push((s[0], d)) }
    }
    let mut beside = vec![vec![]; net.p.len()];
    for (a, b) in side_by_side(net, &near, half).iter().map(|x| (x.0, x.1)).chain(one.iter().copied()) { beside[a].push(b); beside[b].push(a) }
    let land: Vec<f64> = net.p.iter().map(|p| g.at(*p)).collect();
    // Down in a tunnel it is the same: the road copied the hill above it.
    let deck: Vec<usize> = (0..net.p.len()).filter(|i| net.up[*i].abs() > 1.0).collect();
    let first: Vec<f64> = land.iter().zip(&net.up).map(|(z, up)| z + up).collect();
    let bent = |z: &[f64]| {
        let mut all: Vec<f64> = deck.iter().filter(|i| near[**i].len() == 2).map(|i| { let [(a, da), (b, db)] = near[*i][..] else { unreachable!() }; (z[*i] - (z[a] * db + z[b] * da) / (da + db)).abs() / da.max(db).max(2.0) * 5.0 }).collect();
        all.sort_by(f64::total_cmp);
        if all.is_empty() { [0.0; 2] } else { [all[all.len() / 2], all[all.len() * 99 / 100]] }
    };
    let pull = |old: &[f64], i: usize| {
        let (mut sum, mut den) = (0.0, 0.0);
        for (k, d) in &near[i] { sum += old[*k] / d; den += 1.0 / d }
        for k in &beside[i] { sum += old[*k] / 4.0; den += 0.25 }
        if den > 0.0 { sum / den - old[i] } else { 0.0 }
    };
    // Lorries below need their room: a deck comes down by half a metre at most. Where one street goes over another, the two come no closer than they were, or than 4.7 m.
    let (mut least, mut most): (Vec<f64>, Vec<f64>) = (first.iter().zip(&net.up).map(|(z, up)| z - if *up > 0.0 { 0.5 } else { 1.5 }).collect(), first.iter().zip(&net.up).map(|(z, up)| z + if *up > 0.0 { 2.0 } else { 0.4 }).collect());
    let over = crossings(net);
    let gap = |z: &[f64], (a, b, t): &Cross| { let high = |s: &[usize; 2], t: f64| { let l = &net.roads[s[0]]; z[l[s[1] - 1]] * (1.0 - t) + z[l[s[1]]] * t }; high(a, t[0]) - high(b, t[1]) };
    let mut held = vec![];
    for c in &over {
        let g = gap(&first, c);
        if g.abs() <= SAME { continue }
        let spare = ((g.abs() - 4.7) / 2.0).max(0.0);
        for (s, up) in [(&c.0, g > 0.0), (&c.1, g < 0.0)] { for i in [net.roads[s[0]][s[1] - 1], net.roads[s[0]][s[1]]] {
            if up { least[i] = least[i].max(first[i] - spare) } else { most[i] = most[i].min(first[i] + spare) }
            if net.up[i].abs() > 1.0 { held.push(i) }
        } }
    }
    let (mut z, mut old) = (first.clone(), first.clone());
    // One step in, one step a little further out (Taubin): waves shorter than some 80 m go, long rises and the height itself stay.
    for _ in 0..3000 { for step in [0.6, -0.60145] {
        for &i in &deck { z[i] = old[i] + step * pull(&old, i) }
        for &i in &deck { old[i] = z[i] }
    } for &i in &held { old[i] = old[i].clamp(least[i], most[i]) } }
    for &i in &deck { old[i] = old[i].clamp(least[i], most[i]) }
    for _ in 0..12 {
        for &i in &deck { z[i] = (old[i] + 0.5 * pull(&old, i)).clamp(least[i], most[i]) }
        for &i in &deck { old[i] = z[i] }
    }
    // No ramp is steeper than hill and ramp together may be, and none gets steeper by this than it was or than a gentle one is. The hill above a tunnel or below a
    // bridge is not its road: some climbed 21 % because of it.
    let loose: Vec<bool> = net.up.iter().map(|up| up.abs() > 1.0).collect();
    let yard: HashSet<usize> = roads.iter().zip(&net.roads).filter(|(r, _)| r.kind == "service").flat_map(|(_, l)| l.iter().copied()).collect();
    for _ in 0..400 { for &i in &held { z[i] = z[i].clamp(least[i], most[i]) } for i in (0..z.len()).filter(|i| loose[*i]) { for (k, d) in &near[i] {
        let steep = if yard.contains(&i) && yard.contains(k) { STEEP_BOTH - 0.01 } else { BOTH };
        let over = (z[i] - z[*k]).abs() - (first[i] - first[*k]).abs().clamp(0.06 * d, steep * d);
        if over > 0.0 {
            let share = if loose[*k] { 0.5 } else { 1.0 };
            let by = over * share * (z[i] - z[*k]).signum();
            z[i] -= by;
            if share < 1.0 { z[*k] += by }
        }
    } } }
    let tight = |z: &[f64]| over.iter().filter(|c| gap(&first, c).abs() > SAME && gap(z, c).abs() < 4.4).count();
    println!("streets one over the other with less than 4.4 m between: {} before the decks were straightened, {} after", tight(&first), tight(&z));
    let (a, b) = (bent(&first), bent(&z));
    for i in 0..z.len() { if loose[i] { net.up[i] = z[i] - land[i] } }
    [a[0], a[1], b[0], b[1]]
}

/// A slip road that leaves a big road on a bridge or in a cut lies on the asphalt of the big road at first, and as high as that is there: with a slope of its own it made a step of 20 to 40 cm across a
/// lane of the ring at -4236 -2844. What it was off fades out over the next 40 m. Gives how many ends were joined and the most a point moved.
pub fn join(roads: &[Road], net: &mut Net, wide: &[Vec<f64>]) -> (usize, f64) {
    const FADE: f64 = 40.0;
    let mut at: HashMap<usize, Vec<(usize, usize)>> = HashMap::new();
    for (r, l) in net.roads.iter().enumerate() { for (k, i) in l.iter().enumerate() { at.entry(*i).or_default().push((r, k)) } }
    let rank = |r: usize| (crate::fast(&roads[r].kind), roads[r].width, std::cmp::Reverse(r));
    let z: Vec<f64> = net.z.iter().zip(&net.up).map(|(z, u)| z + u).collect();
    let (mut many, mut most) = (0, 0f64);
    for (r, l) in net.roads.iter().enumerate() { if l.len() > 2 { for back in [false, true] {
        let l: Vec<usize> = if back { l.iter().rev().copied().collect() } else { l.clone() };
        // The big road here: one that goes through, or two pieces of one that meet.
        let big: Vec<(usize, usize)> = at[&l[0]].iter().copied().filter(|x| x.0 != r && crate::fast(&roads[x.0].kind) && rank(x.0) > rank(r)).collect();
        if big.is_empty() || net.up[l[0]].abs() < 0.3 && net.up[l[2]].abs() < 0.3 { continue }
        let on = |p: P| big.iter().flat_map(|&(o, k)| { let n = net.roads[o].len(); (k.saturating_sub(12)..(k + 12).min(n - 1)).map(move |i| (o, i)) }).filter_map(|(o, i)| {
            let (a, b) = (net.roads[o][i], net.roads[o][i + 1]);
            let (pa, pb) = (net.p[a], net.p[b]);
            let t = (((p[0] - pa[0]) * (pb[0] - pa[0]) + (p[1] - pa[1]) * (pb[1] - pa[1])) / dist(pa, pb).powi(2).max(1e-9)).clamp(0.0, 1.0);
            let d = dist(p, mix(pa, pb, t)) - wide[o][i].max(wide[o][i + 1]);
            (d < 0.5).then(|| (d, z[a] + (z[b] - z[a]) * t))
        }).min_by(|a, b| a.0.total_cmp(&b.0)).map(|x| x.1);
        let Some(last) = (0..l.len() - 1).take_while(|k| on(net.p[l[*k]]).is_some()).last() else { continue };
        if last == 0 { continue }
        let mut by = 0.0;
        for k in 1..=last { by = on(net.p[l[k]]).unwrap() - z[l[k]]; net.up[l[k]] = z[l[k]] + by - net.z[l[k]]; most = most.max(by.abs()) }
        many += 1;
        let (mut far, mut k) = (0.0, last);
        while k + 1 < l.len() && by.abs() > 0.005 { far += dist(net.p[l[k]], net.p[l[k + 1]]); k += 1; if far >= FADE || at[&l[k]].len() > 1 { break } net.up[l[k]] += by * (1.0 - far / FADE) }
    } } }
    (many, most)
}

/// How far every point of the street net is above (or below) the ground. `half`: half the width of the widest street there.
/// `one`: points that have one height.
pub fn heights(roads: &[Road], net: &Net, half: &[f64], one: &[(usize, usize)]) -> Vec<f64> {
    let mut near = vec![vec![]; net.p.len()];
    // Ways to yards and car parks, and the points of real streets.
    let (mut back, mut street) = (HashSet::new(), vec![false; net.p.len()]);
    for (r, l) in roads.iter().zip(&net.roads) {
        for i in l { street[*i] |= r.kind != "service" }
        for s in l.windows(2) { let d = dist(net.p[s[0]], net.p[s[1]]); near[s[0]].push((s[1], d)); near[s[1]].push((s[0], d)); if r.kind == "service" { back.extend([(s[0], s[1]), (s[1], s[0])]) } }
    }
    let mut glued = vec![vec![]; net.p.len()];
    for (a, b, most) in side_by_side(net, &near, half).into_iter().chain(one.iter().map(|x| (x.0, x.1, RAMP * 3.0))) { glued[a].push((b, most)); glued[b].push((a, most)) }
    // A fast road keeps its own height: a ramp of a lesser street that meets it ends there, it does not take the fast road along.
    let mut quick = vec![false; net.p.len()];
    let mut mine: HashSet<(usize, usize)> = HashSet::new();
    for (r, l) in roads.iter().zip(&net.roads) { if crate::fast(&r.kind) { for i in l { quick[*i] = true } for s in l.windows(2) { mine.extend([(s[0], s[1]), (s[1], s[0])]) } } }
    for (a, l) in glued.iter().enumerate() { for (b, _) in l { if quick[a] && quick[*b] { mine.insert((a, *b)); } } }
    let over = crossings(net);
    let mut out = vec![0.0; net.p.len()];
    for sign in [-1, 1] {
        // One level is enough for a road that crosses nothing but the ground, whatever number the map gives it.
        let mut base = vec![0f64; net.p.len()];
        let below = |r: &Road| r.level * sign > 0 && !(sign < 0 && r.kind == "service");
        for (r, l) in roads.iter().zip(&net.roads) { if below(r) { for i in l { if crate::fast(&r.kind) || !quick[*i] { base[*i] = DEEP } } } }
        // How much less a neighbour has to be off the ground.
        let drops = |i: usize| near[i].iter().map(|&(k, d)| {
            let (most, both) = if sign < 0 && back.contains(&(i, k)) { (STEEP, STEEP_BOTH) } else { (RAMP, BOTH) };
            (k, (both * d - sign as f64 * (net.z[i] - net.z[k])).clamp(0.03 * d, most * d))
        }).chain(glued[i].iter().copied()).collect::<Vec<_>>();
        // `most`: no point gets further from the ground than this. `own`: along fast roads only.
        let along = |base: &[f64], most: Option<&[f64]>, own: bool| {
            let mut v = base.to_vec();
            let mut heap: BinaryHeap<(u64, usize)> = v.iter().enumerate().filter(|x| *x.1 > 0.0).map(|(i, z)| ((z * 1e4) as u64, i)).collect();
            while let Some((z, i)) = heap.pop() {
                if (z as f64) < v[i] * 1e4 - 2.0 { continue }
                for (k, drop) in drops(i) {
                    if own && !mine.contains(&(i, k)) { continue }
                    let to = (v[i] - drop).min(most.map_or(f64::MAX, |m| m[k]));
                    if to > v[k] + 1e-3 { v[k] = to; heap.push(((to * 1e4) as u64, k)) }
                }
            }
            v
        };
        let spread = |base: &[f64]| {
            let fast = along(&base.iter().zip(&quick).map(|(z, q)| if *q { *z } else { 0.0 }).collect::<Vec<_>>(), None, true);
            // What meets a fast road is no further off the ground than a ramp from there gets it. A tunnel or a bridge itself keeps its height.
            let mut most: Vec<f64> = fast.iter().zip(&quick).map(|(z, q)| if *q { *z } else { f64::MAX }).collect();
            let mut heap: BinaryHeap<(Reverse<u64>, usize)> = most.iter().enumerate().filter(|x| *x.1 < f64::MAX).map(|(i, z)| (Reverse((z * 1e4) as u64), i)).collect();
            while let Some((Reverse(z), i)) = heap.pop() {
                if (z as f64) > most[i] * 1e4 + 2.0 || most[i] >= DEEP { continue }
                for &(k, d) in &near[i] {
                    if quick[k] || base[k] > 0.0 { continue }
                    let to = most[i] + STEEP * d;
                    if to < most[k] - 1e-3 { most[k] = to; heap.push((Reverse((to * 1e4) as u64), k)) }
                }
            }
            along(base, Some(&most), false)
        };
        if sign < 0 {
            // A way down to a car park goes only as deep as it gets from the street it leaves: it does not take the street down with it.
            let streets = spread(&base);
            let mut most: Vec<f64> = (0..net.p.len()).map(|i| if street[i] { streets[i] } else { f64::MAX }).collect();
            let mut heap: BinaryHeap<(Reverse<u64>, usize)> = most.iter().enumerate().filter(|x| *x.1 < f64::MAX).map(|(i, z)| (Reverse((z * 1e4) as u64), i)).collect();
            while let Some((Reverse(z), i)) = heap.pop() {
                if (z as f64) > most[i] * 1e4 + 2.0 || most[i] >= DEEP { continue }
                for k in near[i].iter().map(|n| n.0).chain(glued[i].iter().map(|n| n.0)) {
                    // What `k` would ask of `i`.
                    let Some(drop) = drops(k).into_iter().filter(|n| n.0 == i).map(|n| n.1).min_by(f64::total_cmp) else { continue };
                    if most[i] + drop < most[k] - 1e-3 { most[k] = most[i] + drop; heap.push((Reverse((most[k] * 1e4) as u64), k)) }
                }
            }
            for (r, l) in roads.iter().zip(&net.roads) { if r.level < 0 && !below(r) { for i in l { base[*i] = base[*i].max(most[*i].min(DEEP)) } } }
        }
        let mut v = vec![];
        for _ in 0..8 {
            v = spread(&base);
            // A road that crosses another one off the ground has to clear that one too.
            let mut more = false;
            for (a, b, t) in &over {
                let ends = |s: &[usize; 2]| [net.roads[s[0]][s[1] - 1], net.roads[s[0]][s[1]]];
                let high = |s: &[usize; 2], t: f64| { let e = ends(s); v[e[0]] * (1.0 - t) + v[e[1]] * t };
                let (la, lb, ha, hb) = (roads[a[0]].level * sign, roads[b[0]].level * sign, high(a, t[0]), high(b, t[1]));
                let first = if la != lb { la > lb } else if (ha - hb).abs() > 1.0 { ha > hb } else { continue };
                let (top, zt, zl) = if first { (a, ha, hb) } else { (b, hb, ha) };
                if zl < 0.05 || zt > zl + DEEP - 0.05 || zl > 2.0 * DEEP { continue }
                for i in ends(top) { base[i] = base[i].max(zl + DEEP) }
                more = true;
            }
            if !more { break }
        }
        // Round off the top and the foot of the ramp.
        for _ in 0..6 {
            let old = v.clone();
            for i in 0..v.len() {
                let n = near[i].len() + glued[i].len();
                if quick[i] {
                    let own: Vec<f64> = near[i].iter().chain(&glued[i]).filter(|k| mine.contains(&(i, k.0))).map(|k| old[k.0]).collect();
                    if !own.is_empty() { v[i] = 0.5 * old[i] + 0.5 * own.iter().sum::<f64>() / own.len() as f64 }
                } else if n > 0 { v[i] = 0.5 * old[i] + 0.5 * near[i].iter().chain(&glued[i]).map(|k| old[k.0]).sum::<f64>() / n as f64 }
            }
        }
        for i in 0..v.len() { out[i] += v[i] * sign as f64 }
    }
    for z in &mut out { if z.abs() < FLAT { *z = 0.0 } }
    out
}

/// One step of a road off the ground: its middle line, how high its ends are over the ground, half its width.
pub struct Step { pub a: P, pub b: P, pub za: f64, pub zb: f64, pub half: f64, pub road: usize, pub ends: [usize; 2], /// How far it is off the ground, whatever `za` and `zb` count from.
    pub high: f64 }
impl Step {
    /// How far `p` is from the middle line, and the height there: over the ground once the ends are, above the sea after `Lift::new`.
    fn at(&self, p: P) -> (f64, f64) {
        let (dx, dy) = (self.b[0] - self.a[0], self.b[1] - self.a[1]);
        let t = (((p[0] - self.a[0]) * dx + (p[1] - self.a[1]) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0);
        (dist(p, mix(self.a, self.b, t)), self.za + (self.zb - self.za) * t)
    }
    /// Metres between the edges of two steps (below 0: one lies over the other), and the heights of both where they are closest.
    fn to(&self, o: &Step) -> (f64, f64, f64) {
        let along = |s: &Step| { let d = dist(s.a, s.b).max(1e-6); [(s.b[0] - s.a[0]) / d, (s.b[1] - s.a[1]) / d] };
        let (u, v) = (along(self), along(o));
        let (m, n) = (mix(self.a, self.b, 0.5), mix(o.a, o.b, 0.5));
        let wide = |s: &Step, w: P, x: P| dist(s.a, s.b) / 2.0 * (w[0] * x[0] + w[1] * x[1]).abs() + s.half * (w[1] * x[0] - w[0] * x[1]).abs();
        let gap = [u, [-u[1], u[0]], v, [-v[1], v[0]]].iter().map(|x| ((n[0] - m[0]) * x[0] + (n[1] - m[1]) * x[1]).abs() - wide(self, u, *x) - wide(o, v, *x)).fold(f64::MIN, f64::max);
        if let Some([s, t]) = cross(self.a, self.b, o.a, o.b) { return (gap, self.za + (self.zb - self.za) * s, o.za + (o.zb - o.za) * t) }
        let ways = [(o.at(self.a), self.za, true), (o.at(self.b), self.zb, true), (self.at(o.a), o.za, false), (self.at(o.b), o.zb, false)];
        let ((_, z), own, mine) = ways.into_iter().min_by(|a, b| a.0.0.total_cmp(&b.0.0)).unwrap();
        if mine { (gap, own, z) } else { (gap, z, own) }
    }
}

/// The height over the ground of the roads that go up, or of those that go down. Where one goes over another there are two heights at one spot: they lie
/// on different sheets.
#[derive(Default)]
pub struct Lift<'g> { /// The ground they lie over. A deck is level across, whatever the hill below it does: the heights of its edges come from its middle line, not from the ground under them.
    land: Option<&'g Ground>, steps: Vec<Step>, sheet: Vec<usize>, sheets: usize, against: Vec<Vec<usize>>, at: HashMap<(i64, i64), Vec<u32>> }
impl<'g> Lift<'g> {
    const CELL: f64 = 25.0;
    fn new(mut steps: Vec<Step>, land: Option<&'g Ground>) -> Self {
        if let Some(g) = land { for s in &mut steps { s.high = (s.za + s.zb).abs() / 2.0; s.za += g.at(s.a); s.zb += g.at(s.b) } } else { for s in &mut steps { s.high = (s.za + s.zb).abs() / 2.0 } }
        let mut at: HashMap<(i64, i64), Vec<u32>> = HashMap::new();
        for (i, s) in steps.iter().enumerate() {
            let k = |v: f64| (v / Self::CELL).floor() as i64;
            for x in k(s.a[0].min(s.b[0]) - 20.0)..=k(s.a[0].max(s.b[0]) + 20.0) { for y in k(s.a[1].min(s.b[1]) - 20.0)..=k(s.a[1].max(s.b[1]) + 20.0) { at.entry((x, y)).or_default().push(i as u32) } }
        }
        let mut lift = Lift { land, steps, at, ..Default::default() };
        lift.lay_out();
        lift
    }
    fn around(&self, p: P) -> impl Iterator<Item = usize> + '_ { self.at.get(&((p[0] / Self::CELL).floor() as i64, (p[1] / Self::CELL).floor() as i64)).into_iter().flatten().map(|i| *i as usize) }
    fn ground(&self, p: P) -> f64 { self.land.map_or(0.0, |g| g.at(p)) }
    /// How far `p` is from the middle of a step, and how high that one is there over the ground.
    fn step(&self, i: usize, p: P) -> (f64, f64) { let (d, z) = self.steps[i].at(p); (d, z - self.ground(p)) }
    /// Puts every step on a sheet. A sheet follows its road as far as it can and never holds two steps that are near each other at different heights.
    fn lay_out(&mut self) {
        let n = self.steps.len();
        let (mut against, mut with) = (vec![vec![]; n], vec![vec![]; n]);
        for (i, s) in self.steps.iter().enumerate() {
            for j in self.around(mix(s.a, s.b, 0.5)) {
                if j <= i { continue }
                let o = &self.steps[j];
                let one = s.ends.iter().any(|e| o.ends.contains(e));
                let (gap, zs, zo) = s.to(o);
                if one { with[i].push(j); with[j].push(i) }
                else if gap > WALL { continue }
                else if (zs - zo).abs() > SAME { against[i].push(j); against[j].push(i) }
                else if gap < 0.0 { with[i].push(j); with[j].push(i) }
            }
        }
        let mut order: Vec<usize> = (0..n).collect();
        let high = |i: usize| self.steps[i].high;
        order.sort_by(|a, b| high(*b).total_cmp(&high(*a)).then(a.cmp(b)));
        let (mut sheet, mut shut) = (vec![usize::MAX; n], vec![usize::MAX; n]);
        for first in order {
            if sheet[first] != usize::MAX { continue }
            let (mut ahead, mut aside) = (VecDeque::from([first]), VecDeque::new());
            while let Some(i) = ahead.pop_front().or_else(|| aside.pop_front()) {
                if sheet[i] != usize::MAX || shut[i] == self.sheets { continue }
                sheet[i] = self.sheets;
                for j in &against[i] { shut[*j] = self.sheets }
                for j in &with[i] { if self.steps[*j].road == self.steps[i].road { ahead.push_back(*j) } else { aside.push_back(*j) } }
            }
            self.sheets += 1;
        }
        (self.sheet, self.against) = (sheet, against);
    }
    /// The height at `p` of the road that is about `own` high there, smooth where two such roads touch.
    pub fn at(&self, p: P, own: f64) -> f64 {
        let (mut sum, mut den) = (0.0, 0.0);
        for i in self.around(p) {
            let (d, z) = self.step(i, p);
            let w = (2.0 - (z - own).abs() / SAME).clamp(0.0, 1.0) / (0.01 + (d / self.steps[i].half).powi(6));
            sum += w * z;
            den += w;
        }
        if den > 1e-9 { sum / den } else { own }
    }
    /// The same for a road that is `own` high above the sea.
    pub fn of(&self, p: P, own: f64) -> f64 { self.at(p, own - self.ground(p)) }
    /// The height of a sheet at `p`: that of the road whose edge is nearest. Not by its share of the width, or the corner of a narrow lane jumps up to the wide road above it.
    fn on(&self, p: P, sheet: usize) -> f64 {
        let own = self.around(p).filter(|i| self.sheet[*i] == sheet).map(|i| { let (d, z) = self.step(i, p); let h = self.steps[i].half; (if d < h { d / h - 1.0 } else { d - h }, z) }).min_by(|a, b| a.0.total_cmp(&b.0));
        own.map_or(0.0, |o| self.at(p, o.1))
    }
    /// The height of a sheet at `p`, where it is.
    pub fn height(&self, p: P, sheet: usize) -> Option<f64> { self.around(p).any(|i| self.sheet[i] == sheet && self.step(i, p).0 < self.steps[i].half + 1.0).then(|| self.on(p, sheet)) }
    /// The deepest road at `p`, and its sheet.
    pub fn lowest(&self, p: P) -> Option<(f64, usize)> {
        self.around(p).filter(|i| self.step(*i, p).0 < self.steps[*i].half + 0.5).map(|i| (self.step(i, p).1, self.sheet[i])).min_by(|a, b| a.0.total_cmp(&b.0))
    }
    /// The highest road at `p` or up to 12 m from it: a pylon may stand between two roads.
    pub fn highest(&self, p: P) -> Option<f64> { self.around(p).filter(|i| self.step(*i, p).0 < self.steps[*i].half + 12.0).map(|i| self.step(i, p).1).max_by(f64::total_cmp) }
    /// How deep `p` lies in the dry shade under a deck: 1 well inside, 0 a step outside of its edge. Low ramps stand on earth, there is nothing under them.
    pub fn roofs(&self, p: P) -> f64 { self.around(p).map(|i| { let (d, up) = self.step(i, p); if up < 2.5 { 0.0 } else { ((self.steps[i].half + 1.0 - d) / 3.0).clamp(0.0, 1.0) } }).fold(0.0, f64::max) }
    /// Does a road lie at `p` at about this height above the sea?
    pub fn covers(&self, p: P, height: f64) -> bool { let height = height - self.ground(p); self.around(p).any(|i| { let s = &self.steps[i]; let (d, h) = self.step(i, p); d < s.half - 0.1 && (h - height).abs() < 1.2 }) }
    /// How high the lowest asphalt is at `p` that lies up to 1.5 m under `height` (above the sea), or `height`: what stands under the one road may not come through the other.
    pub fn cap(&self, p: P, height: f64) -> f64 { let z = self.ground(p); self.around(p).filter_map(|i| { let (d, h) = self.step(i, p); (d < self.steps[i].half + 0.2 && h + z < height && h + z > height - 1.5).then_some(h + z) }).fold(height, f64::min) }
    /// Does a road of this kind run below `road` (metres above the sea) within `gap` metres of `p`?
    pub fn passes_under(&self, p: P, road: f64, gap: f64) -> bool { let road = road - self.ground(p); self.around(p).any(|i| { let s = &self.steps[i]; let (d, low) = self.step(i, p); d < s.half + gap && low < road - 1.0 }) }
    /// Every road in here as a line, with half its width and its sheet.
    pub fn ways(&self, g: &Ground) -> Vec<(Vec<Spot>, f64, usize)> {
        let mut out: Vec<(Vec<Spot>, f64, usize)> = vec![];
        let spot = |p: P, sheet: usize| { let ground = g.at(p); Spot { p, road: ground + self.on(p, sheet), ground } };
        for (i, s) in self.steps.iter().enumerate() {
            let sheet = self.sheet[i];
            let goes_on = i > 0 && { let o = &self.steps[i - 1]; o.road == s.road && dist(o.b, s.a) < 1e-6 && self.sheet[i - 1] == sheet && (o.half - s.half).abs() < 0.4 };
            if !goes_on { out.push((vec![spot(s.a, sheet)], s.half, sheet)) }
            out.last_mut().unwrap().0.push(spot(s.b, sheet));
        }
        out
    }
    /// The heights of the roads of other sheets at `p`.
    fn others(&self, p: P, sheet: usize) -> impl Iterator<Item = f64> + '_ {
        self.around(p).filter(move |i| self.sheet[*i] != sheet).filter_map(move |i| { let (d, z) = self.step(i, p); (d < self.steps[i].half).then_some(z) })
    }
}

#[derive(Default)]
/// `beside`: what comes now belongs to a strip beside the first box.
pub struct Plan { pub beside: bool, pub down: Layer, pub roofed: Layer, pub ends: Vec<(P, P)>, /// Are there models for the edges (spans.rs)? Then they are only written down here.
    pub dress: bool, pub rims: Vec<Rim>, pillars: Vec<(P, f64)>, steps: [Vec<Step>; 2], shapes: [Vec<Vec<geo::Polygon<f64>>>; 2], discs: [Vec<(usize, geo::Polygon<f64>)>; 2] }
impl Plan {
    /// One step of road, `tri`: its two triangles.
    pub fn add(&mut self, tri: &[[P; 3]; 2], s: Step, level: i32) {
        let up = (s.za + s.zb > 0.0) as usize;
        let shapes: Vec<_> = tri.iter().filter(|t| osm::area(*t).abs() > 1e-3).map(|t| poly(t, &[])).collect();
        for t in &shapes {
            if up == 0 { self.down.add_kind(t.clone(), self.beside as usize) }
            if level < 0 { self.roofed.add_kind(t.clone(), self.beside as usize) }
        }
        self.steps[up].push(s);
        self.shapes[up].push(shapes);
    }
    /// The round patch where streets meet at a point of the net.
    pub fn disc(&mut self, node: usize, c: &[P], up: bool) {
        if !up { self.down.add_kind(poly(c, &[]), self.beside as usize) }
        self.discs[up as usize].push((node, poly(c, &[])));
    }
    /// What lies on the lid of the longer tunnels, both tubes and the strip between them: a green strip, as between the lanes of a Baku avenue. The map says
    /// nothing about these places, and as bare earth the avenue looked cut off.
    pub fn lids(&self) -> Vec<geo::Polygon<f64>> {
        let whole = geo::MultiPolygon::new(merged(&self.roofed));
        whole.buffer(6.0).buffer(-5.0).0.into_iter().filter(|p| p.unsigned_area() > 1500.0).collect()
    }
    pub fn portal(&mut self, a: P, b: P) { self.ends.push((a, b)) }
    /// `z`: how high the road is that it carries.
    pub fn pillar(&mut self, p: P, z: f64) { self.pillars.push((p, z)) }
}

/// A wall from `a` to `b` with its inner face on that line and its body to the right of it. Heights are absolute.
pub fn wall(t: &mut Tiles, a: P, b: P, thick: f64, lo: [f64; 2], hi: [f64; 2]) { wall_in(t, a, b, thick, lo, hi, CONCRETE) }
pub fn wall_in(t: &mut Tiles, a: P, b: P, thick: f64, lo: [f64; 2], hi: [f64; 2], colour: [f32; 3]) {
    let d = dist(a, b);
    if d < 0.02 { return }
    let o = [(b[1] - a[1]) / d * thick, -(b[0] - a[0]) / d * thick];
    let q = |p: P, k: f64, z: f64| [p[0] + o[0] * k, p[1] + o[1] * k, z];
    let c = [q(a, 1.0, lo[0]), q(b, 1.0, lo[1]), q(b, 0.0, lo[1]), q(a, 0.0, lo[0]), q(a, 1.0, hi[0]), q(b, 1.0, hi[1]), q(b, 0.0, hi[1]), q(a, 0.0, hi[0])];
    let m = t.of(a, HOUSES);
    for f in [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]] { for k in [[f[0], f[1], f[2]], [f[0], f[2], f[3]]] { m.tri(c[k[0]], c[k[1]], c[k[2]]) } }
    m.paint(colour);
}

/// How far behind the end of its road a barrier stands.
const NOSE: f64 = 3.0;
/// Where a street leaves the map: a row of red and white concrete blocks. `out`: the way the street goes on.
pub fn road_block(t: &mut Tiles, g: &Ground, p: P, out: P, half: f64, lane: &dyn Fn(P) -> bool) {
    // A car that comes to the very end of the road still has its nose free.
    let p = [p[0] + out[0] * NOSE, p[1] + out[1] * NOSE];
    let across = [-out[1], out[0]];
    let n = ((2.0 * half + 1.0) / 2.0).ceil() as i32;
    for k in 0..n {
        let at = |x: f64| [p[0] + across[0] * x, p[1] + across[1] * x];
        let x = (k as f64 - n as f64 / 2.0) * 2.0;
        // Two halves, one red and one white.
        for (h, c) in [(0.0, [0.45, 0.03, 0.02]), (0.9, [0.62, 0.60, 0.56])] {
            let (a, b) = (at(x + 0.1 + h), at(x + 0.1 + h + 0.9));
            if lane(a) || lane(b) { continue }
            let (za, zb) = (g.at(a), g.at(b));
            wall_in(t, a, b, 0.55, [za - 0.3, zb - 0.3], [za + 0.35, zb + 0.35], c);
            wall_in(t, a, b, 0.28, [za + 0.35, zb + 0.35], [za + 0.95, zb + 0.95], c);
        }
    }
}

/// The shapes of a layer, one with what they touch. Joining rounds to a share of the size of the whole. So the streets of the first box are joined as if
/// there were nothing beside it, and only what touches a street of a strip is joined again with it: a wider map moves no bridge in the city, not by a
/// millimetre.
fn merged(layer: &Layer) -> Vec<geo::Polygon<f64>> {
    let (home, mut more) = (unary_union(layer.of(0)).0, layer.of(1));
    if more.is_empty() { return home }
    let ends: Vec<(P, P)> = more.iter().map(|s| osm::ends(&rings(s)[0])).collect();
    let touches = |s: &geo::Polygon<f64>| {
        let (a, b) = osm::ends(&rings(s)[0]);
        ends.iter().any(|(p, q)| p[0] <= b[0] + 0.01 && q[0] >= a[0] - 0.01 && p[1] <= b[1] + 0.01 && q[1] >= a[1] - 0.01)
    };
    let (again, mut out): (Vec<_>, Vec<_>) = home.into_iter().partition(touches);
    more.extend(&again);
    out.extend(unary_union(more).0);
    out
}

/// Writes down two spots of an edge: behind the one before if they go on from there. `start`: where the rims of this ring begin; `along`: whether the
/// ring runs with the road on its left. If not, its lines come from their end to their start.
fn rim(rims: &mut Vec<Rim>, side: Side, sheet: usize, start: usize, [a, b]: [Spot; 2], along: bool) {
    let near = |p: Spot, q: Spot| dist(p.p, q.p) < 0.01;
    if rims.len() > start { let r = rims.last_mut().unwrap(); if r.side == side {
        if along && near(r.line[r.line.len() - 1], a) { r.line.push(b); return }
        if !along && near(r.line[0], b) { r.line.insert(0, a); return }
    } }
    rims.push(Rim { side, sheet, line: vec![a, b] });
}
/// The first and the last line of a ring are often one.
fn close(rims: &mut Vec<Rim>, start: usize) {
    if rims.len() < start + 2 { return }
    let (first, last) = (&rims[start], &rims[rims.len() - 1]);
    if first.side != last.side { return }
    let meets = |a: &Rim, b: &Rim| dist(a.line[a.line.len() - 1].p, b.line[0].p) < 0.01;
    let whole = if meets(last, first) { [&last.line[..], &first.line[1..]].concat() } else if meets(first, last) { [&first.line[..], &last.line[1..]].concat() } else { return };
    rims[start].line = whole;
    rims.pop();
}

/// Draws everything that is not on the ground. Gives the square metres of road below and above, and both height maps.
/// `road`: the asphalt on the ground.
pub fn build<'g>(t: &mut Tiles, g: &'g Ground, plan: &mut Plan, road: &Layer) -> ([f64; 2], [Lift<'g>; 2]) {
    let lifts = std::mem::take(&mut plan.steps).map(|s| Lift::new(s, Some(g)));
    let mut sum = [0.0; 2];
    for (k, lift) in lifts.iter().enumerate() {
        // Every sheet is one piece: the steps on it, and the round patches where they meet.
        let mut parts: Vec<Vec<&geo::Polygon<f64>>> = vec![vec![]; lift.sheets];
        let mut meet: HashMap<usize, usize> = HashMap::new();
        for (i, s) in plan.shapes[k].iter().enumerate() {
            parts[lift.sheet[i]].extend(s);
            for e in lift.steps[i].ends { let m = meet.entry(e).or_insert(lift.sheet[i]); *m = lift.sheet[i].min(*m) }
        }
        for (node, c) in &plan.discs[k] { if let Some(s) = meet.get(node) { parts[*s].push(c) } }
        for (sheet, parts) in parts.into_iter().enumerate() {
            let whole = unary_union(parts);
            for p in &whole.0 {
                for c in triangles(p) {
                    let m = t.of(c[0], ROADS);
                    sum[k] += osm::area(&c);
                    drape_by(m, g, &c, &|q| lift.on(q, sheet), false);
                    // Bridges have an underside.
                    if k == 1 { let m = t.of(c[0], HOUSES); drape_by(m, g, &c, &|q| (lift.on(q, sheet) - if plan.dress { 0.45 } else { ROOF }).max(-0.3), true); m.paint(CONCRETE) }
                }
                for (h, r) in rings(p).iter().enumerate() {
                    let start = plan.rims.len();
                    let along = (osm::area(r) > 0.0) == (h == 0);
                    for i in 0..r.len() {
                        let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
                        if !along { std::mem::swap(&mut a, &mut b) }
                        let n = (dist(a, b) / 3.0).ceil().max(1.0);
                        for s in 0..n as usize {
                            // One after the other round the ring, also where it runs the other way round.
                            let s = if along { s } else { n as usize - 1 - s };
                            let (u, v) = (mix(a, b, s as f64 / n), mix(a, b, (s + 1) as f64 / n));
                            let (zu, zv) = (lift.on(u, sheet), lift.on(v, sheet));
                            let big = zu.abs().max(zv.abs());
                            if big < 0.05 { continue }
                            let (mid, d, z) = (mix(u, v, 0.5), dist(u, v).max(1e-6), (zu + zv) / 2.0);
                            // `to` metres to the outside of the edge.
                            let side = |to: f64| [mid[0] + (v[1] - u[1]) / d * to, mid[1] - (v[0] - u[0]) / d * to];
                            // The road goes on here on another sheet.
                            if lift.others(side(0.25), sheet).any(|o| (o - z).abs() < SAME + 0.2) { continue }
                            // And here on the ground: a kerb ran across the lanes where a ramp comes down.
                            let out = side(0.5);
                            if big < 0.35 && road.near(out, out).iter().any(|s| { let r = rings(s); osm::inside(out, &r[0]) && !r[1..].iter().any(|h| osm::inside(out, h)) }) { continue }
                            let (gu, gv) = (g.at(u), g.at(v));
                            let spot = |p: P, z: f64| Spot { p, road: g.at(p) + z, ground: g.at(p) };
                            // Next to a deep road: a wall with a parapet. Where it is nearly level: only a kerb.
                            let top: f64 = if big > 0.35 { 0.9 } else { 0.12 };
                            if k == 0 {
                                // A little to the inside, or it is unclear on which side of the edge the spot lies.
                                let mid = side(-0.2);
                                let roofed = plan.roofed.near(mid, mid).iter().any(|s| osm::inside(mid, &rings(s)[0]));
                                let top = if roofed { -0.15 } else { top };
                                // Under another road the wall ends at its underside.
                                let under = lift.others(mid, sheet).filter(|o| *o > z + 2.5).map(|o| o - ROOF).fold(f64::MAX, f64::min);
                                let top = top.min(under);
                                if plan.dress && (roofed && big > 4.0 || !roofed && big > 0.35) && under > 1.4 { rim(&mut plan.rims, if roofed { Side::Tunnel } else { Side::Cut }, sheet, start, [spot(u, zu), spot(v, zv)], along); continue }
                                if plan.dress && std::env::var("SPANS_WHY").is_ok() { println!("PLAIN cut {:.0} {:.0} z {z:.1} roofed {roofed} under {under:.1} top {top:.1} {d:.1}", u[0], u[1]) }
                                wall(t, u, v, 0.3, [gu + zu - 0.2, gv + zv - 0.2], [gu + top, gv + top]);
                            } else {
                                if plan.dress && big > 0.35 { rim(&mut plan.rims, if z < OPEN { Side::Foot } else { Side::Deck }, sheet, start, [spot(u, zu), spot(v, zv)], along); continue }
                                let foot = |g: f64, z: f64| if z < 3.0 { g - 0.5 } else { g + z - ROOF };
                                wall(t, u, v, 0.3, [foot(gu, zu), foot(gv, zv)], [gu + zu + top, gv + zv + top]);
                            }
                        }
                    }
                    close(&mut plan.rims, start);
                }
            }
            if k == 1 { continue }
            // A road below that lies over a deeper one is seen from there.
            let deeper: Vec<_> = (0..lift.steps.len()).filter(|i| lift.sheet[*i] == sheet).flat_map(|i| lift.against[i].iter().filter(move |j| lift.steps[**j].za < lift.steps[i].za - 2.5)).collect::<HashSet<_>>().into_iter().flat_map(|j| &plan.shapes[k][*j]).collect();
            if deeper.is_empty() { continue }
            for p in &unary_union(deeper).intersection(&whole).0 { for c in triangles(p) {
                let m = t.of(c[0], HOUSES);
                drape_by(m, g, &c, &|q| lift.on(q, sheet) - ROOF, true);
                m.paint(CONCRETE);
            } }
        }
    }
    // Tunnel roofs, seen from below, and the beam over each mouth.
    for p in &merged(&plan.roofed) { for c in triangles(p) {
        let m = t.of(c[0], HOUSES);
        // Thinner over a way that lies close under the street, or nobody stands upright in it.
        let thick = |q: P| { let deep = lifts[0].lowest(q).map_or(9.0, |x| -x.0); 0.2 + 0.15 * ((deep - 2.9) / 0.5).clamp(0.0, 1.0) };
        drape_by(m, g, &c, &|q| if plan.dress { -thick(q) } else { -ROOF }, true);
        m.paint(CONCRETE);
    } }
    for (a, b) in &plan.ends {
        let (za, zb) = (g.at(*a), g.at(*b));
        if plan.dress { break }
        wall(t, *a, *b, 0.4, [za - ROOF, zb - ROOF], [za + 0.9, zb + 0.9]);
    }
    for (p, z) in &plan.pillars {
        if plan.dress { break }
        // Not through a road that runs below on a bridge of its own.
        if lifts[1].around(*p).any(|i| { let s = &lifts[1].steps[i]; let (d, low) = lifts[1].step(i, *p); d < s.half + 1.2 && low < z - 1.0 }) { continue }
        let (lo, hi) = (g.at(*p) - 0.5, g.at(*p) + lifts[1].at(*p, *z) - ROOF + 0.05);
        let (a, b) = ([p[0] - 0.5, p[1] + 0.5], [p[0] + 0.5, p[1] + 0.5]);
        wall(t, a, b, 1.0, [lo, lo], [hi, hi]);
    }
    println!("roads over roads: {} pieces below, {} above", lifts[0].sheets, lifts[1].sheets);
    (sum, lifts)
}

/// Looks for what a driver would call a broken bridge: a road that leans or sags because of another one beside it (more than 0.35 m at its edge), and
/// a road that goes over or under another one without room for a car. Prints the worst and gives how many of each.
pub fn check(net: &Net, lifts: &[Lift; 2]) -> [usize; 2] {
    let mut lean: Vec<(f64, P)> = vec![];
    for l in lifts { for s in &l.steps {
        let (m, d, z) = (mix(s.a, s.b, 0.5), dist(s.a, s.b).max(1e-6), (s.za + s.zb) / 2.0);
        for side in [-0.9, 0.0, 0.9] {
            let p = [m[0] - (s.b[1] - s.a[1]) / d * s.half * side, m[1] + (s.b[0] - s.a[0]) / d * s.half * side];
            let off = (l.of(p, z) + l.ground(p) - z).abs();
            if off > 0.35 { lean.push((off, m)); break }
        }
    } }
    let mut tight: Vec<(f64, P)> = vec![];
    for (a, b, t) in crossings(net) {
        let high = |s: [usize; 2], t: f64| { let l = &net.roads[s[0]]; net.up[l[s[1] - 1]] * (1.0 - t) + net.up[l[s[1]]] * t };
        let gap = (high(a, t[0]) - high(b, t[1])).abs();
        if gap > SAME && gap < 4.4 { tight.push((gap, mix(net.p[net.roads[a[0]][a[1] - 1]], net.p[net.roads[a[0]][a[1]]], t[0]))) }
    }
    lean.sort_by(|a, b| b.0.total_cmp(&a.0));
    tight.sort_by(|a, b| a.0.total_cmp(&b.0));
    let show = |l: &[(f64, P)]| l.iter().take(12).map(|(v, p)| format!(" {v:.1} m at {:.0} {:.0}", p[0], p[1])).collect::<Vec<_>>().join(",");
    println!("bridges: {} of {} steps lean{}; {} crossings too low{}", lean.len(), lifts[0].steps.len() + lifts[1].steps.len(), show(&lean), tight.len(), show(&tight));
    // One road lies in the lanes of another, half a metre up to a lorry's height over it: its wall stands there.
    let mut cut: Vec<(f64, P)> = vec![];
    for l in lifts { for (i, a) in l.against.iter().enumerate() { for j in a { if *j > i {
        let (gap, x, y) = l.steps[i].to(&l.steps[*j]);
        if gap < -0.3 && (x - y).abs() < 4.4 { cut.push(((x - y).abs(), mix(l.steps[i].a, l.steps[i].b, 0.5))) }
    } } } }
    cut.sort_by(|a, b| b.0.total_cmp(&a.0));
    cut.retain(|c| c.0 < 3.8);
    println!("bridges: {} pairs of steps where one road stands in the lanes of another{}", cut.len(), show(&cut));
    if std::env::var("SPANS_WHY").is_ok() { for c in &cut { println!("CUT {:.1} {:.0} {:.0}", c.0, c.1[0], c.1[1]) } }
    [lean.len(), tight.len()]
}

/// Cuts what lies in the open part of an underpass out of a shape.
pub fn open_cut(plan: &Plan, lo: P, hi: P) -> geo::MultiPolygon<f64> {
    let down = plan.down.within(lo, hi);
    if down.0.is_empty() { return down }
    down.difference(&plan.roofed.within(lo, hi))
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Roads as (level, width, corners), cut into steps of 5 m. Corners at the same spot are one point.
    fn town(ways: &[(i32, f64, &[P])]) -> (Vec<Road>, Net) {
        let (mut p, mut roads, mut lines): (Vec<P>, Vec<Road>, Vec<Vec<usize>>) = (vec![], vec![], vec![]);
        for (level, width, c) in ways {
            let mut l = vec![];
            for s in c.windows(2) {
                let n = (dist(s[0], s[1]) / 5.0).ceil() as usize;
                for k in 0..=n {
                    let q = mix(s[0], s[1], k as f64 / n as f64);
                    let i = p.iter().position(|o| dist(*o, q) < 0.01).unwrap_or_else(|| { p.push(q); p.len() - 1 });
                    if l.last() != Some(&i) { l.push(i) }
                }
            }
            lines.push(l);
            roads.push(Road { id: 0, nodes: vec![], kind: "primary".into(), name: String::new(), sign: String::new(), width: *width, lanes: 2, dir: 0, level: *level, setts: false, ramp: false });
        }
        let n = p.len();
        (roads, Net { p, z: vec![0.0; n], roads: lines, up: vec![0.0; n] })
    }
    fn halves(roads: &[Road], net: &Net) -> Vec<f64> { let mut h = vec![0f64; net.p.len()]; for (r, l) in roads.iter().zip(&net.roads) { for i in l { h[*i] = h[*i].max(r.width / 2.0) } } h }
    fn lift(roads: &[Road], net: &mut Net) -> Lift<'static> {
        net.up = heights(roads, net, &halves(roads, net), &[]);
        let steps = net.roads.iter().enumerate().flat_map(|(r, l)| l.windows(2).map(move |s| (r, s[0], s[1]))).filter(|(_, a, b)| net.up[*a] + net.up[*b] > 0.0)
            .map(|(r, a, b)| Step { a: net.p[a], b: net.p[b], za: net.up[a], zb: net.up[b], half: roads[r].width / 2.0, road: r, ends: [a, b], high: 0.0 }).collect();
        Lift::new(steps, None)
    }
    fn up(net: &Net, p: P) -> f64 { let i = (0..net.p.len()).min_by(|a, b| dist(net.p[*a], p).total_cmp(&dist(net.p[*b], p))).unwrap(); net.up[i] }
    /// The heights of all roads at a spot, the lowest first.
    fn roads_at(l: &Lift, p: P) -> Vec<f64> {
        let mut z: Vec<f64> = (0..l.sheets).filter(|s| l.others(p, usize::MAX).count() > 0 && l.around(p).any(|i| l.sheet[i] == *s && l.steps[i].at(p).0 < l.steps[i].half)).map(|s| l.on(p, s)).collect();
        z.sort_by(f64::total_cmp);
        z
    }

    #[test]
    fn a_slip_road_on_the_asphalt_of_a_bridge_is_as_high_as_the_bridge() {
        let road = |kind: &str, width: f64| Road { kind: kind.into(), width, ..Default::default() };
        // The big road runs along x on a deck of 6 m, the slip road leaves it at x 100 and falls with 10 % from its middle on.
        let mut p: Vec<P> = (0..=40).map(|i| [5.0 * i as f64, 0.0]).collect();
        p.extend((1..=20).map(|i| [100.0 + 4.7 * i as f64, 1.7 * i as f64]));
        let up: Vec<f64> = (0..=40).map(|_| 6.0).chain((1..=20).map(|i| (6.0 - 0.5 * i as f64).max(0.0))).collect();
        let mut net = Net { z: vec![0.0; p.len()], up, roads: vec![(0..=40).collect(), std::iter::once(20).chain(41..=60).collect()], p };
        let wide = [vec![5.4; 41], vec![2.8; 21]];
        let (many, most) = join(&[road("motorway", 10.8), road("living_street", 5.6)], &mut net, &wide);
        assert!(many == 1 && most > 1.0, "{many} {most}");
        for i in 41..=43 { assert!((net.up[i] - 6.0).abs() < 1e-6, "{} at {:?}", net.up[i], net.p[i]) }
        let l = &net.roads[1];
        assert!(l.windows(2).all(|w| (net.up[w[1]] - net.up[w[0]]).abs() < 0.16 * 5.0), "{:?}", l.iter().map(|i| net.up[*i]).collect::<Vec<_>>());
    }
    #[test]
    fn a_ramp_stays_on_the_bridge_until_it_is_beside_it() {
        let (roads, mut net) = town(&[(1, 10.0, &[[0.0, 0.0], [60.0, 0.0], [300.0, 0.0]]), (0, 5.0, &[[60.0, 0.0], [120.0, 9.0], [260.0, 12.0]]), (0, 10.0, &[[-150.0, 0.0], [0.0, 0.0]])]);
        let l = lift(&roads, &mut net);
        // At x 90 the ramp still lies on the bridge, at 150 it is beside it and more than 3 m down.
        assert!((up(&net, [90.0, 4.5]) - 6.0).abs() < 0.3, "{}", up(&net, [90.0, 4.5]));
        assert!(up(&net, [150.0, 9.6]) < 3.0);
        let bridge = roads_at(&l, [150.0, 4.6]);
        assert!(bridge.len() == 1 && (bridge[0] - 6.0).abs() < 0.15, "the edge of the bridge hangs down to the ramp: {bridge:?}");
        let (z, ramp) = (up(&net, [150.0, 9.6]), roads_at(&l, [150.0, 7.6]));
        assert!(ramp.len() == 1 && (ramp[0] - z).abs() < 0.3, "the edge of the ramp is pulled up to the bridge: {ramp:?}, {z}");
    }

    /// Pushkin Street in Baku: beside it the way down to a car park under the ground. It took the street 5 m down with it.
    #[test]
    fn a_way_down_to_a_car_park_leaves_the_street_alone() {
        let (mut roads, mut net) = town(&[(0, 14.0, &[[0.0, -200.0], [0.0, 200.0]]), (0, 3.0, &[[0.0, 0.0], [15.0, 0.0]]), (-1, 3.0, &[[15.0, 0.0], [80.0, 0.0]]), (0, 3.0, &[[0.0, 100.0], [-60.0, 100.0]])]);
        for k in 1..4 { roads[k].kind = "service".into() }
        let z = heights(&roads, &net, &halves(&roads, &net), &[]);
        let at = |p: P| z[(0..net.p.len()).min_by(|a, b| dist(net.p[*a], p).total_cmp(&dist(net.p[*b], p))).unwrap()];
        assert!(at([0.0, 0.0]) > -0.5, "the street lies {} m under the ground", -at([0.0, 0.0]));
        assert!(at([15.0, 0.0]) < -1.2 && at([80.0, 0.0]) < -5.5, "the way does not go down: {} {}", at([15.0, 0.0]), at([80.0, 0.0]));
        // An underpass of its own takes the ways beside it along as before.
        roads[0].level = -1; net.up = vec![];
        assert!(heights(&roads, &net, &halves(&roads, &net), &[])[net.roads[3][1]] < -4.0);
    }

    /// 8 November Avenue at (9937, -2169): the end of a slip road at the edge of the map closed the avenue beside it, and on every last lane a car stood with its nose in the blocks.
    #[test]
    fn the_blocks_at_the_edge_of_the_map_stand_behind_their_road_and_not_in_another() {
        let g = Ground::slope(60, 0.0);
        let blocks = |lane: &dyn Fn(P) -> bool| {
            let mut t = Tiles { cols: 1, rows: 1, x0: 0.0, y0: 0.0, t: vec![(0..=crate::HOUSES).map(|_| Default::default()).collect()], region: None };
            road_block(&mut t, &g, [100.0, 100.0], [1.0, 0.0], 4.0, lane);
            t.t[0][crate::HOUSES].v.iter().map(|v| [v[0] as f64, v[1] as f64]).collect::<Vec<P>>()
        };
        let all = blocks(&|_| false);
        assert!(all.len() > 100 && all.iter().all(|v| v[0] > 102.5), "{:?}", all.iter().map(|v| v[0]).fold(f64::MAX, f64::min));
        let some = blocks(&|p| p[1] > 101.0);
        assert!(some.len() > 20 && some.len() < all.len() && some.iter().all(|v| v[1] < 101.3), "{} of {}", some.len(), all.len());
    }

    /// The Baku ring at (-4236, -2844): a lane runs under it, and lanes from its two ends climb to the ring right there. They pulled the ring down, 40 cm in one step.
    #[test]
    fn a_ramp_of_a_lane_does_not_take_a_fast_road_along() {
        let (mut roads, net) = town(&[(0, 5.4, &[[0.0, -200.0], [0.0, 0.0], [0.0, 200.0]]), (-1, 3.0, &[[-17.5, 17.5], [17.5, 17.5]]), (0, 3.0, &[[17.5, 17.5], [17.5, 0.0], [0.0, 0.0]]), (0, 3.0, &[[-17.5, 17.5], [-120.0, 17.5]])]);
        roads[0].kind = "motorway".into();
        for r in &mut roads[1..] { r.kind = "living_street".into() }
        let z = heights(&roads, &net, &halves(&roads, &net), &[]);
        let ring = net.roads[0].iter().map(|i| z[*i]).fold(0.0, f64::min);
        assert!(ring > -0.01, "the ring lies {ring} m lower");
        let low = net.roads[1].iter().map(|i| z[*i]).fold(0.0, f64::min);
        assert!(low < -5.0, "the lane under it is only {low} m down");
        // Where the ring itself goes down it still does.
        roads[0].level = -1; roads[1].level = 0;
        assert!(heights(&roads, &net, &halves(&roads, &net), &[])[net.roads[0][4]] < -5.0);
    }

    /// Over a slope of 25 % the decks of the bypass leaned by 25 % as well.
    #[test]
    fn a_deck_over_a_hill_does_not_lean() {
        let g = Ground::slope(60, 0.25);
        let s = Step { a: [60.0, 120.0], b: [160.0, 120.0], za: 6.0, zb: 6.0, half: 8.0, road: 0, ends: [0, 1], high: 0.0 };
        let l = Lift::new(vec![s], Some(&g));
        for y in [112.5, 120.0, 127.5] { let p = [110.0, y]; assert!((g.at(p) + l.on(p, 0) - 36.0).abs() < 0.01, "{:.2} m high at {y}", g.at(p) + l.on(p, 0)) }
        assert!(l.covers([110.0, 127.0], 36.0) && l.passes_under([110.0, 127.0], 38.0, 1.0) && !l.passes_under([110.0, 113.0], 36.5, 1.0));
    }

    /// On the bridges at Khojasan stones of the wall under one ramp came through the asphalt of the next.
    #[test]
    fn the_wall_under_a_ramp_stays_below_the_road_beside_it() {
        let s = |y: f64, z: f64, k: usize| Step { a: [0.0, y], b: [100.0, y], za: z, zb: z, half: 4.0, road: k, ends: [2 * k, 2 * k + 1], high: 0.0 };
        let l = Lift::new(vec![s(0.0, 6.0, 0), s(6.0, 5.2, 1), s(6.0, 1.0, 2)], None);
        assert_eq!((l.cap([50.0, 4.0], 6.0), l.cap([50.0, -4.0], 6.0)), (5.2, 6.0));
    }

    #[test]
    fn a_bridge_over_a_bridge_clears_it() {
        let (roads, mut net) = town(&[(1, 10.0, &[[-100.0, 0.0], [100.0, 0.0]]), (2, 8.0, &[[0.0, -60.0], [0.0, 57.0]]), (0, 8.0, &[[0.0, -300.0], [0.0, -60.0]]), (0, 8.0, &[[0.0, 57.0], [0.0, 300.0]]), (0, 6.0, &[[42.5, -100.0], [42.5, 100.0]])]);
        let l = lift(&roads, &mut net);
        for p in [[0.0, 0.0], [3.0, 4.0], [-3.0, -4.0]] {
            let z = roads_at(&l, p);
            assert!(z.len() == 2 && (z[0] - 6.0).abs() < 0.1 && z[1] > 10.8, "{p:?}: {z:?}");
        }
        // A road that only crosses the ground needs one level, and the ground stays where it is.
        assert!((up(&net, [40.0, 0.0]) - 6.0).abs() < 0.1);
        assert_eq!(up(&net, [42.5, 0.0]), 0.0);
    }
}
