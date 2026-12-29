//! Open country, where the map knows what grows there but not each plant: orchards in rows, a bush here and there on the heath. Only copies, the ground stays uncut.
//! And the tracks of a rail yard: flat strips just over the ground, with sleepers and rails only in their picture.
use crate::osm::{self, P};
use crate::{chance, dist};

/// Metres between two trees of an orchard, in the row and from row to row.
const ROW: f64 = 8.0;
/// One bush on so many metres of heath, each way.
const WILD: f64 = 31.0;

/// Spots of a square net inside a ring, `step` apart, along its longest edge.
fn net(ring: &[P], step: f64) -> Vec<P> {
    if ring.len() < 3 { return vec![] }
    let (a, b) = (0..ring.len()).map(|i| (ring[i], ring[(i + 1) % ring.len()])).max_by(|x, y| dist(x.0, x.1).total_cmp(&dist(y.0, y.1))).expect("a ring");
    let d = dist(a, b).max(1e-6);
    let (u, v) = ([(b[0] - a[0]) / d, (b[1] - a[1]) / d], [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]);
    let ends = |w: P| ring.iter().map(|p| (p[0] - a[0]) * w[0] + (p[1] - a[1]) * w[1]).fold((f64::MAX, f64::MIN), |e, x| (e.0.min(x), e.1.max(x)));
    let (x, y) = (ends(u), ends(v));
    let n = |e: (f64, f64)| ((e.1 - e.0) / step) as usize;
    (0..=n(y)).flat_map(|j| (0..=n(x)).map(move |i| (i, j))).map(|(i, j)| {
        let (s, t) = (x.0 + (i as f64 + 0.5) * step, y.0 + (j as f64 + 0.5) * step);
        [a[0] + u[0] * s + v[0] * t, a[1] + u[1] * s + v[1] * t]
    }).filter(|p| osm::inside(*p, ring)).collect()
}
/// The trees of an orchard: rows, each tree a little beside its place, now and then one missing.
pub fn orchard(ring: &[P]) -> Vec<P> {
    net(ring, ROW).into_iter().filter(|p| chance(*p, 901) > 0.08).map(|p| [p[0] + 0.7 * (chance(p, 902) - 0.5), p[1] + 0.7 * (chance(p, 903) - 0.5)]).collect()
}
/// The bushes of the heath, without any order.
pub fn heath(ring: &[P]) -> Vec<P> {
    net(ring, WILD).into_iter().map(|p| [p[0] + WILD * 0.95 * (chance(p, 911) - 0.5), p[1] + WILD * 0.95 * (chance(p, 912) - 0.5)]).filter(|p| osm::inside(*p, ring)).collect()
}

/// The yard at Khirdalan, some 57 km of track: from the bypass it was bare earth. Two corners.
pub const YARD: [P; 2] = [[-6000.0, 5700.0], [-2600.0, 7800.0]];
/// Half the width of a strip: rails, sleepers and the edge of the gravel. Tracks lie 5 m from each other there.
pub const TRACK: f64 = 1.9;
/// How far a strip lies over the ground at its ends, and how close to it and how high over it it may come between them.
const OVER: f64 = 0.09;
const NEAR: [f64; 2] = [0.03, 0.22];
/// The longest piece of a strip, and the shortest.
const LONG: usize = 30;
const SHORT: usize = 2;

/// One piece of a strip: left and right at its begin, right and left at its end, with how far along the track it begins and ends.
pub struct Strip { pub at: [[f64; 3]; 4], pub from: f64, pub to: f64 }
/// The colour that tells the paint of the roofs that here lies a track (`roofs` in tools/unreal_looks.py). No roof has it.
const SIGN: [f32; 3] = [1.0, 0.0, 1.0];
impl Strip {
    /// Its place on the picture: metres along the track, metres left of its middle.
    pub fn lay(&self, mesh: &mut crate::mesh::Mesh) {
        let ([a, b, c, d], from, to, w) = (self.at, self.from as f32, self.to as f32, TRACK as f32);
        for (tri, uv) in [([a, b, c], [[from, w], [from, -w], [to, -w]]), ([a, c, d], [[from, w], [to, -w], [to, w]])] {
            let n = mesh.v.len();
            mesh.tri(tri[0], tri[1], tri[2]);
            if mesh.v.len() > n { mesh.uv.extend(uv) }
        }
        mesh.paint(SIGN);
    }
}
/// Strips along a track, as long as the ground lets them be. `free`: may something lie here?
pub fn track(line: &[P], ground: &dyn Fn(P) -> f64, free: &dyn Fn(P) -> bool) -> Vec<Strip> {
    // A spot every metre, or nearly, with the way across.
    let mut spots: Vec<(P, f64)> = vec![];
    let mut far = 0.0;
    for w in line.windows(2) {
        let d = dist(w[0], w[1]);
        if d < 1e-6 { continue }
        let n = d.ceil() as usize;
        for k in 0..n { let t = k as f64 / n as f64; spots.push((crate::mix(w[0], w[1], t), far + d * t)) }
        far += d;
    }
    if spots.is_empty() { return vec![] }
    spots.push((line[line.len() - 1], far));
    let last = spots.len() - 1;
    let edge: Vec<[P; 2]> = (0..=last).map(|i| {
        let (a, b) = (spots[i.saturating_sub(1)].0, spots[(i + 1).min(last)].0);
        let d = dist(a, b).max(1e-6);
        let (x, y) = (-(b[1] - a[1]) / d * TRACK, (b[0] - a[0]) / d * TRACK);
        let p = spots[i].0;
        [[p[0] + x, p[1] + y], [p[0] - x, p[1] - y]]
    }).collect();
    let open: Vec<bool> = (0..=last).map(|i| free(spots[i].0) && free(edge[i][0]) && free(edge[i][1])).collect();
    let high = |i: usize| edge[i].map(|p| ground(p) + OVER);
    // Does one flat piece from `i` to `j` stay over the ground, near it, and on its track?
    let fits = |i: usize, j: usize| {
        let (a, b) = (high(i), high(j));
        (i + 1..j).all(|k| {
            let t = (spots[k].1 - spots[i].1) / (spots[j].1 - spots[i].1);
            (0..5).all(|s| {
                let s = s as f64 / 4.0;
                let across = |e: usize| crate::mix(edge[e][0], edge[e][1], s);
                let p = crate::mix(across(i), across(j), t);
                let z = (a[0] * (1.0 - s) + a[1] * s) * (1.0 - t) + (b[0] * (1.0 - s) + b[1] * s) * t;
                (NEAR[0]..=NEAR[1]).contains(&(z - ground(p)))
            }) && dist(crate::mix(spots[i].0, spots[j].0, t), spots[k].0) < 0.12
        })
    };
    let (mut out, mut i) = (vec![], 0);
    while i < last {
        if !open[i] || !open[i + 1] { i += 1; continue }
        let mut j = i + 1;
        while j < last && j - i < LONG && open[j + 1] && (j - i < SHORT || fits(i, j + 1)) { j += 1 }
        let (a, b) = (high(i), high(j));
        let v = |p: P, z: f64| [p[0], p[1], z];
        out.push(Strip { at: [v(edge[i][0], a[0]), v(edge[i][1], a[1]), v(edge[j][1], b[1]), v(edge[j][0], b[0])], from: spots[i].1, to: spots[j].1 });
        i = j;
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn an_orchard_stands_in_rows_and_a_heath_does_not() {
        // One hectare, turned.
        let (c, s) = (0.4f64.cos(), 0.4f64.sin());
        let at = |x: f64, y: f64| [500.0 + c * x - s * y, 700.0 + s * x + c * y];
        let ring = [at(0.0, 0.0), at(125.0, 0.0), at(125.0, 80.0), at(0.0, 80.0)];
        let trees = orchard(&ring);
        assert!((125..=160).contains(&trees.len()), "{}", trees.len());
        // Seen along its long side every tree stands within half a metre of its row.
        for p in &trees { let y = -s * (p[0] - 500.0) + c * (p[1] - 700.0); let off = (y / ROW - 0.5).fract().abs(); assert!(off.min(1.0 - off) * ROW < 0.55, "{y}") }
        for (i, p) in trees.iter().enumerate() { assert!(trees[i + 1..].iter().all(|q| dist(*p, *q) > 6.5)) }
        let wild = heath(&[[0.0, 0.0], [1000.0, 0.0], [1000.0, 1000.0], [0.0, 1000.0]]);
        assert!((850..1100).contains(&wild.len()), "{}", wild.len());
        assert!(orchard(&[[0.0, 0.0], [1.0, 1.0]]).is_empty());
    }
    #[test]
    fn a_track_lies_on_the_ground_in_long_pieces_and_leaves_the_road_free() {
        // Flat, then a rise with a crest at x 300; a road crosses at x 100.
        let land = |p: P| if p[0] < 200.0 { 5.0 } else { 5.0 + 2.0 * (((p[0] - 200.0) / 200.0 * std::f64::consts::PI).sin()).max(0.0) };
        let road = |p: P| (p[0] - 100.0).abs() > 6.0;
        let l = track(&[[0.0, 0.0], [200.0, 0.0], [400.0, 40.0]], &land, &road);
        let long: f64 = l.iter().map(|s| s.to - s.from).sum();
        assert!((388.0..396.0).contains(&long), "{long}");
        assert!(l.len() < 40, "{} pieces", l.len());
        for s in &l {
            for t in [0.0, 0.25, 0.5, 0.75, 1.0] { for u in [0.0, 0.5, 1.0] {
                let q: [f64; 3] = std::array::from_fn(|k| (s.at[0][k] * (1.0 - u) + s.at[1][k] * u) * (1.0 - t) + (s.at[3][k] * (1.0 - u) + s.at[2][k] * u) * t);
                assert!(road([q[0], q[1]]), "on the road at {q:?}");
                let over = q[2] - land([q[0], q[1]]);
                assert!((0.02..0.24).contains(&over), "{over} over the ground at {q:?}");
            } }
        }
        // Seen from above, each corner with its place on the picture.
        let mut mesh = crate::mesh::Mesh::default();
        for s in &l { s.lay(&mut mesh) }
        assert_eq!((mesh.i.len(), mesh.uv.len(), mesh.c.len()), (l.len() * 6, mesh.v.len(), mesh.v.len()));
        assert!(mesh.n.iter().all(|n| n[2] > 0.9));
        assert!(track(&[[0.0, 0.0]], &land, &road).is_empty());
    }
}
