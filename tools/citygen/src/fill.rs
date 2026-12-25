//! Houses for blocks the map has none in. Photos from above show the Old City built full, wall to wall, between its lanes; the free map leaves its middle empty.
//! Which house stands where is a guess, that houses stand there is not. The blocks are named in `mapdata/squares/things.json`, kind "houses".
use crate::{chance, osm::{ends, inside, P}, to_wall};

/// Side of one square of the plan, metres.
const S: f64 = 0.5;

/// A lane: from, to, half its width.
pub type Lane = (P, P, f64);

/// The plan of one block: what is taken is true.
struct Plan { lo: P, w: usize, h: usize, taken: Vec<bool> }
impl Plan {
    fn new(block: &[P]) -> Plan {
        let (lo, hi) = ends(block);
        let (w, h) = (((hi[0] - lo[0]) / S) as usize + 1, ((hi[1] - lo[1]) / S) as usize + 1);
        let mut p = Plan { lo, w, h, taken: vec![false; w * h] };
        for k in 0..w * h { if !inside(p.at(k), block) { p.taken[k] = true } }
        p
    }
    fn at(&self, k: usize) -> P { [self.lo[0] + ((k % self.w) as f64 + 0.5) * S, self.lo[1] + ((k / self.w) as f64 + 0.5) * S] }
    /// Takes every square within the box round a shape that `is` names.
    fn take(&mut self, lo: P, hi: P, is: &dyn Fn(P) -> bool) {
        let c = |v: f64, o: f64, n: usize| ((v - o) / S).clamp(0.0, n as f64) as usize;
        for y in c(lo[1], self.lo[1], self.h)..c(hi[1] + S, self.lo[1], self.h) { for x in c(lo[0], self.lo[0], self.w)..c(hi[0] + S, self.lo[0], self.w) {
            let k = y * self.w + x;
            if !self.taken[k] && is(self.at(k)) { self.taken[k] = true }
        } }
    }
    fn free(&self, p: P) -> bool {
        let (x, y) = ((p[0] - self.lo[0]) / S, (p[1] - self.lo[1]) / S);
        x >= 0.0 && y >= 0.0 && (x as usize) < self.w && (y as usize) < self.h && !self.taken[y as usize * self.w + x as usize]
    }
    /// Whether a house fits: every spot of it is free. Its edges may touch a neighbour.
    fn fits(&self, r: &[P; 4]) -> bool {
        let n = |a: P, b: P| (crate::dist(a, b) / S).ceil().max(2.0) as usize;
        let (i, j) = (n(r[0], r[1]), n(r[1], r[2]));
        (0..i).all(|a| (0..j).all(|b| {
            let (u, v) = ((a as f64 + 0.5) / i as f64, (b as f64 + 0.5) / j as f64);
            self.free([0, 1].map(|k| r[0][k] + (r[1][k] - r[0][k]) * u + (r[3][k] - r[0][k]) * v))
        }))
    }
    fn put(&mut self, r: &[P; 4]) { let (lo, hi) = ends(r); let q = *r; self.take(lo, hi, &|p| inside(p, &q)) }
}

/// The houses of one block and how high each is. `stand`: outlines that are taken already, `lanes`: ways between them.
pub fn block(area: &[P], stand: &[&[P]], lanes: &[Lane]) -> Vec<(Vec<P>, f64)> {
    let mut plan = Plan::new(area);
    for s in stand { let (lo, hi) = ends(s); plan.take(lo, hi, &|p| inside(p, s)) }
    for l in lanes {
        let (lo, hi) = ends(&[l.0, l.1]);
        plan.take([lo[0] - l.2, lo[1] - l.2], [hi[0] + l.2, hi[1] + l.2], &|p| to_wall(p, l.0, l.1) < l.2);
    }
    let mut all = vec![];
    let mut add = |plan: &mut Plan, r: [P; 4]| {
        plan.put(&r);
        let x = chance(r[0], 311);
        // One to three floors, most have two. A bit of every height, so no two roofs lie in one plane.
        let floors = if x < 0.24 { 1.0 } else if x < 0.80 { 2.0 } else { 3.0 };
        all.push((r.to_vec(), floors * 3.3 + 0.5 + chance(r[1], 312) * 0.9));
    };
    // First the fronts along the lanes, side by side.
    for l in lanes {
        let long = crate::dist(l.0, l.1);
        if long < 4.0 { continue }
        let u = [(l.1[0] - l.0[0]) / long, (l.1[1] - l.0[1]) / long];
        for side in [1.0, -1.0] {
            let v = [-u[1] * side, u[0] * side];
            let mut x = 0.3;
            while x < long - 4.0 {
                let here = [l.0[0] + u[0] * x + v[0], l.0[1] + u[1] * x + v[1]];
                let wide = 6.5 + chance(here, 313) * 6.5;
                let deep = 7.5 + chance(here, 314) * 5.0;
                let r = |w: f64, d: f64| [(0.0, 0.0), (w, 0.0), (w, d), (0.0, d)].map(|(a, b)| [l.0[0] + u[0] * (x + a) + v[0] * (l.2 + 0.15 + b), l.0[1] + u[1] * (x + a) + v[1] * (l.2 + 0.15 + b)]);
                match [(wide, deep), (wide, deep * 0.7), (wide * 0.7, deep * 0.7), (4.6, 5.0)].into_iter().find(|s| x + s.0 < long + 1.0 && plan.fits(&r(s.0, s.1))) {
                    Some(s) => { add(&mut plan, r(s.0, s.1)); x += s.0 + 0.02 }
                    None => x += 1.0,
                }
            }
        }
    }
    // Then what is left behind them. A fifth of it stays open: small yards.
    for size in [(11.0, 9.0), (8.5, 7.5), (6.5, 6.0), (4.8, 4.6)] {
        let step = 1.5;
        let (lo, hi) = ends(area);
        let mut y = lo[1];
        while y < hi[1] {
            let mut x = lo[0];
            while x < hi[0] {
                let p = [x, y];
                x += step;
                if !plan.free(p) { continue }
                // It lies like the lane next to it.
                let Some(l) = lanes.iter().filter(|l| crate::dist(l.0, l.1) > 3.0).min_by(|a, b| to_wall(p, a.0, a.1).total_cmp(&to_wall(p, b.0, b.1))) else { continue };
                if chance([(x / 14.0).floor(), (y / 14.0).floor()], 315) < 0.2 { continue }
                let d = crate::dist(l.0, l.1);
                let u = [(l.1[0] - l.0[0]) / d, (l.1[1] - l.0[1]) / d];
                let r = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)].map(|(a, b)| [p[0] + u[0] * a * size.0 - u[1] * b * size.1, p[1] + u[1] * a * size.0 + u[0] * b * size.1]);
                if plan.fits(&r) { add(&mut plan, r) }
            }
            y += step;
        }
    }
    all
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn houses_fill_a_block_and_keep_off_lanes_and_neighbours() {
        let area = [[0.0, 0.0], [80.0, 0.0], [80.0, 60.0], [0.0, 60.0]];
        let old = [[30.0, 40.0], [50.0, 40.0], [50.0, 55.0], [30.0, 55.0]];
        let lanes: Vec<Lane> = vec![([0.0, 25.0], [80.0, 25.0], 1.5), ([40.0, 0.0], [40.0, 25.0], 1.2)];
        let all = block(&area, &[&old], &lanes);
        let size = |r: &[P]| crate::dist(r[0], r[1]) * crate::dist(r[1], r[2]);
        let built: f64 = all.iter().map(|h| size(&h.0)).sum::<f64>() + 300.0;
        assert!(built / 4800.0 > 0.5 && built / 4800.0 < 0.95, "built {:.0} %", built / 48.0);
        for (k, (r, high)) in all.iter().enumerate() {
            assert!(*high > 3.0 && *high < 12.0);
            // A spot well inside a house lies on no lane, in no other house and in the block.
            for (a, b) in [(0.1, 0.1), (0.9, 0.1), (0.5, 0.5), (0.1, 0.9), (0.9, 0.9)] {
                let p = [0, 1].map(|i| r[0][i] + (r[1][i] - r[0][i]) * a + (r[3][i] - r[0][i]) * b);
                assert!(inside(p, &area) && !inside(p, &old), "house {k}");
                assert!(lanes.iter().all(|l| to_wall(p, l.0, l.1) > l.2 - 0.3), "house {k} on a lane");
                assert!(all.iter().enumerate().all(|(i, o)| i == k || !inside(p, &o.0)), "house {k} in another");
            }
        }
        // The same block gives the same houses.
        assert_eq!(format!("{:?}", block(&area, &[&old], &lanes)), format!("{all:?}"));
    }
}
