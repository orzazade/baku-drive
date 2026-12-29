//! How high the rails lie: level in the stations, never too steep between them, under the ground, under roads and ways that lie in it, and clear of the other lines.
use crate::plan::{answer, factor, P};

/// The steepest track. The heights are looked for with a little less, so that the check never argues about the last millimetre.
pub const STEEP: f64 = 0.04;
const TRY: f64 = 0.0385;
/// Hills and dips of the track itself.
const ROUND: f64 = 1600.0;

/// One point of a line, about every ten metres.
#[derive(Clone)]
pub struct Node {
    pub at: P,
    /// Half of the way between both tracks.
    pub half: f64,
    /// The highest the rail may lie.
    pub top: f64,
    /// Where it would like to lie, and how much.
    pub want: Option<(f64, f64)>,
    /// In a station: level with the point before.
    pub level: bool,
    /// How much shorter the inner track is than the middle: on it the same climb is steeper.
    pub inner: f64,
    pub z: f64,
}

/// Finds the heights of one line: the calmest ones that keep every rule. `below` and `above`: point and height the other lines ask for.
/// The rules are bounds on sums of neighbours, solved by turns (ADMM): the heights that fit best, then the nearest values the rules allow.
pub fn solve(l: &mut [Node], step: &[f64], below: &[(usize, f64)], above: &[(usize, f64)], rounds: usize) {
    let n = l.len();
    struct Rule { at: usize, c: [f64; 3], lo: f64, hi: f64, stiff: f64, y: f64, u: f64 }
    let mut rules = vec![];
    let mut rule = |at: usize, c: [f64; 3], lo: f64, hi: f64, stiff: f64| { let v: f64 = (0..3).filter(|k| c[*k] != 0.0).map(|k| c[k] * l[at + k].z).sum(); rules.push(Rule { at, c, lo, hi, stiff, y: v.clamp(lo, hi), u: 0.0 }) };
    for i in 0..n { if l[i].top < f64::MAX { rule(i, [1.0, 0.0, 0.0], f64::MIN, l[i].top, 1.0) } }
    for i in 0..n - 1 { let most = if l[i + 1].level { 0.0 } else { TRY * step[i] * l[i].inner.min(l[i + 1].inner) }; rule(i, [-1.0, 1.0, 0.0], -most, most, if l[i + 1].level { 1000.0 } else { 20.0 }) }
    for i in 0..n - 2 {
        let (a, b) = (step[i], step[i + 1]);
        let c = [b, -a - b, a].map(|v| v * 2.0 / (a + b));
        let most = a * b / ROUND;
        rule(i, c, -most, most, 400.0);
    }
    let mut a = vec![[0.0; 3]; n];
    let mut still = vec![[0.0; 1]; n];
    let mut row = |i: usize, c: &[f64], w: f64, want: f64| for x in 0..c.len() { still[i + x][0] += w * c[x] * want; for y in x..c.len() { a[i + x][y - x] += w * c[x] * c[y] } };
    for i in 0..n { row(i, &[1.0], 1e-7, l[i].z); if let Some((z, w)) = l[i].want { row(i, &[1.0], w, z) } }
    for i in 0..n - 2 { row(i, &[1.0, -2.0, 1.0], 1.0, 0.0) }
    for &(i, z) in below { if l[i].z > z { row(i, &[1.0], 20.0, z) } }
    for &(i, z) in above { if l[i].z < z { row(i, &[1.0], 20.0, z) } }
    for r in &rules { let k = if r.at + 3 > n { n - r.at } else { 3 }; row(r.at, &r.c[..k], r.stiff, 0.0) }
    let up = factor(a);
    let mut last = (0.0, 0.0);
    for _ in 0..rounds {
        let mut b = still.clone();
        for r in &rules { for k in 0..3 { if r.c[k] != 0.0 { b[r.at + k][0] += r.stiff * r.c[k] * (r.y - r.u) } } }
        let z = answer(&up, b);
        let mut miss = 0.0f64;
        for r in &mut rules {
            let v: f64 = (0..3).filter(|k| r.c[*k] != 0.0).map(|k| r.c[k] * z[r.at + k][0]).sum();
            r.y = (v + r.u).clamp(r.lo, r.hi);
            r.u += v - r.y;
            miss = miss.max((v - v.clamp(r.lo, r.hi)).abs());
        }
        let far = z.iter().zip(l.iter()).map(|(a, b)| (a[0] - b.z).abs()).fold(0.0, f64::max);
        for (a, b) in z.iter().zip(l.iter_mut()) { b.z = a[0] }
        if far < 1e-5 && miss < 1e-3 { break }
        last = (far, miss);
    }
    if last.1 > 0.2 { eprintln!("heights: still moving {:.6}, rules missed by {:.4}", last.0, last.1) }
}
