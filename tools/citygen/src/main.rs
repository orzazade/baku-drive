//! Makes the grey city: `citygen <map.json.gz> <heights.tif> <output folder> [extra houses.json.gz]`
mod clear;
mod corners;
mod airport;
mod bigroads;
mod spans;
mod ruler;
mod sight;
mod stairs;
mod under;
mod strips;
mod streetlife;
mod dress;
mod fill;
mod fit;
mod floors;
mod ground;
mod kit;
mod lamps;
mod lanes;
mod lights;
mod level;
mod looks;
mod mesh;
mod monuments;
mod names;
mod near;
mod osm;
mod quarters;
mod quay;
mod rampart;
mod plan;
mod own;
mod real;
mod region;
mod ride;
mod sums;
mod surface;
mod things;
mod sky;
mod tree;
mod twins;
mod walks;
mod widths;
mod land;
mod wires;
mod yards; mod plots;
use ground::{Ground, CELL};
use mesh::Mesh;
use osm::{Building, Frame, Map, P};
use serde_json::json;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};
use std::io::Read;
use surface::{poly, rings, triangles, Layer, Skin};

pub const TILE: f64 = 500.0;
/// Painted lines lie this much above the road.
const LINE_UP: f64 = 0.03;
const STEEP_STREET: f64 = 0.13;
const STEEP_YARD: f64 = 0.16;
/// The first map: Flame Towers, Old City, 28 May, the sea front.
/// Since 24 Dec 2026 north to the Dernegul metro, west to 20 Yanvar and the bus station, south to the Flag Square
/// and the Aquatics Centre, east to the Olympic Stadium.
const BOX: [f64; 4] = [40.3323, 49.7844, 40.43925, 49.9595];
/// A point in Baku Bay, to know which side of the coast is water.
const IN_THE_SEA: (f64, f64) = (40.361, 49.855);

/// The street net, cut into short steps so it can follow the hills. Crossings share one point, so heights meet there.
/// `up`: how far a point is above the ground (bridge) or below it (underpass).
pub struct Net { pub p: Vec<P>, pub z: Vec<f64>, pub roads: Vec<Vec<usize>>, pub up: Vec<f64> }

pub fn dist(a: P, b: P) -> f64 { (a[0] - b[0]).hypot(a[1] - b[1]) }
pub fn mix(a: P, b: P, t: f64) -> P { [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] }

/// A bridge that is cut off by the edge of the map would end in the air. It goes on the way it went, down to the ground, to the end of the last tile.
fn come_down(m: &mut Map, region: &region::Region) {
    for k in 0..m.cuts.len() {
        let (id, way) = m.cuts[k];
        let Some(r) = m.roads.iter().find(|r| r.level > 0 && (r.nodes[0] == id || r.nodes[r.nodes.len() - 1] == id)) else { continue };
        let (from, d) = (m.pos[&id], way[0].hypot(way[1]).max(1e-6));
        let at = |far: f64| [from[0] + way[0] / d * far, from[1] + way[1] / d * far];
        let far = (1..80).map(|n| n as f64 * 5.0).take_while(|far| region.holds(at(*far), 4.0)).last().unwrap_or(0.0);
        if far < 40.0 { continue }
        let end = -9_000_000_000 - k as i64;
        // Along the line or against it, as the bridge itself runs.
        let nodes = if r.nodes[0] == id { vec![end, id] } else { vec![id, end] };
        let more = osm::Road { id: r.id, nodes, kind: r.kind.clone(), name: r.name.clone(), sign: r.sign.clone(), width: r.width, lanes: r.lanes, dir: r.dir, level: 0, setts: false, ramp: r.ramp };
        println!("bridge {} goes on for {far:.0} m to the edge of the map and comes down", r.id);
        m.pos.insert(end, at(far));
        m.roads.push(more);
        m.cuts[k].0 = end;
    }
}

fn build_net(m: &Map, g: &Ground) -> Net {
    let (mut p, mut known, mut roads) = (vec![], HashMap::<i64, usize>::new(), vec![]);
    for r in &m.roads {
        let mut line: Vec<usize> = vec![];
        for id in &r.nodes {
            let k = *known.entry(*id).or_insert_with(|| { p.push(m.pos[id]); p.len() - 1 });
            if let Some(&last) = line.last() {
                let (a, b): (P, P) = (p[last], p[k]);
                let n = (dist(a, b) / 5.0).ceil().max(1.0) as usize;
                for s in 1..n { p.push(mix(a, b, s as f64 / n as f64)); line.push(p.len() - 1) }
            }
            line.push(k);
        }
        line.dedup();
        roads.push(line);
    }
    let mut z: Vec<f64> = p.iter().map(|q| g.at(*q).max(g.sea_level + 1.5)).collect();
    let mut near = vec![vec![]; p.len()];
    for l in &roads { for s in l.windows(2) { near[s[0]].push(s[1]); near[s[1]].push(s[0]) } }
    for _ in 0..40 {
        let old = z.clone();
        for i in 0..z.len() {
            if near[i].is_empty() { continue }
            let avg = near[i].iter().map(|k| old[*k]).sum::<f64>() / near[i].len() as f64;
            z[i] = 0.5 * old[i] + 0.5 * avg;
        }
    }
    relax(m, &p, &roads, &g.region, &mut z, 3000);
    let up = vec![0.0; p.len()];
    let mut net = Net { p, z, roads, up };
    let mut half = vec![0f64; net.p.len()];
    for (r, l) in m.roads.iter().zip(&net.roads) { for i in l { half[*i] = half[*i].max(r.width / 2.0) } }
    net.up = level::heights(&m.roads, &net, &half, &[]);
    net
}

/// The roads people drive fast on: they are smooth, level across and without a bend a car feels.
pub fn fast(kind: &str) -> bool { matches!(kind.trim_end_matches("_link"), "motorway" | "trunk" | "primary") }
/// How much the climb of a fast road may change for each metre: a crest or a dip of 500 m radius.
const BEND: f64 = 0.002;
/// Three points of fast roads in a row, also where one road ends and the next goes on, with the metres between them.
fn rows(m: &Map, p: &[P], roads: &[Vec<usize>]) -> Vec<(usize, usize, usize, f64, f64)> {
    let mut next: HashMap<usize, Vec<usize>> = HashMap::new();
    for (_, l) in m.roads.iter().zip(roads).filter(|(r, _)| fast(&r.kind)) { for s in l.windows(2) { for (a, b) in [(s[0], s[1]), (s[1], s[0])] { let v = next.entry(a).or_default(); if !v.contains(&b) { v.push(b) } } } }
    let mut at: Vec<_> = next.iter().collect();
    at.sort_unstable_by_key(|x| x.0);
    at.into_iter().flat_map(|(&b, v)| v.iter().enumerate().flat_map(move |(i, &a)| v[i + 1..].iter().map(move |&c| (a, b, c)))).filter_map(|(a, b, c)| {
        let (d, e) = (dist(p[a], p[b]), dist(p[b], p[c]));
        // Ahead, not round the corner.
        let on = ((p[b][0] - p[a][0]) * (p[c][0] - p[b][0]) + (p[b][1] - p[a][1]) * (p[c][1] - p[b][1])) / (d * e).max(1e-9);
        (on > 0.85 && d > 0.3 && e > 0.3).then_some((a, b, c, d, e))
    }).collect()
}
/// How far a fast road may lie above or below the street beside it, `gap` metres between their edges, without a lane that leans more than 5 % (measured with `fit::fit`:
/// within 2.5 m both share their squares of the ground; from 9 m on each has its own, and what is between is a bank).
fn abreast(gap: f64) -> f64 {
    const KNOWN: [(f64, f64); 7] = [(2.5, 0.35), (4.0, 0.6), (5.0, 0.95), (6.0, 1.55), (7.0, 2.4), (8.0, 3.4), (9.0, 5.5)];
    let i = KNOWN.iter().position(|k| k.0 > gap).unwrap_or(KNOWN.len());
    if i == 0 { return KNOWN[0].1 }
    if i == KNOWN.len() { return KNOWN[i - 1].1 + 0.9 * (gap - KNOWN[i - 1].0) }
    let (a, b) = (KNOWN[i - 1], KNOWN[i]);
    a.1 + (b.1 - a.1) * (gap - a.0) / (b.0 - a.0)
}
/// Takes from the bend at `b` what is more than a fast road may have, off all three heights. Gives how far that moved the middle one.
fn unbend(z: &mut [f64], (a, b, c, d, e): (usize, usize, usize, f64, f64)) -> f64 {
    let bend = (z[c] - z[b]) / e - (z[b] - z[a]) / d;
    let most = BEND * (d + e) / 2.0;
    let over = bend - bend.clamp(-most, most);
    if over == 0.0 { return 0.0 }
    let (x, y) = (1.0 / d, 1.0 / e);
    let k = over / (x * x + y * y + (x + y) * (x + y));
    z[a] -= k * x; z[b] += k * (x + y); z[c] -= k * y;
    (k * (x + y)).abs()
}

/// Metres between the edges of two streets from which on each can have its own height: the slope between them needs one square of the ground of 4 m for itself and may touch neither edge.
const APART: f64 = 9.0;
/// Lets the heights `z` of the points of the net give way until no street is too steep and none leans because of the one beside it.
fn relax(m: &Map, p: &[P], roads: &[Vec<usize>], region: &region::Region, z: &mut [f64], rounds: usize) {
    let mut near = vec![vec![]; p.len()];
    for l in roads { for s in l.windows(2) { near[s[0]].push(s[1]); near[s[1]].push(s[0]) } }
    // No road is steeper than this. Both ends of a too steep step give way, and the hill is dug to fit later.
    let mut steps: Vec<(usize, usize, f64)> = vec![];
    for (r, l) in m.roads.iter().zip(roads) {
        let most = if r.kind == "service" { STEEP_YARD } else { STEEP_STREET };
        for s in l.windows(2) { steps.push((s[0], s[1], most * dist(p[s[0]], p[s[1]]))) }
    }
    // Streets that touch side by side share the same ground, so their heights have to be close too.
    let mut half = vec![0f64; p.len()];
    for (r, l) in m.roads.iter().zip(roads) { for i in l { half[*i] = half[*i].max(r.width / 2.0) } }
    let along = |i: usize| near[i].first().map(|k| { let (a, b) = (p[i], p[near[i].get(1).copied().unwrap_or(i)]); let (a, b) = if near[i].len() > 1 { (p[*k], b) } else { (a, p[*k]) }; let d = dist(a, b).max(1e-6); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] }).unwrap_or([1.0, 0.0]);
    let mut quick = vec![false; p.len()];
    for (r, l) in m.roads.iter().zip(roads) { if fast(&r.kind) { for i in l { quick[*i] = true } } }
    // Two streets of which one is fast, right beside each other: both points, the two the second lies between, how far from the one to the other the first is abreast, what they may differ.
    let mut pairs: Vec<(usize, usize, usize, usize, f64, f64)> = vec![];
    let key = |q: P| ((q[0] / 20.0).floor() as i64, (q[1] / 20.0).floor() as i64);
    let mut grid: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    for (i, q) in p.iter().enumerate() { grid.entry(key(*q)).or_default().push(i) }
    for i in 0..p.len() {
        let k = key(p[i]);
        for x in -1..=1 { for y in -1..=1 { for &j in grid.get(&(k.0 + x, k.1 + y)).into_iter().flatten() {
            let d = dist(p[i], p[j]);
            if j > i && (quick[i] || quick[j]) && near[i].len() == 2 && near[j].len() == 2 && !near[i].contains(&j) && d < half[i] + half[j] + APART + 2.6 {
                let (u, v) = (along(i), along(j));
                if (u[0] * v[0] + u[1] * v[1]).abs() > 0.94 {
                    let to = [p[i][0] - p[j][0], p[i][1] - p[j][1]];
                    let ahead = to[0] * v[0] + to[1] * v[1];
                    let gap = (to[0] * v[1] - to[1] * v[0]).abs() - half[i] - half[j];
                    // One behind the other on one road is no neighbour.
                    if gap > -half[i].min(half[j]) { if ahead.abs() <= 2.6 && gap < APART { let (a, b) = (near[j][0], near[j][1]); pairs.push((i, j, a, b, ahead / dist(p[a], p[b]).max(1.0), abreast(gap))) } continue }
                }
            }
            if j > i && d < half[i] + half[j] + APART { steps.push((i, j, beside(d, half[i] + half[j], [along(i), along(j)], [p[j][0] - p[i][0], p[j][1] - p[i][1]]))) }
        } } }
    }
    // The strip to the airport gets its own rounds: the first map has as many as it had without it, so its streets stay as high as they were.
    let beside: Vec<bool> = p.iter().map(|q| region.beside(*q, 400.0)).collect();
    let steps = steps.into_iter().map(|(a, b, most)| (a, b, most, (beside[a] || beside[b]) as usize)).collect::<Vec<_>>();
    let bends: Vec<_> = rows(m, p, roads).into_iter().map(|t| (t, (beside[t.0] || beside[t.1] || beside[t.2]) as usize)).collect();
    let mut left = (0, 0.0);
    let mut done = [false; 2];
    for round in 0..rounds {
        let mut both = [0f64; 2];
        for &(a, b, most, part) in &steps {
            if done[part] { continue }
            let worst = &mut both[part];
            let d = z[b] - z[a];
            let over = d.abs() - most;
            if over > 0.0 {
                *worst = worst.max(over);
                let move_by = over / 2.0 * d.signum();
                z[a] += move_by;
                z[b] -= move_by;
            }
        }
        for &(i, j, a, b, share, most) in &pairs {
            let part = (beside[i] || beside[j]) as usize;
            if done[part] { continue }
            let d = z[j] + (z[b] - z[a]) * share - z[i];
            let over = d - d.clamp(-most, most);
            both[part] = both[part].max(over.abs());
            z[i] += over / 2.0; z[j] -= over / 2.0;
        }
        for &(t, part) in &bends { if !done[part] { both[part] = both[part].max(unbend(z, t)) } }
        left = (round + 1, both[0].max(both[1]));
        for k in 0..2 { done[k] |= both[k] < 0.002 }
        if done == [true; 2] { break }
    }
    println!("heights of the streets: {} rounds, {:.3} m too steep at most", left.0, left.1);
}

/// How much the heights of two points of streets may differ that are `d` apart, `halves` of it asphalt. Along the street as much as a street climbs. Side by side
/// they lie on one level: only in the gap between their edges the ground may step, or both streets lean.
fn beside(d: f64, halves: f64, along: [P; 2], to: P) -> f64 {
    // A side street comes in level: the ground is drawn in squares of 4 m, so what it climbs within 5 m of the big one is a bump in the big one's lane.
    let halves = if (along[0][0] * along[1][0] + along[0][1] * along[1][1]).abs() < 0.7 { halves + 3.0 } else { halves };
    let climb = along.iter().map(|u| (u[0] * to[0] + u[1] * to[1]).abs()).fold(f64::MAX, f64::min);
    let across = (d * d - climb * climb).max(0.0).sqrt();
    // A gap narrower than a square of the ground hides hardly any step, a wider one a bank.
    let bank = |gap: f64| 0.15 * gap.clamp(0.0, 4.0) + 0.7 * (gap - 4.0).max(0.0);
    (STEEP_STREET * climb + 0.03 * across.min(halves) + bank(across - halves)).clamp(0.05, STEEP_STREET * d.max(0.5) + bank(d - halves))
}

/// How it feels in the car, see ride.rs. Both wheel tracks of the first lane, streets longer than 60 m: avenues, streets and yards, the middle and the worst tenth.
fn rough(m: &Map, net: &Net, g: &Ground) -> ([(f64, f64); 3], Vec<(f64, f64, usize)>) {
    let mut ride: Vec<(f64, f64, usize)> = vec![];
    for (r, l) in net.roads.iter().enumerate() {
        let line: Vec<P> = l.iter().map(|i| net.p[*i]).collect();
        let lane = (m.roads[r].width / 4.0).min(1.9);
        for side in [lane - 0.8, lane + 0.8] {
            // A road off the ground is level across, whatever the ground under it does.
            let z = ride::track(&line, side, &|p, i, k| { let (a, b) = (net.up[l[i]], net.up[l[i + 1]]); if a.abs().min(b.abs()) > level::FLAT { (g.at(line[i]) + a) * (1.0 - k) + (g.at(line[i + 1]) + b) * k } else { g.at(p) + a * (1.0 - k) + b * k } });
            if z.len() > 240 { ride.push((ride::iri(&z), z.len() as f64 * 0.25, r)) }
        }
    }
    ride.sort_by(|a, b| b.0.total_cmp(&a.0));
    let iri = |yes: &dyn Fn(&str) -> bool| { let v: Vec<_> = ride.iter().filter(|x| yes(&m.roads[x.2].kind)).collect(); let d: f64 = v.iter().map(|x| x.1).sum(); (v.iter().map(|x| x.0 * x.1).sum::<f64>() / d, v[v.len() / 10].0) };
    let small = |k: &str| matches!(k, "residential" | "living_street" | "unclassified");
    ([iri(&|k| k != "service" && !small(k)), iri(&small), iri(&|k| k == "service")], ride)
}

/// Pavement that lies in folds, like a saw: a line along it, as far out as it goes, jumps up and back down against the road beside it from one spot to the next, 2 m apart. A slope is no fold. `on`: is
/// this pavement? Gives the metres of pavement, those with folds, and the worst places.
fn folded(net: &Net, wide: &[Vec<f64>], g: &Ground, on: &(dyn Fn(P) -> bool + Sync)) -> (f64, f64, Vec<(f64, P)>) {
    const STEP: f64 = 2.0;
    const FOLD: f64 = 0.1;
    let (mut all, mut bad, mut worst) = (0.0, 0.0, vec![]);
    for (l, w) in net.roads.iter().zip(wide) { for side in [-1.0, 1.0] {
        // How much higher than the road the outer edge lies, at each spot that has pavement.
        let mut high: Vec<Option<(f64, P, [f64; 19])>> = vec![];
        for (s, half) in l.windows(2).zip(w.windows(2)) {
            let (a, b) = (net.p[s[0]], net.p[s[1]]);
            let d = dist(a, b);
            if d < 0.1 { continue }
            let out = [-(b[1] - a[1]) / d * side, (b[0] - a[0]) / d * side];
            let n = (d / STEP).round().max(1.0) as usize;
            for k in 0..n {
                let t = (k as f64 + 0.5) / n as f64;
                let (p, half) = (mix(a, b, t), half[0] + (half[1] - half[0]) * t);
                let at = |x: f64| [p[0] + out[0] * x, p[1] + out[1] * x];
                let edge = (1..=18).map(|k| 0.5 * k as f64).take_while(|x| on(at(half + *x))).last();
                high.push(edge.filter(|_| net.up[s[0]].abs() < 0.05 && net.up[s[1]].abs() < 0.05).map(|x| (x, at(half + x), std::array::from_fn(|k| g.at(at(half + 0.5 * k as f64)) - g.at(at(half))))));
            }
        }
        all += STEP * high.iter().flatten().count() as f64;
        for w in high.windows(3) {
            let [Some(a), Some((x, p, b)), Some(c)] = w else { continue };
            let far = (a.0.min(*x).min(c.0) / 0.5) as usize;
            let fold = (1..=far).map(|k| (b[k] - (a.2[k] + c.2[k]) / 2.0).abs()).fold(0.0, f64::max);
            if fold > FOLD { bad += STEP; worst.push((fold, *p)) }
        }
    } }
    worst.sort_by(|a, b| b.0.total_cmp(&a.0));
    (all, bad, worst)
}


/// The steepest stretches of about 15 m, and how far the ground lies off the streets' own heights.
fn steep(m: &Map, net: &Net, g: &Ground) {
    let mut all: Vec<(f64, usize, usize)> = net.roads.iter().enumerate().flat_map(|(r, l)| l.windows(4).filter_map(move |s| {
        let d: f64 = s.windows(2).map(|w| dist(net.p[w[0]], net.p[w[1]])).sum();
        (d > 9.0).then(|| ((g.at(net.p[s[3]]) + net.up[s[3]] - g.at(net.p[s[0]]) - net.up[s[0]]).abs() / d * 100.0, r, s[0]))
    })).collect();
    all.sort_by(|a, b| b.0.total_cmp(&a.0));
    let mut off: Vec<f64> = net.roads.iter().flatten().map(|i| (g.at(net.p[*i]) - net.z[*i]).abs()).collect();
    off.sort_by(f64::total_cmp);
    println!("steepest {:.1}%, over 20%: {}, over 16%: {}, steepest hundredth over {:.1}%; ground off its street: half under {:.2} m, a hundredth over {:.2} m, worst {:.2} m",
        all[0].0, all.iter().filter(|x| x.0 > 20.0).count(), all.iter().filter(|x| x.0 > 16.0).count(), all[all.len() / 100].0, off[off.len() / 2], off[off.len() * 99 / 100], off[off.len() - 1]);
    for s in all.iter().take(12) { let l = &net.roads[s.1]; let k = l.iter().position(|i| *i == s.2).unwrap_or(0); println!("  {:.0}% way {} {} at {:.0?}, ground and height over it: {:.1?}", s.0, m.roads[s.1].id, m.roads[s.1].kind, net.p[s.2], l[k..(k + 4).min(l.len())].iter().map(|i| (g.at(net.p[*i]), net.up[*i])).collect::<Vec<_>>()) }
    // How much they lean, away from where they meet others.
    let mut at_node = vec![0; net.p.len()];
    for l in &net.roads { for (k, i) in l.iter().enumerate() { at_node[*i] += if k == 0 || k == l.len() - 1 { 1 } else { 2 } } }
    let mut lean: Vec<(f64, usize, usize)> = vec![];
    for (r, l) in net.roads.iter().enumerate() { for k in 2..l.len().saturating_sub(2) {
        if net.up[l[k]].abs() > 0.05 || l[k - 2..=k + 2].iter().any(|i| at_node[*i] > 2) { continue }
        let (a, b, p, w) = (net.p[l[k - 1]], net.p[l[k + 1]], net.p[l[k]], m.roads[r].width / 2.0);
        let d = dist(a, b).max(1e-6);
        let n = [-(b[1] - a[1]) / d * w, (b[0] - a[0]) / d * w];
        lean.push(((g.at([p[0] + n[0], p[1] + n[1]]) - g.at([p[0] - n[0], p[1] - n[1]])).abs() / (2.0 * w) * 100.0, r, l[k]));
    } }
    lean.sort_by(|a, b| b.0.total_cmp(&a.0));
    println!("roughness {:.2?}", rough(m, net, g).0);
    // Fast roads on the ground: how much their slope changes over 10 m, and how much they lean, on three lines along them.
    let (mut bends, mut leans): (Vec<(f64, P)>, Vec<(f64, P)>) = (vec![], vec![]);
    for (r, l) in net.roads.iter().enumerate().filter(|(r, l)| fast(&m.roads[*r].kind) && l.len() > 5) {
        let half = m.roads[r].width / 2.0;
        for side in [-0.6, 0.0, 0.6] {
            let line: Vec<P> = (0..l.len()).map(|k| { let (a, b, p) = (net.p[l[k.max(1) - 1]], net.p[l[(k + 1).min(l.len() - 1)]], net.p[l[k]]); let d = dist(a, b).max(1e-6); [p[0] - (b[1] - a[1]) / d * half * side, p[1] + (b[0] - a[0]) / d * half * side] }).collect();
            for k in 2..l.len() - 2 {
                if l[k - 2..=k + 2].iter().any(|i| net.up[*i].abs() > 0.05) { continue }
                let (a, b) = (dist(line[k - 2], line[k]).max(1.0), dist(line[k], line[k + 2]).max(1.0));
                bends.push((((g.at(line[k + 2]) - g.at(line[k])) / b - (g.at(line[k]) - g.at(line[k - 2])) / a).abs() * 100.0, line[k]));
                if side == 0.0 { let (a, b) = (net.p[l[k - 1]], net.p[l[k + 1]]); let d = dist(a, b).max(1e-6); let q = |s: f64| [line[k][0] - (b[1] - a[1]) / d * s, line[k][1] + (b[0] - a[0]) / d * s]; leans.push(((g.at(q(half * 0.8)) - g.at(q(-half * 0.8))).abs() / (1.6 * half) * 100.0, line[k])) }
            }
        }
    }
    for (what, v, most) in [("slope changes over 10 m", &mut bends, [2.0, 3.0, 5.0]), ("leans", &mut leans, [4.0, 6.0, 10.0])] {
        v.sort_by(|a, b| b.0.total_cmp(&a.0));
        // Why: is it at a junction, beside another street, at the end of a way?
        let (mut why, mut seen): (HashMap<&str, usize>, Vec<P>) = (HashMap::new(), vec![]);
        for (_, p) in v.iter().filter(|x| x.0 > most[1]) {
            if seen.iter().any(|q| dist(*q, *p) < 15.0) { continue }
            seen.push(*p);
            let mut ends = 0; let mut mids = 0; let mut beside = f64::MAX; let mut raised = false;
            for (r, l) in net.roads.iter().enumerate() { for (i, w) in l.windows(2).enumerate() {
                let d = to_wall(*p, net.p[w[0]], net.p[w[1]]) - m.roads[r].width / 2.0;
                if d > 12.0 { continue }
                if d > 0.0 { beside = beside.min(d) } else { mids += 1 }
                if d <= 6.0 && (i < 2 || i + 4 > l.len()) { ends += 1 }
                if net.up[w[0]].abs() > 0.3 { raised = true }
            } }
            *why.entry(if raised { "near a ramp" } else if ends > 2 { "at a junction" } else if beside < 9.0 { "beside a street" } else if ends > 0 { "at an end" } else { "alone" }).or_default() += 1;
            let _ = mids;
        }
        println!("  {} places: {why:?} {:.0?}", seen.len(), seen.iter().take(12).collect::<Vec<_>>());
        println!("fast roads, {what}: {} spots, over {most:?} %: {:?}, worst {:.1?}", v.len(), most.map(|m| v.iter().filter(|x| x.0 > m).count()), v.iter().take(4).collect::<Vec<_>>());
    }
    println!("lean across: {} points, over 8%: {}, over 4%: {}", lean.len(), lean.iter().filter(|x| x.0 > 8.0).count(), lean.iter().filter(|x| x.0 > 4.0).count());
    for s in lean.iter().take(12) { println!("  leans {:.0}% way {} {} at {:.0?}", s.0, m.roads[s.1].id, m.roads[s.1].kind, net.p[s.2]) }
}

/// The lines that wheels follow on every street that lies on the ground, and what height each spot of them should have: that of the street's middle, `z`, so it lies level across. Beside the lanes the
/// pavement asks for the same, softly. `beside`: only the lines beside the lanes, also further out, over banks and yards: there the ground may be as high as it likes, but not lie in folds.
fn tracks(m: &Map, net: &Net, wide: &[Vec<f64>], z: &[f64], beside: bool) -> Vec<fit::Track> {
    let rank = |r: &osm::Road| match r.kind.trim_end_matches("_link") { "motorway" | "trunk" | "primary" => 4.0, "secondary" | "tertiary" => 2.0, "service" => 0.5, _ => 1.0 };
    // The greatest street at each point, and whether one of that rank runs through it.
    let mut top: Vec<(f64, bool)> = vec![(0.0, false); net.p.len()];
    for (r, l) in m.roads.iter().zip(&net.roads) { for (k, i) in l.iter().enumerate() {
        let through = k > 0 && k + 1 < l.len();
        if rank(r) > top[*i].0 { top[*i] = (rank(r), through) } else if rank(r) == top[*i].0 { top[*i].1 |= through }
    } }
    let mut out = vec![];
    for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide) {
        let mine = rank(r);
        let far: Vec<f64> = std::iter::once(0.0).chain(l.windows(2).scan(0.0, |s, w| { *s += dist(net.p[w[0]], net.p[w[1]]); Some(*s) })).collect();
        let long = far.last().copied().unwrap_or(0.0);
        // Where it ends in a greater street, or in one like it that goes on, that one runs through as if nothing joined it.
        let gives = |i: usize| top[i].0 > mine || top[i].0 == mine && top[i].1;
        let ends = [l.first().is_some_and(|i| gives(*i)), l.last().is_some_and(|i| gives(*i))];
        let quick = mine == 4.0;
        let every = if quick { 1.0 } else { 2.0 };
        let half = w.iter().fold(r.width / 2.0, |a, b| a.max(*b));
        let n = ((half - 0.4) / if quick { 0.6 } else { 0.9 }).ceil().max(1.0) as i32;
        let out_by = |by: &[f64], counts: f64| by.iter().flat_map(|by| [(1.0, *by, counts), (-1.0, -by, counts)]).collect::<Vec<(f64, f64, f64)>>();
        let sides = if beside { [out_by(&[1.0, 2.4], 0.05), out_by(&[4.0, 5.5, 7.0, 8.5], 0.2)].concat() } else { (-n..=n).map(|k| (k as f64 / n as f64, 0.0, 1.0)).chain(out_by(&[1.0, 2.4], 0.05)).collect() };
        for (share, more, counts) in sides {
            let more: f64 = more;
            let mut t = fit::Track { at: vec![], z: vec![], weight: vec![], bump: (mine * every * counts) as f32, lean: if quick { 1.0 } else { 6.0 }, lag: if quick { 2 } else { 1 }, beside: share > -1.0 && more == 0.0, lanes: more == 0.0 };
            let mut left = 0.0;
            let side = |k: usize| { let (a, b, p) = (net.p[l[k.max(1) - 1]], net.p[l[(k + 1).min(l.len() - 1)]], net.p[l[k]]); let (d, off) = (dist(a, b).max(1e-6), share * (w[k].max(r.width / 2.0) - 0.4) + if more == 0.0 { 0.0 } else { more + 0.4 * more.signum() }); [p[0] - (b[1] - a[1]) / d * off, p[1] + (b[0] - a[0]) / d * off] };
            for k in 1..l.len() {
                let (i, j) = (l[k - 1], l[k]);
                if net.up[i].abs() >= 1.5 || net.up[j].abs() >= 1.5 { if t.at.len() > 1 { let (bump, lean, lag, beside, lanes) = (t.bump, t.lean, t.lag, t.beside, t.lanes); out.push(std::mem::replace(&mut t, fit::Track { at: vec![], z: vec![], weight: vec![], bump, lean, lag, beside, lanes })) } t.at.clear(); t.z.clear(); t.weight.clear(); left = 0.0; continue }
                let d = dist(net.p[i], net.p[j]).max(1e-6);
                let (a, b) = (side(k - 1), side(k));
                while left < d {
                    let s = left / d;
                    let here = far[k - 1] + left;
                    let e = [ends[0].then_some(here), ends[1].then_some(long - here)].into_iter().flatten().fold(1.0, |e: f64, s| e.min(0.02 + (s / 10.0).powi(2)));
                    t.at.push(mix(a, b, s)); t.z.push(z[i] + (z[j] - z[i]) * s); t.weight.push((mine * every * counts * e * if more.abs() > 3.0 { 1e-4 } else { 1.0 }) as f32);
                    left += every;
                }
                left -= d;
            }
            if t.at.len() > 1 { out.push(t) }
        }
    }
    out
}

/// What one feels on the streets, as the road check (`bin/roads.rs`) counts it on the finished city: steps, kinks, bumps and leans on every lane. For each class of fast road and all others together, with the worst places.
fn felt(m: &Map, net: &Net, wide: &[Vec<f64>], g: &Ground) {
    let mut all: std::collections::BTreeMap<(&str, &str), Vec<(f64, P)>> = Default::default();
    for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide).filter(|((_, l), _)| l.len() > 2) {
        let n = if r.dir != 0 { r.lanes.max(1) } else { (r.lanes / 2).max(1) } as usize;
        let mut shares: Vec<f64> = if r.dir != 0 { (0..n).map(|k| -1.0 + (2 * k + 1) as f64 / n as f64).collect() } else { (0..n).map(|k| (2 * k + 1) as f64 / (2 * n) as f64).collect() };
        if r.dir == 0 { let other: Vec<f64> = shares.iter().map(|s| -s).collect(); shares.extend(other) }
        for share in shares {
            let line: Vec<P> = (0..l.len()).map(|k| {
                let (a, b, p) = (net.p[l[k.max(1) - 1]], net.p[l[(k + 1).min(l.len() - 1)]], net.p[l[k]]);
                let (d, off) = (dist(a, b).max(1e-6), share.abs().min(((w[k] - 1.25) / w[k]).max(0.0)) * share.signum() * w[k]);
                [p[0] + (b[1] - a[1]) / d * off, p[1] - (b[0] - a[0]) / d * off]
            }).collect();
            let mut z: Vec<(P, [f64; 3])> = vec![];
            let mut left = 0.0;
            for k in 1..line.len() {
                let (a, b) = (line[k - 1], line[k]);
                let d = dist(a, b).max(1e-6);
                let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
                while left < d {
                    let (p, up) = (mix(a, b, left / d), net.up[l[k - 1]] + (net.up[l[k]] - net.up[l[k - 1]]) * left / d);
                    z.push((p, [0.0, 0.8, -0.8].map(|y| g.at([p[0] - u[1] * y, p[1] + u[0] * y]) + up)));
                    left += 0.5;
                }
                left -= d;
            }
            let quick = fast(&r.kind);
            let class = if quick { r.kind.trim_end_matches("_link") } else { "other" };
            let mut tell = |what: &'static str, p: P, size: f64| { let v = all.entry((class, what)).or_default(); match v.last_mut() { Some(e) if dist(e.1, p) < 8.0 => e.0 = e.0.max(size), _ => v.push((size, p)) } };
            for i in 5..z.len().saturating_sub(5) {
                let over = (0..3).map(|k| { let h = |j: usize| z[j].1[k]; ((h(i) - h(i - 1)) - ((h(i - 1) - h(i - 2)) + (h(i + 1) - h(i))) / 2.0).abs() }).fold(0.0, f64::max);
                if over > if quick { 0.05 } else { 0.1 } { tell("step", z[i].0, over) }
                let lean = (z[i].1[1] - z[i].1[2]).abs() / 1.6;
                if lean > if quick { 0.06 } else { 0.08 } { tell("lean", z[i].0, lean) }
                let bend = (((z[i + 5].1[0] - z[i].1[0]) / 2.5).atan() - ((z[i].1[0] - z[i - 5].1[0]) / 2.5).atan()).to_degrees().abs();
                if bend > 6.0 { tell("kink", z[i].0, bend) }
                if !quick { continue }
                for (f, most) in [(5, 0.035), (20, 0.03)] { if i >= f && i + f < z.len() { let bend = (z[i + f].1[0] + z[i - f].1[0] - 2.0 * z[i].1[0]).abs() / (f as f64 * 0.5); if bend > most { tell("bump", z[i].0, bend) } } }
            }
        }
    }
    for ((class, what), v) in &mut all { v.sort_by(|a, b| b.0.total_cmp(&a.0)); println!("felt {class} {what}: {} {:.2?}", v.len(), v.iter().take(4).collect::<Vec<_>>()) }
}

pub fn to_wall(p: P, a: P, b: P) -> f64 {
    let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
    let t = (((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0);
    dist(p, [a[0] + dx * t, a[1] + dy * t])
}

/// The two halves of an avenue are two streets in the map. Where they would lie on top of each other, both get narrower,
/// so a strip of 0.8 m stays between them. Gives how many streets changed.
fn part_halves(m: &mut Map) -> usize {
    let key = |p: P| ((p[0] / 25.0).floor() as i64, (p[1] / 25.0).floor() as i64);
    let one_way = |r: &osm::Road| r.dir != 0 && r.kind != "service";
    let mut lines: HashMap<(i64, i64), Vec<(usize, P, P)>> = HashMap::new();
    for (k, r) in m.roads.iter().enumerate().filter(|(_, r)| one_way(r)) { for s in r.nodes.windows(2) {
        let (mut a, mut b) = (m.pos[&s[0]], m.pos[&s[1]]);
        if r.dir < 0 { std::mem::swap(&mut a, &mut b) }
        let (lo, hi) = osm::ends(&[a, b]);
        let (lo, hi) = (key(lo), key(hi));
        for x in lo.0..=hi.0 { for y in lo.1..=hi.1 { lines.entry((x, y)).or_default().push((k, a, b)) } }
    } }
    let mut new: Vec<(usize, f64)> = vec![];
    for (k, r) in m.roads.iter().enumerate().filter(|(_, r)| one_way(r)) {
        let mut gaps: Vec<(f64, f64)> = vec![];
        for s in r.nodes.windows(2) {
            let (a, b) = (m.pos[&s[0]], m.pos[&s[1]]);
            let d = dist(a, b).max(1e-6);
            let u = [(b[0] - a[0]) / d * r.dir as f64, (b[1] - a[1]) / d * r.dir as f64];
            for i in 0..(d / 5.0).ceil() as usize {
                let p = mix(a, b, i as f64 * 5.0 / d);
                let c = key(p);
                let other = (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| lines.get(&c)).flatten()
                    .filter(|(o, a, b)| { let l = dist(*a, *b).max(1e-6); *o != k && ((b[0] - a[0]) * u[0] + (b[1] - a[1]) * u[1]) / l < -0.94 })
                    .map(|(o, a, b)| (to_wall(p, *a, *b), m.roads[*o].width)).min_by(|a, b| a.0.total_cmp(&b.0));
                gaps.push(other.unwrap_or((99.0, 0.0)));
            }
        }
        gaps.sort_by(|a, b| a.0.total_cmp(&b.0));
        // Where the halves come together at an end they are close for a moment. The typical distance counts.
        let (gap, theirs) = gaps[gaps.len() * 2 / 5];
        let fits = ((gap - 0.8) * 2.0 * r.width / (r.width + theirs)).max(widths::ONE);
        if gap > 2.5 && fits < r.width - 0.1 { new.push((k, fits)) }
    }
    for (k, w) in &new { let r = &mut m.roads[*k]; r.width = *w; r.lanes = widths::lanes(r, *w) }
    new.len()
}

/// Left-hand side direction at each point of a line, longer in bends so the road keeps its width.
fn sides(l: &[P]) -> Vec<P> {
    let dir = |a: P, b: P| { let d = dist(a, b).max(1e-6); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] };
    (0..l.len()).map(|i| {
        let a = if i > 0 { dir(l[i - 1], l[i]) } else { dir(l[0], l[1]) };
        let b = if i + 1 < l.len() { dir(l[i], l[i + 1]) } else { a };
        let (nx, ny) = (-(a[1] + b[1]), a[0] + b[0]);
        let len = nx.hypot(ny);
        if len < 0.5 { return [-b[1], b[0]] }
        let k = (2.0 / len).min(1.5) / len;
        [nx * k, ny * k]
    }).collect()
}

/// Does `work` for every item, on all cores, in no fixed order.
pub fn side_by_side<T: Send>(items: impl IntoIterator<Item = T, IntoIter: Send>, work: impl Fn(T) + Sync) {
    let left = std::sync::Mutex::new(items.into_iter());
    std::thread::scope(|on| for _ in 0..std::thread::available_parallelism().map_or(4, |n| n.get()) {
        on.spawn(|| loop { let Some(x) = left.lock().expect("the list").next() else { break }; work(x) });
    });
}

pub struct Tiles { cols: usize, rows: usize, x0: f64, y0: f64, t: Vec<Vec<Mesh>>, /// Which tiles there are, when not all. What stands a little off the map belongs to the nearest one.
    region: Option<region::Region> }
pub const GROUND: usize = 0;
pub const ROADS: usize = 1;
const LINES: usize = 2;
pub const HOUSES: usize = 3;
pub const GRASS: usize = 5;
pub const ROOFS: usize = 6;
pub const COBBLES: usize = 7;
pub const WATER: usize = 8;
/// The side of the pavement that a wheel bumps into.
pub const KERBS: usize = 4;
/// From here on: one shape for each kind of paving, in the order of looks::PAVES.
pub const PAVES_AT: usize = 9;
/// Then the walls that no street sees, one shape for each front kit.
pub const WALLS_AT: usize = PAVES_AT + looks::PAVES.len();
/// The walls of houses built from photos, by what they are made of, and the letters on their signs.
pub const SKINS_AT: usize = WALLS_AT + kit::KITS.len();
pub const LETTERS: usize = SKINS_AT + own::SKINS.len();
/// What only cars feel: the plain boxes of bridge and tunnel pieces.
pub const UNSEEN: usize = LETTERS + 1;
const SHAPES: usize = UNSEEN + 1;
impl Tiles {
    pub fn of(&mut self, p: P, kind: usize) -> &mut Mesh {
        let c = |v: f64, o: f64, n: usize| (((v - o) / TILE).max(0.0) as usize).min(n - 1);
        let (mut col, mut row) = (c(p[0], self.x0, self.cols), c(p[1], self.y0, self.rows));
        if let Some(r) = self.region.as_ref().filter(|r| !r.on(col as i64, row as i64)) {
            let e = r.nearest((p[0] - self.x0) / TILE, (p[1] - self.y0) / TILE, 1);
            (col, row) = (col.clamp(e[0], e[1] - 1), row.clamp(e[2], e[3] - 1));
        }
        let k = row * self.cols + col;
        &mut self.t[k][kind]
    }
    /// One strip for each row of tiles, so that several threads can fill them side by side. `join` puts them back.
    pub fn strips(&mut self) -> Vec<Tiles> {
        let mut all = std::mem::take(&mut self.t).into_iter();
        (0..self.rows).map(|r| Tiles { cols: self.cols, rows: 1, x0: self.x0, y0: self.y0 + r as f64 * TILE, t: all.by_ref().take(self.cols).collect(), region: None }).collect()
    }
    pub fn join(&mut self, strips: Vec<Tiles>) { self.t = strips.into_iter().flat_map(|s| s.t).collect() }
}

/// Lays a flat shape on the ground. It is cut along the ground's own triangles, so the ground can never poke through.
/// `shape` has to be convex and run against the clock.
pub fn drape(m: &mut Mesh, g: &Ground, shape: &[P], up: f64) { drape_by(m, g, shape, &|_| up, false) }
/// The same with a height over the ground that changes from spot to spot. `under`: seen from below.
pub fn drape_by(m: &mut Mesh, g: &Ground, shape: &[P], up: &dyn Fn(P) -> f64, under: bool) {
    let ends = |k: usize, o: f64, n: usize| {
        let (lo, hi) = shape.iter().fold((f64::MAX, f64::MIN), |e, p| (e.0.min(p[k]), e.1.max(p[k])));
        ((((lo - o) / CELL).floor().max(0.0)) as usize, (((hi - o) / CELL).floor().max(0.0) as usize).min(n - 2))
    };
    let ((i0, i1), (j0, j1)) = (ends(0, g.x0, g.nx), ends(1, g.y0, g.ny));
    for j in j0..=j1 { for i in i0..=i1 {
        let (x, y) = (g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL);
        let h = |a: usize, b: usize| g.z[(j + b) * g.nx + i + a] as f64;
        let (a, b, c, d) = ([x, y], [x + CELL, y], [x + CELL, y + CELL], [x, y + CELL]);
        // The two flat triangles of this square of ground. Slopes: height gained per metre east and north.
        for (tri, sx, sy) in [([a, b, c], h(1, 0) - h(0, 0), h(1, 1) - h(1, 0)), ([a, c, d], h(1, 1) - h(0, 1), h(0, 1) - h(0, 0))] {
            let mut poly = shape.to_vec();
            for e in 0..3 {
                let (p, q) = (tri[e], tri[(e + 1) % 3]);
                let side = |r: P| (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
                let old = std::mem::take(&mut poly);
                for k in 0..old.len() {
                    let (r, s) = (old[k], old[(k + 1) % old.len()]);
                    let (u, v) = (side(r), side(s));
                    if u >= 0.0 { poly.push(r) }
                    if (u >= 0.0) != (v >= 0.0) { poly.push(mix(r, s, u / (u - v))) }
                }
                if poly.len() < 3 { break }
            }
            if poly.len() < 3 || osm::area(&poly) < 1e-4 { continue }
            let (sx, sy) = (sx / CELL, sy / CELL);
            let first = m.v.len() as u32;
            for q in &poly { m.point([q[0], q[1], h(0, 0) + (q[0] - x) * sx + (q[1] - y) * sy + up(*q)], if under { [0.0, 0.0, -1.0] } else { g.normal(*q) }); }
            for k in 1..poly.len() as u32 - 1 { m.i.extend(if under { [first, first + k + 1, first + k] } else { [first, first + k, first + k + 1] }) }
        }
    } }
}

fn pavement(r: &osm::Road) -> f64 {
    if r.ramp { return 0.0 }
    match r.kind.as_str() { "service" | "living_street" => 0.0, "motorway" | "trunk" | "primary" | "secondary" => 3.0, _ => 1.8 }
}
fn circle(c: P, r: f64) -> Vec<P> { (0..16).map(|k| { let a = k as f64 / 16.0 * std::f64::consts::TAU; [c[0] + a.cos() * r, c[1] + a.sin() * r] }).collect() }

/// Lines on the asphalt of squares, read from photos by hand. `line`: from, to; `dash`: metres painted, metres left; `lean`: short stripes across, so many metres along for each metre.
fn paint_squares(t: &mut Tiles, g: &Ground, lines: &[&serde_json::Value], place: &dyn Fn(&serde_json::Value) -> Vec<P>) {
    for x in lines {
        let l = place(&x["line"]);
        let number = |k: &str, or: f64| x[k].as_f64().unwrap_or(or);
        let (long, wide) = (dist(l[0], l[1]), number("wide", 0.15) / 2.0);
        let (u, dash) = ([(l[1][0] - l[0][0]) / long, (l[1][1] - l[0][1]) / long], x["dash"].as_array().map(|d| (d[0].as_f64().unwrap(), d[1].as_f64().unwrap())));
        let at = |s: f64, o: f64| [l[0][0] + u[0] * s - u[1] * o, l[0][1] + u[1] * s + u[0] * o];
        let mut lay = |mut p: [P; 4]| {
            if osm::area(&p) < 0.0 { p.reverse() }
            let to = t.of(p[0], LINES);
            drape_by(to, g, &p, &|_| LINE_UP, false);
            to.paint(if x["yellow"] == true { [0.44, 0.29, 0.055] } else { [0.72, 0.72, 0.68] });
        };
        // Without dashes in pieces of 20 m, so each lies in the tile it belongs to.
        let (on, off) = dash.unwrap_or((20.0, 0.0));
        let mut s = 0.0;
        while s < long {
            let e = (s + on).min(long);
            if let Some(across) = x["across"].as_f64() {
                let lean = number("lean", 0.0) * across;
                lay([at(s, 0.0), at(e, 0.0), at(e + lean, across), at(s + lean, across)]);
            } else { lay([at(s, -wide), at(e, -wide), at(e, wide), at(s, wide)]) }
            s += on + off;
        }
    }
}

/// The models of bridges and tunnels (spans.rs), if there are any.
fn dress_spans(t: &mut Tiles, pieces: &mut Vec<kit::Piece>, g: &Ground, plan: &level::Plan, lifts: &[level::Lift; 2], kit: &spans::Kit, skin: &Skin) {
    if !plan.dress { return }
    // Free of every street on the ground, by so much.
    let sunk = |p: P, r: f64| plan.down.near([p[0] - r, p[1] - r], [p[0] + r, p[1] + r]).iter().any(|s| { let l = &rings(s)[0]; osm::inside(p, l) || (0..l.len()).any(|k| to_wall(p, l[k], l[(k + 1) % l.len()]) < r) });
    let free = |p: P, r: f64| g.holds(p, 0.0) && !sunk(p, r) && !skin.road.near([p[0] - r, p[1] - r], [p[0] + r, p[1] + r]).iter().any(|s| { let l = &rings(s)[0]; osm::inside(p, l) || (0..l.len()).any(|k| to_wall(p, l[k], l[(k + 1) % l.len()]) < r) });
    let before = pieces.len();
    let mut asphalt = spans::Asphalt::default();
    for m in t.t.iter().map(|k| &k[ROADS]) { for c in m.i.chunks_exact(3) {
        let c = [c[0], c[1], c[2]].map(|i| m.v[i as usize]);
        if lifts[1].highest([c[0][0] as f64, c[0][1] as f64]).is_some() { asphalt.add([c[0], c[1], c[2]]) }
    } }
    let mut d = spans::Dress { kit, t, g, out: pieces, metres: [0.0; 4], stood: [0; 3], asphalt: Some(asphalt) };
    d.all(plan, lifts, &free);
    let (m, n) = (d.metres.map(|m| m / 1000.0), d.stood);
    println!("bridges and tunnels: {} pieces; edges {:.1} km open, {:.1} km on walls, {:.1} km of ramps down, {:.1} km in tunnels; {} pillars, {} spans with no room for one, {} fronts", pieces.len() - before, m[0], m[1], m[2], m[3], n[0], n[1], n[2]);
}

fn look_dump(file: &str, t: &Tiles, pieces: &[kit::Piece]) {
    use std::fmt::Write;
    let at: Vec<Vec<f64>> = std::env::var("SPANS_AT").unwrap_or_default().split(';').filter(|s| !s.is_empty()).map(|s| s.split(',').map(|v| v.parse().unwrap()).collect()).collect();
    let near = |x: f64, y: f64| at.iter().position(|c| (c[0] - x).abs() < c[2] && (c[1] - y).abs() < c[2]);
    let mut out = String::new();
    for p in pieces { if let Some(k) = near(p.at[0], p.at[1]) { writeln!(out, "p {k} {} {:.3} {:.3} {:.3} {:.3} {:.3} {:.4} {:.4} {:.4}", p.part, p.at[0], p.at[1], p.at[2], p.turn, p.pitch, p.size[0], p.size[1], p.size[2]).unwrap() } }
    for layer in 0..SHAPES {
        let kind = if layer == UNSEEN { "unseen" } else if layer == ROADS || layer == COBBLES { "road" } else if layer == LINES { "lines" } else if layer == GRASS { "grass" } else if layer == WATER { "water" } else if layer == GROUND { "earth" } else if layer == KERBS || (PAVES_AT..WALLS_AT).contains(&layer) { "pave" } else { "house" };
        for tile in &t.t { for c in tile[layer].i.chunks(3) {
            let v: Vec<[f32; 3]> = c.iter().map(|i| tile[layer].v[*i as usize]).collect();
            if let Some(k) = near(v[0][0] as f64, v[0][1] as f64) { writeln!(out, "t {k} {kind} {}", v.iter().flatten().map(|x| format!("{x:.2}")).collect::<Vec<_>>().join(" ")).unwrap() }
        } }
    }
    std::fs::write(file, out).unwrap();
    println!("LOOK OK {file}");
}

fn spans_only(file: &str, t: &mut Tiles, g: &Ground, net: &Net, plan: &mut level::Plan, kit: &spans::Kit, skin: &Skin) {
    let (_, lifts) = level::build(t, g, plan, &skin.road);
    level::check(net, &lifts);
    let mut pieces = vec![];
    dress_spans(t, &mut pieces, g, plan, &lifts, kit, skin);
    let at: Vec<Vec<f64>> = std::env::var("SPANS_AT").unwrap_or_default().split(';').filter(|s| !s.is_empty()).map(|s| s.split(',').map(|v| v.parse().unwrap()).collect()).collect();
    let near = |x: f64, y: f64| at.iter().position(|c| (c[0] - x).abs() < c[2] && (c[1] - y).abs() < c[2]);
    let mut out = String::new();
    use std::fmt::Write;
    for p in &pieces { if let Some(k) = near(p.at[0], p.at[1]) { writeln!(out, "p {k} {} {:.3} {:.3} {:.3} {:.3} {:.3} {:.4} {:.4} {:.4}", p.part, p.at[0], p.at[1], p.at[2], p.turn, p.pitch, p.size[0], p.size[1], p.size[2]).unwrap() } }
    for (layer, kind) in [(ROADS, "road"), (HOUSES, "plain"), (UNSEEN, "unseen")] { for tile in &t.t { for c in tile[layer].i.chunks(3) {
        let v: Vec<[f32; 3]> = c.iter().map(|i| tile[layer].v[*i as usize]).collect();
        if let Some(k) = near(v[0][0] as f64, v[0][1] as f64) { writeln!(out, "t {k} {kind} {}", v.iter().flatten().map(|x| format!("{x:.3}")).collect::<Vec<_>>().join(" ")).unwrap() }
    } } }
    // The ground in squares of 1 m, without the open cuts; streets on it are a colour of their own.
    for (k, c) in at.iter().enumerate() {
        let n = c[2] as i32;
        let hole = level::open_cut(plan, [c[0] - c[2], c[1] - c[2]], [c[0] + c[2], c[1] + c[2]]);
        let holes: Vec<Vec<Vec<P>>> = hole.0.iter().map(rings).collect();
        for i in -n..n { for j in -n..n {
            let q = [c[0] + i as f64, c[1] + j as f64];
            let mid = [q[0] + 0.5, q[1] + 0.5];
            if holes.iter().any(|h| osm::inside(mid, &h[0]) && !h[1..].iter().any(|r| osm::inside(mid, r))) { continue }
            let road = skin.road.near(mid, mid).iter().any(|s| osm::inside(mid, &rings(s)[0]));
            writeln!(out, "g {k} {} {:.1} {:.1} {:.2} {:.2} {:.2} {:.2}", road as u8, q[0], q[1], g.at(q), g.at([q[0] + 1.0, q[1]]), g.at([q[0] + 1.0, q[1] + 1.0]), g.at([q[0], q[1] + 1.0])).unwrap();
        } }
    }
    std::fs::write(file, out).unwrap();
    println!("SPANS OK {file}");
}

/// Puts roads and pavements into the skin, and what has to stay free of houses into `clear`.
/// How wide the pavement beside a street may be at each of its points, up to `most`: it ends at the foot of a bank and at the top of one, where the ground leaves the height of the street. The old centre
/// has pavement up to the houses, and where there was a bank and no house it lay on the bank, in folds as high as a man. `edge`: the spot so many metres beside the asphalt at a point.
fn room_beside(n: usize, edge: &dyn Fn(usize, f64) -> P, apart: &dyn Fn(usize) -> f64, most: f64, ground: &dyn Fn(P) -> f64) -> Vec<f64> {
    // Narrower than this it is none: between two halves of a big road on a hill the bank begins at the asphalt.
    const LEAST: f64 = 1.0;
    let mut w: Vec<f64> = (0..n).map(|i| {
        let at = ground(edge(i, 0.0));
        let mut d = 0.0;
        while d < most && (ground(edge(i, d + 0.5)) - at).abs() < 0.12 + 0.05 * d { d += 0.5 }
        if d < LEAST { 0.0 } else { d.min(most) }
    }).collect();
    // Its edge runs in a soft line, a metre in for four along.
    for i in 1..n { w[i] = w[i].min(w[i - 1] + apart(i) * 0.25) }
    for i in (1..n).rev() { w[i - 1] = w[i - 1].min(w[i] + apart(i) * 0.25) }
    w
}
fn plan_roads(m: &Map, net: &Net, g: &Ground, wide: &[Vec<f64>], looks: &looks::Looks, real: &real::Real, skin: &mut Skin, clear: &mut Layer, plan: &mut level::Plan, old: P, walls: &[P], big: &bigroads::Big, first: &dyn Fn(P) -> bool) {
    // How many ends of streets of the first box meet at a point.
    let mut own: HashMap<usize, usize> = HashMap::new();
    let mut joint: HashMap<usize, (f64, f64, usize, usize)> = HashMap::new();
    // How many of the streets that meet there are laid with stones: the round patch between them is too, then.
    let mut stony: HashMap<usize, usize> = HashMap::new();
    let ground_end: std::collections::HashSet<usize> = m.roads.iter().zip(&net.roads).filter(|(r, l)| r.level == 0 && l.len() > 1).flat_map(|(_, l)| [l[0], l[l.len() - 1]]).collect();
    for (me, ((r, idx), wide)) in m.roads.iter().zip(&net.roads).zip(wide).enumerate() {
        if idx.len() < 2 { continue }
        let l: Vec<P> = idx.iter().map(|i| net.p[*i]).collect();
        plan.beside = !l.iter().all(|p| first(*p));
        let s = sides(&l);
        // In the old centre the pavement goes up to the houses. Houses are cut out of it later.
        let walk = if big.bare(me) { 0.0 } else { pavement(r) } + if big.bare(me) || pavement(r) == 0.0 { 0.0 } else if dist(l[0], old) < OLD_TOWN.2 { 5.0 } else { 1.7 };
        let room = [-1.0, 1.0].map(|side| room_beside(l.len(), &|i, d| { let d = side * (wide[i] + d); [l[i][0] + s[i][0] * d, l[i][1] + s[i][1] * d] }, &|i| dist(l[i - 1], l[i]), 9.0, &|p| g.at(p)));
        for i in 0..l.len() - 1 {
            // `side` is -1 or 1: left or right.
            let corner = |i: usize, side: f64, more: f64| { let d = side * (wide[i] + more); [l[i][0] + s[i][0] * d, l[i][1] + s[i][1] * d] };
            // Two triangles, because in a tight bend the four corners can fold over.
            let step = |more: f64| [[corner(i, -1.0, more), corner(i + 1, -1.0, more), corner(i + 1, 1.0, more)], [corner(i, -1.0, more), corner(i + 1, 1.0, more), corner(i, 1.0, more)]];
            let look = looks.of(r, l[i]);
            let put = |more: f64, kind: usize, to: &mut Layer| for tri in step(more) { if osm::area(&tri).abs() > 1e-3 { to.add_kind(poly(&tri, &[]), kind) } };
            let (za, zb) = (net.up[idx[i]], net.up[idx[i + 1]]);
            let most = if za.abs() > zb.abs() { za } else { zb };
            if most != 0.0 { plan.add(&step(0.0), level::Step { a: l[i], b: l[i + 1], za, zb, half: wide[i].max(1.0), road: me, ends: [idx[i], idx[i + 1]], high: 0.0 }, r.level) }
            // The foot of a bridge has a road below it, so no pavement pokes through.
            // Inside the old walls every street is laid with stones, whatever its name has elsewhere.
            if most >= 0.0 && most < 1.0 { put(0.0, (look.cobbles || r.setts || osm::inside(l[i], walls)) as usize, &mut skin.road) }
            if r.level < 0 { continue }
            put(0.4, 0, clear);
            if most < 0.5 { for side in [-1.0, 1.0] {
                let mid = (real.along(me, i) + real.along(me, i + 1)) / 2.0;
                // What the photos say about this side, else what the whole street is like.
                let (kind, walk) = match real.walk(me, mid, side) { Some((k, w)) => (k, w.unwrap_or(walk.max(1.2))), None => (look.pave, walk) };
                if walk <= 0.0 { continue }
                let (from, to) = { let r = &room[(side > 0.0) as usize]; (walk.min(r[i]), walk.min(r[i + 1])) };
                for tri in [[l[i], l[i + 1], corner(i + 1, side, to)], [l[i], corner(i + 1, side, to), corner(i, side, from)]] { if osm::area(&tri).abs() > 1e-3 { skin.pave.add_kind(poly(&tri, &[]), kind) } }
            } }
        }
        if r.level < 0 {
            for (i, k) in [(0, 1), (l.len() - 1, l.len() - 2)] {
                if !ground_end.contains(&idx[i]) { continue }
                let d = dist(l[i], l[k]).max(1e-6);
                let left = [-(l[k][1] - l[i][1]) / d * (wide[i] + 0.3), (l[k][0] - l[i][0]) / d * (wide[i] + 0.3)];
                plan.portal([l[i][0] - left[0], l[i][1] - left[1]], [l[i][0] + left[0], l[i][1] + left[1]]);
            }
        }
        for k in [0, idx.len() - 1] {
            let (half, out) = (wide[k], if walk > 0.0 { wide[k] + walk.min(room[0][k]).min(room[1][k]) } else { 0.0 });
            if !plan.beside { *own.entry(idx[k]).or_default() += 1 }
            if looks.of(r, l[k]).cobbles || r.setts || osm::inside(l[k], walls) { *stony.entry(idx[k]).or_default() += 1 }
            let e = joint.entry(idx[k]).or_insert((0.0, 0.0, 0, 0));
            // The corner is paved like the street with the widest pavement there.
            if out > e.1 { e.3 = looks.of(r, l[k]).pave }
            *e = (e.0.max(half), e.1.max(out), e.2 + 1, e.3);
        }
    }
    // Round patches fill the corners where streets meet.
    let mut joint: Vec<_> = joint.into_iter().collect();
    joint.sort_by_key(|j| j.0);
    let arms = arms_of(m, net);
    for r in &net.roads { for i in r { if arms[*i].1 > 2 && net.up[*i] == 0.0 && skin.corner.near(net.p[*i], net.p[*i]).iter().all(|s| rings(s)[0][0] != circle(net.p[*i], arms[*i].0 + 6.0)[0]) { skin.corner.add(poly(&circle(net.p[*i], arms[*i].0 + 6.0), &[])) } } }
    for (i, (half, walk, n, kind)) in joint {
        if n < 2 { continue }
        let up = net.up[i];
        plan.beside = own.get(&i).is_none_or(|n| *n < 2);
        if up != 0.0 { plan.disc(i, &circle(net.p[i], half), up > 0.0) }
        if up >= 0.0 && up < 1.0 { skin.road.add_kind(poly(&circle(net.p[i], half), &[]), (2 * stony.get(&i).copied().unwrap_or(0) > n) as usize) }
        if walk > 0.0 && up < 0.5 && up > -1.0 { skin.pave.add_kind(poly(&circle(net.p[i], walk), &[]), kind) }
    }
    // A pillar every 20 m under a bridge, but never on the road below.
    for (r, idx) in m.roads.iter().zip(&net.roads) {
        if r.level <= 0 { continue }
        for i in idx.iter().skip(2).step_by(4) {
            let p = net.p[*i];
            if net.up[*i] > 3.0 && !skin.road.near(p, p).iter().any(|s| { let r = &rings(s)[0]; osm::inside(p, r) || (0..r.len()).any(|k| to_wall(p, r[k], r[(k + 1) % r.len()]) < 1.2) }) { plan.pillar(p, net.up[*i]) }
        }
    }
}

/// For every point of the net: half the widest street there, and how many ways lead out of it. Three or more is a crossing.
fn arms_of(m: &Map, net: &Net) -> Vec<(f64, usize)> {
    let mut a = vec![(0.0, 0); net.p.len()];
    for (r, l) in m.roads.iter().zip(&net.roads) { for (k, i) in l.iter().enumerate() {
        a[*i].0 = r.width.max(2.0 * a[*i].0) / 2.0;
        a[*i].1 += if k == 0 || k == l.len() - 1 { 1 } else { 2 };
    } }
    a
}

/// Lane lines, stop lines and zebra crossings.
fn add_lines(t: &mut Tiles, g: &Ground, m: &Map, net: &Net, wide: &[Vec<f64>], skin: &Skin, lifts: &[level::Lift; 2], looks: &looks::Looks, real: &real::Real) -> (Vec<walks::Zebra>, Vec<lights::Stop>) {
    // Where a driver waits at a red light: the kerb on the right, and the way the driver looks.
    let mut stops = vec![];
    let cm = |p: P| ((p[0] * 100.0).round() as i64, (p[1] * 100.0).round() as i64);
    let cross: std::collections::HashSet<_> = m.crossings.iter().map(|p| cm(*p)).collect();
    let lights: std::collections::HashSet<_> = m.signals.iter().map(|p| cm(*p)).collect();
    // The streets that meet at each point, without yards: those are what lines stop for.
    let mut meet: HashMap<usize, Vec<(usize, f64, usize)>> = HashMap::new();
    for (k, (r, l)) in m.roads.iter().zip(&net.roads).enumerate() { if r.kind != "service" { for (n, i) in l.iter().enumerate() { meet.entry(*i).or_default().push((k, r.width / 2.0, if n == 0 || n == l.len() - 1 { 1 } else { 2 })) } } }
    // Where another street already covers the spot, lines would cross each other: which streets lie near each 20 m square?
    let square = |p: P| ((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64);
    let mut lies: HashMap<(i64, i64), Vec<(usize, P, P, f64)>> = HashMap::new();
    for (k, (r, l)) in m.roads.iter().zip(&net.roads).enumerate() { if r.kind != "service" { for (n, s) in l.windows(2).enumerate() {
        let (a, b) = (net.p[s[0]], net.p[s[1]]);
        let c = square(mix(a, b, 0.5));
        for x in -1..=1 { for y in -1..=1 { lies.entry((c.0 + x, c.1 + y)).or_default().push((k, a, b, wide[k][n])) } }
    } } }
    // Crossings on a street: where, and how far the other street reaches.
    let junctions_of = |me: usize, idx: &[usize]| -> Vec<(usize, f64)> { (0..idx.len()).filter_map(|i| {
        let all = &meet[&idx[i]];
        (all.iter().map(|a| a.2).sum::<usize>() > 2).then(|| (i, all.iter().filter(|a| a.0 != me).map(|a| a.1).fold(0.0, f64::max)))
    }).collect() };
    // The map marks a light on one of the streets that meet. Then the others have one too.
    let mut lit: std::collections::HashSet<usize> = Default::default();
    for (me, (r, idx)) in m.roads.iter().zip(&net.roads).enumerate() {
        if idx.len() < 2 || r.kind == "service" { continue }
        for (j, reach) in junctions_of(me, idx) { if idx.iter().any(|i| lights.contains(&cm(net.p[*i])) && dist(net.p[*i], net.p[idx[j]]) < reach + 25.0) { lit.insert(idx[j]); } }
    }
    // A wide crossing has several points on the map, one for each half of a road: a light for one of them is a light for all.
    let first: Vec<P> = lit.iter().map(|i| net.p[*i]).collect();
    for (me, (r, idx)) in m.roads.iter().zip(&net.roads).enumerate() {
        if idx.len() < 2 || r.kind == "service" { continue }
        for (j, _) in junctions_of(me, idx) { if first.iter().any(|q| dist(*q, net.p[idx[j]]) < 20.0) { lit.insert(idx[j]); } }
    }
    // Where cars wait on the street that leads into the point `end` and goes on the way `to`, `need` metres before a crossing.
    let before = |me: usize, end: usize, to: P, cross: P, need: f64| -> Option<lights::Stop> {
        meet[&end].iter().filter(|a| a.0 != me && a.2 == 1).find_map(|(k, ..)| {
            let (r, l) = (&m.roads[*k], &net.roads[*k]);
            let n = l.len();
            let along = l[n - 1] == end;
            if (along && r.dir < 0) || (!along && r.dir > 0) || n < 2 { return None }
            let at = |b: usize| if along { n - 1 - b } else { b };
            let b = (1..n).find(|b| dist(net.p[l[at(*b)]], cross) > need)?;
            let (p, q) = (net.p[l[at(b)]], net.p[l[at(b - 1)]]);
            let d = dist(p, q).max(1e-6);
            let way = [(q[0] - p[0]) / d, (q[1] - p[1]) / d];
            if (way[0] * to[0] + way[1] * to[1]) / to[0].hypot(to[1]).max(1e-6) < 0.7 || net.up[l[at(b)]] != 0.0 { return None }
            if l.iter().any(|i| lit.contains(i) && dist(net.p[*i], cross) > 1.0 && dist(net.p[*i], cross) < 40.0 && dist(net.p[*i], p) < need) { return None }
            let w = wide[*k][at(b)];
            Some(lights::Stop { post: [p[0] + way[1] * (w + 0.45), p[1] - way[0] * (w + 0.45)], line: p, way, cross, wide: w, shift: 0.0, green: 0.0, stands: true })
        })
    };
    // Which ways a driver may go on at a crossing: left, ahead, right.
    let ways = |cross: P, way: P| {
        let mut on = [false; 3];
        let c = square(cross);
        for k in (-2..=2).flat_map(|x| (-2..=2).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| lies.get(&c)).flatten().map(|x| x.0).collect::<std::collections::BTreeSet<_>>() {
            let (r, l) = (&m.roads[k], &net.roads[k]);
            let Some(near) = (0..l.len()).min_by(|a, b| dist(net.p[l[*a]], cross).total_cmp(&dist(net.p[l[*b]], cross))).filter(|i| dist(net.p[l[*i]], cross) < 26.0) else { continue };
            for up in [true, false] {
                if up && r.dir < 0 || !up && r.dir > 0 { continue }
                let Some(far) = (if up { (near + 1..l.len()).find(|i| dist(net.p[l[*i]], cross) > 32.0) } else { (0..near).rev().find(|i| dist(net.p[l[*i]], cross) > 32.0) }) else { continue };
                let v = [net.p[l[far]][0] - cross[0], net.p[l[far]][1] - cross[1]];
                let turn = (way[0] * v[1] - way[1] * v[0]).atan2(way[0] * v[0] + way[1] * v[1]).to_degrees();
                if turn.abs() < 37.0 { on[1] = true } else if (37.0..135.0).contains(&turn) { on[0] = true } else if (-135.0..=-37.0).contains(&turn) { on[2] = true }
            }
        }
        on
    };
    // The middle of an arrow, the way ahead and what it shows.
    let mut arrows: Vec<(P, P, &str)> = vec![];
    let mut zebras = vec![];
    for (me, ((r, idx), wide)) in m.roads.iter().zip(&net.roads).zip(wide).enumerate() {
        if idx.len() < 2 || r.kind == "service" { continue }
        let l: Vec<P> = idx.iter().map(|i| net.p[*i]).collect();
        let s = sides(&l);
        let half = r.width / 2.0;
        let stripes: Vec<usize> = (0..l.len()).filter(|i| cross.contains(&cm(l[*i]))).collect();
        let junctions = junctions_of(me, idx);
        let seen = |i: usize| real.painted(me, real.along(me, i));
        let mut line = |i: usize, share: f64, from: f64, to: f64, yellow: bool| {
            if seen(i) { return }
            let (e, se) = (mix(l[i], l[i + 1], share), mix(s[i], s[i + 1], share));
            let q = |p: P, s: P, d: f64| [p[0] + s[0] * d, p[1] + s[1] * d];
            let mut shape = [q(l[i], s[i], from), q(e, se, from), q(e, se, to), q(l[i], s[i], to)];
            if osm::area(&shape) < 0.0 { shape.reverse() }
            let up = net.up[idx[i]] + net.up[idx[i + 1]];
            let own = (g.at(l[i]) + g.at(l[i + 1]) + up) / 2.0;
            let lift = |p: P| LINE_UP + if up < 0.0 { lifts[0].of(p, own) } else if up > 0.0 { lifts[1].of(p, own) } else { 0.0 };
            let to = t.of(l[i], LINES);
            drape_by(to, g, &shape, &lift, false);
            to.paint(if yellow { [0.44, 0.29, 0.055] } else { [0.72, 0.72, 0.68] });
        };
        // No stopping: the yellow line that runs along most kerbs in the centre.
        // On 735 clear sheets a third of the streets have one, nearly always along one kerb only, and hardly any small street has one at all.
        let named = r.name.bytes().fold(if r.name.is_empty() { r.id } else { 0 }, |h, c| h.wrapping_mul(31).wrapping_add(c as i64)) % 100_000;
        let luck = |k: u64| chance([named as f64 * 0.73, 29.0], k);
        let often = match r.kind.trim_end_matches("_link") { "primary" => 0.71, "secondary" => 0.38, "motorway" | "trunk" | "tertiary" => 0.30, "residential" | "unclassified" => 0.11, _ => 0.0 };
        let kerbs: &[f64] = if luck(613) < 0.17 { &[-1.0, 1.0] } else if luck(614) < 0.7 { &[-1.0] } else { &[1.0] };
        for i in 0..l.len() - 1 {
            let mid = mix(l[i], l[i + 1], 0.5);
            if !(looks.of(r, mid).yellow || luck(612) < often) || junctions.iter().any(|(j, reach)| dist(l[*j], mid) < reach + 5.0) { continue }
            for &side in kerbs {
                let off = side * (wide[i].min(wide[i + 1]) - 0.28);
                let at = [mid[0] + s[i][0] * off, mid[1] + s[i][1] * off];
                // Only along a pavement: a lane without one has no kerb to paint.
                let beside = off + side * 0.9;
                let beside = [mid[0] + s[i][0] * beside, mid[1] + s[i][1] * beside];
                if ![&skin.pave, &skin.corner].iter().any(|l| l.near(beside, beside).iter().any(|q| osm::inside(beside, &rings(q)[0]))) { continue }
                if lies.get(&square(at)).into_iter().flatten().any(|(k, a, b, half)| *k != me && to_wall(at, *a, *b) < half + 0.3) { continue }
                line(i, 1.0, off - 0.06, off + 0.06, true);
            }
        }
        // What nobody photographed gets lines as often as the photographed streets of its kind have them (605 clear sheets, 24 Dec 2026), the same all along a street.
        let share = match r.kind.as_str() { "motorway" | "trunk" | "primary" => 1.0, "secondary" => 0.6, "tertiary" => 0.43, "residential" | "unclassified" => 0.2, _ => 0.0 };
        let street = r.name.bytes().fold(if r.name.is_empty() { r.id } else { 0 }, |h, c| h.wrapping_mul(31).wrapping_add(c as i64)) % 100_000;
        // Before a light the lanes are always painted, and nobody may change them there.
        let ways_in = if r.dir != 0 { r.lanes } else { r.lanes / 2 };
        let waits = |i: usize, off: f64| ways_in >= 2 && net.up[idx[i]] == 0.0 && junctions.iter().any(|(j, reach)| {
            let ahead = if r.dir != 0 { r.dir > 0 } else { off < 0.0 };
            lit.contains(&idx[*j]) && (i < *j) == ahead && dist(l[i], l[*j]) < reach + 33.0
        });
        let lined = chance([street as f64 * 1.37, 17.0], 611) < share;
        if r.lanes >= 2 && (lined || ways_in >= 2) {
            let lane = (r.width - 0.6) / r.lanes as f64;
            for i in 0..l.len() - 1 {
                let mid = mix(l[i], l[i + 1], 0.5);
                // Crossings and zebras stay clean.
                if stripes.iter().any(|z| dist(l[*z], mid) < 5.5) || junctions.iter().any(|(j, reach)| dist(l[*j], mid) < reach + 4.0) { continue }
                for k in 1..r.lanes {
                    let off = -half + 0.3 + lane * k as f64;
                    if off.abs() + 0.8 > wide[i].min(wide[i + 1]) { continue }
                    let at = [mid[0] + s[i][0] * off, mid[1] + s[i][1] * off];
                    if lies.get(&square(at)).into_iter().flatten().any(|(k, a, b, half)| *k != me && to_wall(at, *a, *b) < half - 0.1) { continue }
                    // Between the two directions the line has no gaps, on a big street there are two of them.
                    if r.dir == 0 && 2 * k == r.lanes && r.kind != "residential" && r.kind != "living_street" {
                        if !lined { continue }
                        if r.lanes >= 4 { line(i, 1.0, off - 0.22, off - 0.10, false); line(i, 1.0, off + 0.10, off + 0.22, false) } else { line(i, 1.0, off - 0.07, off + 0.07, false) }
                    } else if waits(i, off) { line(i, 1.0, off - 0.06, off + 0.06, false) } else if lined && i % 2 == 0 { line(i, (3.0 / dist(l[i], l[i + 1])).min(1.0), off - 0.07, off + 0.07, false) }
                }
            }
        }
        // A stop line on the right side, before a crossing with traffic lights.
        for (j, reach) in &junctions {
            if !lit.contains(&idx[*j]) { continue }
            for ahead in [true, false] {
                // `ahead`: cars that drive along the line of the street.
                if (ahead && r.dir < 0) || (!ahead && r.dir > 0) { continue }
                let find = |need: f64| if ahead { (0..*j).rev().find(|i| dist(l[*i], l[*j]) > need) } else { (*j + 1..l.len() - 1).find(|i| dist(l[*i], l[*j]) > need) };
                let Some(mut i) = find(reach + 3.0) else {
                    // The street begins just before the crossing: they come out of the one before it and wait there.
                    let (end, next) = if ahead { (0, 1) } else { (l.len() - 1, l.len() - 2) };
                    if dist(l[end], l[*j]) < reach + 3.0 && *j != end { if let Some(s) = before(me, idx[end], [l[next][0] - l[end][0], l[next][1] - l[end][1]], l[*j], reach + 3.0) { stops.push(s) } }
                    continue
                };
                // Cars wait before the zebra, not on it.
                if let Some(z) = stripes.iter().find(|z| dist(l[**z], l[*j]) < reach + 12.0 && (**z < *j) == ahead) { match find(dist(l[*z], l[*j]) + 2.5) { Some(k) => i = k, None => continue } }
                if i + 1 >= l.len() || net.up[idx[i]] != 0.0 { continue }
                // Between two points of one crossing stands a light only if a car has room to wait there: tools/traffic counts the same 7 m.
                if junctions.iter().any(|(k, r)| k != j && lit.contains(&idx[*k]) && dist(l[*k], l[*j]) < 40.0 && dist(l[*k], l[i]) < r + 9.0) { continue }
                let w = wide[i] - 0.3;
                let (from, to) = if r.dir != 0 { (-w, w) } else if ahead { (-w, -0.15) } else { (0.15, w) };
                line(i, (0.4 / dist(l[i], l[i + 1])).min(1.0), from, to, false);
                let d = dist(l[i], l[i + 1]).max(1e-6);
                let (way, side) = (if ahead { 1.0 } else { -1.0 }, if ahead { -1.0 } else { 1.0 });
                let off = side * (wide[i] + 0.45);
                stops.push(lights::Stop { post: [l[i][0] + s[i][0] * off, l[i][1] + s[i][1] * off], line: l[i], way: [(l[i + 1][0] - l[i][0]) / d * way, (l[i + 1][1] - l[i][1]) / d * way],
                    cross: l[*j], wide: wide[i], shift: 0.0, green: 0.0, stands: true });
                // An arrow on every lane, 9 m before the line and once more 32 m before it.
                if ways_in < 2 { continue }
                let way = stops[stops.len() - 1].way;
                let on = ways(l[*j], way);
                // Only one way to go, or none that we find: no arrow.
                if on.iter().filter(|w| **w).count() < 2 && (on[1] || !on[0] && !on[2]) { continue }
                for back in [9.0, 32.0] {
                    let Some(b) = (if ahead { (0..i).rev().find(|b| dist(l[*b], l[i]) >= back) } else { (i + 1..l.len() - 1).find(|b| dist(l[*b], l[i]) >= back) }) else { break };
                    if seen(b) || net.up[idx[b]] != 0.0 || stripes.iter().any(|z| dist(l[*z], l[b]) < 6.0) || junctions.iter().any(|(k, r)| dist(l[*k], l[b]) < r + 6.0) { break }
                    let c = dist(l[b], l[b + 1]).max(1e-6);
                    let way = [(l[b + 1][0] - l[b][0]) / c * way_sign(ahead), (l[b + 1][1] - l[b][1]) / c * way_sign(ahead)];
                    let lane = (r.width - 0.6) / r.lanes as f64;
                    for n in 0..ways_in {
                        // To the right of the middle of the street, for the driver.
                        let right = if r.dir != 0 { -half + 0.3 } else { 0.0 } + lane * (n as f64 + 0.5);
                        if right.abs() + 0.9 > wide[b] { continue }
                        let of = match (n == 0 && on[0], n + 1 == ways_in && on[2]) {
                            (true, _) if ways_in > 2 || !on[1] => "left",
                            (true, _) => "aheadleft",
                            (_, true) if on[1] => "aheadright",
                            (_, true) => "right",
                            _ if on[1] => "ahead",
                            _ if on[0] => "left",
                            _ => "right",
                        };
                        let at = [l[b][0] + way[1] * right, l[b][1] - way[0] * right];
                        // Where another road lies over this one nothing is painted, as with the lines.
                        if lies.get(&square(at)).into_iter().flatten().any(|(k, a, b, half)| *k != me && to_wall(at, *a, *b) < half + 0.3) { continue }
                        arrows.push((at, way, of));
                    }
                }
            }
        }
        for i in stripes {
            if net.up[idx[i]] != 0.0 || seen(i) { continue }
            let side = s[i];
            let len = side[0].hypot(side[1]);
            let (side, along) = ([side[0] / len, side[1] / len], [side[1] / len, -side[0] / len]);
            zebras.push(walks::Zebra { mid: l[i], across: side, half: wide[i] });
            let n = (2.0 * wide[i] - 0.6).floor() as i32;
            for k in 0..n {
                let c = (k as f64 - (n - 1) as f64 / 2.0) * 1.0;
                let q = |a: f64, b: f64| [l[i][0] + along[0] * a + side[0] * (c + b), l[i][1] + along[1] * a + side[1] * (c + b)];
                let to = t.of(l[i], LINES);
                drape(to, g, &[q(-1.6, -0.25), q(1.6, -0.25), q(1.6, 0.25), q(-1.6, 0.25)], LINE_UP);
                to.paint([0.72, 0.72, 0.68]);
            }
        }
    }
    println!("{} arrows on the lanes before lights", arrows.len());
    for (p, way, of) in arrows {
        for shape in real::arrow(of) {
            let to = t.of(p, LINES);
            let mut q: Vec<P> = shape.iter().map(|(x, y)| [p[0] + way[0] * x + way[1] * y, p[1] + way[1] * x - way[0] * y]).collect();
            if osm::area(&q) < 0.0 { q.reverse() }
            drape(to, g, &q, LINE_UP);
            to.paint([0.72, 0.72, 0.68]);
        }
    }
    (zebras, stops)
}

/// Which way a driver goes along the line of a street.
fn way_sign(ahead: bool) -> f64 { if ahead { 1.0 } else { -1.0 } }

/// A number from 0 to 1 that is always the same for the same place.
pub fn chance(p: P, salt: u64) -> f64 {
    let mut h = ((p[0] * 10.0).round() as i64 as u64).wrapping_mul(0x9E3779B97F4A7C15) ^ ((p[1] * 10.0).round() as i64 as u64).wrapping_mul(0xC2B2AE3D27D4EB4F) ^ salt.wrapping_mul(0x165667B19E3779F9);
    h ^= h >> 29; h = h.wrapping_mul(0xBF58476D1CE4E5B9); h ^= h >> 32; h = h.wrapping_mul(0x94D049BB133111EB); h ^= h >> 31;
    (h >> 11) as f64 / (1u64 << 53) as f64
}

/// A box from one spot to another, standing on the ground, `v` in floors so stone lines have the right size, and no windows.
fn slab(m: &mut Mesh, g: &Ground, a: P, b: P, thick: f64, lo: f64, hi: f64) {
    let d = dist(a, b);
    let s = [-(b[1] - a[1]) / d * thick / 2.0, (b[0] - a[0]) / d * thick / 2.0];
    let (za, zb) = (g.at(a), g.at(b));
    let q = |p: P, k: f64, z: f64| [p[0] + s[0] * k, p[1] + s[1] * k, z];
    let c = [q(a, -1.0, za + lo), q(b, -1.0, zb + lo), q(b, 1.0, zb + lo), q(a, 1.0, za + lo), q(a, -1.0, za + hi), q(b, -1.0, zb + hi), q(b, 1.0, zb + hi), q(a, 1.0, za + hi)];
    for f in [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]] {
        for t in [[f[0], f[1], f[2]], [f[0], f[2], f[3]]] {
            let had = m.v.len();
            m.tri(c[t[0]], c[t[1]], c[t[2]]);
            if m.v.len() > had { m.uv.extend(t.map(|k| [0.0, ((if k > 3 { hi } else { lo }) / osm::FLOOR) as f32 + 0.3])) }
        }
    }
}

/// How far a spot lies from the edge of the nearest lane, below 0 in it, 9 where there is none near.
fn from_lanes(net: &Net, wide: &[Vec<f64>]) -> impl Fn(P) -> f64 {
    const CELL: f64 = 20.0;
    let c = |v: f64| (v / CELL).floor() as i64;
    let mut at: HashMap<(i64, i64), Vec<(P, P, f64)>> = HashMap::new();
    for (l, w) in net.roads.iter().zip(wide) { for k in 1..l.len() {
        let (a, b, half) = (net.p[l[k - 1]], net.p[l[k]], w[k - 1].max(w[k]));
        let r = half + 9.0;
        for x in c(a[0].min(b[0]) - r)..=c(a[0].max(b[0]) + r) { for y in c(a[1].min(b[1]) - r)..=c(a[1].max(b[1]) + r) { at.entry((x, y)).or_default().push((a, b, half)) } }
    } }
    move |p| at.get(&(c(p[0]), c(p[1]))).into_iter().flatten().map(|(a, b, half)| to_wall(p, *a, *b) - half).fold(9.0, f64::min)
}

/// Free-standing walls and fences. They stop where a street goes through. The piece before such a gap goes too when
/// it ends within a metre of a lane, else it stands there like a post. Gives the metres of old city wall, other walls and fences, and how many such ends there were.
fn add_walls(t: &mut Tiles, pieces: &mut Vec<kit::Piece>, g: &Ground, m: &Map, clear: &Layer, lane: &dyn Fn(P) -> f64, way_down: &things::Taken) -> ([f64; 3], usize) {
    let (mut sum, mut ends) = ([0.0; 3], 0);
    for (l, kind, _) in &m.walls { for w in l.windows(2) {
        let n = (dist(w[0], w[1]) / 2.0).ceil();
        for i in 0..n as usize {
            let (a, b) = (mix(w[0], w[1], i as f64 / n), mix(w[0], w[1], (i + 1) as f64 / n));
            let mid = mix(a, b, 0.5);
            let cut = |p: P| clear.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
            if dist(a, b) < 0.05 || g.is_sea(mid) || !way_down.free(mid, 0.5) || cut(mid) { continue }
            let on = |t: f64| mix(w[0], w[1], (i as f64 + t) / n);
            if kind != "city_wall" && !kind.starts_with("road:") && [(a, -0.5), (b, 1.5)].iter().any(|(end, next)| lane(*end) < 1.0 && (cut(on(*next)) || lane(on(*next)) < 0.0)) { ends += 1; continue }
            let d = dist(a, b);
            match kind.as_str() {
                "city_wall" => {
                    // About 8 m high with teeth on top, like the walls of the Old City.
                    let m = t.of(mid, HOUSES);
                    slab(m, g, a, b, 2.2, -1.0, 8.0);
                    slab(m, g, mix(a, b, 0.2), mix(a, b, 0.8), 0.7, 8.0, 9.2);
                    m.paint([0.50, 0.41, 0.28]);
                    sum[0] += d;
                }
                "fence" | "hedge" => {
                    let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
                    let mut p = kit::Piece::new(if kind == "fence" { "FenceIron" } else { "HedgePiece" }, [mid[0], mid[1], g.at(mid)], (-u[1]).atan2(u[0]).to_degrees());
                    p.size[0] = d / 2.0;
                    pieces.push(p);
                    sum[2] += d;
                }
                // Laid later, piece by piece (spans.rs).
                k if k.starts_with("road:") => (),
                _ => {
                    let m = t.of(mid, HOUSES);
                    slab(m, g, a, b, 0.35, -0.5, 2.3);
                    slab(m, g, a, b, 0.5, 2.3, 2.42);
                    m.paint([0.44, 0.38, 0.29]);
                    sum[1] += d;
                }
            }
        }
    } }
    (sum, ends)
}

/// Lamps where no photo shows one: in turns on both sides of big streets, on one side of small ones. Our guess. Gives the spot, the way to the road, and if the street is big.
/// `seen`: the lamps from photos. A lamp keeps clear of every other one, also of those of the next piece of road and round the corner: without that the city had
/// three times as many as a street in the photos.
fn guess_lamps(m: &Map, net: &Net, seen: &[P], real: &things::Taken, standing: &mut things::Taken, free: &dyn Fn(P, f64) -> bool, big: &bigroads::Big) -> Vec<(P, P, usize, bool)> {
    const APART: [f64; 2] = [44.0, 31.0]; // small streets, big ones
    let mut made = vec![];
    let key = |p: P| ((p[0] / 50.0).floor() as i64, (p[1] / 50.0).floor() as i64);
    let mut lit: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    for p in seen { lit.entry(key(*p)).or_default().push(*p) }
    for (me, (r, idx)) in m.roads.iter().zip(&net.roads).enumerate() {
        let walk = pavement(r);
        if walk == 0.0 || idx.len() < 5 { continue }
        let l: Vec<P> = idx.iter().map(|i| net.p[*i]).collect();
        let s = sides(&l);
        let wide = walk > 2.5;
        for i in (2..l.len() - 2).step_by(2) { for d in if wide { &[-1.0, 1.0][..] } else { &[1.0][..] } {
            if net.up[idx[i]] != 0.0 || !real.free(l[i], 0.0) || big.lights(me, i) { continue }
            let off = d * (r.width / 2.0 + 0.5);
            let p = [l[i][0] + s[i][0] * off, l[i][1] + s[i][1] * off];
            let k = key(p);
            if (-1..=1).flat_map(|x| (-1..=1).map(move |y| (k.0 + x, k.1 + y))).filter_map(|c| lit.get(&c)).flatten().any(|q| dist(*q, p) < APART[wide as usize]) { continue }
            if !free(p, 0.02) || !standing.free(p, 4.7) { continue }
            standing.add(p, 0.25);
            lit.entry(k).or_default().push(p);
            let len = s[i][0].hypot(s[i][1]) * -d;
            made.push((p, [s[i][0] / len, s[i][1] / len], me, wide));
        } }
    }
    made
}

/// Trees from photos and from the open map, then the real ones seen from above, and no others: who knows the street sees a made-up tree at once.
/// `ours`: the spot belongs to one of our own buildings, whose trees are written down one by one.
fn add_trees(g: &Ground, m: &Map, skin: &Skin, clear: &Layer, down: &Layer, standing: &things::Taken, streets: &things::Streets, looks: &looks::Looks, seen: &[(P, String)], sky: &[sky::Tree], ours: &(dyn Fn(P) -> bool + Sync)) -> ([usize; 5], Vec<[f64; 6]>) {
    let free = |p: P, gap: f64| {
        let (lo, hi) = ([p[0] - gap, p[1] - gap], [p[0] + gap, p[1] + gap]);
        // Not on asphalt, over a hole or in a house; a yard with houses all round is a good place.
        !g.is_sea(p) && [&skin.house, clear, &skin.road, down].iter().all(|l| l.near(lo, hi).iter().all(|s| {
            let r = rings(s);
            !(osm::inside(p, &r[0]) && !r[1..].iter().any(|yard| osm::inside(p, yard))) && r.iter().all(|r| (0..r.len()).all(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) > gap))
        }))
    };
    let on = |l: &Layer, p: P| l.near(p, p).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|hole| osm::inside(p, hole)) });
    let mut taken = things::Taken::default();
    let mut count = [0; 5];
    // The tree from above that is the same as one we know, up to 5 m away: it says how high that one is, and does not stand there twice.
    let mut above: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    let key = |p: P| ((p[0] / 5.0).floor() as i64, (p[1] / 5.0).floor() as i64);
    for (i, t) in sky.iter().enumerate() { above.entry(key(t.at)).or_default().push(i) }
    let mut used = vec![false; sky.len()];
    // Where it stands, what the readers call it, the tree from above.
    let mut spots: Vec<(P, Option<&str>, Option<usize>)> = vec![];
    let known = seen.iter().map(|(p, w)| (*p, Some(w.as_str()), 2.4, 0)).chain(m.trees.iter().map(|p| (*p, None, 1.0, 1)));
    for (p, word, apart, from) in known {
        if !free(p, 0.3) || !standing.free(p, 0.3) || !taken.free(p, apart) { continue }
        taken.add(p, 0.0);
        let k = key(p);
        let twin = (-1..=1).flat_map(|x| (-1..=1).map(move |y| (k.0 + x, k.1 + y))).filter_map(|c| above.get(&c)).flatten().copied().filter(|i| !used[*i] && dist(sky[*i].at, p) < 5.0).min_by(|a, b| dist(sky[*a].at, p).total_cmp(&dist(sky[*b].at, p)));
        if let Some(i) = twin { used[i] = true }
        spots.push((p, word, twin));
        count[from] += 1;
    }
    // From above a tree is known to a metre or two: one that comes out in a house, on the road or on a path stands beside it.
    let moved: Vec<Option<P>> = {
        let mut out = vec![None; sky.len()];
        let n = out.len().div_ceil(16).max(1);
        side_by_side(out.chunks_mut(n).enumerate(), |(c, part)| for (i, v) in part.iter_mut().enumerate() {
            let k = c * n + i;
            let t = &sky[k];
            if used[k] || !g.holds(t.at, 2.0) || ours(t.at) { continue }
            // On a path only where nothing else is near: that is a square.
            *v = [true, false].iter().find_map(|off_path| (0..25).map(|k| { let (r, a) = ((k as f64 / 8.0).ceil(), k as f64 * std::f64::consts::FRAC_PI_4); [t.at[0] + r * a.cos(), t.at[1] + r * a.sin()] })
                .find(|p| free(*p, 0.35) && !ours(*p) && standing.free(*p, 0.5) && !(*off_path && on(&skin.stroll, *p)) && !on(&skin.water, *p)));
        });
        out
    };
    for (i, p) in moved.iter().enumerate().filter_map(|(i, p)| p.map(|p| (i, p))) {
        // In a wood the crowns run into each other, but two trunks are never closer than a man can walk between.
        if !taken.free(p, (0.9 + 0.12 * sky[i].high).min(3.0)) { continue }
        taken.add(p, 0.0);
        spots.push((p, None, Some(i)));
        count[2] += 1;
    }
    let mut trees = vec![];
    for (p, word, above) in &spots {
        let from_above = above.map(|i| &sky[i]);
        // On a street the scout's words about its trees count, or the photos of the next ones. Else what the satellite saw.
        let on_street = || streets.lane(*p).filter(|x| x.off < 14.0).and_then(|x| tree::spoken(&looks.of(&m.roads[x.road], *p).trees)).map(|words| match from_above { Some(t) => sky::fitting(words, t), None => words });
        let mix = word.and_then(tree::named).or_else(on_street).or_else(|| from_above.map(sky::mix)).unwrap_or_else(|| tree::of_street(""));
        let kind = tree::pick(*p, &mix);
        // A crown must not grow far into a house.
        let room = skin.house.near([p[0] - 5.0, p[1] - 5.0], [p[0] + 5.0, p[1] + 5.0]).iter().map(|s| {
            rings(s).iter().map(|r| (0..r.len()).map(|i| to_wall(*p, r[i], r[(i + 1) % r.len()])).fold(5.0, f64::min)).fold(5.0, f64::min)
        }).fold(5.0, f64::min);
        // A cone is a cypress somebody clips to a man's height and a half; it stands on grass.
        let cone = *word == Some("cone");
        let (_, wide, high) = tree::KINDS[kind];
        let size = if cone { 0.30 + 0.05 * chance(*p, 5) } else {
            // As high as it looks from above, but no pine as wide as a house and no plane like a stick.
            let own = from_above.map_or(0.82 + 0.36 * chance(*p, 5), |t| (t.high * (0.94 + 0.12 * chance(*p, 5)) / high).clamp(0.45, 1.5));
            own.min((room + 1.0) / (wide * 0.45)).max(0.45)
        };
        // On slabs it grows out of a square hole with a low stone edge, on a lawn or bare ground it has none.
        let kerb = !cone && on(&skin.pave, *p) && !on(&skin.bed, *p);
        let slabs = kerb || !cone && on(&skin.path, *p);
        let z = g.at(*p) + if kerb { surface::KERB } else { 0.0 };
        trees.push([p[0], p[1], z, size, chance(*p, 16) * 360.0, kind as f64]);
        if slabs { count[3] += 1; trees.push([p[0], p[1], z, 1.0, streets.lane(*p).map_or(0.0, |x| (-x.u[1]).atan2(x.u[0]).to_degrees()), tree::PIT as f64]) }
    }
    count[4] = used.iter().filter(|u| **u).count();
    (count, trees)
}

/// Floors for houses the map says nothing about. The height seen from space is put right with our photographs before it gets here (`bin/heights.rs`), so it
/// counts as it is. Houses without one go by the 9 nearest houses with a known height and by their size.
fn guess_heights(b: &[Building]) -> Vec<f64> {
    let mid = |x: &Building| { let n = x.outer.len() as f64; [x.outer.iter().map(|p| p[0]).sum::<f64>() / n, x.outer.iter().map(|p| p[1]).sum::<f64>() / n] };
    let known: Vec<(P, f64)> = b.iter().filter_map(|x| Some((mid(x), (x.height? - 0.8) / osm::FLOOR))).collect();
    b.iter().map(|x| x.height.unwrap_or_else(|| {
        let (c, size) = (mid(x), osm::area(&x.outer).abs().max(10.0));
        if size < 45.0 { return osm::FLOOR + 0.8 }
        if let Some(s) = x.sat { return ((s - 0.8) / osm::FLOOR).round().clamp(1.0, 30.0) * osm::FLOOR + 0.8 }
        let mut near: Vec<(f64, f64)> = known.iter().map(|k| (dist(c, k.0), k.1)).collect();
        near.select_nth_unstable_by(8, |a, b| a.0.total_cmp(&b.0));
        near.truncate(9);
        near.sort_by(|a, b| a.1.total_cmp(&b.1));
        let floors = (-1.629 + 0.3551 * size.ln() + 0.4523 * near[4].1.max(1.0).ln()).exp();
        floors.round().clamp(1.0, 30.0) * osm::FLOOR + 0.8
    })).collect()
}

/// Flat roofs in Baku: old bitumen, dust, rusty tin.
fn roof(p: P, height: f64) -> [f32; 3] {
    const ROOF: [[f32; 3]; 5] = [[0.20, 0.17, 0.15], [0.26, 0.24, 0.22], [0.21, 0.12, 0.08], [0.16, 0.15, 0.15], [0.30, 0.27, 0.23]];
    if height > 26.0 { ROOF[1] } else { ROOF[(chance(p, 9) * 5.0) as usize % 5] }
}

/// The three Flame Towers in OpenStreetMap.
/// The old city wall. OpenStreetMap has it as three very thin houses.
/// Towards the sea the Old City has no wall any more: these are its corners there.
const SEA_SIDE: [(f64, f64); 5] = [(40.36385, 49.8343), (40.3647, 49.8365), (40.3660, 49.8379), (40.3672, 49.8383), (40.3684, 49.8371)];
const OLD_WALL: [i64; 3] = [1311487151, 1502989778, 1502989779];
/// The stone houses of art/astra belong to the old centre: this far around Fountain Square.
const OLD_TOWN: (f64, f64, f64) = (40.3725, 49.8400, 1350.0);
/// Blue-green glass. The wall material takes any wall that is this blue for a glass front.

/// The old city wall: it follows the hill, 8.5 m high, with teeth on both edges.
fn add_old_wall(t: &mut Tiles, g: &Ground, shape: &geo::Polygon<f64>) {
    // The stone pieces of dress::old_wall stand in front; this only fills what they leave open.
    const HIGH: f64 = 7.4;
    for c in triangles(shape) { let m = t.of(c[0], HOUSES); drape(m, g, &c, HIGH); m.paint([0.47, 0.38, 0.25]) }
    let r = &rings(shape)[0];
    let ccw = osm::area(r) > 0.0;
    for i in 0..r.len() {
        let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
        if !ccw { std::mem::swap(&mut a, &mut b) }
        let d = dist(a, b);
        let n = (d / 2.0).ceil().max(1.0);
        for k in 0..n as usize {
            let (u, v) = (mix(a, b, k as f64 / n), mix(a, b, (k + 1) as f64 / n));
            let (zu, zv) = (g.at(u), g.at(v));
            let m = t.of(u, HOUSES);
            for (q, h) in [([[u[0], u[1], zu - 1.0], [v[0], v[1], zv - 1.0], [v[0], v[1], zv + HIGH]], [-1.0, -1.0, HIGH]), ([[u[0], u[1], zu - 1.0], [v[0], v[1], zv + HIGH], [u[0], u[1], zu + HIGH]], [-1.0, HIGH, HIGH])] {
                let had = m.v.len();
                m.tri(q[0], q[1], q[2]);
                if m.v.len() > had { m.uv.extend(h.map(|h| [0.0, (h / osm::FLOOR) as f32 + 0.35])) }
            }
            if d > 3.0 {
                let inward = |p: P| [p[0] - (b[1] - a[1]) / d * 0.25, p[1] + (b[0] - a[0]) / d * 0.25];
                slab(m, g, inward(mix(u, v, 0.2)), inward(mix(u, v, 0.8)), 0.45, HIGH, HIGH + 1.1);
            }
            m.paint([0.50, 0.41, 0.28]);
        }
    }
}

/// The triangles of what one bumps into at a famous building (`<Model>Hit.glb`), x to its right, y up, z to its front. None: it has no such file.
fn hull_of(file: &std::path::Path, model: &str) -> Option<Vec<[[f64; 3]; 3]>> {
    let home = file.parent()?;
    let b = [home.join(format!("../heroes/{model}Hit.glb")), home.join(format!("{model}Hit.glb"))].iter().find_map(|p| std::fs::read(p).ok())?;
    let long = u32::from_le_bytes(b[12..16].try_into().unwrap()) as usize;
    let g: serde_json::Value = serde_json::from_slice(&b[20..20 + long]).expect("a GLB");
    let data = &b[28 + long..];
    let view = |i: &serde_json::Value| { let a = &g["accessors"][i.as_u64().unwrap() as usize]; let v = &g["bufferViews"][a["bufferView"].as_u64().unwrap() as usize];
        (v["byteOffset"].as_u64().unwrap_or(0) as usize + a["byteOffset"].as_u64().unwrap_or(0) as usize, a["count"].as_u64().unwrap() as usize, a["componentType"].as_u64().unwrap(), v["byteStride"].as_u64().map(|s| s as usize)) };
    let mut out = vec![];
    for n in g["nodes"].as_array()? {
        let Some(mesh) = n["mesh"].as_u64() else { continue };
        let at = [0, 1, 2].map(|k| n["translation"][k].as_f64().unwrap_or(0.0));
        for p in g["meshes"][mesh as usize]["primitives"].as_array().into_iter().flatten() {
            let (from, _, _, step) = view(&p["attributes"]["POSITION"]);
            let spot = |i: usize| [0, 1, 2].map(|k| { let o = from + i * step.unwrap_or(12) + 4 * k; f64::from(f32::from_le_bytes(data[o..o + 4].try_into().unwrap())) + at[k] });
            let (first, many, kind, _) = view(&p["indices"]);
            let index = |i: usize| match kind { 5121 => data[first + i] as usize, 5123 => u16::from_le_bytes(data[first + 2 * i..][..2].try_into().unwrap()) as usize, _ => u32::from_le_bytes(data[first + 4 * i..][..4].try_into().unwrap()) as usize };
            out.extend((0..many / 3).map(|i| [0, 1, 2].map(|k| spot(index(3 * i + k)))));
        }
    }
    Some(out)
}
/// How far a model reaches from its middle: left, right, back, front and up, in metres. A GLB begins with a list that says so.
fn size_of(file: &std::path::Path) -> [f64; 5] {
    // Only the head of the file: the big ones have 60 MB of stones behind it.
    let head = || -> std::io::Result<Vec<u8>> {
        let (mut f, mut b) = (std::fs::File::open(file)?, [0; 20]);
        f.read_exact(&mut b)?;
        let mut words = vec![0; u32::from_le_bytes(b[12..16].try_into().unwrap()) as usize];
        f.read_exact(&mut words).map(|_| words)
    };
    let g: serde_json::Value = serde_json::from_slice(&head().unwrap_or_else(|e| panic!("{}: {e}", file.display()))).expect("a GLB");
    let mut s = [f64::MAX, f64::MIN, f64::MAX, f64::MIN, f64::MIN];
    let mut todo: Vec<(usize, [f64; 3])> = g["scenes"][0]["nodes"].as_array().into_iter().flatten().map(|n| (n.as_u64().unwrap() as usize, [0.0; 3])).collect();
    while let Some((i, from)) = todo.pop() {
        let n = &g["nodes"][i];
        let at = [0, 1, 2].map(|k| from[k] + n["translation"][k].as_f64().unwrap_or(0.0));
        todo.extend(n["children"].as_array().into_iter().flatten().map(|c| (c.as_u64().unwrap() as usize, at)));
        let Some(mesh) = n["mesh"].as_u64() else { continue };
        for p in g["meshes"][mesh as usize]["primitives"].as_array().into_iter().flatten() {
            let a = &g["accessors"][p["attributes"]["POSITION"].as_u64().unwrap() as usize];
            let v = |end: &str, k: usize| a[end][k].as_f64().unwrap() + at[k];
            s = [s[0].min(v("min", 0)), s[1].max(v("max", 0)), s[2].min(v("min", 2)), s[3].max(v("max", 2)), s[4].max(v("max", 1))];
        }
    }
    s
}

/// What a famous building stands on where the hill falls away under it: a stone foot in the shape of the old house, up to its floor.
fn add_foot(t: &mut Tiles, g: &Ground, shape: &geo::Polygon<f64>, floor: f64) {
    let stone = [0.50, 0.42, 0.30];
    let top = floor - 0.03;
    for c in triangles(shape) {
        let m = t.of(c[0], HOUSES);
        let had = m.v.len();
        m.tri([c[0][0], c[0][1], top], [c[1][0], c[1][1], top], [c[2][0], c[2][1], top]);
        if m.v.len() > had { m.uv.extend([[0.0, 0.3]; 3]) }
        m.paint(stone);
    }
    for (i, r) in rings(shape).iter().enumerate() {
        let turned = (osm::area(r) > 0.0) != (i == 0);
        for i in 0..r.len() {
            let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
            if turned { std::mem::swap(&mut a, &mut b) }
            let n = (dist(a, b) / 4.0).ceil().max(1.0);
            for k in 0..n as usize {
                let (u, v) = (mix(a, b, k as f64 / n), mix(a, b, (k + 1) as f64 / n));
                let (zu, zv) = (g.at(u).min(top) - 0.6, g.at(v).min(top) - 0.6);
                if zu.min(zv) > top - 0.61 { continue }
                let m = t.of(u, HOUSES);
                let c = [([u[0], u[1], zu], zu), ([v[0], v[1], zv], zv), ([v[0], v[1], top], top), ([u[0], u[1], top], top)];
                for q in [[0, 1, 2], [0, 2, 3]] {
                    let had = m.v.len();
                    m.tri(c[q[0]].0, c[q[1]].0, c[q[2]].0);
                    if m.v.len() > had { m.uv.extend(q.map(|k| [0.0, ((c[k].1 - top) / osm::FLOOR) as f32 + 0.3])) }
                }
                m.paint(stone);
            }
        }
    }
}

/// The files that say where the famous buildings stand.
const LISTS: [&str; 5] = ["landmarks.json", "skyline.json", "places.json", "seafront.json", "astra/target/east.json"];

/// Those that stand on level ground in every photo, whatever the height file says.
const FLAT: [&str; 6] = ["ParkBulvar", "CarpetMuseum", "SabunchuStation", "StationHall", "Carousel", "AbsheronHotel"];

/// The part of a house that a model takes counts as a house of its own, under this number and that of the house.
const PART: i64 = 9_200_000_000;
/// The houses whose place a model of the lists takes.
fn replaced(x: &serde_json::Value) -> Vec<i64> {
    let part = if x["takes"].is_array() { PART } else { 0 };
    x["replaces"].as_array().into_iter().flatten().filter_map(|i| i.as_i64()).map(|i| i + part).collect()
}
fn floor(b: &osm::Building) -> f64 { osm::area(&b.outer).abs() - b.holes.iter().map(|h| osm::area(h).abs()).sum::<f64>() }
/// Splits a house along the edge of `line`: what lies inside, and what stays outside and keeps the number, so the photos of its walls still belong to it.
fn share(b: &osm::Building, line: &[P]) -> [Vec<osm::Building>; 2] {
    let (all, cut) = (poly(&b.outer, &b.holes), poly(line, &[]));
    let to = |shapes: geo::MultiPolygon<f64>, id: i64| shapes.into_iter().map(|s| { let mut r = rings(&s); let outer = r.remove(0); osm::Building { id, outer, holes: r, height: b.height, sat: b.sat, flats: b.flats } }).filter(|b| floor(b) > 20.0).collect();
    [to(geo::BooleanOps::intersection(&all, &cut), b.id + PART), to(geo::BooleanOps::difference(&all, &cut), b.id)]
}
/// The part of `spots` inside the box `body` of a building that stands at `at` and looks towards `out`; then the same with the sign of its turn changed.
fn turned_right(at: P, out: P, body: [f64; 5], spots: &[P]) -> [f64; 2] {
    [out, [-out[0], out[1]]].map(|o| {
        let r = [-o[1], o[0]];
        spots.iter().filter(|p| { let d = [p[0] - at[0], p[1] - at[1]]; let (x, y) = (d[0] * r[0] + d[1] * r[1], d[0] * o[0] + d[1] * o[1]); x > body[0] && x < body[1] && y > body[2] && y < body[3] }).count() as f64 / spots.len().max(1) as f64
    })
}
/// A famous building, modelled by hand. It takes the place of one or more houses of the map, or of a piece of one.
struct Landmark { name: String, model: String, file: String, clear: f64, at: P, out: P, z: f64, replaces: Vec<i64>, part_of: i64, width: f64, size: [f64; 5], body: [f64; 5], /// Its height is known from photos.
    measured: bool }
impl Landmark {
    fn read(path: &str, f: &Frame, g: &Ground) -> Vec<Landmark> {
        let doc: serde_json::Value = serde_json::from_slice(&std::fs::read(path).expect("read landmarks")).expect("landmarks as JSON");
        // The models lie beside their list; the first ones (art/astra) one folder up.
        let home = std::path::Path::new(path).parent().unwrap();
        let home = if home.ends_with("target") { home.parent().unwrap() } else { home };
        doc.as_array().expect("a list of landmarks").iter().map(|x| {
            let at = f.to_m(x["lat"].as_f64().unwrap(), x["lon"].as_f64().unwrap());
            let turn = x["turn"].as_f64().unwrap().to_radians();
            let part_of = x["partial_way"].as_i64().unwrap_or(0);
            // Houses that look the same share one model.
            let model = x["model"].as_str().unwrap_or(x["name"].as_str().unwrap()).to_string();
            // A famous building (tools/heroes.zsh) may never have had a first model here.
            let (first, hero) = (home.join(format!("{model}.glb")), home.join(format!("../heroes/{model}.glb")));
            let file = if first.exists() { first } else { hero.clone() };
            let size = size_of(&file);
            // The one that stands in the game: it may be wider than our first model, with steps of its own.
            let body = if hero.exists() { size_of(&hero) } else { size };
            let turned = |x: f64, y: f64| { let (o, r) = ([turn.sin(), turn.cos()], [-turn.cos(), turn.sin()]); [at[0] + r[0] * x + o[0] * y, at[1] + r[1] * x + o[1] * y] };
            // A whole building has its door at the street in front of it, `add_foot` closes what stays open below. A gate stands on the road.
            // `z`: how high it stands, where that was measured from photos.
            let z = if let Some(z) = x["z"].as_f64() { z } else if part_of != 0 { g.at(at) } else { (-4..=4).map(|i| { let w = (size[1] - size[0]).min(24.0); g.at(turned((size[0] + size[1]) / 2.0 + w * i as f64 / 10.0, size[3] + 0.5)).max(g.sea_level) }).fold(f64::MIN, f64::max) };
            Landmark { size, body, measured: x["z"].as_f64().is_some(), model, file: file.to_string_lossy().into_owned(), name: x["name"].as_str().unwrap().to_string(), clear: x["clear_m"].as_f64().unwrap_or(0.0), at, out: [turn.sin(), turn.cos()], z, part_of, width: x["cut_width_m"].as_f64().unwrap_or(0.0),
                replaces: replaced(x) }
        }).collect()
    }
    fn right(&self) -> P { [-self.out[1], self.out[0]] }
    /// The corners of the box the model fills on the map.
    fn foot(&self) -> Vec<P> {
        let (r, o, b) = (self.right(), self.out, self.body);
        [(b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3])].map(|(x, y)| [self.at[0] + r[0] * x + o[0] * y, self.at[1] + r[1] * x + o[1] * y]).to_vec()
    }
    /// The spot lies on the model or in one of its corners.
    fn holds(&self, p: P) -> bool {
        let (d, r, b) = ([p[0] - self.at[0], p[1] - self.at[1]], self.right(), self.body);
        let (x, y) = (d[0] * r[0] + d[1] * r[1], d[0] * self.out[0] + d[1] * self.out[1]);
        (b[0]..=b[1]).contains(&x) && (b[2]..=b[3]).contains(&y)
    }
    /// The piece of the old house that has to go.
    fn hole(&self) -> geo::Polygon<f64> {
        let (r, o, w, d) = (self.right(), self.out, self.width / 2.0, 7.0);
        poly(&[(-w, -d), (w, -d), (w, d), (-w, d)].map(|(x, y)| [self.at[0] + r[0] * x + o[0] * y, self.at[1] + r[1] * x + o[1] * y]), &[])
    }
}

/// A house: flat roof and walls. The walls wear the far picture of kit `k`: four windows wide and four floors high, so 1 in the picture is
/// that much of the wall. `first`: where the first upper floor begins. `under`: the house hangs over a street and is seen from below.
fn add_house(t: &mut Tiles, shape: &geo::Polygon<f64>, foot: f64, top: f64, first: f64, k: usize, kit: &kit::Kit, under: bool, (shade, roof): ([f32; 3], [f32; 3]), cuts: &[own::Cut]) -> bool {
    let (r, flat) = (rings(shape), triangles(shape));
    if flat.is_empty() { return false }
    let m = t.of(r[0][0], ROOFS);
    for [a, b, c] in flat {
        m.tri([a[0], a[1], top], [b[0], b[1], top], [c[0], c[1], top]);
        if under { m.tri([a[0], a[1], foot], [c[0], c[1], foot], [b[0], b[1], foot]) }
    }
    m.paint(roof);
    let m = t.of(r[0][0], WALLS_AT + k);
    for (k, r) in r.iter().enumerate() {
        // Walls face away from the house: outer ring against the clock, holes with it.
        let along = (osm::area(r) > 0.0) == (k == 0);
        for i in 0..r.len() {
            let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
            if !along { std::mem::swap(&mut a, &mut b) }
            let long = dist(a, b);
            // A short wall shows the plain edge between two windows. Every wall starts at another window.
            let u0 = (chance(a, 22) * 4.0).floor() / 4.0;
            let u1 = u0 + if long < 1.6 { 0.02 } else { (long / kit.bay()).round().max(1.0) / 4.0 };
            let v = |z: f64| ((z - first) / kit.floor() / 4.0) as f32;
            let (u0, u1) = (u0 as f32, u1 as f32);
            // Open where the photographed wall before it lies back.
            let open: Vec<[f64; 4]> = cuts.iter().filter_map(|c| { let [x0, x1] = c.on(a, b)?; Some([x0.max(0.0), x1.min(long), c.z0.max(foot), c.z1.min(top)]) }).filter(|c| c[2] < c[3]).collect();
            let grid = |ends: [f64; 2], at: [usize; 2]| { let mut all: Vec<f64> = ends.into_iter().chain(open.iter().flat_map(|c| at.map(|k| c[k]))).collect(); all.sort_by(f64::total_cmp); all.dedup_by(|p, q| (*p - *q).abs() < 1e-3); all };
            let (xs, zs) = (grid([0.0, long], [0, 1]), grid([foot, top], [2, 3]));
            for (x, z) in xs.windows(2).flat_map(|x| zs.windows(2).map(move |z| (x, z))) {
            let (at, up) = ((x[0] + x[1]) / 2.0, (z[0] + z[1]) / 2.0);
            if open.iter().any(|c| at > c[0] && at < c[1] && up > c[2] && up < c[3]) { continue }
            let (foot, top) = (z[0], z[1]);
            let (u0, u1) = (u0 + (u1 - u0) * (x[0] / long) as f32, u0 + (u1 - u0) * (x[1] / long) as f32);
            let (a, b) = (mix(a, b, x[0] / long), mix(a, b, x[1] / long));
            for (tri, uv) in [([(a, foot), (b, foot), (b, top)], [[u0, v(foot)], [u1, v(foot)], [u1, v(top)]]), ([(a, foot), (b, top), (a, top)], [[u0, v(foot)], [u1, v(top)], [u0, v(top)]])] {
                let had = m.v.len();
                let [x, y, z] = tri.map(|(p, z)| [p[0], p[1], z]);
                m.tri(x, y, z);
                if m.v.len() > had { m.uv.extend(uv) }
            }
            }
        }
    }
    m.paint(shade);
    true
}

/// Good legal way by car between two places: short, but not through back lanes. Gives metres and the points on the way.
fn route(m: &Map, net: &Net, from: P, to: P) -> Option<(f64, Vec<usize>)> {
    let mut next = vec![vec![]; net.p.len()];
    for (r, l) in m.roads.iter().zip(&net.roads) { for s in l.windows(2) {
        // Back lanes run through yards and under houses: a driver takes a normal street when it is not much longer.
        let slow = match r.kind.as_str() { "service" => 4.0, "living_street" => 2.0, "residential" => 1.2, _ => 1.0 };
        let d = (dist(net.p[s[0]], net.p[s[1]]) * 1000.0 * slow) as u64;
        if r.dir >= 0 { next[s[0]].push((s[1], d)) }
        if r.dir <= 0 { next[s[1]].push((s[0], d)) }
    } }
    // A place in the middle of an estate lies on a yard way: that counts when no street is within 60 m more.
    let all: Vec<(usize, f64)> = m.roads.iter().zip(&net.roads).flat_map(|(r, l)| { let far = if r.kind == "service" { 60.0 } else { 0.0 }; l.iter().map(move |i| (*i, far)) }).collect();
    let near = |p: P| all.iter().min_by(|a, b| (dist(net.p[a.0], p) + a.1).total_cmp(&(dist(net.p[b.0], p) + b.1))).unwrap().0;
    let (a, b) = (near(from), near(to));
    let (mut best, mut prev, mut q) = (vec![u64::MAX; net.p.len()], vec![usize::MAX; net.p.len()], BinaryHeap::from([Reverse((0u64, a))]));
    best[a] = 0;
    while let Some(Reverse((d, i))) = q.pop() {
        if i == b { break }
        if d > best[i] { continue }
        for &(k, s) in &next[i] { if d + s < best[k] { best[k] = d + s; prev[k] = i; q.push(Reverse((d + s, k))) } }
    }
    if best[b] == u64::MAX { return None }
    let mut path = vec![b];
    while *path.last().unwrap() != a { path.push(prev[*path.last().unwrap()]) }
    path.reverse();
    Some((path.windows(2).map(|s| dist(net.p[s[0]], net.p[s[1]])).sum(), path))
}

/// Streets with shops on the ground floor.
fn trading(r: &osm::Road) -> bool { !matches!(r.kind.as_str(), "service" | "living_street" | "residential") || r.name == "Nizami Street" }

/// Area seen from above. Kerbs stand upright, so they count as nothing.
fn flat_area(m: &Mesh) -> f64 {
    m.i.chunks(3).map(|c| { let p = [0, 1, 2].map(|k| { let v = m.v[c[k] as usize]; [v[0] as f64, v[1] as f64] }); osm::area(&p) }).sum()
}

/// The first box with the strip to the airport beside it, or only the small first map.
fn whole_map(core: bool) -> (Frame, region::Region) {
    let mut f = Frame::new(if core { osm::CORE } else { BOX });
    let region = Ground::tiles(&f, &if core { vec![] } else { [&region::AIRPORT[..], &region::XOCASAN[..]].concat() });
    if !region.plain() { f.more = Some(region.clone()) }
    (f, region)
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.len() < 4 { eprintln!("citygen <map.json.gz> <heights.tif> <output folder> [extra houses.json.gz] [landmarks.json ...]"); std::process::exit(2) }
    let out = std::path::Path::new(&a[3]);
    std::fs::create_dir_all(out).expect("make output folder");
    let (f, region) = whole_map(std::env::var("BAKU_MAP").is_ok_and(|v| v == "core"));
    let later = |end: &'static str| a.iter().skip(5).filter(move |p| p.contains(end)).map(String::as_str);
    let steps = floors::read(later("-floors.json"), &f);
    let mut m = osm::read(&std::iter::once(&a[1][..]).chain(later("/osm-more-")).collect::<Vec<_>>(), &f, &steps.gone);
    // Houses of our own list that the map does not know bring their outline along, so they get a foot and nothing else stands in them.
    let ours: Vec<serde_json::Value> = a.iter().skip(5).filter(|p| p.ends_with("places.json")).flat_map(|p| serde_json::from_slice::<Vec<serde_json::Value>>(&std::fs::read(p).expect("read places")).unwrap_or_default()).collect();
    let taken: Vec<i64> = ours.iter().flat_map(|x| x["replaces"].as_array().into_iter().flatten()).filter_map(|v| v.as_i64()).collect();
    for x in &ours {
        let Some(line) = x["outline"].as_array() else { continue };
        let outer: Vec<P> = line.iter().map(|q| f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect();
        // The map may know the place after all, as a plain house under another number: then ours stands there alone.
        // Not when one of ours takes its place already: two of ours can share one house of the map.
        let shape = poly(&outer, &[]);
        m.buildings.retain(|b| {
            let twice = b.id < 9_000_000_000 && !taken.contains(&b.id) && dist(b.outer[0], outer[0]) < 500.0
                && geo::Area::unsigned_area(&geo::BooleanOps::intersection(&shape, &poly(&b.outer, &b.holes))) > 0.4 * geo::Area::unsigned_area(&shape);
            if twice { println!("house {} of the map goes, {} stands there", b.id, x["name"].as_str().unwrap_or("")) }
            !twice
        });
        m.buildings.push(osm::Building { id: x["replaces"][0].as_i64().expect("an outline needs a number in `replaces`"), outer, holes: vec![], height: Some(10.0), sat: None, flats: false });
    }
    // A model that takes only a part of a house: `takes` is the ground it needs, the rest of that house stays as it is.
    for x in a.iter().skip(5).filter(|p| LISTS.iter().any(|n| p.ends_with(n))).flat_map(|p| serde_json::from_slice::<Vec<serde_json::Value>>(&std::fs::read(p).expect("read places")).unwrap_or_default()) {
        let Some(line) = x["takes"].as_array() else { continue };
        let line: Vec<P> = line.iter().map(|q| f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect();
        let (whole, name) = (x["replaces"][0].as_i64().expect("`takes` needs a number in `replaces`"), x["name"].as_str().unwrap_or(""));
        let Some(i) = m.buildings.iter().position(|b| b.id == whole) else { println!("FAIL {name} takes a part of house {whole}, which the map does not have"); continue };
        let [part, rest] = share(&m.buildings[i], &line);
        println!("{name} takes {:.0} m2 of house {whole}, {:.0} m2 stay", part.iter().map(floor).sum::<f64>(), rest.iter().map(floor).sum::<f64>());
        m.buildings.remove(i);
        m.buildings.extend(part);
        m.buildings.extend(rest);
    }
    // And the ones that are read from photos like all others: mapdata/fronts/missing.json.
    for x in a.iter().skip(5).filter(|p| p.ends_with("mapdata/fronts")).flat_map(|p| std::fs::read(format!("{p}/missing.json")).map(|b| serde_json::from_slice::<Vec<serde_json::Value>>(&b).expect("missing.json")).unwrap_or_default()) {
        let outer = x["outline"].as_array().expect("an outline").iter().map(|q| f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect();
        m.buildings.push(osm::Building { id: x["number"].as_i64().expect("a number"), outer, holes: vec![], height: x["height"].as_f64(), sat: None, flats: false });
    }
    // Yards we know piece by piece bring a things.json: its ground and walls go into the map here, the loose things are put down later.
    let yards: Vec<serde_json::Value> = a.iter().skip(5).filter(|p| p.ends_with("things.json")).map(|p| {
        let mut y: serde_json::Value = serde_json::from_slice(&std::fs::read(p).unwrap_or_else(|e| panic!("{p}: {e}"))).unwrap_or_else(|e| panic!("{p}: {e}"));
        // The maker of a famous building drew the ground round it from photographs: that wins over the lawns of the map.
        if p.contains("mapdata/heroes/") { for x in y["areas"].as_array_mut().into_iter().flatten() { x["maker"] = json!(true); if x["kind"] != "lawn" { x["over"] = json!(true) } }
            // A tree in a raised court of the building stands on the building: `up` is its height above the model's zero.
            let of = y["model"].clone();
            for x in y["trees"].as_array_mut().into_iter().flatten().filter(|x| x["up"].is_number()) { x["of"] = of.clone() }
        }
        y
    }).collect();
    let spot = |v: &serde_json::Value| f.to_m(v["lat"].as_f64().expect("lat"), v["lon"].as_f64().expect("lon"));
    let line = |v: &serde_json::Value| -> Vec<P> { v.as_array().into_iter().flatten().map(|q| f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect() };
    let every = |k: &'static str| yards.iter().flat_map(move |y| y[k].as_array().into_iter().flatten());
    for x in every("areas") { match x["kind"].as_str().unwrap_or("") { "lawn" => m.greens.push(line(&x["outline"])), "paving" | "playground" | "sport" => m.squares.push(line(&x["outline"])), _ => () } }
    // A big fountain that the older data of the map does not have yet brings its own basin.
    if let Some(b) = std::env::args().find(|p| p.contains("art/spans")).and_then(|p| std::fs::read(format!("{p}/../../mapdata/fountains.json")).ok()) {
        for x in serde_json::from_slice::<serde_json::Value>(&b).unwrap().as_array().unwrap().iter().filter(|x| x["outline"].is_array()) {
            let ring = line(&x["outline"]);
            let c = [0, 1].map(|k| ring.iter().map(|p| p[k]).sum::<f64>() / ring.len() as f64);
            if !m.water.iter().any(|w| osm::inside(c, w)) { m.water.push(ring) }
        }
    }
    let monuments = std::env::args().skip(1).find(|p| p.contains("art/spans")).map_or(vec![], |p| monuments::read(&p, &|lat, lon| f.to_m(lat, lon)));
    // A fountain built after a photo has its own basin: the water of the map would lie round it on the ground.
    let wet = m.water.len();
    m.water.retain(|w| { let size = osm::area(w).abs(); let c = [0, 1].map(|k| w.iter().map(|p| p[k]).sum::<f64>() / w.len() as f64); !monuments.iter().any(|k| !k.guess && k.basin(c, size)) });
    println!("water of the map: {} basins belong to fountains built after photos", wet - m.water.len());
    let lawns_drawn: Vec<Vec<P>> = every("areas").filter(|x| x["kind"] == "lawn" && x["maker"] == true).map(|x| line(&x["outline"])).collect();
    for x in every("walls") { m.walls.push((line(&x["line"]), if x["kind"].as_str().is_some_and(|k| k.contains("iron")) { "fence" } else { "wall" }.to_string(), 0)) }
    let new = a.get(4).map_or(0, |p| osm::add_houses(p, &Frame::new(osm::CORE), None, -90_000, &mut m));
    // Every later list has its own hundred thousand numbers, in the order of the files.
    let new = later("/houses-more-").zip(1..).fold(new, |n, (p, k)| n + osm::add_houses(p, &f, Some(&Frame::new(osm::CORE)), -100_000 * k, &mut m));
    let known_houses: Vec<(Vec<P>, f64)> = m.buildings.iter().map(|b| (b.outer.clone(), b.height.or(b.sat).unwrap_or(0.0))).collect();
    // Houses that photos do not show: race stands and tents on the map, a parked lorry the computer took for a house. After all lists, so any number can be named.
    let not_there: Vec<i64> = every("gone").filter_map(|x| x.as_i64()).collect();
    m.buildings.retain(|b| !not_there.contains(&b.id));
    m.walls.retain(|w| !not_there.contains(&w.2));
    let spans = a.iter().skip(5).find(|p| p.contains("art/spans")).map_or_else(spans::Kit::default, |p| spans::Kit::read(p, &|lat, lon| f.to_m(lat, lon)));
    // Walls beside roads with stones of their own take the place of the plain ones on the same line.
    let on_table = |p: P| spans.walls.iter().any(|w| w.1.windows(2).any(|s| to_wall(p, s[0], s[1]) < 1.5));
    m.walls.retain(|w| !(w.1 != "city_wall" && w.0.windows(2).all(|s| on_table(mix(s[0], s[1], 0.5)))));
    for (kind, l) in &spans.walls { m.walls.push((l.clone(), format!("road:{kind}"), 0)) }
    // Round a famous building we know from photographs what stands there: houses a computer found from above (their numbers are below zero) go, whatever their number is today.
    let known_ground: Vec<Vec<P>> = every("clear").map(|x| line(&x["outline"])).collect();
    let before = m.buildings.len();
    m.buildings.retain(|b| b.id >= 0 || !known_ground.iter().any(|q| osm::inside(osm::middle(&b.outer), q)));
    if !known_ground.is_empty() { println!("{} found houses go, photographs show none there", before - m.buildings.len()) }
    let named = |end: &str| a.iter().skip(5).find(|p| p.contains(end));
    let readings = named("mapdata/fronts").map(|p| own::Own::read(p, &format!("{}/..", named("art/fronts").expect("the folder with the front kits"))));
    // A computer found houses in old pictures from above. Where the map has a park or a lawn now, the low ones were torn down for it. One that a photo of
    // the last years shows, or that is tall, stays. Woods stay out of this: their outlines run around whole rows of real houses.
    let lawns: Vec<(P, P, usize)> = m.greens.iter().enumerate().filter(|(i, _)| m.leafy.get(*i).is_none_or(|l| *l < 0.4)).map(|(i, r)| { let e = osm::ends(r); (e.0, e.1, i) }).collect();
    let mut torn: HashMap<usize, usize> = HashMap::new();
    let greens = &m.greens;
    m.buildings.retain(|b| {
        if b.id >= 0 || b.sat.is_some_and(|h| h >= 12.0) || readings.as_ref().is_some_and(|o| o.stands.contains(&b.id)) { return true }
        let c = osm::middle(&b.outer);
        let Some(q) = lawns.iter().find(|(lo, hi, i)| c[0] > lo[0] && c[0] < hi[0] && c[1] > lo[1] && c[1] < hi[1] && osm::inside(c, &greens[*i])) else { return true };
        *torn.entry(q.2).or_default() += 1;
        false
    });
    println!("{} found houses go, a park or a lawn is there now", torn.values().sum::<usize>());
    if std::env::var("TORN").is_ok() { for (i, n) in &torn { let c = osm::middle(&m.greens[*i]); println!("TORN {n} {:.0} {:.0} {:.0} {:?}", c[0], c[1], osm::area(&m.greens[*i]).abs(), m.leafy.get(*i)) } }
    // Photographs show no tree and no hedge there, apart from those the list itself names.
    let bare: Vec<Vec<P>> = every("no_trees").map(|x| line(&x["outline"])).collect();
    let is_bare = |p: P| bare.iter().any(|q| osm::inside(p, q));
    let before = m.trees.len();
    m.trees.retain(|p| !is_bare(*p));
    if !bare.is_empty() { println!("{} trees of the map go, photographs show none there", before - m.trees.len()) }
    let no_street: Vec<i64> = every("gone_streets").filter_map(|x| x.as_i64()).collect();
    m.roads.retain(|r| !no_street.contains(&r.id));
    println!("{} short ways through houses stay on the ground", osm::passages(&mut m));
    m.asphalt = every("areas").filter(|x| x["kind"] == "asphalt").map(|x| line(&x["outline"])).collect();
    m.paved = every("areas").filter(|x| x["kind"] == "plaza").filter_map(|x| Some((line(&x["outline"]), looks::PAVES.iter().position(|q| Some(*q) == x["paving"].as_str())?))).collect();
    m.tints = every("areas").filter(|x| x["rgb"].is_array()).map(|x| (line(&x["outline"]), [0, 1, 2].map(|k| x["rgb"][k].as_f64().expect("rgb: three numbers")))).collect();
    // The Old City is what lies inside its walls.
    let old_town: Vec<P> = { use geo::ConvexHull; let all: Vec<geo::Point<f64>> = m.buildings.iter().filter(|b| OLD_WALL.contains(&b.id)).flat_map(|b| b.outer.iter().copied()).chain(SEA_SIDE.iter().map(|q| f.to_m(q.0, q.1))).map(|p| geo::Point::new(p[0], p[1])).collect();
        geo::MultiPoint(all).convex_hull().exterior().points().map(|p| [p.x(), p.y()]).collect() };
    // A famous building stays as it is, all others give way to a street that needs the room.
    let fame: std::collections::HashSet<i64> = a.iter().skip(5).filter(|p| LISTS.iter().any(|n| p.ends_with(n))).flat_map(|p| serde_json::from_slice::<Vec<serde_json::Value>>(&std::fs::read(p).expect("read landmarks")).expect("landmarks as JSON"))
        .flat_map(|x| replaced(&x)).chain(OLD_WALL).collect();
    let house_walls = widths::Walls::new(&m, &|id| fame.contains(&id));
    let in_lanes = |p: P| osm::inside(p, &old_town);
    let narrower = widths::fit(&mut m, &house_walls, &in_lanes);
    // The stairs down under a street have their places: there the street stays where it is.
    let ways = std::env::args().skip(5).find(|p| p.contains("art/spans")).map_or(under::Ways::default(), |p| under::read(&p, &|lat, lon| f.to_m(lat, lon)));
    let mouths: Vec<P> = ways.nets.iter().flat_map(|n| n.mouths.iter().map(|m| m.at)).collect();
    let held = |p: P| mouths.iter().any(|q| dist(*q, p) < 28.0);
    let soft = twins::straighten(&mut m, &held);
    println!("big roads laid out anew: {:.0} km with soft bends, {} stretches of two halves with one line between them, {:.0} km; 95 of 100 points went less than {:.2} m, the furthest {:.2} m", soft.roads / 1000.0, soft.pairs, soft.pair_metres / 1000.0, soft.nearly, soft.most);
    let halves_apart = part_halves(&mut m);
    // Wide in both directions: as wide as a square of 44 m, or 100 x 28 m.
    let wide_roofs: Vec<(i64, &[P])> = m.buildings.iter().filter(|b| {
        let round: f64 = b.outer.iter().zip(b.outer.iter().cycle().skip(1)).map(|(p, q)| dist(*p, *q)).sum();
        osm::area(&b.outer).abs() / (round / 2.0) > 22.0
    }).map(|b| (b.id, b.outer.as_slice())).collect();
    // One height file for each degree from west to east.
    let dem = ground::Dem::read(&std::iter::once(&a[2][..]).chain(later("/srtm-")).collect::<Vec<_>>());
    let mut g = Ground::build(&f, &dem, &region, &m.coast, f.to_m(IN_THE_SEA.0, IN_THE_SEA.1), &wide_roofs, &airport::fields(&m));
    let keep: Vec<Vec<P>> = a.iter().skip(5).filter(|p| LISTS.iter().any(|n| p.ends_with(n))).flat_map(|p| Landmark::read(p, &f, &g)).filter(|k| k.measured && f.holds(k.at)).map(|k| k.foot()).collect();
    if std::env::var("RULER").is_ok() { ruler::survey(&g, &m); ruler::press(&mut g, &m, &keep); ruler::drain(&mut g, &m, &keep); ruler::survey(&g, &m); return }
    ruler::press(&mut g, &m, &keep);
    ruler::drain(&mut g, &m, &keep);
    let floors: Vec<(Vec<P>, f64)> = a.iter().skip(5).filter(|p| LISTS.iter().any(|n| p.ends_with(n))).flat_map(|p| Landmark::read(p, &f, &g)).filter(|k| FLAT.contains(&k.name.as_str()) && f.holds(k.at)).map(|k| (k.foot(), k.z)).collect();
    ruler::terrace(&mut g, &floors);
    let (spots, most) = steps.lay(&mut g);
    if spots > 0 { println!("{spots} spots of ground went under the floors of a model or up to its walls, {most:.1} m at most") }
    come_down(&mut m, &region);
    let mut net = build_net(&m, &g);
    let from_photos = lights::from_photos(&a.iter().skip(5).filter(|p| p.contains("mapillary-things")).flat_map(|p| things::read(p, &f)).collect::<Vec<_>>(), &m, &net);
    m.signals.extend(&from_photos);
    // The files after the houses say by their name what they are.
    let extra = |end: &str| a.iter().skip(5).find(|p| p.contains(end));
    let mut wide: Vec<Vec<f64>> = m.roads.iter().zip(&net.roads).map(|(r, l)| vec![r.width / 2.0; l.len()]).collect();
    widths::ease(&m, &net, &mut wide, &house_walls, &in_lanes);
    // Where photos show the street from above, its kerbs go to their true places.
    let photo = extra("mapdata/roads").map_or_else(|| real::Real::read("", &m, &net), |p| real::Real::read(p, &m, &net));
    let (kerbs, moved) = photo.fit(&m, &mut net, &mut wide);
    let asides = widths::aside(&m, &mut net, &wide, &house_walls, &in_lanes);
    let (went, stay): (Vec<_>, Vec<_>) = asides.iter().partition(|x| x.why.is_none());
    println!("streets that went aside for the flyover or the way down beside them: {} stretches, {:.0} m; {} had to stay", went.len(), went.iter().map(|x| x.long).sum::<f64>(), stay.len());
    let name = |r: usize| format!("'{}' ({})", m.roads[r].name, m.roads[r].kind);
    for x in &went { println!("  aside {:.1} m over {:.0} m at {:.0},{:.0}: {} from {}", x.by, x.long, x.at[0], x.at[1], name(x.road), name(x.from)) }
    for x in &stay { println!("  not aside, {} in the way, {:.1} m short at {:.0},{:.0}: {} from {}", x.why.unwrap_or(""), x.by, x.at[0], x.at[1], name(x.road), name(x.from)) }
    let parted = widths::apart(&m, &net, &mut wide, &in_lanes);
    println!("streets side by side: narrower at {parted} points, so that each is asphalt of its own");
    widths::ease(&m, &net, &mut wide, &house_walls, &in_lanes);
    twins::soft_widths(&m, &net, &mut wide);
    // A big road may have got narrower than the street that goes on from it: once more as wide as each other where they meet.
    widths::ease(&m, &net, &mut wide, &house_walls, &in_lanes);
    let done = twins::settle(&m, &mut net, &wide, &held);
    println!("halves of big roads: {} stretches lie along one line again after that, {:.0} km; 95 of 100 points went less than {:.2} m, the furthest {:.2} m", done.pairs, done.pair_metres / 1000.0, done.nearly, done.most);
    // No more lanes than fit where the street is narrow for a while.
    for (r, w) in m.roads.iter_mut().zip(&wide) {
        let mut all = w.clone();
        all.sort_by(f64::total_cmp);
        if let Some(w) = all.get(all.len() / 5) { r.lanes = widths::lanes(r, 2.0 * w + 0.01) }
    }
    // STREETS=<file>: only how the streets lie, for the road check (`roads streets <file>`), in half a minute.
    if let Ok(file) = std::env::var("STREETS") {
        let all: Vec<serde_json::Value> = m.roads.iter().zip(&net.roads).zip(&wide).map(|((r, l), w)| json!({"half": w, "name": r.name, "kind": r.kind, "lanes": r.lanes, "one_way": r.dir, "line": l.iter().map(|i| [net.p[*i][0], net.p[*i][1], 0.0]).collect::<Vec<_>>()})).collect();
        std::fs::write(file, serde_json::to_vec(&json!({ "streets": all })).unwrap()).expect("write the streets");
        return
    }
    let (net, wide) = (net, wide);
    let mut big_roads = bigroads::Big::read(extra("bigroads.json").expect("bigroads.json"), &m, &net, &wide);
    let mut segs = vec![];
    for (r, l) in m.roads.iter().zip(&net.roads) { for s in l.windows(2) { segs.push((net.p[s[0]], net.p[s[1]], net.z[s[0]], net.z[s[1]], r.width / 2.0)) } }
    g.press(&segs);
    let near: Vec<(P, f64)> = m.roads.iter().zip(&net.roads).flat_map(|(r, l)| l.iter().map(|i| (net.p[*i], r.width / 2.0)).collect::<Vec<_>>()).collect();
    g.iron(&near, 10);
    let own: Vec<(P, f64, f64)> = m.roads.iter().zip(&net.roads).flat_map(|(r, l)| l.iter().map(|i| (net.p[*i], net.z[*i], r.width / 2.0)).collect::<Vec<_>>()).collect();
    if std::env::var("STEEP").is_ok() { steep(&m, &net, &g) }
    g.hold(&own);
    if std::env::var("STEEP").is_ok() { steep(&m, &net, &g) }
    // Streets that leave the ground count only near their foot: what they pass over or under is not theirs.
    // Twice: laying them flat moves the heights a little where streets meet.
    for round in 0..2 {
        let mut z: Vec<f64> = net.p.iter().map(|p| g.at(*p)).collect();
        relax(&m, &net.p, &net.roads, &g.region, &mut z, 600);
        let mut low: Vec<Vec<(P, f64, f64)>> = vec![vec![]];
        for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(&wide) {
            for (i, w) in l.iter().zip(w) { if net.up[*i].abs() < 1.5 { low.last_mut().expect("a street").push((net.p[*i], z[*i], w.max(r.width / 2.0))) } else { low.push(vec![]) } }
            low.push(vec![]);
        }
        low.retain(|l| l.len() > 1);
        g.level(&low);
        // A square of the ground is 4 m wide: a last pass takes the edges between them out of the lanes, and is too short to bring the hill back in.
        g.polish(&near, 5);
        // But not too short to bring in the other half of a motorway, some metres higher or lower on the hill: so at the end all lanes are weighed against each other.
        if round == 1 {
            let t = tracks(&m, &net, &wide, &z, false);
            fit::fit(&mut g, &t, &[]);
            // The lanes are done. What lies beside them gets a second turn that no longer moves them.
            let lanes: Vec<fit::Track> = t.into_iter().filter(|t| t.lanes).collect();
            fit::fit(&mut g, &tracks(&m, &net, &wide, &z, true), &lanes);
            println!("the ground under {} lines of wheels was worked out at once", lanes.len());
        }
    }
    let (fit_now, most) = ways.level_out(&mut g, &|_| surface::KERB, &|_| false);
    println!("stairs under the street: the ground went up or down round {} nets of them, {most:.2} m at most; {} more do not fit all the same", fit_now[0], fit_now[1]);
    let mut net = net;
    // The ramps were worked out for the streets' own heights. Now the ground is what it stays, so they start from it: else hill and ramp together got steeper than either may.
    net.z = net.p.iter().map(|p| g.at(*p)).collect();
    let mut half = vec![0f64; net.p.len()];
    for (l, w) in net.roads.iter().zip(&wide) { for (i, w) in l.iter().zip(w) { half[*i] = half[*i].max(*w) } }
    let one = widths::one_height(&m, &net, &in_lanes);
    let many = one.len();
    let (one, clash) = widths::choose(&m, &net, &wide, &half, one);
    println!("two streets with no room for a wall between them get one height where it helps: {} of {many} pairs of points; one stood in the lanes of the other at {} points, now at {} (at {} with all pairs)", one.len(), clash[0], clash[2], clash[1]);
    net.up = level::heights(&m.roads, &net, &half, &one);
    let bent = level::straighten(&m.roads, &mut net, &g, &half, &one);
    println!("bridges: a point lies off the line between its neighbours by {:.1} cm (middle of all) and {:.1} cm (worst hundredth), before {:.1} and {:.1}", bent[2] * 100.0, bent[3] * 100.0, bent[0] * 100.0, bent[1] * 100.0);
    let (many, most) = level::join(&m.roads, &mut net, &wide);
    println!("slip roads on bridges and in cuts: {many} ends lie on the asphalt of their big road, a point moved {most:.2} m at most");
    let net = net;
    // STEEP=1: only says how well the ground follows the streets, in seconds instead of minutes.
    if let Ok(v) = std::env::var("STEEP") { steep(&m, &net, &g); if v != "2" { felt(&m, &net, &wide, &g); return } }

    let (cols, rows) = (((g.nx - 1) as f64 * CELL / TILE) as usize, ((g.ny - 1) as f64 * CELL / TILE) as usize);
    let mut t = Tiles { cols, rows, x0: g.x0, y0: g.y0, t: (0..cols * rows).map(|_| (0..SHAPES).map(|_| Mesh::default()).collect()).collect(), region: (!region.plain()).then(|| region.clone()) };
    let (mut skin, mut clear) = (Skin::default(), Layer::default());
    let mut plan = level::Plan::default();
    plan.dress = !spans.is_empty();
    let looks = looks::Looks::read(extra("streets.json").expect("streets.json"), &f);
    plan_roads(&m, &net, &g, &wide, &looks, &photo, &mut skin, &mut clear, &mut plan, f.to_m(OLD_TOWN.0, OLD_TOWN.1), &old_town, &big_roads, &|p| f.first(p));
    let (corners, area) = corners::lay(&m, &net, &wide, &mut skin, &|p| osm::inside(p, &old_town), &|r, p| (pavement(&m.roads[r]) > 0.0 && !big_roads.bare(r)).then(|| looks.of(&m.roads[r], p).pave));
    println!("{corners} corners where streets meet run in a curve, {:.1} hectares of asphalt", area / 1e4);
    let ramps = m.roads.iter().filter(|r| r.ramp).count();
    println!("{ramps} ramps of motorways, nobody walks beside them");
    if !region.plain() { assert!(ramps > 50, "the ramps are not known as ramps, and get pavements") }
    for p in m.greens.iter().chain(&m.lawns) { skin.grass.add(poly(p, &[])) }
    for p in plan.lids() { skin.grass.add(p) }
    // SPANS=<file>: only the roads that leave the ground, in seconds: what stands round the places of SPANS_AT (x,y,metres;...), for a look at them.
    if let Ok(file) = std::env::var("SPANS") { spans_only(&file, &mut t, &g, &net, &mut plan, &spans, &skin); return }
    airport::lay(&mut skin, &m);
    let beds = photo.beds();
    println!("{} strips of grass and earth along the streets, as photographed", beds.len());
    for (p, green) in &beds { skin.bed.add(poly(p, &[])); if *green { skin.grass.add(poly(p, &[])) } }
    let above = sky::trees(extra("source/trees-").expect("mapdata/source/trees-*.bin.gz"));
    let green = sky::Green::read(extra("source/green-").expect("mapdata/source/green-*.bin.gz"));
    // Where a photograph shows the paving of a square, that counts.
    let shown: Vec<Vec<P>> = every("areas").filter(|x| x["kind"] == "plaza" || x["kind"] == "asphalt").map(|x| line(&x["outline"])).collect();
    let planted = strips::between(&m, &net, &wide, &above, &green, &|p| big_roads.verge(p) || osm::inside(p, &old_town) || shown.iter().any(|q| osm::inside(p, q)));
    println!("between roads: {} strips are planted, {:.1} hectares, {:.0} % of it grass", planted.len(), planted.iter().map(|q| osm::area(&q.0).abs()).sum::<f64>() / 1e4, 100.0 * planted.iter().filter(|q| q.1).count() as f64 / planted.len().max(1) as f64);
    // STRIPS=<file>: only these, for a look at them.
    if let Ok(file) = std::env::var("STRIPS") { std::fs::write(file, planted.iter().map(|(q, g)| format!("{} {}\n", *g as u8, q.iter().map(|p| format!("{:.2} {:.2}", p[0], p[1])).collect::<Vec<_>>().join(" "))).collect::<String>()).unwrap(); return }
    for (p, grass) in &planted { skin.bed.add(poly(p, &[])); if *grass { skin.grass.add(poly(p, &[])) } }
    for p in &m.water { skin.water.add(poly(p, &[])) }
    for x in every("areas").filter(|x| x["kind"] == "basin") { skin.basin.add(poly(&line(&x["outline"]), &[])) }
    let middle = |l: &[P]| [0, 1].map(|k| l.iter().map(|p| p[k]).sum::<f64>() / l.len() as f64);
    // The paving of a plaza, by name or like the walks near it, but the arcs of Nizami Street only by name; ways that cross it have the same.
    let plazas: Vec<(Vec<P>, usize)> = every("areas").filter(|x| x["kind"] == "plaza").map(|x| {
        let p = line(&x["outline"]);
        let kind = x["paving"].as_str().map_or_else(|| looks::walk(middle(&p), &f).max(1), |n| looks::PAVES.iter().position(|q| *q == n).unwrap_or_else(|| panic!("things.json: no paving is called {n}")));
        (p, kind)
    }).collect();
    // A square of the map is paved by our guess, but not where a photograph shows what lies there.
    let mut known = 0.0;
    for p in &m.squares {
        let mut left = geo::MultiPolygon(vec![poly(p, &[])]);
        for q in &plazas { let (a, b) = (osm::ends(p), osm::ends(&q.0)); if (0..2).all(|k| a.0[k] < b.1[k] && b.0[k] < a.1[k]) { left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(&q.0, &[])])) } }
        known += (osm::area(p).abs() - geo::Area::unsigned_area(&left)).max(0.0);
        for one in left { skin.path.add_kind(one, looks::walk(middle(p), &f)) }
    }
    println!("squares of the map: {:.1} of {:.1} hectares are paved as a photograph shows them", known / 1e4, m.squares.iter().map(|p| osm::area(p).abs()).sum::<f64>() / 1e4);
    let walk = |p: P| plazas.iter().find(|q| osm::inside(p, &q.0)).map_or_else(|| looks::walk(p, &f), |q| q.1);
    // A plaza is paved wherever the map has no lawn, or `over` the lawn when photographs show it there. An asphalt square is one with the streets beside it: level, no kerb, no pavement in between.
    // First those whose stones we guess, then those a photograph shows: `own`, and these win wherever anything else lies there too.
    let mut own = 0..0;
    for known in [false, true] {
        own.start = skin.path.len();
        for x in every("areas").filter(|x| (x["kind"] == "plaza" || x["kind"] == "asphalt") && x["paving"].is_string() == known) {
            let p = line(&x["outline"]);
            let mut left = geo::MultiPolygon(vec![poly(&p, &[])]);
            // A park that is larger than the square lies round it: its lawns are cut out, not the park itself.
            let size = osm::area(&p).abs();
            let green: Vec<&Vec<P>> = if x["over"] == true { lawns_drawn.iter().collect() } else { m.greens.iter().enumerate().filter(|(i, q)| m.leafy.get(*i) != Some(&0.3) || osm::area(q).abs() < size).map(|x| x.1).collect() };
            for q in green.into_iter().filter(|q| q.iter().any(|v| dist(*v, p[0]) < 800.0)) { left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(q, &[])])) }
            let kind = plazas.iter().find(|q| q.0 == p).map_or(0, |q| q.1);
            if geo::Area::unsigned_area(&left) < 0.3 * size { println!("the {} at {:.0} {:.0}, {size:.0} m2: {:.0} m2 are left beside lawns", x["kind"], p[0][0], p[0][1], geo::Area::unsigned_area(&left)) }
            for one in left { if x["kind"] == "asphalt" { skin.road.add(one) } else { skin.path.add_kind(one, kind) } }
        }
        own.end = skin.path.len();
    }
    // Between its houses it is paved with small stones from wall to wall, no photo shows earth there. A plaza keeps its own paving.
    let mut left = geo::MultiPolygon(vec![poly(&old_town, &[])]);
    for q in m.greens.iter().chain(plazas.iter().map(|q| &q.0)).filter(|q| q.iter().any(|v| dist(*v, old_town[0]) < 1500.0)) { left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(q, &[])])) }
    for one in left { skin.path.add_kind(one, 1) }
    // Along the sea the boulevard is paved from the rail inland, some 13 m on every photograph; the map draws a thin line there.
    let parks: Vec<(&Vec<P>, (P, P))> = m.greens.iter().zip(&m.leafy).filter(|x| *x.1 > 0.2).map(|(p, _)| (p, osm::ends(p))).collect();
    let in_park = |p: P| parks.iter().any(|(r, (lo, hi))| (0..2).all(|k| p[k] > lo[k] && p[k] < hi[k]) && osm::inside(p, r));
    let hit = |l: &Layer, p: P| l.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
    // From the yacht club to Port Baku the photos show its own paving and its own lamps, benches and sea wall.
    let shore = |p: P, land: P| g.holds(p, 22.0) && g.is_sea([p[0] - land[0] * 6.0, p[1] - land[1] * 6.0]) && !g.is_sea([p[0] + land[0] * 7.0, p[1] + land[1] * 7.0]) && [9.0, 14.0, 19.0, 24.0].iter().any(|k| in_park([p[0] + land[0] * k, p[1] + land[1] * k]));
    let grass: Vec<(&Vec<P>, (P, P))> = m.greens.iter().zip(&m.leafy).filter(|x| *x.1 < 0.2 && dist(x.0[0], [0.0, 0.0]) < 3500.0).map(|(p, _)| (p, osm::ends(p))).collect();
    let on_grass = |p: P| grass.iter().any(|(r, (lo, hi))| (0..2).all(|k| p[k] > lo[k] && p[k] < hi[k]) && osm::inside(p, r));
    let boulevard_near = |p: P| m.coast.iter().flatten().any(|q| dist(*q, p) < 150.0);
    let homes: Vec<(&Vec<P>, (P, P))> = m.buildings.iter().filter(|b| boulevard_near(b.outer[0])).map(|b| (&b.outer, osm::ends(&b.outer))).collect();
    let boulevard = quay::Walk::find(&m.coast, &shore, &|p| !hit(&skin.road, p) && !homes.iter().any(|(r, (lo, hi))| (0..2).all(|k| p[k] > lo[k] - 1.5 && p[k] < hi[k] + 1.5) && (osm::inside(p, r) || (0..r.len()).any(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) < 1.5))), &on_grass);
    let own_paving = looks::PAVES.iter().position(|q| *q == "quay").unwrap();
    let mut paved_like: Vec<(Vec<P>, usize)> = m.paved.clone();
    for q in boulevard.paving() { skin.path.add_kind(poly(&q, &[]), own_paving); paved_like.push((q, own_paving)) }
    let mut quay = 0.0;
    for w in m.coast.iter().flat_map(|l| l.windows(2)) {
        let long = dist(w[0], w[1]);
        let n = (long / 5.0).ceil() as usize;
        for k in 0..n {
            let (a, b) = (mix(w[0], w[1], k as f64 / n as f64), mix(w[0], w[1], (k + 1) as f64 / n as f64));
            let (c, l) = (mix(a, b, 0.5), dist(a, b).max(1e-6));
            // The sea lies to the right of its line.
            let land = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l];
            let at = |p: P, far: f64| [p[0] + land[0] * far, p[1] + land[1] * far];
            if !g.holds(c, 16.0) || !g.is_sea(at(c, -6.0)) || g.is_sea(at(c, 7.0)) || !in_park(at(c, 9.0)) || boulevard.holds(at(c, 6.0), 0.0) { continue }
            // A little longer than the piece, so bends have no gap.
            let e = [(b[0] - a[0]) / l * 0.8, (b[1] - a[1]) / l * 0.8];
            let (a, b) = ([a[0] - e[0], a[1] - e[1]], [b[0] + e[0], b[1] + e[1]]);
            quay += l;
            skin.path.add_kind(poly(&[at(a, 0.2), at(b, 0.2), at(b, 13.0), at(a, 13.0)], &[]), walk(at(c, 6.0)));
        }
    }
    println!("{quay:.0} m of paved walk along the sea, and {:.0} m of the Seaside Boulevard with its own paving", boulevard.long());
    // Where the map draws the lawns of a park one by one, people walk on stones between them. From above those lawns are twice as green as the rest of the park (13 parks, August 2026).
    let (mut laid, mut parks, first) = (0.0, 0, skin.path.len());
    for (q, _) in m.greens.iter().zip(&m.leafy).filter(|(q, leafy)| **leafy == 0.3 && osm::area(q).abs() > 2000.0) {
        let whole = osm::area(q).abs();
        let (lo, hi) = osm::ends(q);
        let lawns: Vec<&Vec<P>> = m.greens.iter().filter(|l| !std::ptr::eq(*l, q) && osm::area(l).abs() < whole * 0.5).filter(|l| {
            let c = [0, 1].map(|k| l.iter().map(|p| p[k]).sum::<f64>() / l.len() as f64);
            c[0] > lo[0] && c[0] < hi[0] && c[1] > lo[1] && c[1] < hi[1] && osm::inside(c, q)
        }).collect();
        if lawns.len() < 5 || lawns.iter().map(|l| osm::area(l).abs()).sum::<f64>() < 0.2 * whole { continue }
        let mut left = geo::MultiPolygon(vec![poly(q, &[])]);
        // A lawn that only reaches into the park is as green as the others.
        let reach = m.greens.iter().filter(|l| !std::ptr::eq(*l, q) && osm::area(l).abs() < whole * 0.5).filter(|l| { let (a, b) = osm::ends(l); (0..2).all(|k| a[k] < hi[k] && lo[k] < b[k]) });
        for l in reach.chain(m.water.iter().filter(|w| w.iter().any(|p| osm::inside(*p, q)))) { left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(l, &[])])) }
        // In a big one there is grass nobody drew: very green, and no lawn beside it that could lend its colour to the dots of the picture.
        if whole > 40000.0 {
            let n = [0, 1].map(|k| ((hi[k] - lo[k]) / 10.0).ceil() as i32);
            for i in 0..n[0] { for j in 0..n[1] {
                let c = [lo[0] + 10.0 * i as f64 + 5.0, lo[1] + 10.0 * j as f64 + 5.0];
                if green.at(c) < 0.42 || !osm::inside(c, q) || lawns.iter().any(|l| osm::inside(c, l) || (0..l.len()).any(|k| to_wall(c, l[k], l[(k + 1) % l.len()]) < 9.0)) { continue }
                left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(&[[c[0] - 5.05, c[1] - 5.05], [c[0] + 5.05, c[1] - 5.05], [c[0] + 5.05, c[1] + 5.05], [c[0] - 5.05, c[1] + 5.05]], &[])]));
            } }
        }
        parks += 1;
        for one in left { laid += geo::Area::unsigned_area(&one); let at = one.exterior().0[0]; skin.path.add_kind(one, walk([at.x, at.y])) }
    }
    println!("between the lawns of {parks} parks: {:.1} ha of paving", laid / 10000.0);
    let between = first..skin.path.len();
    for (l, width) in &m.paths {
        for w in l.windows(2) {
            let d = dist(w[0], w[1]);
            if d < 0.01 { continue }
            // A little longer than the piece, so bends have no gap.
            let (u, h) = ([(w[1][0] - w[0][0]) / d, (w[1][1] - w[0][1]) / d], width / 2.0);
            let q = |p: P, a: f64, b: f64| [p[0] + u[0] * a - u[1] * b, p[1] + u[1] * a + u[0] * b];
            let e = h * 0.4;
            skin.path.add_kind(poly(&[q(w[0], -e, -h), q(w[1], e, -h), q(w[1], e, h), q(w[0], -e, h)], &[]), walk(middle(w)));
        }
    }
    skin.stroll = skin.path.without(between);
    let cut = skin.pave.settle(&m.paved, 0..0) + skin.path.settle(&paved_like, own);
    println!("{cut} pieces of streets and ways are paved like the plaza they cross");

    // Houses give way to roads: what stands on a road is cut off. Where a street runs right through a house of 3 floors or more,
    // the street gets a passage 5 m high and the house goes on above it.
    let mut middle: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    let key = |p: P| ((p[0] / 50.0).floor() as i64, (p[1] / 50.0).floor() as i64);
    for p in &net.p { middle.entry(key(*p)).or_default().push(*p) }
    // Blocks the map leaves empty and photos show full of houses.
    let mut guessed: Vec<osm::Building> = vec![];
    for x in every("areas").filter(|x| x["kind"] == "houses") {
        let area = line(&x["outline"]);
        let (lo, hi) = osm::ends(&area);
        let near = |p: &P| p[0] > lo[0] - 60.0 && p[0] < hi[0] + 60.0 && p[1] > lo[1] - 60.0 && p[1] < hi[1] + 60.0;
        let stand: Vec<&[P]> = m.buildings.iter().map(|b| b.outer.as_slice()).chain(m.greens.iter().map(|q| q.as_slice())).filter(|r| r.iter().any(near)).collect();
        let lanes: Vec<fill::Lane> = segs.iter().map(|s| (s.0, s.1, s.4 + 0.4)).chain(m.paths.iter().flat_map(|(l, w)| l.windows(2).map(move |s| (s[0], s[1], w / 2.0 + 0.3)))).filter(|l| near(&l.0) || near(&l.1)).collect();
        let mut more = fill::block(&area, &stand, &lanes);
        // Where a list says what stands there, nothing is guessed.
        more.retain(|(outer, _)| !known_ground.iter().any(|q| osm::inside(osm::middle(outer), q)));
        println!("{}: {} houses guessed beside {} known shapes", x["name"].as_str().unwrap_or("a block").split(':').next().unwrap(), more.len(), stand.len());
        let first = -600_000 - guessed.len() as i64;
        guessed.extend(more.into_iter().enumerate().map(|(k, (outer, high))| osm::Building { id: first - k as i64, outer, holes: vec![], height: Some(high), sat: None, flats: false }));
    }
    m.buildings.extend(guessed);
    let marks: Vec<Landmark> = a.iter().skip(5).filter(|p| LISTS.iter().any(|n| p.ends_with(n))).flat_map(|p| Landmark::read(p, &f, &g)).filter(|k| f.holds(k.at)).collect();
    // A house nobody drew, only seen from space, cannot stand in a famous building: it was a part of it, or of its court.
    let some = m.buildings.len();
    // The one it takes the place of stays until then: with it goes its ground.
    m.buildings.retain(|b| b.id >= 0 || marks.iter().any(|k| k.replaces.contains(&b.id)) || !marks.iter().any(|k| k.part_of == 0 && k.holds(b.outer.iter().fold([0.0, 0.0], |a, p| [a[0] + p[0] / b.outer.len() as f64, a[1] + p[1] / b.outer.len() as f64]))));
    println!("{} guessed houses stood inside famous buildings", some - m.buildings.len());
    let heights = guess_heights(&m.buildings);
    if std::env::var("SITS").is_ok() {
        // How each famous building sits in its ground: the height 12 m and 40 m before its four sides, counted from its floor.
        for k in &marks {
            let b = k.body;
            let side = |gap: f64| [(b[0] - gap, 0.0), (b[1] + gap, 0.0), (0.0, b[2] - gap), (0.0, b[3] + gap)].map(|(x, y)| {
                let (x, y) = (if y == 0.0 { x } else { (b[0] + b[1]) / 2.0 }, if y == 0.0 { (b[2] + b[3]) / 2.0 } else { y });
                g.at([k.at[0] + k.right()[0] * x + k.out[0] * y, k.at[1] + k.right()[1] * x + k.out[1] * y]) - k.z });
            println!("SITS {} {:.0}x{:.0} floor {:.1}: left right back front at 12 m {:.1?}, at 40 m {:.1?}", k.name, b[1] - b[0], b[3] - b[2], k.z, side(12.0), side(40.0));
        }
        return
    }
    // Nobody walks up to a famous building over earth: where the map shows nothing within 10 m of one, there are slabs. The estate in West Town has a plan of its own.
    let (mut aprons, mut fame) = (0, vec![]);
    for k in marks.iter().filter(|k| k.part_of == 0 && !k.name.starts_with("WestTown") && k.name != "LandauSchool") {
        let mut round = vec![];
        for r in m.buildings.iter().filter(|b| k.replaces.contains(&b.id)).map(|b| &b.outer) { for i in 0..r.len() {
            let (a, b) = (r[i], r[(i + 1) % r.len()]);
            // Not out on the sea, where piers stand.
            if g.at(a).min(g.at(b)) < g.sea_level + 0.8 { continue }
            let d = dist(a, b).max(1e-6);
            let n = [-(b[1] - a[1]) / d * 10.0, (b[0] - a[0]) / d * 10.0];
            round.push(poly(&[[a[0] - n[0], a[1] - n[1]], [b[0] - n[0], b[1] - n[1]], [b[0] + n[0], b[1] + n[1]], [a[0] + n[0], a[1] + n[1]]], &[]));
            round.push(poly(&circle(a, 10.0), &[]));
        } }
        if round.is_empty() { continue }
        let mut left = geo::unary_union(&round);
        fame.extend(geo::BoundingRect::bounding_rect(&left).map(|b| ([b.min().x, b.min().y], [b.max().x, b.max().y])));
        for q in m.greens.iter().chain(&m.lawns).chain(m.water.iter()).chain(plazas.iter().map(|q| &q.0)).filter(|q| q.iter().any(|v| dist(*v, k.at) < 800.0)) { left = geo::BooleanOps::difference(&left, &geo::MultiPolygon(vec![poly(q, &[])])) }
        for one in left { skin.stroll.add(one.clone()); skin.path.add_kind(one, 2) }
        aprons += 1;
    }
    println!("{aprons} famous buildings stand on slabs and not on earth");
    let calm = g.z.clone();
    // A famous building stands on the outline of the house whose place it takes. Nine of them had the sign of their turn wrong on 28 Dec 2026: each looked fine by itself, up to 40 degrees off its street.
    {
        let crooked: Vec<String> = marks.iter().filter(|k| k.part_of == 0 && !k.replaces.is_empty()).filter_map(|k| {
            let spots: Vec<P> = m.buildings.iter().filter(|b| k.replaces.contains(&b.id)).flat_map(|b| {
                let (lo, hi) = osm::ends(&b.outer);
                (0..40).flat_map(move |i| (0..40).map(move |j| [lo[0] + (hi[0] - lo[0]) * (i as f64 + 0.5) / 40.0, lo[1] + (hi[1] - lo[1]) * (j as f64 + 0.5) / 40.0])).filter(|p| osm::inside(*p, &b.outer)).collect::<Vec<_>>()
            }).collect();
            let [now, mirrored] = turned_right(k.at, k.out, k.body, &spots);
            (mirrored > now + 0.12).then(|| format!("{}: covers {:.0}% of the house it replaces, turned the other way {:.0}%", k.name, now * 100.0, mirrored * 100.0))
        }).collect();
        for c in &crooked { println!("FAIL crooked: {c}") }
        if !crooked.is_empty() { std::process::exit(1) }
    }
    for k in marks.iter().filter(|k| k.part_of == 0) { for b in m.buildings.iter().filter(|b| k.replaces.contains(&b.id)) {
        let dug = g.dig(&b.outer, k.z - 0.3, &net.p);
        if dug > 1.0 { println!("the hill inside {} is dug {dug:.1} m down to its floor", k.name) }
    } }
    // The ground of a square runs in one even slope from the floor of the house it belongs to down to the streets around it.
    for x in every("areas").filter(|x| x["level"].is_object()) {
        let name = x["level"]["with"].as_str().expect("level: with which landmark");
        let k = marks.iter().find(|k| k.name == name).unwrap_or_else(|| panic!("no landmark {name} for a square"));
        let (square, floor, around) = (line(&x["outline"]), line(&x["level"]["floor"]), x["level"]["around"].as_f64().unwrap_or(24.0));
        let ((a, b), (c, d)) = (osm::ends(&square), osm::ends(&floor));
        let (lo, hi) = ([a[0].min(c[0]) - around, a[1].min(c[1]) - around], [b[0].max(d[0]) + around, b[1].max(d[1]) + around]);
        // Streets keep their height; one that runs over the square itself rises and falls with it.
        let near: Vec<(P, P, f64)> = m.roads.iter().zip(&net.roads).filter(|(_, l)| !l.iter().any(|i| osm::inside(net.p[*i], &floor)))
            .flat_map(|(r, l)| l.windows(2).map(|s| (net.p[s[0]], net.p[s[1]], r.width / 2.0)).collect::<Vec<_>>())
            .filter(|s| s.0[0].max(s.1[0]) > lo[0] - 20.0 && s.0[0].min(s.1[0]) < hi[0] + 20.0 && s.0[1].max(s.1[1]) > lo[1] - 20.0 && s.0[1].min(s.1[1]) < hi[1] + 20.0).collect();
        let free = |p: P| (osm::inside(p, &square) || (0..floor.len()).any(|i| to_wall(p, floor[i], floor[(i + 1) % floor.len()]) < around)) && !near.iter().any(|s| to_wall(p, s.0, s.1) < s.2 + ground::CELL);
        println!("the ground around {name} is laid flat and runs evenly to its streets, moved {:.1} m at most", g.settle(&floor, k.z - 0.06, lo, hi, &free));
    }
    // A building with courts at many heights brings its own ground along: nothing of the map stands within it, and the slope around it is the measured one.
    let mut courts: Vec<Vec<P>> = vec![];
    // `open`: dug out and open to the sky, like a stadium. It gets no stone foot, that would lie over it like a lid.
    let mut open: Vec<&str> = vec![];
    for x in every("areas").filter(|x| x["kind"] == "land") {
        let name = x["with"].as_str().expect("land: with which landmark");
        let k = marks.iter().find(|k| k.name == name).unwrap_or_else(|| panic!("no landmark {name} for its slope"));
        let r = k.right();
        let n = |v: &serde_json::Value| v.as_f64().expect("a number");
        let put = |q: &serde_json::Value| [k.at[0] + r[0] * n(&q[0]) - k.out[0] * n(&q[1]), k.at[1] + r[1] * n(&q[0]) - k.out[1] * n(&q[1])];
        let edge: Vec<P> = x["inside"].as_array().expect("inside").iter().map(put).collect();
        let spots: Vec<[f64; 3]> = x["spots"].as_array().expect("spots").iter().map(|q| { let p = put(q); [p[0], p[1], k.z + n(&q[2])] }).collect();
        let free = |p: P| !segs.iter().any(|s| to_wall(p, s.0, s.1) < s.4 + ground::CELL);
        let low: Vec<(Vec<P>, f64)> = x["low"].as_array().into_iter().flatten().map(|q| (vec![put(&json!([q[0], q[1]])), put(&json!([q[2], q[1]])), put(&json!([q[2], q[3]])), put(&json!([q[0], q[3]]))], k.z + n(&q[4]))).collect();
        let (off, moved) = g.land(&edge, &spots, &low, k.z + n(&x["floor"]), n(&x["around"]), &free);
        println!("the slope under {name}: the ground was {off:.1} m off at the measured spots, moved {moved:.1} m at most");
        // The map draws a wall round it: the building has its own.
        m.walls.retain(|w| !w.0.iter().all(|p| osm::inside(*p, &edge) || (0..edge.len()).any(|i| to_wall(*p, edge[i], edge[(i + 1) % edge.len()]) < 6.0)));
        courts.push(edge);
        if x["open"] == true { open.push(name) }
    }
    // Streets that run along a level square come to its height, give or take a kerb. The big avenues give way less: they are wide and open, and the height file
    // knows them well. A road of a yard keeps to the square only while it is on it: a ramp may really lie at another height, and so may a street that is 7 m off, as above the wall of the Old City. Beside a
    // landmark without such a square the streets stay as they are.
    let level: Vec<(Vec<P>, f64)> = every("areas").filter(|x| x["level"].is_object()).map(|x| (line(&x["level"]["floor"]), marks.iter().find(|k| x["level"]["with"] == k.name.as_str()).expect("a landmark").z - 0.06)).collect();
    let houses: Vec<&[P]> = marks.iter().filter(|k| k.part_of == 0).flat_map(|k| m.buildings.iter().filter(|b| k.replaces.contains(&b.id)).map(|b| b.outer.as_slice())).collect();
    let off = |p: P, r: &[P]| if osm::inside(p, r) { 0.0 } else { (0..r.len()).map(|i| to_wall(p, r[i], r[(i + 1) % r.len()])).fold(f64::MAX, f64::min) };
    let around = |p: P, r: &[P], d: f64| { let (lo, hi) = osm::ends(r); p[0] > lo[0] - d && p[0] < hi[0] + d && p[1] > lo[1] - d && p[1] < hi[1] + d };
    let mut fixed: HashMap<usize, f64> = HashMap::new();
    let mut far = 0f64;
    for (r, l) in m.roads.iter().zip(&net.roads) {
        if r.level != 0 { continue }
        let yard = r.kind == "service";
        let give = if matches!(r.kind.as_str(), "trunk" | "primary" | "motorway") { 1.0 } else { 0.25 };
        for i in l {
            let (p, reach) = (net.p[*i], if yard { 0.01 } else { r.width / 2.0 + 9.0 });
            let old = net.z[*i];
            if let Some((_, z)) = level.iter().filter(|(f, _)| around(p, f, reach)).map(|(f, z)| (off(p, f), *z)).filter(|x| x.0 < reach && (old - x.1).abs() < if yard { 3.5 } else { 7.0 }).min_by(|a, b| a.0.total_cmp(&b.0)) {
                far = far.max((old - z).abs());
                fixed.insert(*i, old.clamp(z - give, z + give));
            } else if !yard && houses.iter().any(|h| around(p, h, reach) && off(p, h) < reach) { fixed.entry(*i).or_insert(f64::NAN); }
        }
    }
    println!("{} points of streets run along a level square, the worst lay {far:.1} m off it", fixed.values().filter(|z| !z.is_nan()).count());
    let (cells, most) = g.mend(calm, &net.p, &m.roads.iter().zip(&net.roads).map(|(r, l)| (l.as_slice(), r.width / 2.0)).collect::<Vec<_>>(), &fixed,
        &|p| level.iter().any(|(f, _)| around(p, f, 0.0) && osm::inside(p, f)) || houses.iter().any(|h| around(p, h, 6.0) && off(p, h) < 6.0) || courts.iter().any(|c| around(p, c, 0.0) && osm::inside(p, c)));
    let (again, up) = steps.keep(&mut g);
    if std::env::var("STEEP").is_ok_and(|v| v == "2") {
        steep(&m, &net, &g);
        felt(&m, &net, &wide, &g);
        let on = |p: P| skin.pave.near(p, p).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) }) && !skin.road.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
        let (all, bad, worst) = folded(&net, &wide, &g, &on);
        let land = |p: P| ![&skin.road, &skin.house, &skin.water].iter().any(|l| l.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0])));
        let (a2, b2, w2) = folded(&net, &wide, &g, &land);
        println!("ground beside the streets: {:.0} km, folded: {b2:.0} m, worst {:.2?}", a2 / 1000.0, w2.iter().take(6).collect::<Vec<_>>());
        println!("pavement: {:.0} km along the streets, folded: {bad:.0} m, worst {:.2?}", all / 1000.0, worst.iter().take(6).collect::<Vec<_>>());
        return
    }
    if again > 0 { println!("{again} spots of ground that came up through the floors of a model went down again, {up:.1} m at most") }
    println!("floors beside the streets: {cells} spots of ground went back to their street, {most:.1} m at most");
    // Places that somebody builds and that lie level: `z` the height of the ground there, or `under`: something runs over it, and it stays below. They go over into the land
    // around within some 25 m, or `around`, but the streets stay as they are.
    let beside = every("flat").filter_map(|x| Some((x["z"].as_f64()?.to_bits(), x["around"].as_f64()?))).collect::<HashMap<_, _>>();
    let flats: Vec<(String, Vec<P>, Option<f64>, f64)> = every("flat").map(|x| (x["name"].as_str().unwrap_or("").into(), line(&x["outline"]), x["z"].as_f64(), x["under"].as_f64().unwrap_or(f64::MAX))).collect();
    let on_flat = |p: P, by: f64| flats.iter().any(|(_, r, ..)| osm::inside(p, r) || by > 0.0 && (0..r.len()).any(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) < by));
    for z in flats.iter().filter_map(|x| x.2).map(|z| z.to_bits()).collect::<std::collections::BTreeSet<_>>().into_iter().map(f64::from_bits) {
        let one: Vec<&Vec<P>> = flats.iter().filter(|x| x.2 == Some(z)).map(|x| &x.1).collect();
        println!("level places: {} at {z} m, the ground moved {:.2} m at most", one.len(), g.flatten(&one, z, beside.get(&z.to_bits()).copied().unwrap_or(24.0), &m.roads.iter().zip(&net.roads).zip(&wide).filter(|((r, _), _)| r.level == 0).map(|((_, l), w)| l.iter().zip(w).map(|(i, w)| (net.p[*i], *w)).collect::<Vec<_>>()).collect::<Vec<_>>()));
    }
    // The floors of the models and the level places moved the ground once more: round some stairs it has to come back, but not under a model.
    let kerb = |p: P| if skin.pave.near([p[0] - 0.1, p[1] - 0.1], [p[0] + 0.1, p[1] + 0.1]).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) }) { surface::KERB } else { 0.0 };
    let (late, most) = ways.level_out(&mut g, &kerb, &|p| on_flat(p, 0.0) || level.iter().any(|(f, _)| around(p, f, 0.0) && osm::inside(p, f)) || houses.iter().any(|h| around(p, h, 6.0) && off(p, h) < 6.0));
    println!("and after the floors of the models round {} more, {most:.2} m at most; {} do not fit all the same", late[0], late[1]);
    // A track with heights of its own, like the funicular: cut into the hill where it runs lower, on a deck where it runs higher, under a roof between two places.
    let mut rails: Vec<serde_json::Value> = vec![];
    for (n, x) in every("rails").enumerate() {
        let l: Vec<[f64; 3]> = x["line"].as_array().expect("rails: line").iter().map(|q| { let p = f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap()); [p[0], p[1], q[2].as_f64().unwrap()] }).collect();
        let half = x["half"].as_f64().unwrap_or(2.0);
        // From and to, from and to: a roof only under the streets, where it leaves room for somebody who runs along the track.
        let roof: Vec<f64> = x["roof"].as_array().into_iter().flatten().map(|v| v.as_f64().expect("rails: roof")).collect();
        // A roof begins and ends where it says, also between two points of the line.
        let mut l = l;
        for at in &roof {
            let mut far = 0.0;
            for i in 1..l.len() {
                let d = dist([l[i - 1][0], l[i - 1][1]], [l[i][0], l[i][1]]);
                if far + d > *at { let t = (at - far) / d; if t > 0.01 && t < 0.99 { let q = std::array::from_fn(|k| l[i - 1][k] + (l[i][k] - l[i - 1][k]) * t); l.insert(i, q) } break }
                far += d;
            }
        }
        let l = l;
        rails.push(serde_json::json!({ "name": x["name"], "half": half, "line": l }));
        let left = |i: usize, d: f64| { let (a, b) = (l[i.max(1) - 1], l[(i + 1).min(l.len() - 1)]); let k = (b[0] - a[0]).hypot(b[1] - a[1]).max(1e-6); [l[i][0] - (b[1] - a[1]) / k * d, l[i][1] + (b[0] - a[0]) / k * d] };
        let (mut far, mut was) = (0.0, false);
        for i in 1..l.len() {
            let (a, b) = ([l[i - 1][0], l[i - 1][1]], [l[i][0], l[i][1]]);
            let (za, zb) = (l[i - 1][2] - g.at(a), l[i][2] - g.at(b));
            let inside = roof.chunks(2).any(|r| far + 0.05 >= r[0] && far + 0.05 < r[1]);
            if inside != was { plan.portal(left(i - 1, half + 0.3), left(i - 1, -half - 0.3)) }
            let (c, d, e, h) = (left(i - 1, half), left(i, half), left(i, -half), left(i - 1, -half));
            plan.add(&[[c, h, e], [c, e, d]], level::Step { a, b, za, zb, half, road: usize::MAX - n, ends: [usize::MAX - n * 10_000 - i + 1, usize::MAX - n * 10_000 - i], high: 0.0 }, if inside { -1 } else { 0 });
            (far, was) = (far + dist(a, b), inside);
        }
        println!("{}: {far:.0} m of track", x["name"].as_str().unwrap_or("rails"));
    }
    // For the road check (`bin/roads.rs`): how high is it over the track?
    std::fs::write(out.join("rails.json"), serde_json::to_vec(&rails).unwrap()).expect("write rails.json");
    let mut found = std::collections::HashSet::new();
    let mut all = Layer::default();
    for b in &m.buildings { all.add(poly(&b.outer, &b.holes)) }
    let arms = arms_of(&m, &net);
    let streets = things::Streets::new(&m, &net, &wide, &arms);
    let street_net = &streets;
    let lamps = lamps::Lamps::read(extra("roads/lamps.json").expect("mapdata/roads/lamps.json"), &m, &|k| { let i = &net.roads[k]; net.p[i[i.len() / 2]] }, &streets);
    let kinds = lamps.count();
    println!("street lamps by photo: {} pieces of road have the black one with bells, {} a plain one, {} poles", kinds[0], kinds[1], kinds[2]);
    let kits = kit::Kit::read(extra("art/fronts").expect("the folder with the front kits"));
    let mut own = readings;
    if let Some(o) = &mut own { o.street = Some(clear::Lanes::new(&net, &wide, &|i| g.at(net.p[i]) + net.up[i])) }
    if let Some(o) = own.as_mut() { println!("{} houses are far taller in the map than in their photos, the map wins", o.outgrown(&m.buildings)) }
    let (mut photographed, mut gone, mut by_photo, mut by_rhythm) = (0, 0, 0.0, 0.0);
    let mut lost = (0, 0.0);
    let low_too = std::env::var("BAKU_LOW").map_or(true, |v| v != "0");
    let (mut lent, mut by_loan, donors) = (0, 0.0, own.as_ref().filter(|_| std::env::var("BAKU_LEND").map_or(true, |v| v != "0")).map(|o| o.donors()).unwrap_or_default());
    let mut shown: Vec<own::Shown> = vec![];
    let (mut pieces, mut fronts, mut worn) = (vec![], 0, [0; kit::KITS.len()]);
    let mut known: Vec<serde_json::Value> = vec![];
    let town = f.to_m(40.3662, 49.8345);
    // The wall stone by stone, where its pieces are built (tools/heroes.zsh). Without them the simple pieces of dress::old_wall stand along the map's outline.
    let stones = a.iter().skip(5).find(|p| p.ends_with("oldwall.json")).filter(|p| std::path::Path::new(p).parent().unwrap().join("../../art/heroes/CityWallA.glb").exists());
    let rampart = stones.map_or(vec![], |p| {
        let doc = serde_json::from_slice(&std::fs::read(p).expect("read the wall")).expect("the wall as JSON");
        let gates = marks.iter().find(|k| k.name == "DoubleGates").expect("the Double Gates").z;
        let driven = |p: P| streets.lane(p).is_some_and(|x| x.off < 0.3 && !matches!(m.roads[x.road].kind.as_str(), "pedestrian" | "footway" | "steps" | "path"));
        rampart::lay(&doc, &f, &g, gates, &driven)
    });
    for k in &rampart { skin.house.add(poly(&k.under, &[])) }
    println!("the wall of the Old City: {} pieces of 10 m, {} with a tower", rampart.len(), rampart.iter().filter(|k| k.part == "CityWallTower").count());
    // The houses of its lanes. Their list comes only when every model of it is built (tools/heroes.zsh).
    let lanes = lanes::read(every("row_houses"), &f, &g);
    let mut feet = 0;
    for k in lanes.iter().filter(|k| !k.under.is_empty()) {
        let low = k.under.iter().map(|p| g.at(*p)).fold(f64::MAX, f64::min);
        // A little inside its own walls, so no two faces lie in one plane.
        let c = osm::middle(&k.under);
        if low < k.at[2] - lanes::DEEP + 0.2 { feet += 1; add_foot(&mut t, &g, &poly(&k.under.iter().map(|p| mix(*p, c, 0.1 / dist(*p, c))).collect::<Vec<_>>(), &[]), k.at[2] - lanes::DEEP + 0.1) }
        skin.house.add(poly(&k.under, &[]));
    }
    println!("the lanes of the Old City: {} houses, {feet} on a foot of their own", lanes.len());
    // A house does not stand in a bridge: what is under the deck by the map ends below it, and what would be too low to stand in is left out.
    let mut decks: std::collections::HashMap<(i64, i64), Vec<(P, f64)>> = Default::default();
    let ten = |p: P| ((p[0] / 10.0).floor() as i64, (p[1] / 10.0).floor() as i64);
    for (r, l) in net.roads.iter().enumerate() { for i in 0..l.len().saturating_sub(1) {
        let (p, q, up, to) = (net.p[l[i]], net.p[l[i + 1]], net.up[l[i]], net.up[l[i + 1]]);
        if up.max(to) < 2.0 || dist(p, q) < 0.01 { continue }
        let u = [(q[0] - p[0]) / dist(p, q), (q[1] - p[1]) / dist(p, q)];
        let half = wide[r][i].max(wide[r][i + 1]) + 0.6;
        let n = (dist(p, q) / 2.0).ceil() as usize;
        for k in 0..n { for o in -4..=4 {
            let (c, o) = (mix(p, q, k as f64 / n as f64), o as f64 / 4.0 * half);
            let at = [c[0] - u[1] * o, c[1] + u[0] * o];
            decks.entry(ten(at)).or_default().push((at, g.at(at) + up.min(to)));
        } }
    } }
    let under_deck = |ring: &[P]| -> Option<f64> {
        let (lo, hi) = osm::ends(ring);
        let (a, b) = (ten(lo), ten(hi));
        (a.0..=b.0).flat_map(|x| (a.1..=b.1).map(move |y| (x, y))).filter_map(|k| decks.get(&k)).flatten().filter(|d| osm::inside(d.0, ring)).map(|d| d.1).min_by(f64::total_cmp)
    };
    let (mut lowered, mut jammed) = (0, 0);
    // On streets and squares for walkers there are more shops than anywhere: round Fountain Square every ground floor is one.
    let walked: std::collections::HashSet<(i64, i64)> = {
        let centre = f.to_m(OLD_TOWN.0, OLD_TOWN.1);
        let lines = m.paths.iter().filter(|(_, wide)| *wide == 6.0).map(|(l, _)| (l.clone(), false)).chain(m.squares.iter().filter(|q| osm::area(q).abs() > 400.0 && dist(q[0], centre) < 2200.0).map(|q| (q.clone(), true)));
        lines.flat_map(|(mut l, ring)| { if ring { l.push(l[0]) } l.windows(2).flat_map(|w| { let n = (dist(w[0], w[1]) / 4.0).ceil().max(1.0) as usize; let (a, b) = (w[0], w[1]); (0..=n).map(move |i| mix(a, b, i as f64 / n as f64)) }).collect::<Vec<_>>() })
            .map(|p| ((p[0] / 8.0).floor() as i64, (p[1] / 8.0).floor() as i64)).collect()
    };
    let busy = |p: P| { let (x, y) = ((p[0] / 8.0).floor() as i64, (p[1] / 8.0).floor() as i64); (-1..=1).any(|i| (-1..=1).any(|j| walked.contains(&(x + i, y + j)))) };
    let (mut bad, mut in_sea, mut dropped, mut trimmed, mut arches, mut built) = (vec![], 0, 0, 0, 0, 0);
    let mut ways = std::env::args().skip(5).find(|p| p.contains("art/spans")).map_or(under::Ways::default(), |p| under::read(&p, &|lat, lon| f.to_m(lat, lon)));
    // Walls go down to the lowest ground round their house: on a slope that is deep enough to shut a passage. They are open where one runs through.
    let passages: Vec<under::Room> = ways.nets.iter().filter(|n| !n.mouths.is_empty() && n.mouths.iter().all(|m| g.holds(m.at, 20.0))).flat_map(|n| {
        let paved = |p: P| skin.pave.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
        n.base(&|p| g.at(p) + if paved(p) { surface::KERB } else { 0.0 }).into_iter().flat_map(|base| ways.rooms(n, base)).collect::<Vec<_>>()
    }).collect();
    let ways_through = |parts: &[geo::Polygon<f64>], foot: f64| -> Vec<own::Cut> {
        let mut cuts = vec![];
        for r in parts.iter().flat_map(rings) {
            let (lo, hi) = osm::ends(&r);
            let near: Vec<&under::Room> = passages.iter().filter(|s| s.z1 > foot && s.ring.iter().any(|p| p[0] > lo[0] - 5.0 && p[0] < hi[0] + 5.0 && p[1] > lo[1] - 5.0 && p[1] < hi[1] + 5.0)).collect();
            if near.is_empty() { continue }
            for i in 0..r.len() {
                let (a, b) = (r[i], r[(i + 1) % r.len()]);
                for s in &near { if let Some(x) = s.along(a, b) {
                    let (p, q) = (mix(a, b, x[0] / dist(a, b)), mix(a, b, x[1] / dist(a, b)));
                    // Never higher than the ground outside.
                    let z1 = s.z1.min(g.at(p).min(g.at(q)) - 0.1);
                    if z1 > foot && z1 > s.z0 { for (a, b) in [(p, q), (q, p)] { cuts.push(own::Cut { a, b, z0: s.z0, z1 }) } }
                } }
            }
        }
        cuts
    };
    let mut let_through = 0;
    for (b, h) in m.buildings.iter().zip(&heights) {
        // The photos show a road or a park where the old map still has a house.
        if own.as_ref().is_some_and(|o| o.gone.contains(&b.id)) { gone += 1; continue }
        let mut h = h;
        let fits;
        if let Some(deck) = under_deck(&b.outer) {
            let foot = b.outer.iter().map(|p| g.at(*p)).fold(f64::MAX, f64::min);
            if foot + *h > deck - 1.9 {
                // The house of a photo is as high as it is: it can only go.
                if deck - 1.9 - foot < 2.8 || own.as_ref().is_some_and(|o| o.knows(b.id)) { jammed += 1; continue }
                (fits, lowered) = (deck - 1.9 - foot, lowered + 1);
                h = &fits;
            }
        }
        let whole = poly(&b.outer, &b.holes);
        let (lo, hi) = osm::ends(&b.outer);
        let full = geo::Area::unsigned_area(&whole);
        let near = clear.within(lo, hi);
        let mut parts = vec![whole.clone()];
        // Inside `clear` metres of a landmark every house goes that has most of itself there.
        let gone = |k: &Landmark| k.replaces.contains(&b.id) || (k.clear > 0.0 && dist(b.outer[0], k.at) < k.clear + 300.0
            && geo::Area::unsigned_area(&geo::BooleanOps::intersection(&whole, &poly(&circle(k.at, k.clear), &[]))) > full / 2.0);
        if let Some(k) = marks.iter().position(gone) {
            found.insert(k);
            built += 1;
            if marks[k].part_of == 0 && !open.contains(&marks[k].name.as_str()) { add_foot(&mut t, &g, &whole, marks[k].z) }
            skin.house.add(whole);
            continue;
        }
        // The terminal of the airport is made elsewhere, its place stays free.
        if airport::COMING.contains(&b.id) { skin.house.add(whole); continue }
        if !near.0.is_empty() {
            let left = geo::BooleanOps::difference(&whole, &near);
            let share = geo::Area::unsigned_area(&left) / full.max(1.0);
            if share < 0.999 {
                if b.id < 0 && share < 0.5 { dropped += 1; continue }
                trimmed += 1;
                parts = left.0.into_iter().filter(|p| geo::Area::unsigned_area(p) > 12.0).collect();
            }
        }
        let floor: Vec<f64> = b.outer.iter().map(|p| g.at(*p).max(g.sea_level)).collect();
        let (low, high) = (floor.iter().copied().fold(f64::MAX, f64::min), floor.iter().copied().fold(f64::MIN, f64::max));
        let top = (low + *h).max(high + 2.5);
        let street = streets.lane(mix(lo, hi, 0.5)).map_or("", |x| &looks.of(&m.roads[x.road], x.a).houses);
        let which = if osm::inside(b.outer[0], &old_town) && top - high < 16.0 { kit::OLD_CITY } else { kit::choose(top - high, street, b.outer[0]) };
        let kit = &kits[which];
        let paint = (kit::tone(kit.name, b.outer[0]), roof(b.outer[0], *h));
        let (a, c) = (key(lo), key(hi));
        let through = (a.0..=c.0).flat_map(|x| (a.1..=c.1).map(move |y| (x, y))).filter_map(|k| middle.get(&k)).flatten()
            .any(|q| osm::inside(*q, &b.outer) && !b.holes.iter().any(|x| osm::inside(*q, x)));
        let arch = through && top > high + 9.0;
        let split = if arch { high + 5.0 } else { top };
        for k in marks.iter().filter(|k| k.part_of == b.id) {
            found.insert(marks.iter().position(|x| x.name == k.name).unwrap());
            parts = parts.iter().flat_map(|p| geo::BooleanOps::difference(p, &k.hole()).0).collect();
        }
        if OLD_WALL[1..].contains(&b.id) && !rampart.is_empty() { built += 1; continue }
        if OLD_WALL.contains(&b.id) { for p in &parts { add_old_wall(&mut t, &g, p); dress::old_wall(&mut pieces, &g, p, town); skin.house.add(p.clone()) } built += 1; continue }
        // The kit sets how high the floors are, so a house grows or shrinks a little to fit them.
        let (upper, tall) = kit.floors(top - high);
        // A high house is seen over a car park or a lawn too.
        let reach = if top - high > 8.5 { 22 } else { 9 };
        let mut walls: Vec<(P, P)> = parts.iter().flat_map(|p| kit::street_walls(&kit::straight(&rings(p)[0]), &clear, &all, reach)).collect();
        // Where a street goes through the house, the sides of the way are no fronts.
        if arch { let q = rings(&whole); walls.retain(|(a, b)| { let (l, m) = (dist(*a, *b), mix(*a, *b, 0.5)); let p = [m[0] + (b[1] - a[1]) / l, m[1] - (b[0] - a[0]) / l]; !osm::inside(p, &q[0]) || q[1..].iter().any(|h| osm::inside(p, h)) }) }
        // High houses are photographed over the roofs in front of them: such a wall counts too, though no street runs along it.
        if let Some(o) = own.as_ref().filter(|o| o.knows(b.id)) { for p in &parts { o.also(b.id, &kit::straight(&rings(p)[0]), &mut walls, &g) } }
        let base = walls.iter().flat_map(|w| [w.0, w.1, mix(w.0, w.1, 0.5)]).map(|p| g.at(p) + surface::KERB).fold(high, f64::max);
        let top = base + tall;
        let split = if arch { split.min(top - 3.0) } else { top };
        // A house that somebody photographed is built the way it really is.
        if let Some(o) = own.as_ref().filter(|o| o.knows(b.id)) { let (n, m) = o.lost(b.id, &walls, &g); lost.0 += n; lost.1 += m }
        let real = own.as_ref().filter(|o| o.knows(b.id)).and_then(|o| Some((o, None, o.top(b.id, &walls, &g)?)));
        // Nobody photographed it: it gets the front of a photographed house of its kind and height near by. Of the low ones three in ten keep the front of our own kit.
        let real = real.or_else(|| {
            if walls.is_empty() || (top - base < 8.5 && (!low_too || chance(b.outer[0], 79) < 0.3)) || which == kit::OLD_CITY { return None }
            let main = walls.iter().max_by(|a, b| dist(a.0, a.1).total_cmp(&dist(b.0, b.1)))?;
            let long = dist(main.0, main.1);
            // On a slope the walls differ in height: the front has to fit the longest.
            let foot = g.at(mix(main.0, main.1, 0.5)) + surface::KERB;
            let style = ["oilboom", "", "soviet", "stalin", "soviet", "new", "glass"][which];
            let d = own::borrow(&donors, b.id, style, b.outer[0], top - foot, long, full)?;
            // The height is mostly a guess: when the lender is about as high, its floors stay as they are.
            Some((own.as_ref()?, Some(d), if (0.88..1.14).contains(&((top - foot) / d.high)) { foot + d.high } else { top }))
        });
        if let Some((o, like, roof_at)) = real {
            let shops: Vec<bool> = walls.iter().map(|(u, v)| { let mid = mix(*u, *v, 0.5); busy(mid) || m.roads.iter().zip(&net.roads).filter(|(r, _)| trading(r)).any(|(_, l)| l.iter().step_by(2).any(|i| dist(net.p[*i], mid) < 22.0)) }).collect();
            // What a photo of it leaves open comes from a house of its own kind near by.
            let spare = if like.is_some() { None } else {
                walls.iter().max_by(|a, b| dist(a.0, a.1).total_cmp(&dist(b.0, b.1))).and_then(|w| own::borrow(&donors, b.id, &o.looks(b.id).0, b.outer[0], roof_at - g.at(mix(w.0, w.1, 0.5)) - surface::KERB, dist(w.0, w.1), full))
            };
            let (mut cuts, mut tips) = (vec![], vec![]);
            // Its photographed front stands before the plain body and opens in the same places.
            let below = ways_through(&parts, low - 1.0);
            let (seen, more) = o.build(&mut pieces, &mut t, &g, b.id, b.outer[0], &walls, &shops, roof_at, like, spare, (&mut cuts, &mut tips, &below));
            if like.is_none() { shown.extend(o.shown(b.id, &walls, &g)); by_rhythm += more } else { lent += 1; by_loan += more }
            by_photo += seen;
            // Its back walls get the far picture of the kit that is most like it, in the real colour.
            let (style, colour) = o.looks(like.map_or(b.id, |d| d.house));
            let k = match style.as_str() { "oilboom" => 0, "stalin" => 3, "soviet" => if roof_at - base > 17.0 { 4 } else { 2 }, "new" => if roof_at - base > 24.0 { 5 } else { 3 }, "glass" => 6, "oldcity" => kit::OLD_CITY, _ => 1 };
            let back = kits[k].back(colour);
            let mut ok = false;
            use geo::BooleanOps;
            let tips = geo::MultiPolygon::new(tips.iter().map(|r| poly(r, &[])).collect());
            let parts: Vec<_> = if tips.0.is_empty() { parts } else { parts.iter().flat_map(|p| p.difference(&tips).0).collect() };
            let up_to = if arch { split.min(roof_at - 3.0) } else { roof_at };
            let below = ways_through(&parts, low - 1.0);
            let_through += usize::from(!below.is_empty());
            cuts.extend(below);
            for p in &parts { ok |= add_house(&mut t, p, low - 1.0, up_to, base + kits[k].rest(0), k, &kits[k], false, (back, paint.1), &cuts); skin.house.add(p.clone()); if !arch { dress::roof(&mut pieces, p, roof_at, kit::KITS[k]) } }
            if arch { arches += 1; for p in if tips.0.is_empty() { vec![whole.clone()] } else { whole.difference(&tips).0 } { ok |= add_house(&mut t, &p, up_to, roof_at, base + kits[k].rest(0), k, &kits[k], true, (back, paint.1), &cuts); dress::roof(&mut pieces, &p, roof_at, kit::KITS[k]) } }
            known.push(serde_json::json!({"id": b.id, "kit": kit::KITS[k], "low": low, "base": base, "top": roof_at, "upper": upper, "arch": arch, "guess": *h, "photo": like.is_none(), "like": like.map(|d| d.house),
                "rings": parts.iter().map(|p| rings(p)[0].clone()).collect::<Vec<_>>(), "walls": walls.iter().map(|w| [w.0[0], w.0[1], w.1[0], w.1[1]]).collect::<Vec<_>>()}));
            photographed += like.is_none() as usize;
            if ok { built += 1 } else { bad.push(b.id) }
            continue
        }
        let first = base + tall - kit.rest(upper);
        for (u, v) in &walls {
            let mid = mix(*u, *v, 0.5);
            let shops = busy(mid) || m.roads.iter().zip(&net.roads).filter(|(r, _)| trading(r))
                .any(|(_, l)| l.iter().step_by(2).any(|i| dist(net.p[*i], mid) < 22.0));
            kit::front(kit, &mut pieces, &mut t, &g, *u, *v, base, upper, shops, b.outer[0]);
            fronts += 1;
        }
        worn[which] += 1;
        // What the photo tool has to know to find each house in the pictures.
        known.push(serde_json::json!({"id": b.id, "kit": kit::KITS[which], "low": low, "base": base, "top": top, "upper": upper, "arch": arch, "guess": *h,
            "rings": parts.iter().map(|p| rings(p)[0].clone()).collect::<Vec<_>>(), "walls": walls.iter().map(|w| [w.0[0], w.0[1], w.1[0], w.1[1]]).collect::<Vec<_>>()}));
        let mut ok = false;
        if arch { dress::roof(&mut pieces, &whole, top, kit::KITS[which]) } else { for p in &parts { dress::roof(&mut pieces, p, split, kit::KITS[which]) } }
        let cuts = ways_through(&parts, low - 1.0);
        let_through += usize::from(!cuts.is_empty());
        for p in &parts { ok |= add_house(&mut t, p, low - 1.0, split, first, which, kit, false, paint, &cuts); skin.house.add(p.clone()) }
        if arch { arches += 1; ok |= add_house(&mut t, &whole, split, top, first, which, kit, true, paint, &[]) }
        if g.is_sea(b.outer[0]) { in_sea += 1 }
        if ok { built += 1 } else if parts.is_empty() { dropped += 1 } else { bad.push(b.id) }
    }
    println!("under the street: {let_through} houses let a passage through their walls below the ground");
    // Ways for people under and over the big roads. The stairs down are holes in the pavement.
    let inside = |l: &Layer, p: P, r: f64| l.near([p[0] - r, p[1] - r], [p[0] + r, p[1] + r]).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) });
    let mut laid_ways: Vec<(usize, f64)> = vec![];
    let (stairs, mut takes, climbs) = {
        let room = |p: P| g.holds(p, 1.0) && !inside(&skin.road, p, 0.1) && !inside(&skin.house, p, 0.1) && !inside(&skin.water, p, 0.1) && !inside(&plan.down, p, 0.1) && !g.is_sea(p) && !clear.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
        // For tools/underpass_ground.py, which lays them: where a stair may come up round each mouth, 45 m each way, a spot every half metre. The same question as below, so both agree.
        if std::env::var("UNDER").is_ok() {
            const WIDE: usize = 181;
            let free: Vec<serde_json::Value> = ways.nets.iter().flat_map(|n| n.asked.iter().map(move |at| (n, at))).map(|(n, at)| {
                let o = [at[0] - 45.0, at[1] - 45.0];
                let rows: Vec<String> = (0..WIDE).map(|j| (0..WIDE).map(|i| if room([o[0] + i as f64 * 0.5, o[1] + j as f64 * 0.5]) { '1' } else { '0' }).collect()).collect();
                json!({"id": n.id, "x": o[0], "y": o[1], "step": 0.5, "rows": rows})
            }).collect();
            std::fs::write(out.join("under.json"), serde_json::to_vec(&free).unwrap()).expect("write under.json");
        }
        // The passages with everything in them: only where each stair comes out at the street, on free pavement, and no road below the ground runs through.
        let (mut uneven, mut full, mut crossed) = (vec![], vec![], vec![]);
        let sunk: Vec<(P, P, f64)> = net.roads.iter().enumerate().filter(|(i, _)| m.roads[*i].level < 0).flat_map(|(i, l)| { let half = wide[i].iter().copied().fold(3.0, f64::max); l.windows(2).map(|w| (net.p[w[0]], net.p[w[1]], half)).collect::<Vec<_>>() }).collect();
        for (i, n) in ways.nets.iter().enumerate() {
            if n.mouths.is_empty() || n.mouths.iter().any(|m| !g.holds(m.at, 20.0)) { continue }
            let street = |p: P| g.at(p) + if inside(&skin.pave, p, 0.1) { surface::KERB } else { 0.0 };
            let base = match n.base(&street) { Ok(z) => z, Err(d) => { uneven.push(format!("{} {d:.1}", n.id)); continue } };
            if let Some(m) = n.mouths.iter().find(|m| m.spots(0.3).iter().any(|p| !room(*p))) { 
                // What stands or lies there, for `ROUND=1`: the first thing found at each mouth without room.
                let what = |p: P| if inside(&skin.road, p, 0.1) { "road" } else if inside(&skin.house, p, 0.1) { "house" } else if inside(&plan.down, p, 0.1) { "a ramp or a cutting" } else if inside(&skin.water, p, 0.1) || g.is_sea(p) { "water" } else { "kept clear" };
                let at = |m: &under::Mouth| { let bad: Vec<P> = m.spots(0.3).into_iter().filter(|p| !room(*p)).collect(); bad.first().map(|p| format!("{:.0} {:.0}: {} at {} of {} spots", m.at[0], m.at[1], what(*p), bad.len(), m.spots(0.3).len())) };
                full.push(format!("{} at {}", n.id, if std::env::var("ROUND").is_ok() { n.mouths.iter().filter_map(at).collect::<Vec<_>>().join("; ") } else { format!("{:.0} {:.0}", m.at[0], m.at[1]) })); continue }
            if n.floor().any(|(p, _)| sunk.iter().any(|(a, b, half)| to_wall(p, *a, *b) < half + 3.0)) { crossed.push(n.id.clone()); continue }
            laid_ways.push((i, base));
        }
        println!("under the street: {} of {} nets of passages; {} on uneven ground, {} with no room for a stair, {} where a road runs below", laid_ways.len(), ways.nets.iter().filter(|n| !n.mouths.is_empty()).count(), uneven.len(), full.len(), crossed.len());
        if std::env::var("ROUND").is_ok() { println!("  uneven {uneven:?}\n  no room {full:?}\n  crossed {crossed:?}") }
        // One of them takes the place of the stairs that led nowhere.
        let near = |p: P| laid_ways.iter().any(|(i, _)| ways.nets[*i].mouths.iter().any(|m| dist(m.at, p) < 25.0 || dist(m.hole[1], p) < 25.0));
        let mut stairs = spans::Dress::stairs(&spans, &room);
        stairs.retain(|s| !near(s.0));
        let mut takes: Vec<P> = vec![];
        let mut over = 0;
        let holes: Vec<geo::Polygon<f64>> = stairs.iter().map(|s| poly(&s.3, &[])).collect();
        let apart = |p: P| room(p) && holes.iter().zip(&stairs).all(|(h, s)| dist(p, s.0) > 6.0 || !osm::inside(p, &rings(h)[0]));
        let mut d = spans::Dress { kit: &spans, t: &mut t, g: &g, out: &mut pieces, metres: [0.0; 4], stood: [0; 3], asphalt: None };
        for (a, b, _) in &spans.foot { if let Some(p) = d.foot_bridge(*a, *b, &apart) { takes.extend(p); over += 1 } }
        println!("on foot: {} stairs down of {} known, {over} of {} bridges", stairs.len(), spans.stairs.len(), spans.foot.len());
        // All the others that the map knows.
        let (mut up, mut none, mut climbs) = (0, vec![], vec![]);
        for o in m.over.iter().filter(|o| !spans.foot.iter().any(|f| f.2 == o.id)) {
            let below = spans::over::under(&m, &net, &wide, &|p| g.at(p), o.line[0], o.line[o.line.len() - 1]);
            match below.and_then(|b| d.over(o, &b, &apart)) { Some(p) => { takes.extend(p); climbs.extend(o.steps.iter().flatten().cloned()); up += 1 } None => none.push(o.id) }
        }
        println!("on foot over the roads, from the map: {up} bridges up, no room or no road for {}: {none:?}", none.len());
        let (mut round, mut left) = (vec![], vec![]);
        for (id, l) in &m.bent { match d.bent(l, &|a, b| spans::over::under(&m, &net, &wide, &|p| g.at(p), a, b), &apart, &|p| skin.house.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]))) { Some(p) => { takes.extend(p); round.push(*id) } None => left.push(*id) } }
        println!("bridges for people that bend: up {round:?}, no road below or no way down {left:?}");
        (stairs, takes, climbs)
    };
    // The stairs of these bridges are not stairs up a hill.
    m.stairs.retain(|l| !climbs.contains(l) && !climbs.iter().any(|c| c.len() == l.len() && c[0] == l[l.len() - 1] && c[c.len() - 1] == l[0]));
    for s in &stairs {
        plan.down.add_kind(poly(&s.3, &[]), 0);
        for i in 0..=11 { for j in -1..=1 { let (x, y) = (-4.6 + i as f64 * 0.85, j as f64 * 0.9); takes.push([s.0[0] + s.1[0] * x - s.1[1] * y, s.0[1] + s.1[1] * x + s.1[0] * y]) } }
    }
    // A sunken court of a famous building brings its own floor and walls: the ground is open there.
    for x in every("holes") { plan.down.add_kind(poly(&line(&x["outline"]), &[]), 0) }
    for m in laid_ways.iter().flat_map(|(i, _)| &ways.nets[*i].mouths) { plan.down.add_kind(poly(&m.hole, &[]), 0); takes.extend(m.spots(0.8)) }
    // Every stair down to a passage, with the 4 m before its first step: no fence, no kiosk, no swing, no other stair in the way.
    let mut way_down = things::Taken::default();
    for m in laid_ways.iter().flat_map(|(i, _)| &ways.nets[*i].mouths) {
        for p in m.spots(0.8).into_iter().chain(m.before(4.0)) { way_down.add(p, 1.0) }
        takes.extend(m.before(4.0));
    }
    // The way into the metro has a tall post with an M on a red box wherever it is a door in the street (`posts`). It stands on the free spot nearest to the one asked for, and like the ones at the stairs with nothing close by that could hide it.
    // From where a driver looks for a sign at `at`: every lane on the ground or over it, as long as no house and no famous building stands between.
    // Of the famous building on whose ground the sign itself stands its real walls count, not its box: a station has its signs between its own halls.
    type Walls = Vec<[[f64; 3]; 3]>;
    let walls_at = |at: P| -> Walls { marks.iter().filter(|k| k.holds(at)).filter_map(|k| Some((k, hull_of(std::path::Path::new(&k.file), &k.model)?))).flat_map(|(k, shape)| {
        let r = k.right();
        shape.into_iter().map(move |c| c.map(|q| [k.at[0] + r[0] * q[0] + k.out[0] * q[2], k.at[1] + r[1] * q[0] + k.out[1] * q[2], k.z + q[1]]))
    }).collect() };
    let lanes_to = |at: P, home: P| {
        let far = |p: P| (sight::FROM[0]..sight::FROM[1]).contains(&dist(p, at));
        let sees = |p: P| { let n = (dist(p, at) / 1.5).ceil(); (1..n as usize).all(|k| { let q = mix(p, at, k as f64 / n); !inside(&skin.house, q, 0.0) && !marks.iter().any(|m| !m.holds(home) && m.holds(q)) }) };
        let mut eyes: Vec<[f64; 3]> = vec![];
        for (_, l) in m.roads.iter().zip(&net.roads).filter(|(r, _)| r.level >= 0) { for w in l.windows(2) {
            let (a, b) = (net.p[w[0]], net.p[w[1]]);
            let long = dist(a, b);
            if long < 0.1 || dist(a, at) > sight::FROM[1] + long { continue }
            let n = (long / 5.0).ceil() as usize;
            for k in 0..n { let t = (k as f64 + 0.5) / n as f64; for off in [-3.0, 3.0] {
                let p = mix(a, b, t);
                let p = [p[0] + (b[1] - a[1]) / long * off, p[1] - (b[0] - a[0]) / long * off];
                if far(p) && inside(&skin.road, p, 0.0) && sees(p) { eyes.push([p[0], p[1], g.at(p) + net.up[w[0]] * (1.0 - t) + net.up[w[1]] * t]) }
            } }
        } }
        eyes
    };
    let past = |at: P, eyes: &[[f64; 3]], walls: &Walls| -> Vec<[f64; 3]> { let foot = [at[0], at[1], g.at(at)]; eyes.iter().filter(|e| !sight::walled(foot, **e, walls)).copied().collect() };
    let drivers = |at: P| past(at, &lanes_to(at, at), &walls_at(at));
    let red_m: Vec<(P, P)> = every("posts").filter_map(|x| {
        let (at, turn) = (spot(x), x["turn"].as_f64().unwrap_or(0.0).to_radians());
        let round = |c: P, r: f64, n: usize| (0..n).map(move |k| { let a = std::f64::consts::TAU * k as f64 / n as f64; [c[0] + r * a.cos(), c[1] + r * a.sin()] });
        let free = |p: P| round(p, 0.7, 8).all(|q| g.holds(q, 1.0) && !inside(&skin.road, q, 0.1) && !inside(&skin.house, q, 0.1) && !inside(&plan.down, q, 0.1));
        let found = (0..=16).flat_map(|r| round(at, r as f64 * 0.5, 16)).find(|p| free(*p));
        // Where the building of the station itself hides it from a part of the street, a few steps to the side.
        let found = found.map(|p| {
            let had = drivers(p).len();
            let better = (1..=7).flat_map(|r| round(p, r as f64, 12)).filter(|q| free(*q) && dist(*q, at) < x["reach"].as_f64().unwrap_or(9.0)).map(|q| (drivers(q).len(), q)).fold((had, p), |a, b| if b.0 > a.0 + a.0 / 20 { b } else { a });
            if better.0 > had { println!("red M: {} moved {:.1} m, seen from {} places instead of {had}", x["name"].as_str().unwrap_or(""), dist(better.1, p), better.0) }
            better.1
        });
        match found { Some(p) => println!("red M: {} at {:.1} {:.1}, {:.1} m from the spot asked for", x["name"].as_str().unwrap_or(""), p[0], p[1], dist(p, at)), None => println!("FAIL no room for the red M of {} at {:.0} {:.0}", x["name"].as_str().unwrap_or(""), at[0], at[1]) }
        found.map(|p| (p, [turn.sin(), turn.cos()]))
    }).collect();
    // The M of a stair beside or inside a hall: where the hall hides it from more than one of ten drivers it goes to the spot near by where most of them see it.
    for (i, base) in &laid_ways { for (k, at) in ways.nets[*i].posts() {
        let walls = walls_at(at);
        if walls.is_empty() { continue }
        // How many see it, and the part that has only the hall before it: of all, or of those far away who look for it, whichever is more.
        let count = |p: P| {
            let all = lanes_to(p, at);
            let see = past(p, &all, &walls);
            let far = |l: &[[f64; 3]]| l.iter().filter(|e| dist([e[0], e[1]], p) > 75.0).count();
            let hid = |n: usize, of: usize| if of == 0 { 0.0 } else { 1.0 - n as f64 / of as f64 };
            (see.len(), hid(see.len(), all.len()).max(hid(far(&see), far(&all))))
        };
        let (had, hid) = count(at);
        let name = &ways.nets[*i].id;
        if hid <= sight::WALLED { println!("red M: {name} at {:.1} {:.1} stays, its hall hides it from {:.0} %, {had} places see it", at[0], at[1], hid * 100.0); continue }
        let ring = |p: P, r: f64, n: usize| (0..n).map(move |k| { let a = std::f64::consts::TAU * k as f64 / n as f64; [p[0] + r * a.cos(), p[1] + r * a.sin()] });
        let free = |p: P| ring(p, 0.7, 8).all(|q| g.holds(q, 1.0) && !inside(&skin.road, q, 0.1) && !inside(&skin.house, q, 0.1) && !inside(&plan.down, q, 0.1) && !marks.iter().any(|m| !m.holds(at) && m.holds(q)))
            && way_down.free(p, 0.5) && { let z = g.at(p); let c = [p[0], p[1], z + 1.2]; ring(p, 1.0, 8).all(|q| !walls.iter().any(|t| sight::crosses(c, [q[0], q[1], z + 1.2], t))) && !walls.iter().any(|t| sight::crosses(c, [p[0], p[1], z + 40.0], t)) };
        // A step farther has to be worth two of a hundred drivers.
        let best = (1..=13).flat_map(|r| ring(at, r as f64, 16)).filter(|q| free(*q)).map(|q| { let (n, h) = count(q); ((h <= sight::WALLED, n as f64 * (1.0 - 0.02 * dist(q, at))), q, n, h) }).max_by(|a, b| a.0.0.cmp(&b.0.0).then(a.0.1.total_cmp(&b.0.1)));
        match best {
            Some(((good, _), q, n, h)) if n > had + had / 10 || good && n * 10 >= had * 9 => {
                println!("red M: {name} at {:.1} {:.1} had its hall before it ({had} places, hidden from {:.0} %), now {:.1} m away at {:.1} {:.1}: {n} places, hidden from {:.0} %", at[0], at[1], hid * 100.0, dist(q, at), q[0], q[1], h * 100.0);
                let z = g.at(q) + if inside(&skin.pave, q, 0.0) { surface::KERB } else { 0.0 } - base;
                ways.nets[*i].put(k, q, z);
            }
            _ => println!("red M: {name} at {:.1} {:.1} stays though its hall hides it from {:.0} % ({had} places see it), the best place near by has {:?}", at[0], at[1], hid * 100.0, best.map(|b| (b.1, b.2, b.3))),
        }
    } }
    for p in red_m.iter().map(|p| p.0).chain(laid_ways.iter().flat_map(|(i, _)| ways.nets[*i].signs())) { for i in -2..=2 { for j in -2..=2 { takes.push([p[0] + i as f64, p[1] + j as f64]) } } }
    // Where a wall stands by the sea the land ends at the wall, with no earth in front of it.
    let water_side = quay::water_side(&m.coast, &|p, land| {
        let at = |far: f64| [p[0] + land[0] * far, p[1] + land[1] * far];
        g.holds(p, 12.0) && [-6.0, -9.0].iter().all(|k| g.is_sea(at(*k))) && !g.is_sea(at(7.0)) && !hit(&skin.house, at(0.6)) && !hit(&skin.road, at(0.6))
    });
    for q in &water_side { skin.quay.add(poly(q, &[])) }
    println!("{} m of quay end in the water without earth in front", (water_side.iter().map(|q| dist(q[0], q[3])).sum::<f64>()).round());
    // The yards of the low houses, each by itself, and the lawns of the blocks. Not where a photograph or a list says what lies there.
    let on_any = |layers: &[&Layer], p: P| layers.iter().any(|l| l.near(p, p).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) }));
    let away = |p: P| g.holds(p, 12.0) && !g.is_sea(p) && !osm::inside(p, &old_town) && !marks.iter().any(|k| dist(k.at, p) < 60.0);
    let mut plots = plots::plots(&m.buildings, &heights);
    plots.retain(|q| q.ring.iter().all(|p| away(*p)));
    let (courts, lawns) = {
        let to_road = |p: P, n: P, most: f64| (1..=(most / 0.5) as usize).map(|k| k as f64 * 0.5).find(|d| on_any(&[&skin.road, &skin.pave, &skin.corner], [p[0] + n[0] * d, p[1] + n[1] * d]));
        let plain = |p: P| !on_any(&[&skin.road, &skin.pave, &skin.corner, &skin.path, &skin.grass, &skin.bed, &skin.water, &skin.open, &skin.basin, &plan.down], p);
        let mut paved = plots::courts(&plots, &to_road);
        paved.retain(|r| (0..r.len()).all(|i| plain(r[i]) && plain(mix(r[i], r[(i + 1) % r.len()], 0.5))) && plain(osm::middle(r)));
        let around = |p: P| away(p) && plain(p) && !on_any(&[&skin.house], p) && (0..8).all(|k| { let a = k as f64 * std::f64::consts::FRAC_PI_4; let q = [p[0] + 1.6 * a.cos(), p[1] + 1.6 * a.sin()]; !on_any(&[&skin.road, &skin.pave, &skin.house], q) });
        let green = plots::lawns(&m.buildings, &heights, &around);
        println!("yards: {} low houses with one of their own, {} paved courts; {} lawns beside blocks", plots.len(), paved.len(), green.len());
        (paved, green)
    };
    let slabs = [looks::PAVES.iter().position(|n| *n == "slab").expect("slab"), looks::PAVES.iter().position(|n| *n == "tar").expect("tar")];
    for r in &courts { skin.path.add_kind(poly(r, &[]), slabs[(chance(r[0], 831) < 0.35) as usize]) }
    let mut own_lawns = Layer::default();
    for r in &lawns { skin.grass.add(poly(r, &[])); own_lawns.add(poly(r, &[])) }
    let covered = surface::lay(&mut t, &g, &skin, &plan);
    let (mut off, mut samples) = (0f64, 0);
    for mesh in t.t.iter().flat_map(|x| [&x[ROADS], &x[COBBLES]]) { for c in mesh.i.chunks(3) {
        let v: Vec<[f32; 3]> = c.iter().map(|i| mesh.v[*i as usize]).collect();
        let mid = [0, 1, 2].map(|k| (v[0][k] as f64 + v[1][k] as f64 + v[2][k] as f64) / 3.0);
        off = off.max((g.at([mid[0], mid[1]]) - mid[2]).abs());
        samples += 1;
    } }
    // Road, pavement, grass and bare ground together have to be the whole map: less is a hole, more is an overlap.
    let (sum, all): (f64, f64) = (covered.iter().sum::<f64>(), region.count() as f64 * TILE * TILE);
    let drawn: f64 = [GROUND, ROADS, COBBLES, GRASS, WATER].into_iter().chain(PAVES_AT..WALLS_AT).map(|k| t.t.iter().map(|x| flat_area(&x[k])).sum::<f64>()).sum::<f64>() + covered[5];
    let (levels, lifts) = level::build(&mut t, &g, &mut plan, &skin.road);
    level::check(&net, &lifts);
    dress_spans(&mut t, &mut pieces, &g, &plan, &lifts, &spans, &skin);
    println!("houses in the way of a bridge: {jammed} left out, {lowered} made lower");
    let (mut blocks, mut shut) = (0, vec![]);
    for (id, way) in &m.cuts {
        // Only where the street net really ends, with the width it has there.
        for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(&wide) { for (n, i) in [(r.nodes[0], 0), (r.nodes[r.nodes.len() - 1], l.len() - 1)] {
            if n == *id && l.len() > 1 { blocks += 1; shut.push((net.p[l[i]], w[i])); {
                // Not across a street that goes on beside this one: 8 November Avenue was closed by the end of a slip road.
                let (end, much) = (net.p[l[i]], w[i] + 12.0);
                let on: Vec<(P, P, f64)> = net.roads.iter().zip(&wide).filter(|(o, _)| !o.contains(&l[i])).flat_map(|(o, w)| o.windows(2).zip(w).map(|(s, w)| (net.p[s[0]], net.p[s[1]], *w))).filter(|(a, b, w)| to_wall(end, *a, *b) < much + w).collect();
                level::road_block(&mut t, &g, end, *way, w[i], &|p| on.iter().any(|(a, b, w)| to_wall(p, *a, *b) < w + 0.4))
            } }
        } }
    }
    let lane = from_lanes(&net, &wide);
    let (walls, ends) = add_walls(&mut t, &mut pieces, &g, &m, &clear, &lane, &way_down);
    println!("walls and fences of the map: {ends} pieces left out that ended within a metre of a lane");
    paint_squares(&mut t, &g, &every("paint").collect::<Vec<_>>(), &line);
    let (mut zebras, mut stops) = add_lines(&mut t, &g, &m, &net, &wide, &skin, &lifts, &looks, &photo);
    // Every third traffic light hangs over its road. The strip beside the first box comes last, so those in the city stay as they were.
    stops.sort_by_key(|s| !f.first(s.post));
    let (crossings, stars) = lights::times(&mut stops);
    println!("traffic lights: {crossings} crossings, {stars} of them stars where two ways that cross have green together, {} of them only photos know, {} places to wait", from_photos.len(), stops.len());
    let mut pen = airport::Pen { t: &mut t, g: &g, metres: 0.0 };
    pen.airfield(&m);
    println!("airfield: {} pieces of the map, {:.1} km of painted lines", m.air.len(), pen.metres / 1000.0);
    let yellow = big_roads.yellow(&mut t, &g, &m, &net, &lifts, &photo);
    let painted_zebras = zebras.len();
    let (painted, arrows) = photo.paint(&mut t, &mut pieces, &g, LINE_UP, &mut zebras);
    let crossings = zebras.len() - painted_zebras;
    println!("streets as photographed: {} stretches, {:.1} km of real kerbs, moved {:.1} m on average; {:.1} km of real lines, {} arrows, {} crossings", photo.all.len(), kerbs / 1000.0, moved, painted / 1000.0, arrows, crossings);

    let within = |l: &Layer, p: P| l.near(p, p).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) });
    // Pavement is a kerb higher than the road.
    let paved = |p: P| if within(&skin.pave, p) && !within(&skin.road, p) { surface::KERB } else { 0.0 };
    // `gap`: as far from a wall; `kerb`: from the asphalt.
    let clear_by = |p: P, gap: f64, kerb: f64| {
        let far = gap.max(kerb);
        let (lo, hi) = ([p[0] - far, p[1] - far], [p[0] + far, p[1] + far]);
        g.holds(p, 0.0) && !g.is_sea(p) && [(&skin.house, gap), (&skin.road, kerb)].iter().all(|(l, gap)| l.near(lo, hi).iter().all(|s| {
            let r = &rings(s)[0];
            !osm::inside(p, r) && (*gap == 0.0 || (0..r.len()).all(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) > *gap))
        }))
    };
    // What stands beside a street stands with all of it beside the street, not only with its middle.
    let open = |p: P, gap: f64| clear_by(p, gap, gap.min(0.4));
    let rail = dress::shore(&mut pieces, &g, &m.coast, &|p| open(p, 0.3) && !boulevard.holds(p, 0.0));
    let set = boulevard.furnish(&mut pieces, &g, &|p| open(p, 0.3));
    println!("Seaside Boulevard: {} m of sea wall, {} lamps, {} benches, {} bins and flower boxes", set[0], set[1], set[2], set[3]);
    println!("{rail:.0} m of rail along the water, {} pieces on roofs", pieces.iter().filter(|p| p.part.starts_with("Roof")).count());
    let (mut standing, mut known_walls) = (things::Taken::default(), things::Taken::default());
    for w in &m.walls { for s in w.0.windows(2) { let n = (dist(s[0], s[1]) / 0.8).ceil().max(1.0); for k in 0..=n as usize { let p = mix(s[0], s[1], k as f64 / n); standing.add(p, 0.15); known_walls.add(p, 0.15) } } }
    for p in &takes { standing.add(*p, 0.5) }
    for p in pieces.iter().filter(|p| p.part.ends_with("Quay") && p.part != "RailQuay") { standing.add([p.at[0], p.at[1]], 0.9) }
    let seen: Vec<things::Thing> = a.iter().skip(5).filter(|p| p.contains("mapillary-things")).flat_map(|p| things::read(p, &f))
        // No lit adverts in the Old City or at its gates: the walls there are bare in every photo. None before a famous building either.
        .filter(|t| t.kind != "object--sign--advertisement" || !(marks.iter().any(|k| dist(k.at, t.at) < 25.0 + k.size[0].abs().max(k.size[1].abs()).hypot(k.size[2].abs().max(k.size[3].abs()))) || osm::inside(t.at, &old_town) || (0..old_town.len()).any(|i| to_wall(t.at, old_town[i], old_town[(i + 1) % old_town.len()]) < 45.0))).collect();
    big_roads.build(&mut pieces, &g, &m, &|p| [&skin.house, &skin.path, &skin.water].iter().any(|l| within(l, p)), &paved);
    let big_roads = big_roads;
    let paved = |p: P| paved(p) + big_roads.raise(p);
    // The stairs of the hills come before everything that stands about.
    let (many, steps, up) = stairs::build(&mut t, &m.stairs, 2.4, &|p| g.at(p) + paved(p), &|p| ![&skin.house, &skin.road, &skin.water].iter().any(|l| within(l, p)) && way_down.free(p, 1.3) && !marks.iter().any(|k| k.holds(p)), &mut standing);
    if std::env::var("ROUND").is_ok() { for k in &marks { let n: f64 = m.stairs.iter().flat_map(|l| l.windows(2)).map(|w| { let n = (dist(w[0], w[1]) / 0.5).ceil() as usize; (0..n).filter(|i| k.holds(mix(w[0], w[1], *i as f64 / n as f64))).count() as f64 * 0.5 }).sum(); if n > 0.0 { println!("stairs on the model {}: {n:.0} m, it is {:.0} x {:.0} m", k.name, k.body[1] - k.body[0], k.body[3] - k.body[2]) } } }
    println!("stairs: {many} of {} climb, {steps} steps, {up:.0} m together", m.stairs.len());
    // First what everybody knows, then lamps, benches and trees find a place beside it.
    println!("{} statues, memorials and fountains", monuments::place(&monuments, &mut spans::Dress { kit: &spans, t: &mut t, g: &g, out: &mut pieces, metres: [0.0; 4], stood: [0; 3], asphalt: None }, &mut standing, &paved, &|p| within(&skin.house, p) || within(&skin.road, p)));
    let (real, placed) = things::place(&mut pieces, &mut standing, &seen, &streets, &m, &g, &mut stops, &open, &paved, &big_roads, &lamps);
    let mut lamps_seen = real.clone();
    let mut lit = things::Taken::default();
    for p in &real { lit.add(*p, 9.9) }
    // Then what the readers of house and street photos wrote down.
    let mut noted: Vec<(String, P, P)> = own.as_ref().map_or(vec![], |o| o.before());
    noted.extend(photo.stand());
    noted.retain(|(w, p, _)| !((w == "tree" || tree::named(w).is_some()) && is_bare(*p)));
    // The way a thing looks: `turn` in degrees from north, with the clock, as for the houses.
    let faces = |x: &serde_json::Value| { let t = x["turn"].as_f64().unwrap_or(0.0).to_radians(); [t.sin(), t.cos()] };
    noted.extend(every("trees").filter(|x| !x["up"].is_number()).map(|x| {
        let word = x["kind"].as_str().unwrap_or("tree");
        assert!(word == "tree" || tree::named(word).is_some(), "things.json: no tree is called {word}");
        (word.to_string(), spot(x), [0.0, 1.0])
    }));
    // What has a model of its own comes as single things; the rest are the street things we have.
    let mut props = vec![];
    for (list, plain) in [("lamps", "lamp"), ("benches", "bench"), ("models", "")] { for x in every(list) {
        let (p, model) = (spot(x), x["model"].as_str().or(x["kind"].as_str()).unwrap_or(plain));
        let Some(file) = a.iter().skip(5).filter(|q| q.ends_with("things.json")).map(|q| std::path::Path::new(q).with_file_name(format!("{model}.glb"))).find(|q| q.exists()) else {
            if plain.is_empty() { panic!("things.json names a model that is not there: {model}") }
            noted.push((plain.to_string(), p, faces(x)));
            continue
        };
        let o = faces(x);
        props.push(json!({"name": x["name"].as_str().unwrap_or(model), "model": model, "file": file.to_string_lossy(), "at": [p[0], p[1], g.at(p) + paved(p)], "turn": (-o[0]).atan2(-o[1]).to_degrees()}));
    } }
    let mut trees_seen: Vec<(P, String)> = vec![];
    let mut noted_things = 0;
    for (word, p, look) in &noted {
        let mut size = 1.0;
        let part = match word.as_str() {
            w if w == "tree" || tree::named(w).is_some() => { trees_seen.push((*p, word.clone())); continue }
            "lamp" => if let Some((k, _)) = streets.lane(*p).filter(|x| x.off < 7.0).and_then(|x| big_roads.lamp(x.road, *p)) { k }
                else if let Some(x) = streets.lane(*p) { let (k, s) = lamps.part(x.road, &m.roads[x.road].kind, m.roads[x.road].width > 10.0, *p); size = s; k } else { "LampOne" },
            "post" | "bollard" => "Bollard", "bin" => "BinOrange", "bench" => "Bench", "planter" => "PlanterStone", "kiosk" => "Kiosk", "pole" => "PoleConcrete", "barrier" => "FenceIron",
            _ => continue,
        };
        let room = match part { "Kiosk" => 1.4, "LampTwin" | "LampOne" | "LampRoadOne" | "LampRoadTwo" | "LampRoadTee" | "LampRoadFour" => 1.5, "Bench" | "PlanterStone" | "FenceIron" => 0.7, _ => 0.3 };
        if !standing.free(*p, room) || !open(*p, 0.25) { continue }
        standing.add(*p, room);
        if part.starts_with("Lamp") { lit.add(*p, 1.0); lamps_seen.push(*p) }
        noted_things += 1;
        pieces.push(kit::Piece { size: [size; 3], ..things::piece(part, *p, g.at(*p) + paved(*p), *look) });
    }
    for (part, p, way, long) in photo.fences() {
        if !standing.free(p, 0.3) || within(&skin.road, p) || within(&skin.house, p) { continue }
        noted_things += 1;
        let mut piece = kit::Piece::new(part, [p[0], p[1], g.at(p) + paved(p)], (-way[1]).atan2(way[0]).to_degrees());
        piece.size[0] = long;
        pieces.push(piece);
        standing.add(p, 0.9);
    }
    let tall = big_roads.light(&mut pieces, &mut standing, &lamps_seen, &g, &open, &paved);
    for p in &big_roads.spots { standing.add(*p, 0.15) }
    let guessed = guess_lamps(&m, &net, &lamps_seen, &lit, &mut standing, &open, &big_roads);
    for (p, look, road, wide) in &guessed {
        let (part, size) = lamps.part(*road, &m.roads[*road].kind, *wide, *p);
        pieces.push(kit::Piece { size: [size; 3], ..things::piece(part, *p, g.at(*p) + paved(*p), *look) });
    }
    let doc = extra("cars.json").map(|p| -> serde_json::Value { serde_json::from_slice(&std::fs::read(p).expect("read cars")).expect("cars as JSON") });
    let kinds = things::car_kinds(doc.as_ref());
    // Barriers that lift stand across their street: one arm, or two that meet when it is wide.
    let mut barriers = vec![];
    // Middle of the lane, the way one drives, half the width, and the sides a post stands on: 1 is right.
    let mut bars: Vec<(P, P, f64, f64, Vec<f64>)> = every("barriers").map(|x| {
        let (p, way) = (spot(x), x["drive_deg"].as_f64().unwrap_or(0.0).to_radians());
        (p, [way.cos(), way.sin()], g.at(p), x["arm_m"].as_f64().unwrap_or(4.0) / 2.0 - 0.2, vec![if x["post_side"] == "left" { -1.0 } else { 1.0 }])
    }).collect();
    let yards_own = bars.len();
    for id in &m.gates {
        let at = m.pos.get(id).copied().unwrap_or([f64::MAX; 2]);
        if bars[..yards_own].iter().any(|s| dist(s.0, at) < 12.0) { continue }
        let Some((me, k)) = m.roads.iter().enumerate().filter(|(_, r)| r.nodes.contains(id) && r.level == 0).map(|(me, _)| {
            let l = &net.roads[me];
            (me, (0..l.len()).min_by(|a, b| dist(net.p[l[*a]], at).total_cmp(&dist(net.p[l[*b]], at))).unwrap())
        }).next() else { continue };
        let l = &net.roads[me];
        let (p, a, b) = (net.p[l[k]], net.p[l[k.saturating_sub(1)]], net.p[l[(k + 1).min(l.len() - 1)]]);
        let d = dist(a, b).max(1e-6);
        let half = wide[me][k].max(1.6);
        bars.push((p, [(b[0] - a[0]) / d, (b[1] - a[1]) / d], g.at(p) + net.up[l[k]], half, if half > 3.3 { vec![1.0, -1.0] } else { vec![1.0] }));
    }
    for (p, u, ground, half, sides) in &bars {
        for side in sides {
            let o = [u[1] * side, -u[0] * side];
            let q = [p[0] + o[0] * (half + 0.35), p[1] + o[1] * (half + 0.35)];
            if skin.house.near(q, q).iter().any(|s| osm::inside(q, &rings(s)[0])) { continue }
            let (z, turn) = (ground + 0.95, o[1].atan2(-o[0]).to_degrees());
            pieces.push(kit::Piece::new("BarrierPost", [q[0], q[1], z], turn));
            barriers.push(json!({"at": [q[0], q[1], z], "turn": turn, "arm": if sides.len() > 1 { half + 0.2 } else { 2.0 * half + 0.4 }}));
            standing.add(q, 0.5);
        }
        // Nobody parks in the way.
        for i in -2..=2 { standing.add([p[0] + u[0] * i as f64 * 2.5, p[1] + u[1] * i as f64 * 2.5], half + 0.3) }
    }
    println!("barriers that lift: {} arms at {} places", barriers.len(), bars.len());
    let stops_made = things::bus_stops(&mut pieces, &mut standing, &m.bus_stops, &streets, &g, &|p, gap, kerb| clear_by(p, gap, kerb) && (kerb < things::BESIDE || lane(p) >= kerb), &paved);
    let mut low_walls: Vec<Vec<P>> = vec![];
    let big_street = |r: usize| matches!(m.roads[r].kind.trim_end_matches("_link"), "trunk" | "primary" | "secondary" | "tertiary");
    let hedges = things::hedges(&mut pieces, &standing, &m.greens, &streets, &g, &|p| is_bare(p) || [&skin.path, &skin.road, &skin.pave, &skin.house, &skin.water].iter().any(|l| within(l, p)), &big_street, &every("hedged").map(|x| f.to_m(x["lat"].as_f64().unwrap(), x["lon"].as_f64().unwrap())).collect::<Vec<P>>(), &mut low_walls);
    let sides: Vec<&(Vec<P>, f64)> = { let spots: Vec<P> = every("hedged_walks").map(|x| f.to_m(x["lat"].as_f64().unwrap(), x["lon"].as_f64().unwrap())).collect(); m.paths.iter().filter(|w| spots.iter().any(|p| w.0.windows(2).any(|l| to_wall(*p, l[0], l[1]) < 2.0))).collect() };
    let green_sides = things::beside(&mut pieces, &standing, &sides, &g, &|p| [&skin.path, &skin.road, &skin.pave, &skin.house, &skin.water].iter().any(|l| within(l, p)), &mut low_walls);
    println!("walks between hedges, from photos: {} of them, {green_sides:.0} m of hedge", sides.len());
    let on = |layers: &[&Layer], p: P| layers.iter().any(|l| l.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0])));
    // Our own buildings and the Old City are copied from photos: no guessed walls near them.
    let famous: Vec<(P, f64)> = marks.iter().map(|k| (k.at, k.size[0].abs().max(k.size[1].abs()).hypot(k.size[2].abs().max(k.size[3].abs())) + 30.0)).collect();
    let ours = |p: P| osm::inside(p, &old_town) || famous.iter().any(|(at, far)| dist(*at, p) < *far);
    let lines: Vec<Vec<P>> = net.roads.iter().map(|r| r.iter().map(|i| net.p[*i]).collect()).collect();
    let low = yards::low(&m, &heights);
    let has: Vec<P> = pieces.iter().filter(|p| ["Pole", "Lamp", "Lyre"].iter().any(|n| p.part.starts_with(n))).map(|p| [p.at[0], p.at[1]]).collect();
    let before = pieces.len();
    pieces.retain(|p| !p.part.starts_with("Pole") || !boulevard.holds([p.at[0], p.at[1]], 3.0));
    println!("{} poles for wires left out on the Seaside Boulevard", before - pieces.len());
    let own_poles = wires::rows(&m, &lines, &|p| !ours(p) && low(p), &|p| !open(p, 0.12) || !standing.free(p, 0.6), &has);
    for (p, look) in &own_poles {
        standing.add(*p, 0.25);
        pieces.push(things::piece(if chance(*p, 71) < 0.5 { "PoleConcrete" } else { "PoleWood" }, *p, g.at(*p) + paved(*p), *look));
    }
    // Where two roads run side by side, the kerb of one can be a lane of the other.
    let all_lanes = bigroads::Lanes::new(&net, &wide);
    let posts = pieces.len();
    pieces.retain(|x| !bigroads::post(x.part) || !(all_lanes.on([x.at[0], x.at[1]], x.at[2], &g) || within(&skin.road, [x.at[0], x.at[1]])));
    println!("{} lamps and poles taken off a lane", posts - pieces.len());
    let hung = wires::build(&mut pieces, &m, &heights, &streets, &|p| g.at(p), &|p| within(&skin.house, p));
    println!("wires: {} poles on small streets, {} of them our guess; {} wires from pole to pole, {} to houses", hung[0], own_poles.len(), hung[1], hung[2]);
    let mut road_rows: Vec<(&'static str, Vec<P>)> = vec![];
    let fences: Vec<(P, P)>;
    // A street that the end of the map cuts off stays open there: no wall across its last metres, nor right behind them.
    let ahead = |a: P, b: P, by: f64| { let d = dist(a, b).max(1e-6); [b[0] + (b[0] - a[0]) / d * by, b[1] + (b[1] - a[1]) / d * by] };
    let cut_off: Vec<(P, f64)> = net.roads.iter().zip(&wide).filter(|(l, _)| l.len() > 1).flat_map(|(l, w)| [(l[0], l[1], w[0]), (l[l.len() - 1], l[l.len() - 2], w[w.len() - 1])]).map(|(e, on, w)| (net.p[e], ahead(net.p[on], net.p[e], 9.0), w)).filter(|(p, on, _)| !f.holds(*on) || !g.holds(*p, 1.2 * region::RIM + 10.0)).flat_map(|(p, on, w)| [(p, w + 3.0), (on, w + 3.0)]).collect();
    let cut_off = |p: P| cut_off.iter().any(|(q, r)| dist(*q, p) < *r);
    let life_kit = a.iter().skip(5).find(|p| p.contains("art/spans")).and_then(|p| streetlife::Kit::read(p));
    let (walled, gates, ends) = yards::build(&mut t, &mut pieces, &mut standing, (!spans.is_empty()).then_some(&mut road_rows), &known_walls, &g, &m, &heights, &net, &wide, &|p| on(&[&skin.road, &skin.pave, &skin.corner], p), &|p| within(&skin.house, p), &|p| ours(p) || on_flat(p, 0.5) || cut_off(p) || !way_down.free(p, 0.3) || on(&[&skin.grass, &skin.path, &skin.water, &skin.bed], p), &lane);
    println!("walls of yards: {} end in the open, {} of them within a metre of a lane", ends[0], ends[1]);
    println!("walls of the yards: {:.1} km, {gates} gates", walled / 1000.0);
    {
        let hard = |p: P| on(&[&skin.road, &skin.pave, &skin.corner], p);
        let to_road = |p: P, n: P, most: f64| (1..=(most / 0.5) as usize).map(|k| k as f64 * 0.5).find(|d| hard([p[0] + n[0] * d, p[1] + n[1] * d]));
        // Not across a way, a court or a lawn, nor through what stands already.
        let free = |p: P| low(p) && !on_flat(p, 0.5) && !cut_off(p) && !within(&skin.house, p) && known_walls.free(p, 0.6) && standing.free(p, 0.3) && !on(&[&skin.path, &skin.grass, &skin.water, &skin.bed, &skin.open, &plan.down], p)
            && [[0.6, 0.0], [-0.6, 0.0], [0.0, 0.6], [0.0, -0.6]].iter().all(|o| !hard([p[0] + o[0], p[1] + o[1]]));
        let leans = |p: P| !standing.free(p, 1.3) || (0..8).any(|k| { let a = k as f64 * std::f64::consts::FRAC_PI_4; within(&skin.house, [p[0] + 1.2 * a.cos(), p[1] + 1.2 * a.sin()]) });
        let between = plots::walls(&plots, &free, &leans, &to_road);
        let mut long = [0.0; 2];
        for (a, b, both) in &between {
            yards::fence(&mut t, &g, *a, *b);
            long[*both as usize] += dist(*a, *b);
            let n = (dist(*a, *b) / 0.8).ceil();
            for k in 0..=n as usize { standing.add(mix(*a, *b, k as f64 / n), 0.2) }
        }
        fences = between.iter().map(|w| (w.0, w.1)).collect();
        let level = |p: P| (g.at([p[0] + 2.0, p[1]]) - g.at([p[0] - 2.0, p[1]])).abs().max((g.at([p[0], p[1] + 2.0]) - g.at([p[0], p[1] - 2.0])).abs()) < 0.5;
        let empty = |p: P| level(p) && way_down.free(p, 1.5) && standing.free(p, 0.35) && !within(&skin.house, p) && !hard(p) && !on(&[&skin.water, &skin.bed, &skin.open, &plan.down], p);
        let own = plots::life(&plots, &empty);
        let mut n = std::collections::BTreeMap::<&str, usize>::new();
        for (part, p, turn) in &own {
            if part.starts_with("Life") && life_kit.as_ref().is_none_or(|k| k.name(&part[4..]).is_none()) { continue }
            *n.entry(part).or_default() += 1;
            pieces.push(kit::Piece::new(part, [p[0], p[1], g.at(*p)], *turn));
            standing.add(*p, 1.2);
        }
        println!("in the yards of the low houses: {n:?}");
        println!("walls between the yards: {:.1} km between neighbours, {:.1} km behind the last house", long[1] / 1000.0, long[0] / 1000.0);
    }
    {
        let clear_of = |a: P, b: P| (0..=4).all(|k| { let p = mix(a, b, k as f64 / 4.0); g.holds(p, 1.0) && !within(&plan.down, p) && !within(&skin.road, p) && !within(&skin.house, p) && !all_lanes.on(p, g.at(p), &g) });
        let mut d = spans::Dress { kit: &spans, t: &mut t, g: &g, out: &mut pieces, metres: [0.0; 4], stood: [0; 3], asphalt: None };
        for (m, u, piece, _) in &stairs { d.stair(*m, *u, piece, g.at(*m) + paved(*m)) }
        let below: usize = laid_ways.iter().map(|(i, base)| ways.place(&ways.nets[*i], *base, &mut d)).sum();
        println!("under the street: {below} pieces");
        for (p, u) in &red_m { d.stand("SignMetro", *p, g.at(*p) + paved(*p), *u, [1.0, 1.0]) }
        let known: f64 = spans.walls.iter().map(|(kind, l)| d.row(kind, l, &clear_of)).sum();
        let low: f64 = low_walls.iter().map(|l| d.row("ParapetLow", l, &clear_of)).sum();
        println!("low stone walls round the parks at big streets: {low:.0} m in {} stretches", low_walls.len());
        // No car parks on them.
        for l in &low_walls { for w in l.windows(2) { let n = (dist(w[0], w[1]) / 1.0).ceil().max(1.0) as usize; for k in 0..=n { standing.add(mix(w[0], w[1], k as f64 / n as f64), 0.35) } } }
        let beside: f64 = road_rows.iter().map(|(kind, l)| d.row(kind, l, &clear_of)).sum();
        println!("walls beside the big roads: {:.1} km from the table, {:.1} km before low houses", known / 1000.0, beside / 1000.0);
    }
    if let Some(kit) = &life_kit {
        let centre = |p: P| dist(p, f.to_m(OLD_TOWN.0, OLD_TOWN.1)) < 2300.0;
        let mut life = streetlife::Life { kit, g: &g, out: &mut pieces, standing: &mut standing, paved: &|p| if within(&plan.down, p) { 0.0 } else { paved(p) }, open: &open, count: Default::default(), posts: vec![] };
        life.crossings(&stops);
        life.shops();
        let seen = a.iter().skip(5).find(|p| p.contains("art/spans")).map_or(vec![], |p| streetlife::stands(p, &|lat, lon| f.to_m(lat, lon)));
        let left = life.kiosks(&seen, &boulevard.spots(500.0, 180.0, 3.6));
        println!("kiosks: {} spots known, no room for {left:?}", seen.len());
        life.along(&m, &net, &wide, &centre);
        life.arches(&m, &net, &wide, &|p| all_lanes.on(p, g.at(p), &g) || within(&skin.road, p), &|p| lifts[1].highest(p).is_none());
        let (count, posts) = (life.count, life.posts);
        let mut d = spans::Dress { kit: &spans, t: &mut t, g: &g, out: &mut pieces, metres: [0.0; 4], stood: [0; 3], asphalt: None };
        for p in posts { d.solid(p, g.at(p), [1.0, 0.0], 0.0, [0.0, 0.0, 2.0], [0.5, 0.5, 5.0]) }
        println!("small things of the street:{}", count.iter().map(|(k, v)| format!(" {k} {v}")).collect::<String>());
    }
    for (p, half) in &shut { standing.add(*p, half + 1.5) }
    let mut cars = things::park(&mut standing, &streets, &m, &net, &wide, &g, &arms, &kinds, &|p, gap| clear_by(p, gap, 0.0), &paved, &photo, &|p| !skin.house.near([p[0] - 45.0, p[1] - 45.0], [p[0] + 45.0, p[1] + 45.0]).is_empty());
    // The yards: open ground 35 cm clear of houses, roads, pavement, lawn and water. Busy is within some 30 m of a house over 350 square metres.
    let bare = |p: P| open(p, 0.35) && !big_roads.verge(p) && ![&skin.pave, &skin.corner, &skin.grass, &skin.bed, &skin.water].iter().any(|l| l.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0])));
    let square = |p: P| ((p[0] / 25.0).floor() as i32, (p[1] / 25.0).floor() as i32);
    let mut big: std::collections::HashSet<(i32, i32)> = Default::default();
    for b in m.buildings.iter().filter(|b| osm::area(&b.outer).abs() > 350.0) { for i in 0..b.outer.len() {
        let (p, q) = (b.outer[i], b.outer[(i + 1) % b.outer.len()]);
        let n = (dist(p, q) / 10.0).ceil().max(1.0);
        for k in 0..n as usize { big.insert(square(mix(p, q, k as f64 / n))); }
    } }
    // WHAT="x y,x y": which kinds of road, pavement, way, lawn and house lie at these spots.
    if let Ok(w) = std::env::var("WHAT") { for q in w.split(',') {
        let v: Vec<f64> = q.split_whitespace().filter_map(|v| v.parse().ok()).collect();
        let p = [v[0], v[1]];
        println!("WHAT {q}: road {:?} pave {:?} corner {:?} path {:?} lawn {:?} house {:?}, {:.2} high", skin.road.kinds_at(p), skin.pave.kinds_at(p), skin.corner.kinds_at(p), skin.path.kinds_at(p), skin.grass.kinds_at(p), skin.house.kinds_at(p), g.at(p));
    } }
    // ROUND=1: what lies within 2 to 14 m of each famous building.
    if std::env::var("ROUND").is_ok() { for k in marks.iter().filter(|k| k.part_of == 0) {
        let own: Vec<&Vec<P>> = m.buildings.iter().filter(|b| k.replaces.contains(&b.id)).map(|b| &b.outer).collect();
        if own.is_empty() { continue }
        let (lo, hi) = own.iter().map(|r| osm::ends(r)).fold(([f64::MAX; 2], [f64::MIN; 2]), |a, b| ([a.0[0].min(b.0[0]), a.0[1].min(b.0[1])], [a.1[0].max(b.1[0]), a.1[1].max(b.1[1])]));
        let mut n = [0usize; 6];
        let mut y = lo[1] - 14.0;
        while y < hi[1] + 14.0 { let mut x = lo[0] - 14.0; while x < hi[0] + 14.0 {
            let p = [x, y]; x += 2.0;
            if own.iter().any(|r| osm::inside(p, r)) { continue }
            let d = own.iter().flat_map(|r| (0..r.len()).map(|i| to_wall(p, r[i], r[(i + 1) % r.len()]))).fold(f64::MAX, f64::min);
            if !(2.0..14.0).contains(&d) { continue }
            let kind = if within(&skin.house, p) { 5 } else if within(&skin.road, p) { 0 } else if [&skin.pave, &skin.corner, &skin.path].iter().any(|l| within(l, p)) { 1 } else if within(&skin.grass, p) { 2 } else if within(&skin.water, p) || within(&skin.bed, p) { 3 } else { 4 };
            n[kind] += 1;
        } y += 2.0; }
        let all = (n[..5].iter().sum::<usize>()).max(1);
        println!("ROUND {} road {} paved {} lawn {} water {} bare {} of {}", k.name, n[0] * 100 / all, n[1] * 100 / all, n[2] * 100 / all, n[3] * 100 / all, n[4] * 100 / all, all);
    } }
    let busy = |p: P| { let (x, y) = square(p); (-1..=1).any(|i| (-1..=1).any(|j| big.contains(&(x + i, y + j)))) };
    let lots: Vec<Vec<P>> = every("areas").filter(|x| x["kind"] == "parking").map(|x| line(&x["outline"])).collect();
    let high_ones: Vec<(&[P], f64)> = m.buildings.iter().zip(&heights).filter(|(b, _)| osm::area(&b.outer).abs() > 180.0 && !ours(b.outer[0])).map(|(b, h)| (&b.outer[..], *h)).collect();
    let life = yards::life(&mut pieces, &mut standing, &g, &high_ones, &|p| (bare(p) || within(&own_lawns, p) && open(p, 0.35) && !big_roads.verge(p)) && !ours(p) && lifts[1].roofs(p) <= 0.0);
    println!("in the yards of the blocks: {:.1} km of front gardens, {} garages, {} washing lines, {} playgrounds, {} benches, tables and the like", life[0] as f64 * 0.0034, life[1], life[2], life[3], life[4]);
    let in_yards = things::park_yards(&mut standing, &m, &net, &wide, &g, &arms, &kinds, &bare, &busy, &lots);
    println!("{} more cars parked in yards", in_yards.len());
    let (on_lots, bays) = airport::park(&mut airport::Pen { t: &mut t, g: &g, metres: 0.0 }, &m, &net, &skin, &mut standing, &kinds);
    println!("{} car parks with {bays} places, {} cars on them", m.parks.len(), on_lots.len());
    cars.extend(on_lots);
    cars.extend(in_yards);
    // A few cars of the road police stand in the car parks, and the purple London cabs and white taxis everybody in Baku knows. They have bodies of our own, so they fit the place of a car
    // of that kind. The traffic takes its own from these.
    if let Some(d) = &doc {
        let mut posts: Vec<(&str, P)> = vec![];
        for c in cars.iter_mut() {
            let at = [c.at[0], c.at[1]];
            let (part, group, gap) = match c.part { "ModernSaloon" => ("PoliceSaloon", "Police", 400.0), "Crossover" => ("PoliceCrossover", "Police", 400.0), "SmallSaloon" => ("LondonTaxi", "LondonTaxi", 70.0), "BudgetSaloon" => ("WhiteTaxi", "WhiteTaxi", 45.0), _ => continue };
            let Some(paint) = d["pieces"][part]["fixedSrgb"].as_array() else { continue };
            if posts.iter().any(|(g, p)| *g == group && dist(*p, at) < gap) { continue }
            posts.push((group, at));
            (c.part, c.colour) = (part, looks::linear([0, 1, 2].map(|k| paint[k].as_f64().expect("cars.json: fixedSrgb"))));
        }
        let of = |group: &str| posts.iter().filter(|(g, _)| *g == group).count();
        println!("{} cars of the road police stand in car parks, {} London cabs, {} white taxis", of("Police"), of("LondonTaxi"), of("WhiteTaxi"));
    }
    let (planted, mut trees) = add_trees(&g, &m, &skin, &clear, &plan.down, &standing, &streets, &looks, &trees_seen, &above, &|p| is_bare(p) || marks.iter().any(|k| k.holds(p)));
    for x in every("trees").filter(|x| x["up"].is_number()) {
        let p = spot(x);
        let k = marks.iter().find(|k| x["of"] == k.name.as_str()).unwrap_or_else(|| panic!("things.json: a tree on {}, that is no landmark", x["of"]));
        let mix = tree::named(x["kind"].as_str().unwrap_or("tree")).unwrap_or_else(|| tree::of_street(""));
        trees.push([p[0], p[1], k.z + x["up"].as_f64().unwrap_or(0.0), 0.72 + 0.26 * chance(p, 5), chance(p, 16) * 360.0, tree::pick(p, &mix) as f64]);
    }
    // Orchards and heath: only where the ground is bare and no tree was seen already. And the tracks of the rail yard.
    let mut tracks: Vec<land::Strip> = vec![];
    {
        let mut taken = things::Taken::default();
        for x in &trees { taken.add([x[0], x[1]], 0.0) }
        let bare = |p: P, wall: f64, tree: f64| open(p, wall) && clear_by(p, wall, 1.5) && taken.free(p, tree) && !is_bare(p) && !within(&plan.down, p) && [&skin.pave, &skin.path, &skin.water, &skin.open, &skin.corner].iter().all(|l| !within(l, p));
        let mut grown = [0; 2];
        for (n, (rings, gap, kinds, size)) in [(&m.orchards, 4.5, ["MulberryA", "OliveA"], 0.6), (&m.heath, 2.5, ["BushRound", "BushCloud"], 0.7)].into_iter().enumerate() {
            let kinds = kinds.map(|k| tree::KINDS.iter().position(|x| x.0 == k).expect("a kind of tree") as f64);
            let mut spots: Vec<P> = rings.iter().flat_map(|r| if n == 0 { land::orchard(r) } else { land::heath(r) }).filter(|p| bare(*p, if n == 0 { 2.5 } else { 1.0 }, gap)).collect();
            spots.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])));
            grown[n] = spots.len();
            trees.extend(spots.iter().map(|p| [p[0], p[1], g.at(*p), size + 0.35 * chance(*p, 5), chance(*p, 16) * 360.0, kinds[(chance(*p, 17) > 0.7) as usize]]));
        }
        let lay = |p: P| g.holds(p, 1.0) && !g.is_sea(p) && !within(&plan.down, p) && [&skin.road, &skin.pave, &skin.corner, &skin.house, &skin.water, &skin.open].iter().all(|l| !within(l, p));
        for l in m.rails.iter().filter(|l| l.iter().any(|p| (0..2).all(|k| p[k] > land::YARD[0][k] && p[k] < land::YARD[1][k]))) { tracks.extend(land::track(l, &|p| g.at(p), &lay)) }
        println!("open country: {} trees in the rows of {} orchards, {} bushes on {} pieces of heath", grown[0], m.orchards.len(), grown[1], m.heath.len());
    }
    {
        let mut trunks = things::Taken::default();
        for x in &trees { trunks.add([x[0], x[1]], 0.35) }
        let mut shops = things::Taken::default();
        for p in pieces.iter().filter(|p| p.part.starts_with("Shop")) { shops.add([p.at[0], p.at[1]], 0.0) }
        // On the ways and squares for walkers, but not on their stairs, in the basins or in the holes of the ways under the street.
        let square = |p: P| ((p[0] / 8.0).floor() as i64, (p[1] / 8.0).floor() as i64);
        let mut steps: std::collections::HashMap<(i64, i64), Vec<(P, P)>> = Default::default();
        for s in m.stairs.iter().flat_map(|l| l.windows(2)) {
            let (a, b) = (square([s[0][0].min(s[1][0]) - 2.5, s[0][1].min(s[1][1]) - 2.5]), square([s[0][0].max(s[1][0]) + 2.5, s[0][1].max(s[1][1]) + 2.5]));
            for x in a.0..=b.0 { for y in a.1..=b.1 { steps.entry((x, y)).or_default().push((s[0], s[1])) } }
        }
        let on_steps = |p: P| steps.get(&square(p)).into_iter().flatten().any(|s| to_wall(p, s.0, s.1) < 2.2);
        let ways = walks::Ways {
            open: &|p| !within(&plan.down, p) && !within(&skin.water, p) && (paved(p) > 0.0 || within(&skin.path, p) && !on_steps(p)),
            paved: &|p| if within(&plan.down, p) { 0.0 } else { paved(p) }, ground: &|p| g.at(p), road: &|p| within(&skin.road, p), standing: &standing, trees: &trunks,
            wall: &|p| skin.house.near([p[0] - 0.45, p[1] - 0.45], [p[0] + 0.45, p[1] + 0.45]).iter().any(|s| { let r = &rings(s)[0]; osm::inside(p, r) || (0..r.len()).any(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) < 0.45) }),
            centre: &|p| dist(p, f.to_m(OLD_TOWN.0, OLD_TOWN.1)) < 2300.0, shops: &|p| !shops.free(p, 10.0),
            homes: &|p| !skin.house.near([p[0] - 40.0, p[1] - 40.0], [p[0] + 40.0, p[1] + 40.0]).is_empty(),
        };
        let walks = ways.walks(&m.roads, &net, &wide, &m.paths, &m.squares, &zebras);
        let long = |w: &walks::Walk| w.line.windows(2).map(|s| dist([s[0][0], s[0][1]], [s[1][0], s[1][1]])).sum::<f64>() / 1000.0;
        println!("walks for people: {} and {} over zebra crossings, {:.0} km, {} ends go on in another", walks.iter().filter(|w| w.busy > 0.0).count(), walks.iter().filter(|w| w.busy < 0.0).count(), walks.iter().map(long).sum::<f64>(), walks.iter().flat_map(|w| w.on).flatten().count());
        std::fs::write(out.join("walks.bin"), walks::write(&walks)).expect("write walks.bin");
    }
    // Who drives by has to find the metro: the trees between the street and its red M go, as few as will do.
    {
        let signs: Vec<(P, String)> = red_m.iter().map(|x| (x.0, "a post".to_string())).chain(laid_ways.iter().flat_map(|(i, _)| ways.nets[*i].signs().map(|p| (p, ways.nets[*i].id.clone())))).collect();
        let mut gone: std::collections::BTreeSet<usize> = Default::default();
        let mut told = vec![];
        for (at, name) in &signs {
            let foot = [at[0], at[1], g.at(*at) + paved(*at)];
            let eyes = drivers(*at);
            let crowns: Vec<(usize, sight::Crown)> = trees.iter().enumerate().filter(|(i, t)| t[5] as usize != tree::PIT && !gone.contains(i) && dist([t[0], t[1]], *at) < sight::FROM[1] + 6.0)
                .map(|(i, t)| { let (_, wide, high) = tree::KINDS[t[5] as usize]; (i, sight::Crown::new([t[0], t[1], t[2]], t[3], wide, high)) }).collect();
            // First those far away, who look for it and have the most leaves before them, then all.
            let far: Vec<[f64; 3]> = eyes.iter().filter(|e| dist([e[0], e[1]], *at) > 70.0).copied().collect();
            let mut out = sight::open(foot, &far, &crowns, 0.85).0;
            let rest: Vec<(usize, sight::Crown)> = crowns.iter().filter(|c| !out.contains(&c.0)).copied().collect();
            let was = sight::open(foot, &eyes, &crowns, 0.0).1[0];
            let (more, [_, now]) = sight::open(foot, &eyes, &rest, 0.8);
            out.extend(more);
            told.push((was, format!("  red M of {name} at {:.0} {:.0}: seen from {:.0} % of {} places, {} trees go, then {:.0} %", at[0], at[1], was * 100.0, eyes.len(), out.len(), now * 100.0)));
            gone.extend(out);
        }
        told.sort_by(|a, b| a.0.total_cmp(&b.0));
        for t in told.iter().filter(|t| t.0 < 0.8) { println!("{}", t.1) }
        let mut tiles: std::collections::BTreeMap<String, usize> = Default::default();
        for i in &gone { *tiles.entry(format!("{}_{}", ((trees[*i][0] - t.x0) / TILE).floor(), ((trees[*i][1] - t.y0) / TILE).floor())).or_default() += 1 }
        println!("trees before the red M of the metro: {} of {} go, in the tiles {tiles:?}", gone.len(), trees.len());
        // With the rim round it.
        let spots: Vec<P> = gone.iter().map(|i| [trees[*i][0], trees[*i][1]]).collect();
        let mut i = 0;
        trees.retain(|x| { i += 1; !(gone.contains(&(i - 1)) || x[5] as usize == tree::PIT && spots.iter().any(|p| dist(*p, [x[0], x[1]]) < 0.3)) });
    }
    // The rims round the trees as photographed, iron grates in the rebuilt streets of the centre.
    if let Some(kit) = &life_kit {
        for x in trees.iter().filter(|x| x[5] as usize == tree::PIT) {
            if let Some(part) = kit.name(if dist([x[0], x[1]], f.to_m(OLD_TOWN.0, OLD_TOWN.1)) < 2300.0 { "TreeGrate" } else { "TreeEdge" }) { pieces.push(kit::Piece::new(part, [x[0], x[1], x[2]], x[4])) }
        }
        trees.retain(|x| x[5] as usize != tree::PIT);
    }
    // The Boulevard has its own lamps, benches and bins; what readers of photos wrote down there were these.
    let before = pieces.len();
    pieces.retain(|p| p.part.ends_with("Quay") || !["Lamp", "Lyre", "Bench", "Bin", "Planter", "LightBox"].iter().any(|n| p.part.starts_with(n)) || !boulevard.holds([p.at[0], p.at[1]], 8.0));
    println!("{} other lamps, benches and bins left out on the Seaside Boulevard", before - pieces.len());
    // No advertisements where people remember their dead.
    let before = pieces.len();
    pieces.retain(|p| !matches!(p.part, "LightBox" | "LifePosterCase" | "LifePosterLantern") || !monuments.iter().any(|k| k.set == "Martyrs" && dist(k.at, [p.at[0], p.at[1]]) < 60.0));
    println!("{} boards with advertisements left out at the memorials", before - pieces.len());
    // LOOK=<file> with SPANS_AT: the whole city round these places, for a look at it in Blender without the game (target/look/spanlook.py).
    if let Ok(file) = std::env::var("LOOK") { look_dump(&file, &t, &pieces); return }
    println!("from readings: {} trees seen, {} planted; {} lamps, posts, benches and the like", trees_seen.len(), planted[0], noted_things);

    {
        let hard = |p: P, gap: f64| {
            let (lo, hi) = ([p[0] - gap, p[1] - gap], [p[0] + gap, p[1] + gap]);
            !g.is_sea(p) && [&skin.house, &clear].iter().all(|l| l.near(lo, hi).iter().all(|s| { let r = &rings(s)[0]; !osm::inside(p, r) && (0..r.len()).all(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) > gap) }))
                && !skin.stroll.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0])) && standing.free(p, 1.0) && !boulevard.holds(p, 8.0)
        };
        kit::furniture(&mut pieces, &g, &m.paths, &m.greens, &hard);
    }
    looks::dress(&mut t, &streets, &looks, &m, &skin, &photo, &lifts[1], &fame, &green);
    // The tracks go into the shape of the roofs, not into one of their own: the game has room for only so many shapes. After `dress`, which gives roofs their colours.
    for s in &tracks { let mesh = t.of([s.at[0][0], s.at[0][1]], ROOFS); s.lay(mesh) }
    println!("rail yard at Khirdalan: {:.1} km of track in {} strips", tracks.iter().map(|s| s.to - s.from).sum::<f64>() / 1000.0, tracks.len());
    println!("shapes in the tiles: {} (tile by kind, without the empty ones)", t.t.iter().flatten().filter(|m| !m.i.is_empty()).count());
    let mut tris = [0usize; SHAPES];
    for tile in &t.t { for i in 0..SHAPES { tris[i] += tile[i].i.len() / 3 } }
    // A trial writes only a few tiles, `BAKU_TILES=4-6_10-12` (columns, rows): all of them take 11 GB.
    let few: Option<Vec<usize>> = std::env::var("BAKU_TILES").ok().map(|v| v.split(['-', '_']).filter_map(|n| n.parse().ok()).collect());
    let sums = sums::Sums::wanted();
    let lanes_kept = {
        let lines: Vec<Vec<[f64; 3]>> = net.roads.iter().map(|l| l.iter().map(|i| [net.p[*i][0], net.p[*i][1], g.at(net.p[*i]) + net.up[*i]]).collect()).collect();
        let tracks: Vec<(Vec<[f64; 3]>, Vec<f64>)> = rails.iter().map(|x| { let l: Vec<[f64; 3]> = serde_json::from_value(x["line"].clone()).expect("a track"); let n = l.len(); (l, vec![x["half"].as_f64().expect("a half"); n]) }).collect();
        sums::Keep::new(&out.join("roadside.bin"), near::Mask::new(lines.iter().map(|l| &l[..]).zip(wide.iter().map(|w| &w[..])).chain(tracks.iter().map(|(l, w)| (&l[..], &w[..])))))
    };
    side_by_side(0..rows * cols, |k| {
        let (row, col) = (k / cols, k % cols);
        if few.as_ref().is_some_and(|f| f.len() == 4 && !((f[0]..=f[1]).contains(&col) && (f[2]..=f[3]).contains(&row))) { return }
        let base = ["ground", "roads", "lines", "houses", "kerbs", "grass", "roofs", "cobbles", "water"];
        let names: Vec<String> = base.iter().map(|n| format!("{n}_{col}_{row}")).chain(looks::PAVES.iter().map(|n| format!("pave{n}_{col}_{row}"))).chain(kit::KITS.iter().map(|n| format!("wall{}_{col}_{row}", n.to_lowercase()))).chain(own::SKINS.iter().map(|n| format!("skin{}_{col}_{row}", n.0))).chain([format!("letters_{col}_{row}"), format!("unseen_{col}_{row}")]).collect();
        let parts: Vec<(&str, [f32; 3], &Mesh)> = (0..SHAPES).map(|i| (names[i].as_str(), [1.0; 3], &t.t[k][i])).collect();
        // Two files, because Unreal has to treat the big shapes (ground, houses) another way than the flat and thin ones.
        for (file, big) in [("tile", true), ("skin", false)] {
            let mine: Vec<_> = parts.iter().enumerate().filter(|(i, _)| (*i == GROUND || *i == HOUSES) == big).map(|(_, p)| *p).collect();
            let path = out.join(format!("{file}_{col}_{row}.glb"));
            // Open sea has no streets.
            if mine.iter().all(|p| p.2.i.is_empty()) { let _ = std::fs::remove_file(&path); continue }
            mesh::write_glb(&path, [g.x0 + (col as f64 + 0.5) * TILE, g.y0 + (row as f64 + 0.5) * TILE], &mine, |all| lanes_kept.take(all)).expect("write tile");
            if let Some(s) = &sums { s.take(&path, mine.iter().map(|p| p.2.i.len() / 3).sum()) }
        }
    });
    drop(lanes_kept);

    // Checks. Each one is something a driver would feel.
    let mut fail = vec![];
    // The arcs of Nizami Street lie in its walking zone and around the Fountains Square, nowhere else.
    let arcs: Vec<P> = skin.pave.corners(0).into_iter().chain(skin.path.corners(0)).collect();
    // Or where the maker of a famous building saw them on a photograph; a footpath that leaves such a square carries them on for a few metres.
    let stray: Vec<&P> = arcs.iter().filter(|p| !looks::arcs(**p, &f, 60.0) && !m.paved.iter().any(|q| q.1 == 0 && (osm::inside(**p, &q.0) || (0..q.0.len()).any(|i| to_wall(**p, q.0[i], q.0[(i + 1) % q.0.len()]) < 4.0)))).collect();
    println!("{} corners of paving with the arcs of Nizami Street, {} outside its walking zone", arcs.len(), stray.len());
    if let Some(p) = stray.first() { fail.push(format!("the arcs of Nizami Street lie at {:.0} {:.0}, where nobody saw them", p[0], p[1])) }
    let mut slope: Vec<(f64, usize, usize)> = vec![];
    for (r, l) in net.roads.iter().enumerate() { for s in l.windows(4) {
        let d: f64 = s.windows(2).map(|w| dist(net.p[w[0]], net.p[w[1]])).sum();
        if d > 9.0 { slope.push(((g.at(net.p[s[3]]) + net.up[s[3]] - g.at(net.p[s[0]]) - net.up[s[0]]).abs() / d * 100.0, r, s[0])) }
    } }
    slope.sort_by(|a, b| b.0.total_cmp(&a.0));
    // A bump: how much the slope changes between two steps of about 5 m. 0.10 is a hard speed bump at 40 km/h.
    let mut bump: Vec<(f64, usize, usize)> = vec![];
    for (r, l) in net.roads.iter().enumerate() { for s in l.windows(3) {
        let (d, e) = (dist(net.p[s[0]], net.p[s[1]]), dist(net.p[s[1]], net.p[s[2]]));
        if d.min(e) > 2.0 {
            let z = [0, 1, 2].map(|k| g.at(net.p[s[k]]) + net.up[s[k]]);
            bump.push((((z[2] - z[1]) / e - (z[1] - z[0]) / d).abs(), r, s[1]));
        }
    } }
    bump.sort_by(|a, b| b.0.total_cmp(&a.0));
    let ([avenues, streets_iri, yards], ride) = rough(&m, &net, &g);
    println!("roughness (IRI, m/km; new asphalt 1 to 2, dirt track 8): avenues {:.1}, worst tenth over {:.1}; streets {:.1}, over {:.1}; yards {:.1}, over {:.1}", avenues.0, avenues.1, streets_iri.0, streets_iri.1, yards.0, yards.1);
    if avenues.1 > 3.5 || streets_iri.1 > 4.5 { fail.push("the streets are too rough to drive".into()) }
    for x in ride.iter().filter(|x| m.roads[x.2].kind != "service").take(12) {
        let l = &net.roads[x.2];
        // Where on it: the place where the slope changes most.
        let at = l.windows(3).max_by(|a, b| { let k = |s: &[usize]| { let z = [0, 1, 2].map(|i| g.at(net.p[s[i]]) + net.up[s[i]]); ((z[2] - z[1]) / dist(net.p[s[1]], net.p[s[2]]).max(1.0) - (z[1] - z[0]) / dist(net.p[s[0]], net.p[s[1]]).max(1.0)).abs() }; k(a).total_cmp(&k(b)) }).map_or(l[0], |s| s[1]);
        println!("  rough {:.1} on '{}' ({}, {:.0} m), worst at {:.0} {:.0}, {:.1} m off the ground", x.0, m.roads[x.2].name, m.roads[x.2].kind, x.1, net.p[at][0], net.p[at][1], net.up[at]);
    }
    println!("big roads: metres of{}, {:.0} of yellow line; lamps where no photo gave a place:{}", big_roads.metres.iter().map(|(k, v)| format!(" {k} {v:.0}")).collect::<String>(), yellow, tall.iter().map(|(k, v)| format!(" {k} {v}")).collect::<String>());
    let wet = net.p.iter().filter(|p| g.at(**p) < g.sea_level + 0.5).count();
    let places = [("Flame Towers", 40.3597, 49.8262), ("28 May", 40.3797, 49.8488), ("Old City gate", 40.3664, 49.8352), ("Sea front", 40.3700, 49.8480), ("West Town", 40.42358, 49.85781)];
    let mut trips = vec![];
    for i in 0..places.len() { for k in 0..places.len() { if i != k {
        let (p, q) = (places[i], places[k]);
        match route(&m, &net, f.to_m(p.1, p.2), f.to_m(q.1, q.2)) {
            Some((d, path)) => trips.push((p.0, q.0, d, path)),
            None => fail.push(format!("no way by car from {} to {}", p.0, q.0)),
        }
    } } }
    // Nothing of a house or of a famous building may stand where people walk below the street: a stair that ends at a wall is worse than none.
    let mut shut: std::collections::BTreeMap<(String, String), (P, f64)> = Default::default();
    {
        let rooms: Vec<(&str, under::Room)> = laid_ways.iter().flat_map(|(i, base)| ways.rooms(&ways.nets[*i], *base).map(|r| (ways.nets[*i].id.as_str(), r))).collect();
        let mut near: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
        let cell = |v: f64| (v / 16.0).floor() as i64;
        for (i, (_, r)) in rooms.iter().enumerate() { let (lo, hi) = osm::ends(&r.ring); for x in cell(lo[0])..=cell(hi[0]) { for y in cell(lo[1])..=cell(hi[1]) { near.entry((x, y)).or_default().push(i) } } }
        let mut ask = |tri: [[f64; 3]; 3], what: &str, but: &str| {
            let (lo, hi) = osm::ends(&tri.map(|p| [p[0], p[1]]));
            let mut had = std::collections::HashSet::new();
            for x in cell(lo[0])..=cell(hi[0]) { for y in cell(lo[1])..=cell(hi[1]) { for i in near.get(&(x, y)).into_iter().flatten() {
                if rooms[*i].0 == but || !had.insert(*i) { continue }
                let size = rooms[*i].1.hit(tri);
                if size > 0.05 { shut.entry((rooms[*i].0.to_string(), what.to_string())).or_insert((rooms[*i].1.ring[0], 0.0)).1 += size }
            } } }
        };
        for tile in &t.t { for layer in std::iter::once(HOUSES).chain(WALLS_AT..LETTERS) { let m = &tile[layer]; for c in m.i.chunks(3) { ask([0, 1, 2].map(|k| m.v[c[k] as usize].map(f64::from)), "a wall", "") } } }
        // Nor a passage of its neighbour.
        for (net, r) in &rooms { let z = r.middle(); for c in [[0, 1, 2], [0, 2, 3]] { ask(c.map(|k| [r.ring[k][0], r.ring[k][1], z]), &format!("a passage of {net}"), net) } }
        for k in &marks {
            let Some(shape) = hull_of(std::path::Path::new(&k.file), &k.model) else { continue };
            let r = k.right();
            for c in shape { ask(c.map(|p| [k.at[0] + r[0] * p[0] + k.out[0] * p[2], k.at[1] + r[1] * p[0] + k.out[1] * p[2], k.z + p[1]]), &k.name, "") }
        }
    }
    println!("under the street: in {} places something stands in a passage", shut.len());
    // WAYS=1: only this check, for a trial in a folder of its own: the tiles are not written.
    if std::env::var("WAYS").is_ok() {
        for ((net, what), (p, size)) in &shut { println!("  {what} stands in the passage of {net} near {:.0} {:.0}, {size:.1} m²", p[0], p[1]) }
        for f in &fail { println!("  FAIL {f}") }
        std::process::exit((!shut.is_empty() || !fail.is_empty()) as i32)
    }
    for ((net, what), (p, size)) in &shut { fail.push(format!("{what} stands in the passage of {net} near {:.0} {:.0}, {size:.1} m²", p[0], p[1])) }
    for (i, k) in marks.iter().enumerate() { if !found.contains(&i) && !(k.replaces.is_empty() && k.part_of == 0) { fail.push(format!("{} takes the place of no house in the map", k.name)) } }
    for (name, r, z, under) in &flats {
        let (mid, n) = (osm::middle(r), 12);
        let high: Vec<f64> = (0..r.len()).flat_map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); (0..=n).flat_map(move |k| [0.02, 0.5, 1.0].map(|s| mix(mix(a, b, k as f64 / n as f64), mid, s))) }).map(|p| g.at(p)).collect();
        let (lo, hi) = high.iter().fold((f64::MAX, f64::MIN), |e, v| (e.0.min(*v), e.1.max(*v)));
        println!("{name}: the ground lies at {lo:.2} to {hi:.2} m");
        if z.is_some_and(|z| lo < z - 0.03 || hi > z + 0.03) || hi > *under { fail.push(format!("{name}: the ground lies at {lo:.2} to {hi:.2} m")) }
    }
    if off > 0.01 { fail.push(format!("a road is {off:.3} m off the ground somewhere")) }
    if (sum / all - 1.0).abs() > 1e-5 { fail.push(format!("the surface covers {:.4}% of the map", sum / all * 100.0)) }
    if (drawn / all - 1.0).abs() > 1e-4 { fail.push(format!("the drawn surface covers {:.4}% of the map", drawn / all * 100.0)) }
    if wet > 0 { fail.push(format!("{wet} road points under water")) }
    let mut told = std::collections::HashSet::new();
    for s in slope.iter().take_while(|s| s.0 > 20.0).filter(|s| told.insert(s.1)).take(6) { fail.push(format!("{:.0}% slope on '{}' (way {}) at {:.0?}", s.0, m.roads[s.1].name, m.roads[s.1].id, net.p[s.2])) }
    if !bad.is_empty() { fail.push(format!("{} houses could not be built: {:?}", bad.len(), bad)) }

    let streets: f64 = net.roads.iter().map(|l| l.windows(2).map(|s| dist(net.p[s[0]], net.p[s[1]])).sum::<f64>()).sum();
    println!("size {:.2} x {:.2} km, {} x {} tiles, {} of them on the map: {:.1} square km", cols as f64 * TILE / 1000.0, rows as f64 * TILE / 1000.0, cols, rows, region.count(), region.count() as f64 * TILE * TILE / 1e6);
    println!("{narrower} of {} street pieces made narrower to fit between the houses", m.roads.len());
    println!("roads {:.1} km, houses built {built} of {} ({new} not in OpenStreetMap, {} heights guessed, {trimmed} trimmed at a road, {arches} with a passage, {dropped} extra ones left out, {in_sea} in the sea)", streets / 1000.0, m.buildings.len(), m.buildings.iter().filter(|b| b.height.is_none()).count());
    println!("square km: road {:.2}, pavement and paths {:.2}, grass {:.2}, bare {:.2}, pools {:.3}", covered[0] / 1e6, covered[1] / 1e6, covered[2] / 1e6, covered[3] / 1e6, covered[4] / 1e6);
    let mut count: std::collections::BTreeMap<&str, usize> = Default::default();
    for p in &pieces { *count.entry(p.part).or_default() += 1 }
    println!("{fronts} street fronts of old houses, {} pieces from art/astra: {count:?}", pieces.len());
    println!("{halves_apart} halves of avenues made narrower to keep them apart");
    println!("{blocks} road blocks where a street leaves the map");
    println!("off the ground: {:.0} square m of road below, {:.0} above, {} of {} street points", levels[0], levels[1], net.up.iter().filter(|z| **z != 0.0).count(), net.p.len());
    println!("walls: {:.0} m of the old city wall, {:.0} m of others, {:.0} m of fence", walls[0], walls[1], walls[2]);
    println!("{} zebra crossings, trees: {} from photos, {} from the map ({} of both seen from above too), {} more seen from above; {} stand in slabs", zebras.len(), planted[0], planted[1], planted[4], planted[2], planted[3]);
    println!("street lamps: {} from photos, {} guessed. Parked cars: {}. From photos, placed (left out):{}", real.len(), guessed.len(), cars.len(), placed.iter().map(|(k, n)| format!(" {k} {} ({})", n[0], n[1])).collect::<String>());
    println!("triangles: ground {}, roads {}, cobbles {}, lines {}, walls {}, kerbs {}, grass {}, roofs {}, paving:{}", tris[0], tris[1], tris[COBBLES], tris[2], tris[WALLS_AT..].iter().sum::<usize>() + tris[HOUSES], tris[KERBS], tris[5], tris[6],
        looks::PAVES.iter().zip(&tris[PAVES_AT..]).map(|(n, k)| format!(" {n} {k}")).collect::<String>());
    println!("{} of the streets the scout described are in the map", looks::known(&looks, &m));
    println!("sea level {:.1} m, highest ground {:.1} m", g.sea_level, g.z.iter().copied().fold(f32::MIN, f32::max));
    println!("slope over 15 m: steepest {:.1}%, steepest hundredth over {:.1}%", slope[0].0, slope[slope.len() / 100].0);
    println!("bumps: worst slope change {:.3}, worst hundredth over {:.3}, worst thousandth over {:.3}", bump[0].0, bump[bump.len() / 100].0, bump[bump.len() / 1000].0);
    for b in &bump[..3] { println!("  bump {:.3} on '{}' ({}) at {:.0} {:.0}", b.0, m.roads[b.1].name, m.roads[b.1].kind, net.p[b.2][0], net.p[b.2][1]) }
    println!("road surface tested against the ground at {samples} spots");
    for (a, b, d, _) in &trips { println!("by car {a} -> {b}: {:.2} km", d / 1000.0) }

    let drive = &trips[0].3;
    // The long test ride, from the centre through the barrier into the yard.
    let north = trips.iter().find(|t| t.0 == "28 May" && t.1 == "West Town").map(|t| &t.3);
    if north.is_none() && std::env::var("BAKU_MAP").is_err() { panic!("no way to West Town") }
    let north = north.unwrap_or(drive);
    // And one from the centre to the door of the terminal.
    let airport = if region.plain() { vec![] } else { let (d, way) = route(&m, &net, f.to_m(places[1].1, places[1].2), f.to_m(airport::DOOR.0, airport::DOOR.1)).expect("no way to the airport"); println!("by car 28 May -> airport: {:.2} km", d / 1000.0); way };
    let at = |p: P| json!([p[0], p[1], g.at(p)]);
    // The car starts at the first spot of the way with 4 m of air to every house.
    let open = |p: P| skin.house.near([p[0] - 4.0, p[1] - 4.0], [p[0] + 4.0, p[1] + 4.0]).iter().all(|s| {
        let r = &rings(s)[0];
        !osm::inside(p, r) && (0..r.len()).all(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) > 4.0)
    });
    let first = (0..drive.len() - 40).find(|i| open(net.p[drive[*i]]) && open(net.p[drive[i + 1]])).expect("no free spot for the car");
    let drive = &drive[first..];
    println!("{} shelters and {} signs alone at {} bus stops, {hedges} pieces of hedge around parks", stops_made[0], stops_made[1], m.bus_stops.len());
    println!("upper floors half hidden on the photo: {} windows and balconies more", own::GONE_ON.load(std::sync::atomic::Ordering::Relaxed));
    println!("ground floors no photo shows: {} windows, doors and shops put in", own::FURNISHED.load(std::sync::atomic::Ordering::Relaxed));
    println!("houses built from their own photos: {photographed}, {:.1} km of wall as photographed, {:.1} km in the same rhythm; {gone} houses are gone in the photos", by_photo / 1000.0, by_rhythm / 1000.0);
    println!("readings that lie on no wall of today: {}, {:.0} m", lost.0, lost.1);
    println!("houses with the front of a photographed house near by: {lent}, {:.1} km of wall, from {} lenders", by_loan / 1000.0, donors.len());
    println!("houses by front:{}", kit::KITS.iter().zip(worn).map(|(k, n)| format!(" {k} {n}")).collect::<String>());
    pieces.extend(cars);
    // An open asphalt square is empty: lamps, bins and parked cars of the street beside it do not stand on it.
    for x in every("areas").filter(|x| x["kind"] == "asphalt" || x["bare"] == true) {
        let p = line(&x["outline"]);
        let before = pieces.len();
        // Bridges, tunnels and stairs stay: their solid boxes and holes are in the ground already.
        pieces.retain(|k| kit::built_in(k.part) || !osm::inside([k.at[0], k.at[1]], &p) || m.greens.iter().any(|q| osm::inside([k.at[0], k.at[1]], q)));
        println!("{}: {} street things taken away", x["name"].as_str().unwrap_or("a square"), before - pieces.len());
    }
    let in_wall = |p: P| courts.iter().any(|e| osm::inside(p, e)) || rampart.iter().any(|k| dist(p, [k.at[0], k.at[1]]) < 8.0 && osm::inside(p, &k.under));
    pieces.retain(|k| kit::built_in(k.part) || !in_wall([k.at[0], k.at[1]]));
    let before = pieces.len();
    pieces.retain(|k| kit::built_in(k.part) || !on_flat([k.at[0], k.at[1]], 0.3));
    println!("{} things stood on ground that is to stay free for a station", before - pieces.len());
    let in_house = |p: P| lanes.iter().any(|k| dist(p, [k.at[0], k.at[1]]) < 25.0 && !k.under.is_empty() && osm::inside(p, &k.under));
    let mut lost: HashMap<&str, usize> = HashMap::new();
    if !lanes.is_empty() { pieces.retain(|k| { let out = !k.part.starts_with("Under") && in_house([k.at[0], k.at[1]]); if out { *lost.entry(k.part).or_default() += 1 } !out }); println!("things inside the houses of the lanes: {lost:?}") }
    pieces.extend(lanes.iter().map(|k| { let mut p = kit::Piece::new(k.part, k.at, k.turn); p.size = k.size; p.colour = k.tone; p }));
    for [x, y, z, size, turn, kind] in trees.iter().filter(|t| !in_wall([t[0], t[1]])) { let mut p = kit::Piece::new(tree::KINDS[*kind as usize].0, [*x, *y, *z], *turn); p.size = [*size; 3]; pieces.push(p) }
    if let Some(art) = std::env::args().skip(5).find(|p| p.ends_with("art/spans")) {
        let sizes = near::boxes(std::path::Path::new(&art).parent().expect("the folder art")).unwrap_or_else(|e| { println!("FAIL {e}"); std::process::exit(1) });
        let all = clear::Lanes::new(&net, &wide, &|i| g.at(net.p[i]) + net.up[i]);
        let [moved, gone] = clear::lanes(&mut pieces, &sizes, &all, &|p| clear_by(p, 0.3, 0.0), &|p| within(&skin.road, p) && !within(&skin.open, p));
        println!("off the asphalt: {} things moved aside {moved:?}, {} left out {gone:?}", moved.values().sum::<usize>(), gone.values().sum::<usize>());
    }
    // A corner is wider now than the rail beside it knew.
    let on: std::collections::HashSet<(&str, u64, u64)> = bigroads::on_lanes(&pieces, &g, &all_lanes, &|p| within(&skin.road, p)).iter().map(|x| (x.0, x.2[0].to_bits(), x.2[1].to_bits())).collect();
    let before = pieces.len();
    if on.len() < 200 { pieces.retain(|k| !on.contains(&(k.part, k.at[0].to_bits(), k.at[1].to_bits()))) }
    println!("{} rails, posts and lamps go where a corner or a lane needs the room", before - pieces.len());
    let stray = bigroads::on_lanes(&pieces, &g, &all_lanes, &|p| within(&skin.road, p));
    if let Some((part, p, _)) = stray.first() { fail.push(format!("{} rails, walls and tall lamps stand on a lane, the first is {part} at {:.0} {:.0}", stray.len(), p[0], p[1])) }
    quarters::measure(&known_houses, &m.buildings, &heights, &[("house", vec![&skin.house]), ("road", vec![&skin.road, &skin.open]), ("paved", vec![&skin.pave, &skin.corner, &skin.path]), ("grass", vec![&skin.grass]), ("beds", vec![&skin.bed]), ("water", vec![&skin.water])], &pieces, &fences, &|p| street_net.lane(p).map(|x| x.off));
    // Only the numbers of the squares, with BAKU_TILES=0-0_0-0: a few minutes and no room on the disk.
    if std::env::var("QUARTERS").is_ok() { return }
    // A cover in the street lies on it, also on a slope: flat it stuck out on one side and sank in on the other.
    for p in pieces.iter_mut().filter(|p| p.part == "ManholeLid") {
        let at = |x: f64, y: f64| g.at([p.at[0] + x, p.at[1] + y]);
        let (x, y) = (at(0.5, 0.0) - at(-0.5, 0.0), at(0.0, 0.5) - at(0.0, -0.5));
        // It is round: turned uphill it only has to lean along itself.
        if x.hypot(y) > 0.003 { p.turn = (-y).atan2(x).to_degrees(); p.pitch = x.hypot(y).atan().to_degrees() }
        p.at[2] += 0.004;
    }
    // All copies in one file, sorted by shape: 12 numbers each. city.json says which shape begins where.
    pieces.sort_by_key(|p| p.part);
    let mut copies: Vec<serde_json::Value> = vec![];
    let mut raw: Vec<u8> = Vec::with_capacity(pieces.len() * 48);
    let mut first = 0;
    for run in pieces.chunk_by(|a, b| a.part == b.part) {
        copies.push(json!({"part": run[0].part, "first": first, "count": run.len()}));
        first += run.len();
        for p in run { for v in [p.at[0], p.at[1], p.at[2], p.turn, p.pitch, p.roll, p.size[0], p.size[1], p.size[2]] { raw.extend((v as f32).to_le_bytes()) } for v in p.colour { raw.extend(v.to_le_bytes()) } }
    }
    std::fs::write(out.join("copies.bin"), raw).expect("write copies.bin");
    println!("{} copies of {} shapes", pieces.len(), copies.len());
    if let Some(s) = sums { s.copies(&pieces, g.x0, g.y0); s.write(out) }
    let info = json!({
        "note": "Metres. x east, y north, z up. Map data (c) OpenStreetMap contributors, ODbL",
        "sea_level": g.sea_level, "tile": TILE, "cols": cols, "rows": rows, "west": g.x0, "south": g.y0,
        "start": {"at": at(net.p[drive[0]]), "look_at": at(net.p[drive[3]])},
        "north_drive": north.iter().map(|i| { let p = net.p[*i]; json!([p[0], p[1], g.at(p) + net.up[*i]]) }).collect::<Vec<_>>(),
        "airport_drive": airport.iter().map(|i| { let p = net.p[*i]; json!([p[0], p[1], g.at(p) + net.up[*i]]) }).collect::<Vec<_>>(),
        // The end of the map: walls stand there, so nobody drives off it.
        "edge": region.outline().iter().map(|(a, b)| json!([a[0], a[1], b[0], b[1]])).collect::<Vec<_>>(),
        "first_drive": drive.iter().map(|i| { let p = net.p[*i]; json!([p[0], p[1], g.at(p) + net.up[*i]]) }).collect::<Vec<_>>(),
        "landmarks": marks.iter().map(|k| { let r = k.right(); json!({"name": k.name, "model": k.model, "file": k.file, "at": [k.at[0], k.at[1], k.z], "turn": (-r[1]).atan2(r[0]).to_degrees()}) }).chain(rampart.iter().map(|k| json!({"name": k.part, "model": k.part, "file": format!("art/heroes/{}.glb", k.part), "at": k.at, "turn": (-k.along[1]).atan2(k.along[0]).to_degrees()}))).collect::<Vec<_>>(),
        "copies": copies, "barriers": barriers, "props": props,
        "traffic_lights": m.signals.iter().map(|p| at(*p)).collect::<Vec<_>>(),
        // Where a driver waits for the light, how the driver looks, and the two numbers that say when it is green.
        "light_round": lights::ROUND, "light_amber": lights::AMBER,
        "lights": stops.iter().filter(|s| s.stands).map(|s| json!({"line": [s.line[0], s.line[1], g.at(s.line)], "way": s.way, "cross": s.cross, "shift": s.shift, "green": s.green})).collect::<Vec<_>>(),
        "crossings": m.crossings.iter().map(|p| at(*p)).collect::<Vec<_>>(),
        "streets": m.roads.iter().zip(&net.roads).zip(&wide).map(|((r, l), w)| json!({"half": w.iter().map(|v| (v * 100.0).round() / 100.0).collect::<Vec<_>>(), "name": r.name, "kind": r.kind, "lanes": r.lanes, "width": r.width, "one_way": r.dir,
            "line": l.iter().map(|i| { let p = net.p[*i]; [p[0], p[1], g.at(p) + net.up[*i]] }).collect::<Vec<_>>()})).collect::<Vec<_>>(),
    });
    // The other cars drive on these lines: over a bridge and through a tunnel, not on the ground below or above it.
    let off_ground = |k: usize| info["streets"][k]["line"].as_array().expect("line").iter().any(|p| { let n = |i: usize| p[i].as_f64().expect("a number"); (n(2) - g.at([n(0), n(1)])).abs() > 2.0 });
    let decks: Vec<usize> = (0..m.roads.len()).filter(|k| m.roads[*k].level != 0 && net.roads[*k].iter().any(|i| net.up[*i].abs() > 2.0)).collect();
    let flat = decks.iter().filter(|k| !off_ground(**k)).count();
    println!("{} streets on bridges and in tunnels, {flat} of them flat on the ground for the other cars", decks.len());
    if flat > 0 || decks.is_empty() { fail.push(format!("{flat} of {} bridges and tunnels are flat for the other cars", decks.len())) }
    plan::write(&out, &m, &net.roads.iter().map(|l| l.iter().map(|i| net.p[*i]).collect()).collect::<Vec<Vec<P>>>(), &g);
    mesh::write_glb(&out.join("far.glb"), [0.0, 0.0], &[("far", [0.30, 0.27, 0.22], &ground::far(&f, &dem, &g))], |_| ()).expect("write far land");
    // Places to photograph, so every change to the city can be looked at from the same spots: name, eye, point looked at.
    let mut views = String::from("air 900 -2100 700 -250 100 0\nroofs -900 -1300 130 200 100 0\n");
    let mut sheets = String::new();
    for (name, eye, up, to, high) in [("flames", (40.3585, 49.8335), 30.0, (40.3600, 49.8263), 70.0), ("boulevard", (40.3690, 49.8440), 1.8, (40.3699, 49.8475), 2.0), ("oldcity", (40.3640, 49.8385), 45.0, (40.3665, 49.8335), 5.0), ("maiden", (40.36555, 49.83775), 3.0, (40.36615, 49.83722), 13.0)] {
        let (a, b) = (f.to_m(eye.0, eye.1), f.to_m(to.0, to.1));
        views += &format!("{name} {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", a[0], a[1], g.at(a) + up, b[0], b[1], g.at(b) + high);
    }
    for (name, street) in [("neftchilar", "Neftchilar Avenue"), ("istiglaliyyat", "İstiqlaliyyət küçəsi"), ("bulbul", "Bulbul Avenue"), ("may28", "28 May Street"),
        ("nizami", "Nizami Street"), ("azadlig", "Azadlig Avenue"), ("parliament", "Parlament Avenue"), ("azneft", "Azneft dairesi"), ("fuzuli", "Fuzuli Street"), ("samad", "Samad Vurgun Street"), ("lane", "Boyuk Gala Street"), ("back", "Tolstoy Street"), ("mukhtarov", "Murtuza Mukhtarov Street")] {
        // The streets come in short pieces. Take the longest and look along it, 50 m ahead.
        let long = |i: &Vec<usize>| i.windows(2).map(|w| dist(net.p[w[0]], net.p[w[1]])).sum::<f64>();
        let Some((_, idx)) = m.roads.iter().zip(&net.roads).filter(|(r, i)| r.name == street && i.len() > 1).max_by(|a, b| long(a.1).total_cmp(&long(b.1))) else { fail.push(format!("no street called {street}")); continue };
        let (a, c) = (net.p[idx[0]], net.p[idx[(idx.len() - 1).min(6)]]);
        let b = mix(a, c, 50.0 / dist(a, c));
        views += &format!("{name} {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", a[0], a[1], g.at(a) + 1.6, b[0], b[1], g.at(b) + 2.4);
    }
    for k in &marks {
        let far = k.size[3] + (k.size[4] * 0.9).clamp(20.0, 70.0);
        let eye = [k.at[0] + k.out[0] * far, k.at[1] + k.out[1] * far];
        views += &format!("{} {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", k.name, eye[0], eye[1], g.at(eye) + 2.0, k.at[0], k.at[1], k.z + k.size[4] * 0.35);
    }
    // The houses with the longest photographed walls, seen from across the street, to lay beside their photos: own1 is the longest.
    shown.sort_by(|a, b| b.long.total_cmp(&a.long));
    for (i, s) in shown.iter().take(24).enumerate() {
        let far = (s.high * 1.1).clamp(9.0, 17.0);
        let eye = [s.mid[0] + s.out[0] * far, s.mid[1] + s.out[1] * far];
        views += &format!("own{} {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", i + 1, eye[0], eye[1], g.at(eye) + 2.2, s.mid[0], s.mid[1], g.at(s.mid) + s.high * 0.45);
        sheets += &format!("own{} {}\n", i + 1, s.sheet);
    }
    // The longest underpass and the longest bridge, seen by a driver 35 m before them.
    for (name, sign) in [("underpass", -1), ("bridge", 1)] {
        let long = |i: &Vec<usize>| i.windows(2).map(|w| dist(net.p[w[0]], net.p[w[1]])).sum::<f64>();
        let Some((_, idx)) = m.roads.iter().zip(&net.roads).filter(|(r, i)| r.level * sign > 0 && i.len() > 2 && r.lanes >= 2).max_by(|a, b| long(a.1).total_cmp(&long(b.1))) else { continue };
        let (a, b) = (net.p[idx[0]], net.p[idx[2]]);
        let eye = mix(b, a, 1.0 + 35.0 / dist(a, b));
        let z = g.at(a) + net.up[idx[0]];
        views += &format!("{name} {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", eye[0], eye[1], z + 4.5, b[0], b[1], z + 1.5);
        let side = [eye[0] - (b[1] - a[1]) / dist(a, b) * 45.0, eye[1] + (b[0] - a[0]) / dist(a, b) * 45.0];
        views += &format!("{name}_above {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", side[0], side[1], g.at(a) + 32.0, a[0], a[1], z);
    }
    let (a, b) = (net.p[drive[0]], net.p[drive[4]]);
    let back = mix(b, a, 1.0 + 8.0 / dist(a, b));
    views += &format!("start {:.2} {:.2} {:.2} {:.2} {:.2} {:.2}\n", back[0], back[1], g.at(a) + 3.5, b[0], b[1], g.at(b) + 1.0);
    std::fs::write(out.join("views.txt"), views).expect("write views.txt");
    std::fs::write(out.join("own.txt"), sheets).expect("write own.txt");
    println!("trees:{}", tree::KINDS.iter().enumerate().map(|(k, x)| format!(" {} {}", x.0, trees.iter().filter(|t| t[5] as usize == k).count())).collect::<String>());
    std::fs::write(out.join("city.json"), serde_json::to_vec(&info).unwrap()).expect("write city.json");
    // For the road check: which streets went off their line on the map.
    let off: Vec<serde_json::Value> = went.iter().map(|x| json!({ "street": x.road, "x": x.at[0], "y": x.at[1], "z": g.at(x.at), "by": x.by, "long": x.long })).collect();
    std::fs::write(out.join("aside.json"), serde_json::to_vec(&off).unwrap()).expect("write aside.json");
    // The streets, for the tool that lays photos on them.
    let lines: Vec<serde_json::Value> = m.roads.iter().enumerate().map(|(k, r)| json!({"id": r.id, "name": r.name, "kind": r.kind, "width": r.width, "lanes": r.lanes, "level": r.level,
        "line": photo.line(k).iter().map(|p| p.map(|v| (v * 100.0).round() / 100.0)).collect::<Vec<_>>()})).collect();
    std::fs::write(out.join("roads.json"), serde_json::to_vec(&lines).unwrap()).expect("write roads.json");
    let known: Vec<serde_json::Value> = known;
    std::fs::write(out.join("houses.json"), serde_json::to_vec(&known).unwrap()).expect("write houses.json");
    // The ground heights every 5 m: x and y of the first, the step, how many in a row, then all rows.
    let n = [(cols as f64 * TILE / 5.0) as usize + 1, (rows as f64 * TILE / 5.0) as usize + 1];
    let heights = (0..n[1]).flat_map(|j| (0..n[0]).map(move |i| (i, j))).map(|(i, j)| g.at([g.x0 + i as f64 * 5.0, g.y0 + j as f64 * 5.0]) as f32);
    let flat: Vec<u8> = [g.x0 as f32, g.y0 as f32, 5.0, n[0] as f32].into_iter().chain(heights).flat_map(f32::to_le_bytes).collect();
    std::fs::write(out.join("ground.bin"), flat).expect("write ground.bin");
    if fail.is_empty() { println!("CITY OK") } else { for x in &fail { println!("FAIL {x}") } std::process::exit(1) }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// The ring at -3923 -1361: its halves lie 21 m apart and 9 m above each other, and the last smoothing brought the bank between them into the lanes, they leaned by 23 %.
    #[test]
    fn a_building_with_the_wrong_sign_of_its_turn_is_found() {
        // A house 100 m long and 20 m wide, its front looks to the bearing of 160 degrees.
        let (t, body) = (160f64.to_radians(), [-50.0, 50.0, -10.0, 10.0, 0.0]);
        let (out, right) = ([t.sin(), t.cos()], [-t.cos(), t.sin()]);
        let spots: Vec<P> = (0..50).flat_map(|i| (0..10).map(move |j| { let (x, y) = (-49.0 + 2.0 * i as f64, -9.0 + 2.0 * j as f64); [7.0 + right[0] * x + out[0] * y, 5.0 + right[1] * x + out[1] * y] })).collect();
        let [now, mirrored] = turned_right([7.0, 5.0], out, body, &spots);
        assert!(now > 0.99 && mirrored < 0.6, "{now} {mirrored}");
        let [now, mirrored] = turned_right([7.0, 5.0], [-out[0], out[1]], body, &spots);
        assert!(now < 0.6 && mirrored > 0.99, "{now} {mirrored}");
    }
    #[test]
    fn a_fast_road_is_level_beside_its_other_half_at_any_height_they_may_have() {
        let lean = |gap: f64, high: f64, last: bool| {
            let mut worst = 0f64;
            for turn in [0.0f64, 0.2, 0.45, 0.785, 1.1] { for shift in [0.0, 1.3, 2.6] {
                let mut g = Ground::slope(90, 0.0);
                let at = |s: f64, off: f64| [170.0 + shift + turn.cos() * s - turn.sin() * off, 170.0 + turn.sin() * s + turn.cos() * off];
                let far = 10.8 + gap;
                let both = [(0.0, 0.0), (far, high)].map(|(off, z)| (-20..=20).map(|i| (at(i as f64 * 5.0, off), z, 5.4)).collect::<Vec<_>>());
                let near: Vec<(P, f64)> = both.iter().flatten().map(|q| (q.0, q.2)).collect();
                for _ in 0..2 { g.level(&both); g.polish(&near, 5) }
                if last {
                    let l: Vec<Vec<usize>> = vec![(0..41).collect(), (41..82).collect()];
                    let net = Net { p: near.iter().map(|q| q.0).collect(), up: vec![0.0; 82], z: vec![0.0; 82], roads: l };
                    let road = || osm::Road { kind: "motorway".into(), width: 10.8, ..Default::default() };
                    fit::fit(&mut g, &tracks(&Map { roads: vec![road(), road()], ..Default::default() }, &net, &[vec![5.4; 41], vec![5.4; 41]], &(0..82).map(|i| if i < 41 { 0.0 } else { high }).collect::<Vec<_>>(), false), &[]);
                }
                for i in -60..60 { for lane in [-3.6, 0.0, 3.6, far - 3.6, far, far + 3.6] { let s = i as f64 * 0.5; worst = worst.max((g.at(at(s, lane + 0.8)) - g.at(at(s, lane - 0.8))).abs() / 1.6) } }
            } }
            worst
        };
        assert!(lean(10.2, 9.0, false) > 0.07 && lean(10.2, 9.0, true) < 0.05, "{} {}", lean(10.2, 9.0, false), lean(10.2, 9.0, true));
        for gap in [0.5, 1.5, 2.5, 3.2, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0, 9.0] { assert!(lean(gap, abreast(gap), true) < 0.06, "{gap} m apart, {:.2} m higher: leans {:.3}", abreast(gap), lean(gap, abreast(gap), true)) }
    }
    /// Lermontov Street at (-1125, -865): the pavement went 8 m out, over a bank, and lay on it in folds.
    #[test]
    fn a_pavement_ends_at_the_foot_of_a_bank() {
        let ground = |bank: f64| move |p: P| 0.06 * p[0] + if p[0] > 40.0 && p[0] < 80.0 { (p[1] - 6.0 - 3.0).max(0.0) * bank } else { 0.0 };
        let room = |bank: f64| room_beside(25, &|i, d| [i as f64 * 5.0, 6.0 + d], &|_| 5.0, 8.0, &ground(bank));
        for bank in [0.5, -0.5] {
            let w = room(bank);
            assert!(w[10..=14].iter().all(|x| (2.5..=4.0).contains(x)), "{w:?}");
            assert!(w[0] == 8.0 && w[24] == 8.0 && w.windows(2).all(|s| (s[1] - s[0]).abs() <= 1.2501), "{w:?}");
        }
        assert!(room(0.04).iter().all(|x| *x == 8.0), "a slope is no bank");
        // Where it begins at the asphalt there is no pavement.
        let w = room_beside(25, &|i, d| [i as f64 * 5.0, 6.0 + d], &|_| 5.0, 8.0, &|p| (p[1] - 6.0).max(0.0) * 0.4);
        assert!(w.iter().all(|x| *x == 0.0), "{w:?}");
    }
    #[test]
    fn a_fast_road_over_a_crest_bends_softly_and_goes_on_through_the_next_way() {
        let road = |kind: &str| osm::Road { kind: kind.into(), width: 7.0, ..Default::default() };
        let m = Map { roads: vec![road("trunk"), road("trunk")], ..Default::default() };
        let p: Vec<P> = (0..81).map(|i| [i as f64 * 5.0, 0.0]).collect();
        // Up with 6 % and down again, the top is where the first way ends.
        let mut z: Vec<f64> = (0..81).map(|i| 12.0 - (i as f64 - 40.0).abs() * 0.3).collect();
        let r = rows(&m, &p, &[(0..=40).collect(), (40..=80).collect()]);
        assert_eq!(r.len(), 79);
        for _ in 0..4000 { for t in &r { unbend(&mut z, *t); } }
        for k in 1..80 { let bend = ((z[k + 1] - z[k]) - (z[k] - z[k - 1])) / 5.0; assert!(bend.abs() < BEND * 5.0 * 1.1, "{bend} at {k}") }
        assert!(rows(&Map { roads: vec![road("residential"), road("service")], ..Default::default() }, &p, &[(0..=40).collect(), (40..=80).collect()]).is_empty());
    }
    /// The corner house at Sahil: the model takes the 47 m at the avenue, the low houses behind it stay, with their yard and their number.
    #[test]
    fn a_model_can_take_a_part_of_a_house_and_the_rest_stays() {
        let b = osm::Building { id: 7, outer: vec![[0.0, 0.0], [40.0, 0.0], [40.0, 140.0], [0.0, 140.0]], holes: vec![vec![[10.0, 110.0], [20.0, 110.0], [20.0, 120.0], [10.0, 120.0]]], height: Some(30.0), sat: None, flats: false };
        // Drawn wider than the house: no thin strip of it may stay beside the model.
        let [part, rest] = share(&b, &[[-3.0, -3.0], [43.0, -3.0], [43.0, 47.4], [-3.0, 47.4]]);
        assert_eq!((part.len(), part[0].id, floor(&part[0]).round()), (1, 7 + PART, 1896.0));
        assert_eq!((rest.len(), rest[0].id, rest[0].holes.len(), floor(&rest[0]).round()), (1, 7, 1, 3604.0));
        // One that lies wholly under the model leaves nothing.
        assert!(share(&b, &[[-3.0, -3.0], [43.0, -3.0], [43.0, 143.0], [-3.0, 143.0]])[1].is_empty());
        assert_eq!(replaced(&json!({"replaces": [7], "takes": [[0, 0]]})), [7 + PART]);
        assert_eq!(replaced(&json!({"replaces": [7, 8]})), [7, 8]);
    }
    /// The bypass at -4793 2161: its two halves lie 5.2 m apart. One was 4 m higher, and the slope between them reached 30 % across the lanes.
    #[test]
    fn two_halves_of_a_motorway_leave_room_for_the_slope_between_them() {
        let most = |gap: f64| super::beside(10.8 + gap, 10.8, [[0.0, 1.0], [0.0, -1.0]], [10.8 + gap, 0.0]);
        assert!(most(0.0) < 0.4 && most(5.2) < 2.0 && most(APART) > 4.0, "{} {} {}", most(0.0), most(5.2), most(APART));
        // The ground drawn in squares of 4 m is level across both of them then, wherever the squares lie.
        for shift in [0.0, 1.0, 2.0, 3.0] {
            let mut g = Ground::slope(76, 0.0);
            let line = |x: f64, z: f64| (0..60).map(|k| ([x + shift, k as f64 * 5.0], z, 5.4)).collect::<Vec<_>>();
            g.level(&[line(142.0, 10.0 + most(5.2) / 2.0), line(158.0, 10.0 - most(5.2) / 2.0)]);
            for x in [142.0, 158.0] { let lean = (g.at([x + shift - 3.6, 150.0]) - g.at([x + shift + 3.6, 150.0])).abs() / 7.2; assert!(lean < 0.08, "leans {lean:.3} at {x}, squares moved {shift}") }
        }
    }
}
