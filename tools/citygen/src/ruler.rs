//! The height file is a radar picture of 2000: it takes roofs and trees for ground, so flat avenues got humps of several metres before every wide house.
//! A ruler is pressed against each street from below: what stands above it over a short way is no hill. The ground beside the street goes down with it.
use crate::ground::{Ground, CELL};
use crate::osm::{Map, P};
use crate::{dist, mix};
use std::collections::HashMap;

/// No ground goes down more than this, in metres.
const MOST: f32 = 9.0;
/// Half the ruler, in metres.
const HALF: f64 = 120.0;
const STEP: f64 = 4.0;

/// Whole streets: ways that go straight on into each other, each corner with the number of its way.
fn chains(m: &Map) -> Vec<Vec<(usize, P)>> {
    let ways: Vec<usize> = (0..m.roads.len()).filter(|i| m.roads[*i].nodes.len() > 1).collect();
    let spot = |n: i64| m.pos[&n];
    // At each end: which ways begin or end there, and where they go.
    let mut ends: HashMap<i64, Vec<(usize, bool, P)>> = HashMap::new();
    for &i in &ways {
        let n = &m.roads[i].nodes;
        for (e, a, b) in [(false, n[0], n[1]), (true, n[n.len() - 1], n[n.len() - 2])] {
            let (a_, b_) = (spot(a), spot(b));
            let d = dist(a_, b_).max(1e-6);
            ends.entry(a).or_default().push((i, e, [(b_[0] - a_[0]) / d, (b_[1] - a_[1]) / d]));
        }
    }
    // The straightest pair first; each end is used once.
    let mut next: HashMap<(usize, bool), (usize, bool)> = HashMap::new();
    for l in ends.values() {
        let mut pairs: Vec<(f64, usize, usize)> = vec![];
        for a in 0..l.len() { for b in a + 1..l.len() { pairs.push((l[a].2[0] * l[b].2[0] + l[a].2[1] * l[b].2[1], a, b)) } }
        pairs.sort_by(|x, y| x.0.total_cmp(&y.0));
        for (cos, a, b) in pairs {
            let (a, b) = ((l[a].0, l[a].1), (l[b].0, l[b].1));
            if cos > -0.8 || a.0 == b.0 || next.contains_key(&a) || next.contains_key(&b) { continue }
            next.insert(a, b);
            next.insert(b, a);
        }
    }
    let mut done = vec![false; m.roads.len()];
    let mut out = vec![];
    // First from the loose ends, then the rings.
    let starts = ways.iter().flat_map(|i| [(*i, false), (*i, true)]).filter(|e| !next.contains_key(e)).chain(ways.iter().map(|i| (*i, false))).collect::<Vec<_>>();
    for s in starts {
        if done[s.0] { continue }
        let (mut line, mut at): (Vec<(usize, P)>, _) = (vec![], s);
        loop {
            done[at.0] = true;
            let mut ps: Vec<(usize, P)> = m.roads[at.0].nodes.iter().map(|n| (at.0, spot(*n))).collect();
            if at.1 { ps.reverse() }
            line.extend(ps.into_iter().skip(usize::from(!line.is_empty())));
            match next.get(&(at.0, !at.1)) { Some(n) if !done[n.0] => at = *n, _ => break }
        }
        out.push(line);
    }
    out
}

/// The ruler is bent like the top of a hill, this many metres round: a street that goes over one so softly stays. A hump under a roof has steeper sides.
/// The low city by the sea is flat, so there it is nearly straight.
fn hill(z: f64) -> f64 { 1600.0 + 2400.0 * ((5.0 - z) / 10.0).clamp(0.0, 1.0) }

/// How high a ruler lies at the middle of each spot's own piece, pressed from below.
fn pressed(z: &[f64], half: usize) -> Vec<f64> {
    (0..z.len()).map(|i| {
        let h = half.min(i).min(z.len() - 1 - i);
        // The highest line under all of them that passes over `i`: the lower hull at `i`. Its bend goes into the heights, so the line itself is straight.
        let round = hill(z[i]);
        let z = |k: usize| z[k] + (k.abs_diff(i) as f64 * STEP).powi(2) / (2.0 * round);
        let mut hull: Vec<usize> = vec![];
        for k in i - h..=i + h {
            while hull.len() > 1 { let (a, b) = (hull[hull.len() - 2], hull[hull.len() - 1]); if (z(b) - z(a)) * (k - a) as f64 >= (z(k) - z(a)) * (b - a) as f64 { hull.pop(); } else { break } }
            hull.push(k);
        }
        hull.windows(2).find(|w| w[0] <= i && i <= w[1]).map_or(z(i), |w| z(w[0]) + (z(w[1]) - z(w[0])) * (i - w[0]) as f64 / (w[1] - w[0]) as f64)
    }).collect()
}

/// Every street as spots 4 m apart with the height a ruler gives them: way number, spot, how high the ground stands above the ruler.
fn over(g: &Ground, m: &Map) -> Vec<Vec<(usize, P, f64)>> {
    chains(m).into_iter().filter_map(|line| {
        let mut p: Vec<(usize, P)> = vec![];
        for w in line.windows(2) { let n = (dist(w[0].1, w[1].1) / STEP).ceil().max(1.0) as usize; for k in 0..n { p.push((w[1].0, mix(w[0].1, w[1].1, k as f64 / n as f64))) } }
        if p.len() < 5 { return None }
        let mut z: Vec<f64> = p.iter().map(|p| g.at(p.1)).collect();
        // Over a bridge and through a tunnel the street goes straight from end to end, whatever the ground does there.
        let mut a = 0;
        while a < p.len() {
            if m.roads[p[a].0].level == 0 { a += 1; continue }
            let b = (a..p.len()).find(|k| m.roads[p[*k].0].level == 0).unwrap_or(p.len());
            let (from, to) = (z[a.saturating_sub(1)], z[b.min(p.len() - 1)]);
            for k in a..b { z[k] = from + (to - from) * (k + 1 - a) as f64 / (b + 1 - a) as f64 }
            a = b;
        }
        let r = pressed(&z, (HALF / STEP) as usize);
        // No edge where the ruler takes hold.
        let soft = |i: usize| (i.saturating_sub(4)..=(i + 4).min(z.len() - 1)).map(|k| z[k] - r[k]).fold((0.0, 0.0), |a, v| (a.0 + v, a.1 + 1.0));
        Some((0..p.len()).map(|i| { let (sum, n) = soft(i); (p[i].0, p[i].1, sum / n) }).collect())
    }).collect()
}

fn big(kind: &str) -> bool { ["motorway", "trunk", "primary", "secondary", "tertiary"].iter().any(|k| kind.starts_with(k)) }

/// Takes the humps out of the big streets, and with them what stands too high beside them. `keep`: the outlines of buildings whose height was measured from photos, the ground stays as it is round them.
pub fn press(g: &mut Ground, m: &Map, keep: &[Vec<P>]) {
    let before = g.z.clone();
    for _ in 0..2 {
        // What the ground has to lose at a street, and the height it gets there. Streets that lie right hold the ground beside them.
        let low = g.sea_level as f32 + 1.5;
        let (mut lose, mut fixed) = (vec![0f32; g.z.len()], vec![false; g.z.len()]);
        let mut to: Vec<f32> = g.z.iter().zip(&g.sea).map(|(z, sea)| if *sea { low } else { *z }).collect();
        for (way, p, d) in over(g, m).into_iter().flatten() {
            let r = &m.roads[way];
            // A small street on a hill may be steep: there only what no street can be.
            let (from, most) = if big(&r.kind) { (0.4, 6.0) } else { (2.0, 4.0) };
            if r.level != 0 || !big(&r.kind) && d < from { continue }
            let t = ((d - from) / 1.0).clamp(0.0, 1.0);
            let d = (d * t * t * (3.0 - 2.0 * t)).min(most) as f32;
            let n = ((r.width / 2.0 + 2.0) / CELL).ceil() as i64;
            let (ci, cj) = (((p[0] - g.x0) / CELL).round() as i64, ((p[1] - g.y0) / CELL).round() as i64);
            for j in cj - n..=cj + n { for i in ci - n..=ci + n {
                if i < 1 || j < 1 || i + 2 > g.nx as i64 || j + 2 > g.ny as i64 { continue }
                let k = j as usize * g.nx + i as usize;
                if g.sea[k] || dist([g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL], p) > r.width / 2.0 + 2.0 { continue }
                if !fixed[k] || d > lose[k] { lose[k] = d; to[k] = g.at(p) as f32 - d }
                fixed[k] = true;
            } }
        }
        for shape in keep {
            let (lo, hi) = crate::osm::ends(shape);
            let cell = |v: f64, from: f64, n: usize| (((v - from) / CELL).max(0.0) as usize).min(n - 1);
            for j in cell(lo[1] - 20.0, g.y0, g.ny)..=cell(hi[1] + 20.0, g.y0, g.ny) { for i in cell(lo[0] - 20.0, g.x0, g.nx)..=cell(hi[0] + 20.0, g.x0, g.nx) {
                // A street before it goes down all the same, or it would climb to the house and fall again.
                let (k, p) = (j * g.nx + i, [g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL]);
                if !fixed[k] && (crate::osm::inside(p, shape) || (0..shape.len()).any(|a| crate::to_wall(p, shape[a], shape[(a + 1) % shape.len()]) < 20.0)) { fixed[k] = true }
            } }
        }
        // The cells within 160 m of a street that goes down.
        let reach = (160.0 / CELL) as i64;
        let mut loose = vec![false; g.z.len()];
        let blocks: std::collections::HashSet<(i64, i64)> = (0..lose.len()).filter(|k| lose[*k] > 0.05).map(|k| ((k % g.nx) as i64 / 8, (k / g.nx) as i64 / 8)).collect();
        for (bi, bj) in blocks { for j in (bj * 8 - reach).max(1)..(bj * 8 + 8 + reach).min(g.ny as i64 - 1) { for i in (bi * 8 - reach).max(1)..(bi * 8 + 8 + reach).min(g.nx as i64 - 1) { loose[j as usize * g.nx + i as usize] = true } } }
        let loose: Vec<usize> = (0..loose.len()).filter(|k| loose[*k] && !fixed[*k] && !g.sea[*k]).collect();
        // Away from the streets the loss dies out within some 80 m, the height goes over from street to street.
        let fade = (CELL / 80.0).powi(2) as f32;
        for _ in 0..400 { for &k in &loose {
            let four = |v: &[f32]| v[k - 1] + v[k + 1] + v[k - g.nx] + v[k + g.nx];
            let (a, b) = (four(&lose) / (4.0 + fade), four(&to) / 4.0);
            lose[k] += (a - lose[k]) * 1.8;
            to[k] += (b - to[k]) * 1.8;
        } }
        // Nothing goes lower than the streets around it, and nothing into the water.
        let mut less: Vec<f32> = (0..g.z.len()).map(|k| if g.sea[k] { 0.0 } else { (g.z[k] - to[k]).clamp(0.0, lose[k].max(0.0)) }).collect();
        crate::ground::blur(&mut less, g.nx, g.ny, 2);
        for k in 0..g.z.len() { if !g.sea[k] && less[k] > 0.0 { g.z[k] = (g.z[k] - less[k]).max(low.min(g.z[k])).max(before[k] - MOST) } }
    }
    let moved = |t: f32| before.iter().zip(&g.z).filter(|(a, b)| **a - **b > t).count() as f64 * CELL * CELL / 1e6;
    println!("humps in the big streets: {:.2} square km of ground went down more than 0.3 m, {:.2} more than 2 m", moved(0.3), moved(2.0));
    if std::env::var("RULER").is_ok() {
        let tiles: std::collections::HashSet<(usize, usize)> = (0..before.len()).filter(|k| before[*k] - g.z[*k] > 0.005).map(|k| ((k % g.nx) * 4 / 500, (k / g.nx) * 4 / 500)).collect();
        println!("RULER {} tiles change", tiles.len());
    }
}

/// Round these buildings every photo shows level ground, but the radar smeared their roofs, or the trees, over it: the ground goes to their floor, up or
/// down, whole within 15 m of them and less and less up to 90 m.
pub fn terrace(g: &mut Ground, floors: &[(Vec<P>, f64)]) {
    for (shape, floor) in floors {
        let (lo, hi) = crate::osm::ends(shape);
        let cell = |v: f64, from: f64, n: usize| (((v - from) / CELL).max(0.0) as usize).min(n - 1);
        for j in cell(lo[1] - 90.0, g.y0, g.ny)..=cell(hi[1] + 90.0, g.y0, g.ny) { for i in cell(lo[0] - 90.0, g.x0, g.nx)..=cell(hi[0] + 90.0, g.x0, g.nx) {
            let (k, p) = (j * g.nx + i, [g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL]);
            if g.sea[k] { continue }
            let off = if crate::osm::inside(p, shape) { 0.0 } else { (0..shape.len()).map(|a| crate::to_wall(p, shape[a], shape[(a + 1) % shape.len()])).fold(f64::MAX, f64::min) };
            let t = (1.0 - (off - 15.0) / 75.0).clamp(0.0, 1.0);
            // By the water the quay stays where it is.
            let to = floor.max(g.sea_level + 1.5);
            g.z[k] += ((to - g.z[k] as f64) * t * t * (3.0 - 2.0 * t)) as f32;
        } }
    }
}

/// Rain runs off to the sea from every street. Where it could not, the radar took the roofs between a square and the sea for ground, and the square lies in a pit
/// that nobody ever saw: such a pit is filled up to where its water would run over. Salt lakes and quarries are wider or deeper than these limits and stay, and so
/// does what is only a dip, or has no street in it.
/// `keep`: buildings whose height was measured from photos; a pit with one in it stays as well.
pub fn drain(g: &mut Ground, m: &Map, keep: &[Vec<P>]) {
    const WIDE: f64 = 15.0; // hectares
    const DEEP: std::ops::RangeInclusive<f32> = 0.8..=6.0; // metres
    const WET: f32 = 0.5; // metres of water over a street in it: a street along the rim of a hollow says nothing
    let streets: std::collections::HashSet<usize> = m.roads.iter().filter(|r| r.level == 0 && r.kind != "service").flat_map(|r| r.nodes.windows(2).flat_map(|w| { let (a, b) = (m.pos[&w[0]], m.pos[&w[1]]); let n = (dist(a, b) / CELL).ceil().max(1.0) as usize; (0..=n).map(move |k| mix(a, b, k as f64 / n as f64)) }))
        .filter(|p| g.holds(*p, 0.0)).map(|p| ((p[1] - g.y0) / CELL).round() as usize * g.nx + ((p[0] - g.x0) / CELL).round() as usize).collect();
    let (nx, ny) = (g.nx, g.ny);
    // Water rises from the edge of the map and from the sea, always over the lowest cell next to it: `full` is how high it stands in each cell.
    // Heights as whole numbers sort the same way, a tenth of a millimetre is fine enough.
    let key = |z: f32| std::cmp::Reverse((z as f64 * 1e4) as i64);
    let mut full = vec![f32::INFINITY; g.z.len()];
    let mut next = std::collections::BinaryHeap::new();
    for k in 0..g.z.len() { let (i, j) = (k % nx, k / nx); if g.sea[k] || i == 0 || j == 0 || i + 1 == nx || j + 1 == ny { full[k] = g.z[k]; next.push((key(g.z[k]), k)) } }
    let beside = |k: usize| { let (i, j) = (k % nx, k / nx); [(i > 0).then(|| k - 1), (i + 1 < nx).then_some(k + 1), (j > 0).then(|| k - nx), (j + 1 < ny).then_some(k + nx)].into_iter().flatten() };
    while let Some((_, k)) = next.pop() { for n in beside(k) { if full[n].is_infinite() { full[n] = g.z[n].max(full[k]); next.push((key(full[n]), n)) } } }
    let spot = |k: usize| [g.x0 + (k % nx) as f64 * CELL, g.y0 + (k / nx) as f64 * CELL];
    let (mut seen, mut filled, mut all, mut most, mut tiles) = (vec![false; g.z.len()], 0, 0.0, 0f32, std::collections::HashSet::new());
    for k in 0..g.z.len() {
        if seen[k] || full[k] - g.z[k] < 0.02 { continue }
        let (mut pit, mut at) = (vec![k], 0);
        seen[k] = true;
        while at < pit.len() { for n in beside(pit[at]) { if !seen[n] && full[n] - g.z[n] >= 0.02 { seen[n] = true; pit.push(n) } } at += 1 }
        let low = *pit.iter().max_by(|a, b| (full[**a] - g.z[**a]).total_cmp(&(full[**b] - g.z[**b]))).unwrap();
        let (wide, deep, p) = (pit.len() as f64 * CELL * CELL / 1e4, full[low] - g.z[low], spot(low));
        let held = keep.iter().any(|s| pit.iter().any(|k| crate::osm::inside(spot(*k), s)));
        if deep < *DEEP.start() || !pit.iter().any(|k| full[*k] - g.z[*k] >= WET && streets.contains(k)) { continue }
        let go = wide <= WIDE && DEEP.contains(&deep) && !held;
        if std::env::var("RULER").is_ok() { println!("RULER pit at {:.0} {:.0}: {wide:.1} hectares, {deep:.1} m deep, {}", p[0], p[1], if go { "filled" } else if held { "stays, a measured building stands in it" } else { "stays, too big for a mistake" }) }
        if !go { continue }
        for k in &pit { g.z[*k] = full[*k]; tiles.insert(((k % nx) * 4 / 500, (k / nx) * 4 / 500)); }
        (filled, all, most) = (filled + 1, all + wide, most.max(deep));
    }
    println!("pits no rain could leave: {filled} filled, {all:.1} hectares in {} tiles, {most:.1} m deep at most", tiles.len());
}

/// Says where streets have humps.
pub fn survey(g: &Ground, m: &Map) {
    for (what, only) in [("big", true), ("small", false)] {
        let mut worst: Vec<(f64, P)> = over(g, m).into_iter().flatten().filter(|(w, ..)| m.roads[*w].level == 0 && big(&m.roads[*w].kind) == only).map(|(_, p, d)| (d, p)).collect();
        let more = [1.0, 2.0, 3.0, 5.0, 8.0].map(|t| (worst.iter().filter(|w| w.0 > t).count() as f64 * STEP / 100.0).round() / 10.0);
        println!("RULER {:.0} km of {what} streets; more than 1, 2, 3, 5, 8 m above the ruler: {more:?} km", worst.len() as f64 * STEP / 1000.0);
        worst.sort_by(|a, b| b.0.total_cmp(&a.0));
        let mut seen: Vec<P> = vec![];
        for (d, p) in worst { if seen.len() < 14 && seen.iter().all(|q| dist(*q, p) > 300.0) { println!("RULER {d:.1} m at {:.0} {:.0}, {:.1} high", p[0], p[1], g.at(p)); seen.push(p) } }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::ground::Region;
    #[test]
    fn the_ground_comes_to_the_floor_and_stays_far_away() {
        let mut g = Ground { nx: 126, ny: 126, x0: 0.0, y0: 0.0, z: vec![5.0; 126 * 126], sea: vec![false; 126 * 126], sea_level: -29.0, region: Region::new(0.0, 0.0, 1, 1, &[]) };
        terrace(&mut g, &[(vec![[200.0, 200.0], [260.0, 200.0], [260.0, 260.0], [200.0, 260.0]], 1.0)]);
        let at = |x: f64| g.at([x, 230.0]);
        assert!((at(230.0) - 1.0).abs() < 1e-4 && (at(272.0) - 1.0).abs() < 1e-4 && (at(360.0) - 5.0).abs() < 1e-4 && at(310.0) > 1.5 && at(310.0) < 4.5);
    }
    #[test]
    fn a_pit_behind_roofs_is_filled_and_a_slope_a_lake_and_a_measured_house_stay() {
        // A slope down to the edge at x = 0, a wall of roofs across it from 300 to 340 m, 3 m high, open at no end.
        let slope = |p: P| p[0] * 0.02;
        let wall = |p: P| slope(p) + if (300.0..340.0).contains(&p[0]) && (100.0..400.0).contains(&p[1]) { 3.0 } else { 0.0 } + if (340.0..420.0).contains(&p[0]) && (180.0..260.0).contains(&p[1]) { -3.0 } else { 0.0 };
        let mut g = flat(wall);
        drain(&mut g, &street(0), &[]);
        let at = |g: &Ground, x: f64| g.at([x, 220.0]);
        assert!(at(&g, 380.0) > 6.7 && at(&g, 380.0) < 9.9 && (at(&g, 200.0) - 4.0).abs() < 1e-3 && (at(&g, 600.0) - 12.0).abs() < 1e-3, "{}", at(&g, 380.0));
        let mut g = flat(wall);
        drain(&mut g, &street(0), &[vec![[370.0, 210.0], [390.0, 210.0], [390.0, 230.0], [370.0, 230.0]]]);
        assert!((at(&g, 380.0) - 4.6).abs() < 1e-3);
        // The same pit with no street through it.
        let mut g = flat(wall);
        drain(&mut g, &Map::default(), &[]);
        assert!((at(&g, 380.0) - 4.6).abs() < 1e-3);
        // 25 hectares: a real basin.
        let mut g = flat(|p| 10.0 - if (200.0..700.0).contains(&p[0]) && (10.0..480.0).contains(&p[1]) { 3.0 } else { 0.0 });
        drain(&mut g, &street(0), &[]);
        assert!((at(&g, 400.0) - 7.0).abs() < 1e-3);
    }
    fn flat(high: impl Fn(P) -> f64) -> Ground {
        let mut g = Ground { nx: 251, ny: 126, x0: 0.0, y0: 0.0, z: vec![0.0; 251 * 126], sea: vec![false; 251 * 126], sea_level: -29.0, region: Region::new(0.0, 0.0, 2, 1, &[]) };
        for k in 0..g.z.len() { g.z[k] = high([(k % 251) as f64 * CELL, (k / 251) as f64 * CELL]) as f32 }
        g
    }
    /// One big street along y = 250 in three pieces, the middle one from 440 to 560 m on the given level.
    fn street(level: i32) -> Map {
        let mut m = Map::default();
        for (n, x) in [(1, 0.0), (2, 440.0), (3, 560.0), (4, 1000.0)] { m.pos.insert(n, [x, 250.0]); }
        for (id, a, b, level) in [(1, 1, 2, 0), (2, 3, 2, level), (3, 3, 4, 0)] { m.roads.push(crate::osm::Road { id, nodes: vec![a, b], kind: "primary".into(), width: 14.0, level, ..Default::default() }) }
        m
    }
    #[test]
    fn a_hump_goes_with_the_ground_beside_it_at_any_height() {
        for base in [-25.0, 0.0, 100.0] {
            let hump = |p: P| base + 4.0 * (1.0 - ((p[0] - 500.0).abs() / 60.0)).clamp(0.0, 0.5) * 2.0;
            let mut g = flat(hump);
            press(&mut g, &street(0), &[]);
            let (on, beside, far) = (g.at([500.0, 250.0]) - base, g.at([500.0, 282.0]) - base, g.at([100.0, 300.0]) - base);
            assert!(on < 1.4 && beside < 2.4 && far.abs() < 0.05, "{base}: {on} {beside} {far}");
        }
    }
    #[test]
    fn a_soft_hill_and_the_street_before_a_bridge_stay() {
        let hill = |p: P| 60.0 - (p[0] - 500.0).powi(2) / (2.0 * 2000.0);
        let mut g = flat(hill);
        press(&mut g, &street(0), &[]);
        assert!((0..50).all(|i| { let p = [i as f64 * 20.0, 250.0]; (g.at(p) - hill(p)).abs() < 0.4 }));
        let dip = |p: P| if p[0] > 440.0 && p[0] < 560.0 { 4.0 } else { 10.0 };
        let mut g = flat(dip);
        press(&mut g, &street(1), &[]);
        assert!((0..21).all(|i| (g.at([i as f64 * 20.0, 250.0]) - 10.0).abs() < 0.4), "{}", g.at([400.0, 250.0]));
    }
    #[test]
    fn a_street_goes_down_before_a_house_that_stays() {
        let mut g = flat(|p| 10.0 + if (p[0] - 500.0).abs() < 40.0 { 4.0 } else { 0.0 });
        press(&mut g, &street(0), &[vec![[480.0, 262.0], [520.0, 262.0], [520.0, 300.0], [480.0, 300.0]]]);
        assert!(g.at([500.0, 250.0]) < 11.5 && g.at([500.0, 285.0]) > 13.5, "{} {}", g.at([500.0, 250.0]), g.at([500.0, 285.0]));
    }
    #[test]
    fn a_hump_goes_and_a_slope_stays() {
        let z: Vec<f64> = (0..200).map(|i| i as f64 * 0.2 + if (90..110).contains(&i) { 4.0 } else { 0.0 }).collect();
        let r = pressed(&z, 30);
        // 4 m high and 80 m long: only what a hill would also have there is left.
        assert!((0..200).all(|i| (-1e-9..0.8).contains(&(r[i] - i as f64 * 0.2))), "{r:?}");
        let valley: Vec<f64> = (0..200).map(|i| ((i as f64 - 100.0) / 20.0).powi(2)).collect();
        assert!(pressed(&valley, 30).iter().zip(&valley).all(|(a, b)| (a - b).abs() < 1e-9));
    }
}
