//! The last word about the ground under the streets. It is made of squares of 4 m, and one square often serves two lanes that lie at different heights: the two halves of an avenue on a slope, or an
//! avenue and the street beside it. Smoothing spot by spot always wronged one of them. Here all lanes say what they want, and the heights that do the least harm to all of them are worked out at once.
use crate::{ground::{Ground, CELL}, P};

/// A line that wheels follow: spots at even distances, with the height each should have. `weight`: how much this street counts there.
pub struct Track { pub at: Vec<P>, pub z: Vec<f64>, pub weight: Vec<f32>,
    /// How much a bump counts here: also where the street gives way to another, for a wheel still goes over it.
    pub bump: f32,
    /// And how much that it leans.
    pub lean: f32,
    /// So many spots before and behind say whether it is a bump.
    pub lag: usize,
    /// The track before this one runs beside it on the same street, spot by spot: one higher than the other, and the street leans.
    pub beside: bool,
    /// Wheels run here, it is not only the ground beside them.
    pub lanes: bool }

/// How much a bump counts, against lying off the wanted height.
const BUMP: f32 = 60.0;
/// How much it counts that a street leans.
const LEAN: f32 = 10.0;
/// What holds the ground where it was: smooth already, but sometimes with the hill still in it.
const STAY: f32 = 4.0;
/// Enough for the whole city, it mostly stops earlier.
const ROUNDS: usize = 150;

/// The three corners a spot of the ground hangs on, and how much on each: the triangle of `Ground::at`.
fn corners(g: &Ground, p: P) -> Option<([usize; 3], [f32; 3])> {
    let (x, y) = ((p[0] - g.x0) / CELL, (p[1] - g.y0) / CELL);
    if x < 0.0 || y < 0.0 || x >= (g.nx - 1) as f64 || y >= (g.ny - 1) as f64 { return None }
    let (i, j) = (x as usize, y as usize);
    let (u, v) = ((x - i as f64) as f32, (y - j as f64) as f32);
    let c = j * g.nx + i;
    Some(if u >= v { ([c, c + 1, c + g.nx + 1], [1.0 - u, u - v, v]) } else { ([c, c + g.nx, c + g.nx + 1], [1.0 - v, v - u, u]) })
}

/// Moves the corners of the squares under the tracks. Sea and what no track touches stay, and so does all that is under those in `still`.
pub fn fit(g: &mut Ground, tracks: &[Track], still: &[Track]) {
    let mut held = vec![false; g.z.len()];
    for p in still.iter().flat_map(|t| &t.at) { if let Some((c, k)) = corners(g, *p) { for q in 0..3 { if k[q] > 0.0 { held[c[q]] = true } } } }
    // Only the corners that a track touches get a number.
    let mut number = vec![u32::MAX; g.z.len()];
    // The first one is nobody's: what may not move hangs on it, and nothing pulls at it.
    let mut nodes: Vec<usize> = vec![0];
    held[0] = true;
    let threads = std::thread::available_parallelism().map_or(4, |n| n.get()).min(8);
    struct Part { ids: Vec<[u32; 3]>, k: Vec<[f32; 3]>, w: Vec<f32>, off: Vec<f32>, now: Vec<f32>, runs: Vec<(usize, usize, usize, bool, f32, f32)> }
    let mut parts: Vec<Part> = vec![];
    for chunk in tracks.chunks(tracks.len().div_ceil(threads).max(1)) {
        let mut a = Part { ids: vec![], k: vec![], w: vec![], off: vec![], now: vec![], runs: vec![] };
        for t in chunk {
            let from = a.ids.len();
            for ((p, z), w) in t.at.iter().zip(&t.z).zip(&t.weight) {
                let Some((c, k)) = corners(g, *p).filter(|(c, _)| c.iter().all(|c| !g.sea[*c])) else { a.ids.push([0; 3]); a.k.push([0.0; 3]); a.w.push(0.0); a.off.push(0.0); a.now.push(0.0); continue };
                a.ids.push(c.map(|c| { if held[c] { return 0 } if number[c] == u32::MAX { number[c] = nodes.len() as u32; nodes.push(c) } number[c] }));
                a.k.push(std::array::from_fn(|q| if held[c[q]] { 0.0 } else { k[q] })); a.w.push(*w);
                let now = (0..3).map(|q| g.z[c[q]] as f64 * k[q] as f64).sum::<f64>();
                a.off.push((z - now) as f32); a.now.push(-now as f32);
            }
            let before = a.runs.last().is_some_and(|r: &(usize, usize, usize, bool, f32, f32)| r.1 - r.0 == t.at.len());
            a.runs.push((from, a.ids.len(), t.lag, t.beside && before, t.bump * BUMP, t.lean * LEAN));
        }
        parts.push(a);
    }
    let n = nodes.len();
    if n == 1 { return }
    // What the wishes of all tracks pull at each corner, when the spots lie `e` off what they should be, and how much the way over the heights `h` bends.
    let pull = |a: &Part, e: &[f32], h: &[f32], out: &mut [f32]| {
        let mut r: Vec<f32> = e.iter().zip(&a.w).map(|(e, w)| e * w).collect();
        for &(from, to, lag, beside, bump, lean) in &a.runs { if beside { let n = to - from; for i in from..to { let b = (e[i] - e[i - n]) * a.w[i].min(a.w[i - n]) * lean; r[i] += b; r[i - n] -= b } }
            for i in from + lag..to.saturating_sub(lag) {
            if a.w[i - lag] == 0.0 || a.w[i] == 0.0 || a.w[i + lag] == 0.0 { continue }
            let b = (h[i - lag] + h[i + lag] - 2.0 * h[i]) * bump;
            r[i - lag] += b; r[i + lag] += b; r[i] -= 2.0 * b;
        } }
        for ((ids, k), r) in a.ids.iter().zip(&a.k).zip(&r) { for q in 0..3 { out[ids[q] as usize] += k[q] * r } }
    };
    let all = |of: &(dyn Fn(&Part) -> [Vec<f32>; 2] + Sync)| -> Vec<f32> {
        let sums: Vec<Vec<f32>> = std::thread::scope(|s| parts.iter().map(|a| s.spawn(move || { let mut o = vec![0f32; n]; let [e, h] = of(a); pull(a, &e, if h.is_empty() { &e } else { &h }, &mut o); o })).collect::<Vec<_>>().into_iter().map(|h| h.join().expect("a part of the streets")).collect());
        let mut it = sums.into_iter();
        let mut o = it.next().unwrap_or_default();
        for s in it { for (a, b) in o.iter_mut().zip(s) { *a += b } }
        o
    };
    // How stiff each corner is, for bigger steps where it is soft.
    let mut stiff = vec![STAY; n];
    for a in &parts { for &(from, to, _, _, bump, lean) in &a.runs { for i in from..to { for q in 0..3 { stiff[a.ids[i][q] as usize] += a.k[i][q] * a.k[i][q] * (a.w[i] * (1.0 + lean) + 2.0 * bump) } } } }
    let dot = |a: &[f32], b: &[f32]| a.iter().zip(b).map(|(a, b)| *a as f64 * *b as f64).sum::<f64>();
    let mut x = vec![0f32; n];
    let mut r = all(&|a| [a.off.clone(), a.now.clone()]);
    let mut d: Vec<f32> = r.iter().zip(&stiff).map(|(r, s)| r / s).collect();
    let mut rz = dot(&r, &d);
    let first = rz;
    for _ in 0..ROUNDS {
        if rz <= first * 1e-8 { break }
        let mut q = all(&|a| [a.ids.iter().zip(&a.k).map(|(i, k)| (0..3).map(|c| d[i[c] as usize] * k[c]).sum()).collect(), vec![]]);
        for (q, d) in q.iter_mut().zip(&d) { *q += STAY * d }
        let step = (rz / dot(&d, &q).max(1e-30)) as f32;
        for i in 0..n { x[i] += step * d[i]; r[i] -= step * q[i] }
        let z: Vec<f32> = r.iter().zip(&stiff).map(|(r, s)| r / s).collect();
        let next = dot(&r, &z);
        let more = (next / rz.max(1e-30)) as f32;
        rz = next;
        for i in 0..n { d[i] = z[i] + more * d[i] }
    }
    for (c, x) in nodes.iter().zip(&x) { if !g.sea[*c] { g.z[*c] += x } }
}

#[cfg(test)]
mod tests {
    use super::*;
    /// 8 November Avenue at 9151 -1490: its halves lie 6 m apart, one 1.3 m higher, and the square between them is under both. A wheel at the edge went over a step of 19 cm each 4 m.
    #[test]
    fn two_lanes_that_share_a_square_get_no_steps() {
        let mut worst = 0f64;
        for turn in [0.0f64, 0.2, 0.3, 0.785, 1.2] {
            let at = |s: f64, off: f64| [170.0 + turn.cos() * s - turn.sin() * off, 170.0 + turn.sin() * s + turn.cos() * off];
            let mut g = Ground::slope(90, 0.0);
            // As it was: each corner as high as the half that is nearer.
            for j in 0..90 { for i in 0..90 { let p = [i as f64 * CELL - 170.0, j as f64 * CELL - 170.0]; if -turn.sin() * p[0] + turn.cos() * p[1] > 0.0 { g.z[j * 90 + i] = 1.3 } } }
            let step = |g: &Ground| [-3.4, 3.4].map(|off| (-120..120).map(|i| { let h = |k: i32| g.at(at((i + k) as f64 * 0.5, off)); ((h(0) - h(-1)) - ((h(-1) - h(-2)) + (h(1) - h(0))) / 2.0).abs() }).fold(0.0, f64::max)).into_iter().fold(0.0, f64::max);
            let before = step(&g);
            let tracks: Vec<Track> = [(-1.0, 0.0), (1.0, 1.3)].into_iter().flat_map(|(side, z)| (0..12).map(move |k| (side * (3.0 + k as f64 * 0.6), z, k > 0))).map(|(off, z, beside)| Track { at: (-100..=100).map(|s| at(s as f64, off)).collect(), z: vec![z; 201], weight: vec![4.0; 201], bump: 4.0, lean: 1.0, lag: 2, beside, lanes: true }).collect();
            fit(&mut g, &tracks, &[]);
            let old = { let mut h = Ground::slope(90, 0.0); h.z.clone_from(&g.z); h };
            let beside = [Track { at: (-100..=100).map(|s| at(s as f64, 0.0)).collect(), z: vec![0.0; 201], weight: vec![4.0; 201], bump: 4.0, lean: 1.0, lag: 2, beside: false, lanes: false }];
            fit(&mut g, &beside, &tracks);
            assert!(tracks.iter().flat_map(|t| &t.at).all(|p| { (g.at(*p) - old.at(*p)).abs() < 1e-6 }));
            worst = worst.max(before);
            assert!(step(&g) < 0.05, "{} before {before}", step(&g));
            assert!((g.at(at(0.0, -7.0))).abs() < 0.1 && (g.at(at(0.0, 7.0)) - 1.3).abs() < 0.1);
        }
        // Along or right across the squares there was none.
        assert!(worst > 0.05, "{worst}");
    }
}
