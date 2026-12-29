//! The last look at the asphalt: nothing that stands beside a street may reach into it, with any part of it. Every maker of things asks for its own spot only, so the end of a
//! light box, the step of a shop or a bush stood in a lane. What only has to go aside a little goes aside, the rest is left out.
use crate::{dist, kit::Piece, near, osm::P, Net};
use std::collections::{BTreeMap, HashMap};

/// As much room as there is between the asphalt and a thing, and as far as a thing may be moved.
const KEEP: f64 = 0.1;
const MOVE: f64 = 1.6;
/// Lower than this a wheel runs over it.
const LOW: f64 = 0.2;
const HIGH: f64 = 1.8;
const LORRY: f64 = 4.4;
const CELL: f64 = 20.0;

/// The lanes: pieces of street with the half width and the height at both ends.
pub struct Lanes { steps: Vec<(P, P, [f64; 2], [f64; 2])>, at: HashMap<(i64, i64), Vec<u32>> }
impl Lanes {
    pub fn new(net: &Net, wide: &[Vec<f64>], high: &dyn Fn(usize) -> f64) -> Lanes {
        let (mut steps, mut at) = (vec![], HashMap::<(i64, i64), Vec<u32>>::new());
        for (l, w) in net.roads.iter().zip(wide) { for k in 1..l.len() {
            let (a, b) = (net.p[l[k - 1]], net.p[l[k]]);
            let r = w[k - 1].max(w[k]) + 1.0;
            let c = |v: f64| (v / CELL).floor() as i64;
            for x in c(a[0].min(b[0]) - r)..=c(a[0].max(b[0]) + r) { for y in c(a[1].min(b[1]) - r)..=c(a[1].max(b[1]) + r) { at.entry((x, y)).or_default().push(steps.len() as u32) } }
            steps.push((a, b, [w[k - 1], w[k]], [high(l[k - 1]), high(l[k])]));
        } }
        Lanes { steps, at }
    }
    /// Can something within `r` of `p` touch a lane at all? Asked first: nine in ten pieces of the city are parts of fronts high over the street.
    fn near(&self, p: P, r: f64, z: [f64; 2]) -> bool {
        let c = |v: f64| (v / CELL).floor() as i64;
        (c(p[0] - r)..=c(p[0] + r)).any(|x| (c(p[1] - r)..=c(p[1] + r)).any(|y| self.at.get(&(x, y)).into_iter().flatten().any(|i| {
            let (a, b, w, h) = &self.steps[*i as usize];
            z[1] > h[0].min(h[1]) + LOW && z[0] < h[0].max(h[1]) + HIGH && crate::to_wall(p, *a, *b) < w[0].max(w[1]) + r
        })))
    }
    /// Does what reaches from `z.0` to `z.1` hang over the asphalt at `p`, lower than a lorry?
    pub fn holds(&self, p: P, z: [f64; 2]) -> bool { self.deep(p, [z[0] - (LORRY - HIGH), z[1]]).is_some() }
    /// How deep `p` lies in the asphalt of the street it is deepest in, the way out, and how high that street is there. Only what reaches from `z.0` to `z.1` meets it.
    fn deep(&self, p: P, z: [f64; 2]) -> Option<(f64, P)> {
        let c = |v: f64| (v / CELL).floor() as i64;
        self.at.get(&(c(p[0]), c(p[1]))).into_iter().flatten().filter_map(|i| {
            let (a, b, w, h) = &self.steps[*i as usize];
            let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
            let t = (((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0);
            let (m, road) = ([a[0] + dx * t, a[1] + dy * t], h[0] + (h[1] - h[0]) * t);
            let (d, in_by) = (dist(p, m), w[0] + (w[1] - w[0]) * t - dist(p, m) + KEEP);
            if in_by <= KEEP || z[1] < road + LOW || z[0] > road + HIGH { return None }
            let out = if d > 0.01 { [(p[0] - m[0]) / d, (p[1] - m[1]) / d] } else { let l = dx.hypot(dy).max(1e-6); [-dy / l, dx / l] };
            Some((in_by, out))
        }).max_by(|a, b| a.0.total_cmp(&b.0))
    }
}

/// The spots of a piece, 0.6 m apart at most, and from where to where it reaches up.
fn spots(p: &Piece, e: &near::Extent) -> (Vec<P>, [f64; 2]) {
    let (s, c) = p.turn.to_radians().sin_cos();
    let end = |k: usize| [e[k][0] * p.size[k], e[k][1] * p.size[k]];
    let (x, y, z) = (end(0), end(1), end(2));
    let n = |v: [f64; 2]| ((v[1] - v[0]) / 0.6).ceil().clamp(1.0, 40.0) as usize;
    let at = |v: [f64; 2], i: usize, n: usize| v[0] + (v[1] - v[0]) * i as f64 / n as f64;
    let (i, j) = (n(x), n(y));
    ((0..=i).flat_map(|a| (0..=j).map(move |b| (a, b))).map(|(a, b)| { let (x, y) = (at(x, a, i), at(y, b, j)); [p.at[0] + c * x + s * y, p.at[1] - s * x + c * y] }).collect(), [p.at[2] + z[0], p.at[2] + z[1]])
}

/// Gives what was moved and what was left out, by name. `free`: may something stand at this spot? `corner`: is this the asphalt of a corner?
pub fn lanes(pieces: &mut Vec<Piece>, sizes: &HashMap<String, near::Extent>, lanes: &Lanes, free: &dyn Fn(P) -> bool, corner: &dyn Fn(P) -> bool) -> [BTreeMap<&'static str, usize>; 2] {
    let mut told = [BTreeMap::new(), BTreeMap::new()];
    // The shops whose front is flat.
    let flat = ["ShopGold", "ShopButcher"].map(|n| (n, sizes.get(n)));
    pieces.retain_mut(|p| {
        // The walls of tunnels and ramps stand at the edge of their road. Where two ramps come together the wall of one went on across the lanes of the other.
        let wall = p.part.starts_with("TubeWall");
        if near::passes(p.part) && !wall { return true }
        let Some(e) = sizes.get(p.part) else { return true };
        let r = (0..2).map(|k| (e[k][0].abs().max(e[k][1].abs()) * p.size[k]).powi(2)).sum::<f64>().sqrt();
        // The asphalt of a corner reaches a few metres further than the lanes.
        if !lanes.near([p.at[0], p.at[1]], r + 5.0, [p.at[2] + e[2][0] * p.size[2], p.at[2] + e[2][1] * p.size[2]]) { return true }
        let worst = |p: &Piece, e: &near::Extent| { let (all, z) = spots(p, e); all.into_iter().filter_map(|q| lanes.deep(q, z).or_else(|| (corner(q) && z[0] < p.at[2] + HIGH && z[1] > p.at[2] + LOW).then_some((MOVE + 1.0, [0.0; 2])))).max_by(|a, b| a.0.total_cmp(&b.0)) };
        let Some((by, out)) = worst(p, e) else { return true };
        if wall {
            let (all, z) = spots(p, e);
            if all.iter().filter(|q| lanes.deep(**q, z).is_some_and(|d| d.0 > 0.7)).count() * 4 < all.len() { return true }
            *told[1].entry(p.part).or_default() += 1;
            return false
        }
        // A rail that only touches the edge stands where it should.
        let rail = near::rail(p.part);
        if rail && (by < 0.45 || { let (all, z) = spots(p, e); all.iter().filter(|q| lanes.deep(**q, z).is_some_and(|d| d.0 > 0.45)).count() * 3 < all.len() }) { return true }
        // What belongs to the front of a house goes only where it really stands in the lane: a balcony without its rail looks worse than a narrow street.
        if p.part.starts_with("Own") && by < 0.45 { return true }
        if p.part.starts_with("Shop") {
            for (n, e) in flat { if let Some(e) = e { let q = Piece { part: n, ..p.clone() }; if worst(&q, e).is_none() { *told[0].entry(p.part).or_default() += 1; *p = q; return true } } }
        } else if !rail && !p.part.starts_with("Own") {
            for k in [by, by + 0.4, by + 0.9] {
                if k > MOVE { break }
                let mut q = p.clone();
                (q.at[0], q.at[1]) = (p.at[0] + out[0] * k, p.at[1] + out[1] * k);
                if worst(&q, e).is_none() && free([q.at[0], q.at[1]]) { *told[0].entry(p.part).or_default() += 1; *p = q; return true }
            }
        }
        *told[1].entry(p.part).or_default() += 1;
        false
    });
    told
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn nothing_reaches_into_a_lane() {
        let net = Net { p: vec![[0.0, 0.0], [50.0, 0.0]], z: vec![0.0; 2], roads: vec![vec![0, 1]], up: vec![0.0; 2] };
        let all = Lanes::new(&net, &[vec![3.0, 3.0]], &|_| 0.0);
        let sizes = HashMap::from([("LightBox".to_string(), [[-1.85, 1.85], [-0.27, 0.27], [-0.3, 4.8]]), ("ShopFruit".into(), [[-1.5, 1.5], [-1.36, 0.4], [0.0, 3.6]]), ("ShopGold".into(), [[-1.5, 1.5], [-0.17, 0.4], [0.0, 3.6]]), ("LampOne".into(), [[-0.2, 0.2], [-0.2, 0.2], [0.0, 8.0]])]);
        // Across the street with its end in the lane; in the middle of it; a shop front with its steps in the lane; a lamp where it should be.
        let mut p = vec![Piece::new("LightBox", [10.0, 4.0, 0.0], 90.0), Piece::new("LightBox", [20.0, 0.5, 0.0], 0.0), Piece::new("ShopFruit", [30.0, 3.6, 0.0], 0.0), Piece::new("LampOne", [40.0, 3.4, 0.0], 0.0)];
        let [moved, gone] = lanes(&mut p, &sizes, &all, &|_| true, &|_| false);
        assert_eq!(p.iter().map(|p| p.part).collect::<Vec<_>>(), ["LightBox", "ShopGold", "LampOne"]);
        assert!(p[0].at[1] > 4.85 && p[0].at[1] < 5.6 && p[2].at[1] == 3.4, "{}", p[0].at[1]);
        assert_eq!((moved.values().sum::<usize>(), gone.values().sum::<usize>()), (2, 1));
        // The wall of a ramp: along the edge it stays, also when a hand's breadth of it is in the lane; across the lane it goes.
        let sizes = HashMap::from([("TubeWallColumnsA".to_string(), [[-2.0, 2.0], [-0.2, 0.2], [0.0, 5.0]])]);
        let mut p = vec![Piece::new("TubeWallColumnsA", [10.0, 3.2, 0.0], 0.0), Piece::new("TubeWallColumnsA", [20.0, 1.5, 0.0], 30.0), Piece::new("TubeWallColumnsA", [30.0, -1.0, 9.0], 0.0)];
        lanes(&mut p, &sizes, &all, &|_| true, &|_| false);
        assert_eq!(p.iter().map(|p| p.at[0]).collect::<Vec<_>>(), [10.0, 30.0]);
    }
}
