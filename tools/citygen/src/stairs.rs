//! Public stairs. The map says where they run, the ground how high they climb: one step for every 15 cm, a low wall on both sides, an iron rail on the high ones.
//! On a gentle slope the steps come in flights with a level stretch after each, as stairs in a park are built, and not one lone step every two metres.
//! Where the ground under a stair is flat (small ones before a house, that the heights do not know) the plain path stays.
use crate::osm::P;
use crate::things::Taken;
use crate::{dist, mix, to_wall, Tiles, HOUSES};

const RISE: f64 = 0.15;
const CHEEK: f64 = 0.26;
/// How deep a tread is in a flight, metres.
const TREAD: f64 = 0.35;
const STONE: [f32; 3] = [0.36, 0.325, 0.27];
/// The upright side of a step stays cleaner than what people walk on. As dark as the treads it looked black against the sun.
const RISER: [f32; 3] = [0.56, 0.51, 0.43];
const EDGE: f64 = 0.045;
const WORN: [f32; 3] = [0.80, 0.74, 0.63];
const WALL: [f32; 3] = [0.44, 0.385, 0.30];
const IRON: [f32; 3] = [0.022, 0.024, 0.026];
/// The run is looked at every so many metres.
const STEP: f64 = 0.05;

/// How high the tread is at each place, from the heights of the ground there (it climbs from the first to the last): never under the ground, at most a flight above it,
/// level with it at both ends. How high one step is, and how many steps a flight has at least.
pub fn treads(z: &[f64]) -> (Vec<f64>, f64, i64) {
    let (a, b) = (z[0], z[z.len() - 1]);
    let all = ((b - a) / RISE).round().max(1.0);
    let r = (b - a) / all;
    let all = all as i64;
    let want = |v: f64| ((v - a) / r - 1e-6).ceil() as i64;
    let far = (0.8 / STEP) as usize;
    let deep = (TREAD / STEP).round() as usize;
    // As steep as a flight or nearly: a step where the ground asks for one.
    let flight = if (b - a) / (z.len() as f64 * STEP) > 0.8 * r / TREAD { 1 } else { 5 };
    let (mut now, mut more, mut since) = (0, 0, 0);
    let k = (0..z.len()).map(|i| {
        let w = want(z[i]);
        let ahead = |h: i64| z[i..(i + far).min(z.len())].iter().all(|v| want(*v) < h);
        if w > now {
            // A new flight, or the ground is faster than this one.
            more = if more > 0 { (more - (w - now)).max(0) } else { flight - (w - now) };
            (now, since) = (w, 0);
        } else if more > 0 && now < all && since >= deep {
            (now, more, since) = (now + 1, more - 1, 0);
        } else if w < now && now > all && ahead(now) {
            // Over a hump and down to the end. A dip shorter than a stride is stepped over.
            (now, more, since) = (w, 0, 0);
        } else if ahead(now - flight - 1) && since >= deep {
            (now, more, since) = (now - 1, 0, 0);
        }
        since += 1;
        a + now as f64 * r
    }).collect();
    (k, r, flight)
}
/// The top of the low wall beside the treads: a smooth line that never lies under them.
fn edge(level: &[f64]) -> Vec<f64> {
    let deep = (TREAD / STEP).round() as usize;
    let round = |j: usize| j.saturating_sub(deep)..(j + deep + 1).min(level.len());
    let high: Vec<f64> = (0..level.len()).map(|j| level[round(j)].iter().copied().fold(f64::MIN, f64::max)).collect();
    (0..level.len()).map(|j| { let q = &high[round(j)]; q.iter().sum::<f64>() / q.len() as f64 + 0.09 }).collect()
}

fn quad(t: &mut Tiles, q: [[f64; 3]; 4], c: [f32; 3]) {
    let m = t.of([q[0][0], q[0][1]], HOUSES);
    m.tri(q[0], q[1], q[2]);
    m.tri(q[0], q[2], q[3]);
    m.paint(c);
}
/// A bar with four sides between two points, as wide as high.
fn bar(t: &mut Tiles, a: [f64; 3], b: [f64; 3], half: f64, c: [f32; 3]) {
    let d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    let flat = d[0].hypot(d[1]);
    let s = if flat < 1e-6 { [half, 0.0, 0.0] } else { [-d[1] / flat * half, d[0] / flat * half, 0.0] };
    let u = if flat < 1e-6 { [0.0, half, 0.0] } else { [0.0, 0.0, half] };
    let at = |p: [f64; 3], i: f64, j: f64| [p[0] + s[0] * i + u[0] * j, p[1] + s[1] * i + u[1] * j, p[2] + s[2] * i + u[2] * j];
    let ring = [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)];
    for k in 0..4 {
        let (p, q) = (ring[k], ring[(k + 1) % 4]);
        quad(t, [at(a, p.0, p.1), at(a, q.0, q.1), at(b, q.0, q.1), at(b, p.0, p.1)], c);
    }
}

/// `top` is the height of what one walks on, `free` says whether nothing else is there. Gives how many stairs, how many steps and how many metres they climb together.
pub fn build(t: &mut Tiles, lines: &[Vec<P>], width: f64, top: &dyn Fn(P) -> f64, free: &dyn Fn(P) -> bool, taken: &mut Taken) -> (usize, usize, f64) {
    let half = width / 2.0;
    let mut all = (0, 0, 0.0);
    // The middle lines of the stairs that stand, each spot with its direction.
    let mut built: Vec<(P, P)> = vec![];
    for line in lines {
        let long: f64 = line.windows(2).map(|w| dist(w[0], w[1])).sum();
        if long < 1.0 { continue }
        let n = (long / STEP) as usize;
        let mut p: Vec<P> = Vec::with_capacity(n + 1);
        let (mut k, mut before) = (0, 0.0);
        for i in 0..=n {
            let s = i as f64 * long / n as f64;
            while k + 2 < line.len() && s > before + dist(line[k], line[k + 1]) { before += dist(line[k], line[k + 1]); k += 1 }
            p.push(mix(line[k], line[k + 1], ((s - before) / dist(line[k], line[k + 1]).max(1e-6)).clamp(0.0, 1.0)));
        }
        // To the left of the way, soft round a bend.
        let left: Vec<P> = (0..=n).map(|i| { let (a, b) = (p[i.saturating_sub(12)], p[(i + 12).min(n)]); let d = dist(a, b).max(1e-6); [-(b[1] - a[1]) / d, (b[0] - a[0]) / d] }).collect();
        let off = |i: usize, w: f64| [p[i][0] + left[i][0] * w, p[i][1] + left[i][1] * w];
        // Some wide stairs are drawn as two or three ways side by side: one stair stands there, not three through each other. Another one may go on where it ends.
        let near: Vec<(P, P)> = built.iter().filter(|(q, _)| line.windows(2).any(|w| to_wall(*q, w[0], w[1]) < width + 2.0 * CHEEK)).copied().collect();
        let beside = |a: P| near.iter().any(|(q, u)| { let d = [a[0] - q[0], a[1] - q[1]]; (d[0] * u[0] + d[1] * u[1]).abs() < STEP && (d[0] * u[1] - d[1] * u[0]).abs() < width + 2.0 * CHEEK });
        let ok: Vec<bool> = (0..=n).map(|i| [-half - CHEEK, 0.0, half + CHEEK].iter().all(|w| free(off(i, *w))) && !beside(p[i])).collect();
        let mut mine = vec![];
        let mut i = 0;
        while i <= n {
            if !ok[i] { i += 1; continue }
            let from = i;
            while i <= n && ok[i] { i += 1 }
            let mut run: Vec<usize> = (from..i).collect();
            if (run.len() as f64) * STEP < 1.2 { continue }
            let high = |i: usize| [-half, 0.0, half].iter().map(|w| top(off(i, *w))).fold(f64::MIN, f64::max) + 0.03;
            let mut z: Vec<f64> = run.iter().map(|i| high(*i)).collect();
            let up = z[z.len() - 1] - z[0];
            if up.abs() < 0.45 || up.abs() / (run.len() as f64 * STEP) < 0.05 { continue }
            // Always from the bottom to the top.
            let side = if up < 0.0 { run.reverse(); z.reverse(); -1.0 } else { 1.0 };
            let (level, _, _) = treads(&z);
            let edge = edge(&level);
            let deep = (TREAD / STEP).round() as usize;
            let at = |j: usize, w: f64, h: f64| { let q = off(run[j], w * side); [q[0], q[1], h] };
            let last = run.len() - 1;
            let mut cuts = vec![0];
            for j in 1..last { if level[j] != level[j - 1] || j + deep <= last && level[j + deep] != level[j + deep - 1] || (j - cuts[cuts.len() - 1]) as f64 * STEP >= 2.0 { cuts.push(j) } }
            cuts.push(last);
            all.0 += 1;
            all.2 += up.abs();
            // Its own foot goes into the ground: on a slope one side of the first step hangs in the air.
            let foot = |j: usize, w: f64| top(off(run[j], w * side)).min(z[j]) - 0.4;
            quad(t, [at(0, half, foot(0, half)), at(0, -half, foot(0, -half)), at(0, -half, level[0]), at(0, half, level[0])], RISER);
            quad(t, [at(last, -half, foot(last, -half)), at(last, half, foot(last, half)), at(last, half, level[last]), at(last, -half, level[last])], RISER);
            for w in cuts.windows(2) {
                let (a, b) = (w[0], w[1]);
                let (h, next) = (level[a], if b == last { level[last] } else { level[b] });
                quad(t, [at(a, -half, h), at(b, -half, h), at(b, half, h), at(a, half, h)], STONE);
                // The worn front edge of each step is pale: from below one sees fronts only, and without it a flight looks like a slide.
                if next > h { let e = (next - EDGE).max(h); quad(t, [at(b, half, h), at(b, -half, h), at(b, -half, e), at(b, half, e)], RISER); quad(t, [at(b, half, e), at(b, -half, e), at(b, -half, next), at(b, half, next)], WORN); all.1 += 1 }
                if next < h { let e = (h - EDGE).max(next); quad(t, [at(b, -half, next), at(b, half, next), at(b, half, e), at(b, -half, e)], RISER); quad(t, [at(b, -half, e), at(b, half, e), at(b, half, h), at(b, -half, h)], WORN); all.1 += 1 }
                let (ca, cb) = (edge[a], edge[b]);
                for s in [-1.0, 1.0] {
                    let (o, inn) = (s * (half + CHEEK), s * half);
                    let foot = |j: usize| foot(j, o);
                    let turn = |q: [[f64; 3]; 4]| if s > 0.0 { q } else { [q[3], q[2], q[1], q[0]] };
                    quad(t, turn([at(a, inn, ca), at(b, inn, cb), at(b, o, cb), at(a, o, ca)]), WALL);
                    quad(t, turn([at(b, o, foot(b)), at(a, o, foot(a)), at(a, o, ca), at(b, o, cb)]), WALL);
                    quad(t, turn([at(a, inn, z[a] - 0.1), at(b, inn, z[b] - 0.1), at(b, inn, cb), at(a, inn, ca)]), WALL);
                    if a == 0 { quad(t, turn([at(a, o, foot(a)), at(a, inn, foot(a)), at(a, inn, ca), at(a, o, ca)]), WALL) }
                    if b == last { quad(t, turn([at(b, inn, foot(b)), at(b, o, foot(b)), at(b, o, cb), at(b, inn, cb)]), WALL) }
                }
            }
            if up.abs() > 1.2 {
                let posts = ((last as f64 * STEP / 1.7).round() as usize).max(1);
                let spot = |k: usize, h: f64| { let j = k * last / posts; at(j, half + CHEEK / 2.0, edge[j] + h) };
                for k in 0..=posts {
                    bar(t, spot(k, 0.0), spot(k, 0.92), 0.018, IRON);
                    if k > 0 { bar(t, spot(k - 1, 0.92), spot(k, 0.92), 0.024, IRON); bar(t, spot(k - 1, 0.45), spot(k, 0.45), 0.012, IRON) }
                }
            }
            mine.extend(run.iter().map(|i| (p[*i], [left[*i][1], -left[*i][0]])));
            for j in (0..=last).step_by(20) { taken.add(p[run[j]], half + CHEEK + 0.2) }
            // Nothing stands in the way before the first step and after the last.
            for (e, i) in [(0, last.min(20)), (last, last.saturating_sub(20))] {
                let (e, i) = (p[run[e]], p[run[i]]);
                let d = dist(e, i).max(1e-6);
                for out in [1.0, 2.2] { taken.add([e[0] + (e[0] - i[0]) / d * out, e[1] + (e[1] - i[1]) / d * out], half) }
            }
        }
        built.extend(mine);
    }
    all
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_stair_meets_the_ground_at_both_ends_and_never_lies_under_it() {
        // Up a bumpy slope: 12 m long, 3 m up.
        let z: Vec<f64> = (0..=240).map(|i| { let s = i as f64 / 240.0; 3.0 * s + 0.12 * (s * 19.0).sin() * s * (1.0 - s) * 4.0 }).collect();
        let (h, r, flight) = treads(&z);
        assert!((r - 0.15).abs() < 0.01, "a step of {r}");
        assert!((h[0] - z[0]).abs() < 1e-6 && (h[240] - z[240]).abs() < 1e-6, "{} {} at the top {} {}", h[0], z[0], h[240], z[240]);
        for i in 0..=240 { assert!(h[i] >= z[i] - 1e-6 && h[i] < z[i] + (flight + 1) as f64 * r, "at {i}: tread {} over ground {}", h[i], z[i]) }
        let steps = h.windows(2).filter(|w| w[0] != w[1]).count();
        assert!((20..=24).contains(&steps), "{steps} steps for 3 m");
        let e = edge(&h);
        assert!(h.iter().zip(&e).all(|(h, e)| *e > *h + 0.05 && *e < *h + 0.6), "the low wall beside it");
    }

    #[test]
    fn on_a_gentle_slope_steps_come_in_flights() {
        // 3 m up on 40 m: one lone step every two metres is no stair anybody built.
        let z: Vec<f64> = (0..=800).map(|i| 3.0 * i as f64 / 800.0).collect();
        let (h, ..) = treads(&z);
        let at: Vec<usize> = (1..h.len()).filter(|i| h[*i] != h[i - 1]).collect();
        assert_eq!(at.len(), 20);
        let close = at.windows(2).filter(|w| (w[1] - w[0]) as f64 * STEP < 0.4).count();
        assert_eq!(close, 16, "four flights of five steps: {at:?}");
        assert!((h[800] - 3.0).abs() < 1e-9 && z.iter().zip(&h).all(|(z, h)| h >= &(z - 1e-6)));
    }

    #[test]
    fn over_a_hump_and_down_it_still_ends_on_the_ground() {
        let z: Vec<f64> = (0..=600).map(|i| { let s = i as f64 * STEP; if s < 15.0 { s * 0.2 } else { 3.0 - (s - 15.0) * 0.1 } }).collect();
        let (h, ..) = treads(&z);
        assert!((h[600] - z[600]).abs() < 1e-6 && z.iter().zip(&h).all(|(z, h)| h >= &(z - 1e-6)), "{} {}", h[600], z[600]);
    }

    #[test]
    fn two_ways_side_by_side_get_one_stair_and_one_behind_the_other_two() {
        let up = |lines: &[Vec<P>]| build(&mut one_tile(), lines, 2.4, &|p| p[0] * 0.3, &|_| true, &mut Taken::default());
        let one = vec![[0.0, 0.0], [10.0, 0.0]];
        assert_eq!(up(&[one.clone(), vec![[10.0, 1.9], [0.0, 1.9]]]).0, 1);
        assert_eq!(up(&[one.clone(), vec![[0.0, 3.5], [10.0, 3.5]]]).0, 2);
        let (many, _, high) = up(&[one, vec![[10.0, 0.0], [20.0, 0.0]]]);
        assert!(many == 2 && (high - 6.0).abs() < 0.1, "{many} {high}");
    }

    fn one_tile() -> Tiles { Tiles { cols: 1, rows: 1, x0: 0.0, y0: 0.0, t: vec![(0..=HOUSES).map(|_| Default::default()).collect()], region: None } }

    #[test]
    fn every_face_of_a_stair_looks_outward() {
        let mut t = one_tile();
        bar(&mut t, [0.0, 0.0, 0.0], [0.0, 0.0, 1.0], 0.02, IRON);
        bar(&mut t, [5.0, 0.0, 0.0], [6.0, 0.4, 0.3], 0.02, IRON);
        for (mid, near) in [([0.0, 0.0], 1.0), ([5.5, 0.2], 1.0)] {
            for m in t.t.iter().flatten() { for k in m.i.chunks_exact(3) {
                let p = m.v[k[0] as usize]; let n = m.n[k[0] as usize];
                if (p[0] as f64 - mid[0]).abs() > near { continue }
                let q = k.iter().map(|i| m.v[*i as usize]).fold([0.0f64; 3], |a, v| [a[0] + v[0] as f64 / 3.0, a[1] + v[1] as f64 / 3.0, a[2] + v[2] as f64 / 3.0]);
                // From the axis of the bar outward.
                let along = if mid[0] < 1.0 { [0.0, 0.0] } else { [q[0], (q[0] - 5.0) * 0.4] };
                assert!((q[0] - along[0]) * n[0] as f64 + (q[1] - along[1]) * n[1] as f64 > -1e-4 || n[2].abs() > 0.5, "{q:?} {n:?}");
            } }
        }
        // A stair of 3 m up to the east: treads look up, risers to the west, the low walls outward.
        let mut t = one_tile();
        let (many, steps, _) = build(&mut t, &[vec![[0.0, 0.0], [10.0, 0.0]]], 2.4, &|p| p[0] * 0.3, &|_| true, &mut Taken::default());
        assert!(many == 1 && (18..=22).contains(&steps), "{many} {steps}");
        let (mut up, mut west, mut east) = (0, 0, 0);
        for m in t.t.iter().flatten() { for k in m.i.chunks_exact(3) {
            let (p, n) = (m.v[k[0] as usize], m.n[k[0] as usize]);
            if p[1].abs() > 1.21 || k.iter().any(|i| m.v[*i as usize][1].abs() < 1.19) { continue }
            if n[2] > 0.99 { up += 1 } else if n[0] < -0.99 { west += 1 } else if n[0] > 0.99 { east += 1 }
            assert!(n[2] > -0.01, "a face looks down at {p:?}");
        } }
        assert!(up >= 36 && west >= 36 && east <= 6, "up {up} west {west} east {east}");
    }
}
