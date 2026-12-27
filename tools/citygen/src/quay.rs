//! The walk along the sea of the Seaside Boulevard: its paving, the sea wall, the tall lamps with four arms, the long benches with a bin and a flower box beside them.
//! What stands where was measured on photos: `promenade/README.md` in baku-buildings.
use crate::dress::along;
use crate::ground::Ground;
use crate::kit::Piece;
use crate::osm::P;
use crate::{dist, mix};

/// The photos show it from the yacht club to Port Baku: north of this and west of that, metres.
const SOUTH: f64 = -760.0;
const EAST: f64 = 2100.0;
/// One length of the sea wall. How wide the paving is where nothing ends it, and the most it goes to a lawn: 16 m by the parachute tower, 19 to 20 further west.
const STEP: f64 = 5.0;
const WIDE: f64 = 17.0;
const MOST: f64 = 20.0;

/// `a` to `b`: the line of the water, the sea on its right. `to`: the way inland at both ends. `wide`: the paving there. `far`: how far along its walk it begins.
struct Step { a: P, b: P, to: [P; 2], wide: [f64; 2], far: f64 }
#[derive(Default)]
pub struct Walk { steps: Vec<Step>, ends: Option<(P, P)> }

fn off(p: P, to: P, far: f64) -> P { [p[0] + to[0] * far, p[1] + to[1] * far] }

/// The strips of water in front of a quay, 9 m wide and side by side, each with the stretch of coast behind it. `quay`: does a wall stand here (the spot, the way inland)?
/// The net of the ground is 4 m wide, so land would reach that far out into the sea.
pub fn water_side(coast: &[Vec<P>], quay: &dyn Fn(P, P) -> bool) -> Vec<Vec<P>> {
    let mut out = vec![];
    for line in coast {
        let (p, to) = even(line, STEP / 2.0);
        if p.len() < 3 { continue }
        let mut on: Vec<bool> = (0..p.len() - 1).map(|i| dist(p[i], p[i + 1]) > 0.5 && quay(mix(p[i], p[i + 1], 0.5), to[i])).collect();
        // A door or a gangway of a few steps does not bring the earth back.
        for i in 0..on.len() { if !on[i] && i > 0 && on[i - 1] { if let Some(n) = (1..4).find(|n| on.get(i + n) == Some(&true)) { on[i..i + n].fill(true) } } }
        for i in (0..on.len()).filter(|i| on[*i]) { out.push(vec![off(p[i], to[i], -0.05), off(p[i], to[i], -9.0), off(p[i + 1], to[i + 1], -9.0), off(p[i + 1], to[i + 1], -0.05)]) }
    }
    out
}

/// A coast line in even steps, and the way inland at each: it is on the left, a mean over four steps, so that lamps and benches stand in a quiet row.
fn even(line: &[P], step: f64) -> (Vec<P>, Vec<P>) {
    let mut p: Vec<P> = vec![];
    let mut left = 0.0;
    for s in line.windows(2) {
        let d = dist(s[0], s[1]);
        let mut x = left;
        while x < d { p.push(mix(s[0], s[1], x / d)); x += step }
        left = x - d;
    }
    let to = (0..p.len()).map(|i| {
        let (a, b) = (p[i.saturating_sub(2)], p[(i + 2).min(p.len() - 1)]);
        let l = dist(a, b).max(1e-6);
        [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]
    }).collect();
    (p, to)
}

impl Walk {
    /// `shore`: is this a spot of the shore with a park behind it (the spot, the way inland)? `clear`: may there be paving? `lawn`: does a lawn begin here?
    pub fn find(coast: &[Vec<P>], shore: &dyn Fn(P, P) -> bool, clear: &dyn Fn(P) -> bool, lawn: &dyn Fn(P) -> bool) -> Walk {
        let mut steps: Vec<Step> = vec![];
        for line in coast {
            let (p, to) = even(line, STEP);
            if p.len() < 3 { continue }
            let wide: Vec<Option<f64>> = (0..p.len()).map(|i| {
                if p[i][1] < SOUTH || p[i][0] > EAST || !shore(p[i], to[i]) { return None }
                let mut w = 0.0;
                let mut ends = false;
                while w < MOST && !ends && clear(off(p[i], to[i], w + 3.0)) { ends = lawn(off(p[i], to[i], w + 1.0)); if !ends { w += 1.0 } }
                if w == MOST { w = WIDE }
                (w >= 4.0).then_some(w)
            }).collect();
            // Its edge runs softly: the least of 40 m, then their mean.
            let around = |of: &[Option<f64>], i: usize| -> Vec<f64> { of[i.saturating_sub(4)..(i + 5).min(of.len())].iter().flatten().copied().collect() };
            let least: Vec<Option<f64>> = (0..p.len()).map(|i| wide[i].map(|_| around(&wide, i).into_iter().fold(f64::MAX, f64::min))).collect();
            let soft: Vec<Option<f64>> = (0..p.len()).map(|i| least[i].map(|_| { let v = around(&least, i); v.iter().sum::<f64>() / v.len() as f64 })).collect();
            let mut far = 0.0;
            for i in 0..p.len() - 1 {
                let (Some(wa), Some(wb)) = (soft[i], soft[i + 1]) else { far = 0.0; continue };
                let l = dist(p[i], p[i + 1]);
                if l < 1.0 { continue }
                steps.push(Step { a: p[i], b: p[i + 1], to: [to[i], to[i + 1]], wide: [wa, wb], far });
                far += l;
            }
        }
        // A walk of a few steps is a corner of the harbour and no boulevard.
        let mut keep = vec![false; steps.len()];
        let mut i = 0;
        while i < steps.len() {
            let mut j = i + 1;
            while j < steps.len() && steps[j].far > 0.0 { j += 1 }
            if steps[j - 1].far > 60.0 { keep[i..j].fill(true) }
            i = j;
        }
        let mut keep = keep.into_iter();
        steps.retain(|_| keep.next().unwrap());
        let ends = steps.iter().flat_map(|s| [s.a, s.b]).fold(None, |e: Option<(P, P)>, p| Some(e.map_or((p, p), |(lo, hi)| ([lo[0].min(p[0]), lo[1].min(p[1])], [hi[0].max(p[0]), hi[1].max(p[1])]))));
        Walk { steps, ends }
    }

    pub fn long(&self) -> f64 { self.steps.iter().map(|s| dist(s.a, s.b)).sum() }

    /// The paving, one piece for each step, side by side without a gap.
    pub fn paving(&self) -> Vec<Vec<P>> {
        self.steps.iter().map(|s| vec![off(s.a, s.to[0], 0.2), off(s.a, s.to[0], s.wide[0]), off(s.b, s.to[1], s.wide[1]), off(s.b, s.to[1], 0.2)]).collect()
    }

    /// Is this spot on the walk or within `more` metres behind it?
    pub fn holds(&self, p: P, more: f64) -> bool {
        let Some((lo, hi)) = self.ends else { return false };
        if (0..2).any(|k| p[k] < lo[k] - MOST - more || p[k] > hi[k] + MOST + more) { return false }
        self.steps.iter().any(|s| dist(s.a, p) < 2.0 * MOST + more && crate::osm::inside(p, &[off(s.a, s.to[0], -1.5), off(s.a, s.to[0], s.wide[0] + more), off(s.b, s.to[1], s.wide[1] + more), off(s.b, s.to[1], -1.5)]))
    }

    /// Spots for something big at the inland edge of the paving, `deep` metres before it, every `each` metres; and the way to the sea.
    pub fn spots(&self, each: f64, first: f64, deep: f64) -> Vec<(P, P)> {
        self.steps.iter().filter_map(|s| {
            let l = dist(s.a, s.b);
            let x = first + ((s.far - first) / each).ceil().max(0.0) * each - s.far;
            (x < l).then(|| {
                let k = x / l;
                let to = [s.to[0][0] + (s.to[1][0] - s.to[0][0]) * k, s.to[0][1] + (s.to[1][1] - s.to[0][1]) * k];
                (off(mix(s.a, s.b, k), to, s.wide[0] + (s.wide[1] - s.wide[0]) * k - deep), [-to[0], -to[1]])
            })
        }).collect()
    }

    /// Sets it up. `free`: nothing stands there yet. Gives what was set up: metres of sea wall, lamps, benches, bins and flower boxes.
    pub fn furnish(&self, out: &mut Vec<Piece>, g: &Ground, free: &dyn Fn(P) -> bool) -> [usize; 4] {
        let (mut much, mut wall) = ([0; 4], 0.0);
        for s in &self.steps {
            let l = dist(s.a, s.b);
            let at = |far: f64, inland: f64| {
                let k = far / l;
                let to = [s.to[0][0] + (s.to[1][0] - s.to[0][0]) * k, s.to[0][1] + (s.to[1][1] - s.to[0][1]) * k];
                off(mix(s.a, s.b, k), to, inland)
            };
            let wide = |far: f64| s.wide[0] + (s.wide[1] - s.wide[0]) * far / l;
            let (m, land) = (at(l / 2.0, 0.35), [-(s.b[1] - s.a[1]) / l, (s.b[0] - s.a[0]) / l]);
            let sea = [-land[0], -land[1]];
            if free(at(l / 2.0, 0.8)) {
                let z = g.at(at(l / 2.0, 3.0)).max(g.sea_level + 1.2);
                out.push(along("RailQuay", [m[0], m[1], z], land, [l / STEP, 1.0, 1.0]));
                let under = mix(s.a, s.b, 0.5);
                out.push(along("SeaWall", [under[0], under[1], z], sea, [1.02 * l / 4.0, 1.0, 1.0]));
                wall += l;
            }
            // What comes every so many metres, the first after `first`.
            let due = |each: f64, first: f64| -> Option<f64> { let k = ((s.far - first) / each).ceil().max(0.0); let x = first + k * each - s.far; (x < l).then_some(x) };
            let mut set = |part: &'static str, p: P| -> bool {
                if !free(p) || g.is_sea(p) { return false }
                out.push(along(part, [p[0], p[1], g.at(p)], sea, [1.0; 3]));
                true
            };
            if let Some(x) = due(43.0, 12.0) { much[1] += set("LampQuay", at(x, wide(x) + 1.4)) as usize }
            // In the order of the photos: bin, bench, flower box, then a gap.
            if let Some(x) = due(24.0, 6.0) { much[2] += set("BenchQuay", at(x, wide(x) - 0.62)) as usize }
            if let Some(x) = due(24.0, 3.4) { much[3] += set("BinQuay", at(x, wide(x) - 0.55)) as usize }
            if let Some(x) = due(24.0, 8.6) { much[3] += set("PlanterQuay", at(x, wide(x) - 0.55)) as usize }
            if let Some(x) = due(70.0, 30.0) { much[3] += set("BinQuay", at(x, 1.15)) as usize }
        }
        much[0] = wall as usize;
        much
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_water_begins_at_the_wall() {
        // A bend of a right angle around a corner of the land, which lies in the north and east.
        let line = vec![[0.0, 0.0], [0.0, -100.0], [100.0, -100.0]];
        let q = water_side(std::slice::from_ref(&line), &|p, _| !(p[1] < -40.0 && p[1] > -45.0) && p[0] < 60.0);
        let wet = |p: P| q.iter().any(|s| crate::osm::inside(p, s));
        assert!(wet([-0.2, -20.0]) && wet([-8.8, -20.0]) && !wet([0.1, -20.0]) && !wet([-9.2, -20.0]));
        // A gangway brings no earth back, the end of the wall does. The corner has no hole.
        assert!(wet([-2.0, -42.0]) && !wet([70.0, -102.0]));
        assert!((1..=8).all(|k| wet([-0.7 * k as f64, -100.0 - 0.7 * k as f64])));
    }

    #[test]
    fn the_paving_lies_on_the_land_side_and_gives_way() {
        // The sea lies to the right of the line: going east, the land is in the north.
        let line = vec![[0.0, 0.0], [400.0, 0.0]];
        let w = Walk::find(std::slice::from_ref(&line), &|_, _| true, &|p| p[1] < 30.0 && !(p[0] > 180.0 && p[0] < 220.0 && p[1] > 12.0), &|p| p[0] > 300.0 && p[1] > 19.0);
        assert!((w.long() - 395.0).abs() < 6.0, "{}", w.long());
        assert!(w.paving().iter().all(|q| q.iter().all(|p| p[1] > 0.0 && p[1] <= MOST + 1e-6)));
        // A house comes near in the middle: the walk is narrower there and wide again further on.
        let deep = |x: f64| w.paving().iter().filter(|q| q[0][0] <= x && q[3][0] > x).map(|q| q[1][1]).next().unwrap();
        assert!(deep(200.0) < 11.0 && (16.5..17.5).contains(&deep(50.0)));
        // Where the map knows a lawn it goes up to that.
        assert!((18.0..19.5).contains(&deep(370.0)), "{}", deep(370.0));
        assert!(w.holds([50.0, 10.0], 3.0) && !w.holds([50.0, 25.0], 3.0) && !w.holds([50.0, -5.0], 3.0));
        // A few steps only are no boulevard.
        assert!(Walk::find(&[vec![[0.0, 0.0], [40.0, 0.0]]], &|_, _| true, &|_| true, &|_| false).long() == 0.0);
    }
}
