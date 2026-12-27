//! The strips between two roads that run side by side: the two halves of an avenue, or an avenue and the road along its houses.
//! In Baku most of them are earth or grass with trees behind a kerb. The map has no word for them; seen from above, the trees and the green give them away.
use crate::osm::{Map, Road, P};
use crate::sky::{Green, Tree};
use crate::{dist, mix, to_wall, Net};
use std::collections::HashMap;

/// Metres from one look across to the next.
const STEP: f64 = 4.0;
const CELL: f64 = 30.0;
/// So wide is a strip that somebody plants. Narrower ones are a kerb, a fence or, on many streets, only the double line, wider ones are land.
const WIDE: std::ops::Range<f64> = 3.0..16.0;
/// The kerb and the stones behind it, on both sides.
const RIM: f64 = 0.25;
/// This green in summer is more than asphalt and slabs show.
const PLANTED: f64 = 0.19;

fn cell(p: P) -> (i64, i64) { ((p[0] / CELL).floor() as i64, (p[1] / CELL).floor() as i64) }
fn round<T>(at: &HashMap<(i64, i64), Vec<T>>, p: P) -> impl Iterator<Item = &T> {
    let c = cell(p);
    (-1..=1).flat_map(move |x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| at.get(&c)).flatten()
}
fn put<T: Clone>(at: &mut HashMap<(i64, i64), Vec<T>>, a: P, b: P, v: T) {
    let (lo, hi) = crate::osm::ends(&[a, b]);
    let (lo, hi) = (cell(lo), cell(hi));
    for x in lo.0..=hi.0 { for y in lo.1..=hi.1 { at.entry((x, y)).or_default().push(v.clone()) } }
}

/// One of the two is a main road, and the other is one too or runs one way beside it. Lanes of a car park and yard ways have nothing between them.
fn pair(a: &Road, b: &Road) -> bool {
    let main = |r: &Road| ["motorway", "trunk", "primary", "secondary", "tertiary"].iter().any(|k| r.kind.starts_with(k));
    let along = |r: &Road| main(r) || r.dir != 0;
    (main(a) || main(b)) && along(a) && along(b)
}

struct Seg { road: usize, a: P, b: P, half: f64, high: bool }

/// Metres from `p` along `n` to the line a-b, and how straight it runs across.
fn hit(p: P, n: P, a: P, b: P) -> Option<(f64, f64)> {
    let (d, long) = ([b[0] - a[0], b[1] - a[1]], dist(a, b).max(1e-6));
    let turn = d[0] * n[1] - d[1] * n[0];
    if turn.abs() / long < 0.1 { return None }
    let w = [p[0] - a[0], p[1] - a[1]];
    let (s, t) = ((w[0] * n[1] - w[1] * n[0]) / turn, (w[0] * d[1] - w[1] * d[0]) / turn);
    ((0.0..=1.0).contains(&s) && t > 0.0).then_some((t, turn.abs() / long))
}

/// The planted strips: their outline in short pieces, and whether grass grows there or it is bare earth.
/// `skip`: nothing is laid here, because somebody else looks after the spot.
pub fn between(m: &Map, net: &Net, wide: &[Vec<f64>], above: &[Tree], green: &Green, skip: &dyn Fn(P) -> bool) -> Vec<([P; 4], bool)> {
    let mut segs: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
    let mut all: Vec<Seg> = vec![];
    for (k, (r, idx)) in m.roads.iter().zip(&net.roads).enumerate() { for i in 1..idx.len() {
        let (a, b) = (net.p[idx[i - 1]], net.p[idx[i]]);
        put(&mut segs, a, b, all.len());
        all.push(Seg { road: k, a, b, half: wide[k][i - 1].max(wide[k][i]), high: r.level != 0 || net.up[idx[i - 1]] != 0.0 || net.up[idx[i]] != 0.0 });
    } }
    let mut walks: HashMap<(i64, i64), Vec<(P, P, f64)>> = HashMap::new();
    for (l, w) in &m.paths { for s in l.windows(2) { put(&mut walks, s[0], s[1], (s[0], s[1], w / 2.0 + 0.6)) } }
    for p in &m.crossings { put(&mut walks, *p, *p, (*p, *p, 3.5)) }
    let mut trees: HashMap<(i64, i64), Vec<P>> = HashMap::new();
    for t in above.iter().filter(|t| t.high > 2.4) { trees.entry(cell(t.at)).or_default().push(t.at) }

    // What lies left or right of a road at one spot: where the strip begins and ends, and how green it is.
    struct Look { from: P, to: P, on: P, tree: bool, green: f64 }
    let look = |me: usize, p: P, u: P, half: f64| -> Option<Look> {
        let n = [-u[1], u[0]];
        // The first road across. One that comes at an angle ends the strip.
        let (t, how, s) = round(&segs, p).map(|i| &all[*i]).filter(|s| s.road != me).filter_map(|s| hit(p, n, s.a, s.b).map(|h| (h.0, h.1, s))).min_by(|a, b| a.0.total_cmp(&b.0))?;
        if how < 0.9 || s.high || s.road < me || !pair(&m.roads[me], &m.roads[s.road]) { return None }
        let gap = t - s.half / how - half;
        if !WIDE.contains(&gap) { return None }
        let at = |d: f64| [p[0] + n[0] * d, p[1] + n[1] * d];
        let (from, to, mid) = (at(half + RIM), at(half + gap - RIM), at(half + gap / 2.0));
        if skip(mid) || round(&walks, mid).any(|w| to_wall(mid, w.0, w.1) < w.2) { return None }
        // Seen from above a tree is known to a metre or two.
        let tree = round(&trees, mid).any(|q| {
            let (dx, dy) = (q[0] - p[0], q[1] - p[1]);
            let (along, off) = (dx * u[0] + dy * u[1], dx * n[0] + dy * n[1]);
            along.abs() < 10.0 && (half - 1.0..half + gap + 1.0).contains(&off)
        });
        Some(Look { from, to, on: u, tree, green: green.at(mid) })
    };
    let mut out = vec![];
    for (k, idx) in net.roads.iter().enumerate() {
        if idx.len() < 2 || m.roads[k].level != 0 { continue }
        let l: Vec<P> = idx.iter().map(|i| net.p[*i]).collect();
        for side in [1.0, -1.0] {
            let mut row: Vec<Option<Look>> = vec![];
            for i in 1..l.len() {
                let (a, b, d) = (l[i - 1], l[i], dist(l[i - 1], l[i]));
                if d < 0.01 { continue }
                let up = net.up[idx[i - 1]] != 0.0 || net.up[idx[i]] != 0.0;
                let u = [(b[0] - a[0]) / d * side, (b[1] - a[1]) / d * side];
                let n = (d / STEP).ceil() as usize;
                for j in 0..n {
                    let f = (j as f64 + 0.5) / n as f64;
                    row.push(if up { None } else { look(k, mix(a, b, f), u, wide[k][i - 1] + (wide[k][i] - wide[k][i - 1]) * f) });
                }
            }
            // A tree or some green within 12 m along the strip says it is planted; and it is planted as a whole, or not.
            let sure = |i: usize| (i.saturating_sub(3)..(i + 4).min(row.len())).any(|j| row[j].as_ref().is_some_and(|x| x.tree || x.green >= PLANTED));
            let mut i = 0;
            while i < row.len() {
                let mut j = i;
                while j < row.len() && row[j].is_some() { j += 1 }
                let known = (i..j).filter(|q| sure(*q)).count();
                if j - i >= 3 && known * 2 >= j - i {
                    let grass = (i..j).filter_map(|q| row[q].as_ref()).map(|x| x.green).sum::<f64>() / (j - i) as f64 > 0.15;
                    for q in i + 1..j {
                        let (a, b) = (row[q - 1].as_ref().unwrap(), row[q].as_ref().unwrap());
                        // At a sharp bend, or where another road takes over, the two looks do not belong together.
                        if dist(a.from, b.from) > 3.0 * STEP || dist(a.to, b.to) > 3.0 * STEP { continue }
                        out.push(([a.from, b.from, b.to, a.to], grass));
                    }
                    // Where the street goes on under another number in the map the strip goes on too.
                    let mut end = |x: &Look, d: f64| { let go = |p: P| [p[0] + x.on[0] * d * side, p[1] + x.on[1] * d * side]; out.push(([x.from, go(x.from), go(x.to), x.to], grass)) };
                    if i == 0 { end(row[0].as_ref().unwrap(), -STEP / 2.0) }
                    if j == row.len() { end(row[j - 1].as_ref().unwrap(), STEP / 2.0) }
                }
                i = j.max(i + 1);
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_road_across_is_as_far_as_it_is() {
        let (t, how) = hit([0.0, 0.0], [0.0, 1.0], [-5.0, 9.0], [5.0, 9.0]).unwrap();
        assert!((t - 9.0).abs() < 1e-9 && (how - 1.0).abs() < 1e-9);
        assert!(hit([0.0, 0.0], [0.0, 1.0], [-5.0, -9.0], [5.0, -9.0]).is_none(), "behind");
        assert!(hit([0.0, 0.0], [0.0, 1.0], [2.0, 9.0], [5.0, 9.0]).is_none(), "beside");
    }
}
