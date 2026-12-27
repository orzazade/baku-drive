//! The ways under the street, from the repo baku-buildings (`underpass/`): stairs in the pavement, tiled passages, crossings, doors to the hall of the metro.
//! They are laid there, on heights that tools/underpass_ground.py took from this city; here they only find their height, cut the pavement and get something to walk on.
use crate::osm::P;
use crate::spans::Dress;
use std::collections::HashMap;

/// `z`: the height of its street edge over the net's zero. `hole`: the ground that goes.
pub struct Mouth { pub at: P, pub z: f64, pub hole: Vec<P> }
pub struct Net { pub id: String, pub mouths: Vec<Mouth>, pieces: Vec<(String, P, f64, P, [f64; 2])> }
/// A slope below the steps, in the axes of its piece: from, to, how wide.
type Ramp = ([f64; 3], [f64; 3], f64);
#[derive(Default)]
struct Shape { ramps: Vec<Ramp>, x: P, y: P, z: P }
#[derive(Default)]
pub struct Ways { pub nets: Vec<Net>, shapes: HashMap<String, Shape> }

/// How far the street may lie above or below the first step.
const STEP: f64 = 0.3;
/// And how far at the corners of the opening, whose walls stand on it all round.
const SKEW: f64 = 0.8;
/// From the floor of a passage to the top of its ceiling.
const ROOF: f64 = 3.05;
/// How high its walls are.
const WALL: f64 = 2.5;

/// What one walks on where the piece itself brings no floor: a bend, and the parts of a crossing, which meet in its middle. In the axes of the piece.
fn floor(name: &str, x: P, y: P) -> Option<Vec<P>> {
    if name.contains("Turn90") { return Some(vec![[0.0, 0.0], [x[0], y[0] / 2.0], [0.0, y[0]], [x[1], y[0] / 2.0]]) }
    if name.contains("Turn") { return Some(vec![[0.0, 0.0], [x[0], y[0]], [x[1], y[0]]]) }
    if name.contains("Arm") || name.contains("Side") { return Some(vec![[0.0, 0.0], [x[1], y[0]], [x[1], y[1]]]) }
    None
}
/// Walls it does not bring: the two outer ones of a right angle, and those beside steps under a ceiling. The way is on their left.
fn walls(name: &str, x: P, y: P) -> Vec<(P, P)> {
    if name.contains("Turn90") { return vec![([x[0], y[0] / 2.0], [0.0, y[0]]), ([0.0, y[0]], [x[1], y[0] / 2.0])] }
    if name.contains("FlightIn") { return vec![([x[0], y[0]], [x[1], y[0]]), ([x[1], y[1]], [x[0], y[1]])] }
    vec![]
}

pub fn read(folder: &str, to_m: &dyn Fn(f64, f64) -> P) -> Ways {
    let load = |n: &str| -> Option<serde_json::Value> { std::fs::read(format!("{folder}/{n}")).ok().map(|b| serde_json::from_slice(&b).unwrap_or_else(|e| panic!("{n}: {e}"))) };
    let (Some(shapes), Some(nets)) = (load("Underpass.json"), load("UnderpassPlaces.json")) else { return Ways::default() };
    let num = |v: &serde_json::Value| v.as_f64().expect("a number");
    let three = |v: &serde_json::Value| [0, 1, 2].map(|k| num(&v[k]));
    let two = |v: &serde_json::Value| [num(&v[0]), num(&v[1])];
    let shapes = shapes.as_array().unwrap().iter().map(|s| (s["name"].as_str().unwrap().to_string(), Shape {
        ramps: s["ramps"].as_array().into_iter().flatten().map(|r| (three(&r["from"]), three(&r["to"]), num(&r["width"]))).collect(),
        x: two(&s["size"]["x"]), y: two(&s["size"]["y"]), z: two(&s["size"]["z"]),
    })).collect();
    let nets = nets.as_array().unwrap().iter().map(|n| {
        let o = to_m(num(&n["lat"]), num(&n["lon"]));
        let spot = |v: &serde_json::Value| [o[0] + num(&v[0]), o[1] + num(&v[1])];
        Net {
            id: n["id"].as_str().unwrap().to_string(),
            mouths: n["mouths"].as_array().unwrap().iter().map(|m| Mouth { at: spot(&m["at"]), z: m["z"].as_f64().unwrap_or(0.0), hole: m["hole"].as_array().unwrap().iter().map(spot).collect() }).collect(),
            pieces: n["pieces"].as_array().unwrap().iter().map(|p| { let turn = num(&p[4]).to_radians(); (p[0].as_str().unwrap().to_string(), [o[0] + num(&p[1]), o[1] + num(&p[2])], num(&p[3]), [turn.cos(), turn.sin()], [num(&p[5]), num(&p[6])]) }).collect(),
        }
    }).collect();
    Ways { nets, shapes }
}

impl Net {
    /// The height of its zero, if all its mouths come out at the street.
    pub fn base(&self, ground: &dyn Fn(P) -> f64) -> Result<f64, f64> {
        let mut at: Vec<f64> = self.mouths.iter().map(|m| ground(m.at) - m.z).collect();
        at.sort_by(f64::total_cmp);
        let (Some(low), Some(high)) = (at.first(), at.last()) else { return Err(0.0) };
        if high - low > 2.0 * STEP { return Err(high - low) }
        let base = (low + high) / 2.0;
        // The walls round an opening stand on the pavement, and no ceiling looks out of it.
        let skew = self.mouths.iter().flat_map(|m| m.hole.iter().map(|p| (ground(*p) - base - m.z).abs())).fold(0.0, f64::max);
        let out = self.floor().map(|(p, z)| base + z + ROOF - ground(p)).fold(0.0, f64::max);
        if skew > SKEW { Err(skew) } else if out > 0.0 { Err(out) } else { Ok(base) }
    }
    /// Spots along its passages with the height of the floor there, for whoever asks if a tunnel for cars runs through it.
    pub fn floor(&self) -> impl Iterator<Item = (P, f64)> + '_ { self.pieces.iter().filter(|p| p.2 < -1.0).map(|p| (p.1, p.2)) }
}

impl Mouth {
    /// Spots all over it, half a metre apart, `more` metres beyond its edges.
    pub fn spots(&self, more: f64) -> Vec<P> {
        let [a, b, d] = [self.hole[0], self.hole[1], self.hole[3]];
        let (l, w) = ((b[0] - a[0]).hypot(b[1] - a[1]), (d[0] - a[0]).hypot(d[1] - a[1]));
        let (u, v) = ([(b[0] - a[0]) / l, (b[1] - a[1]) / l], [(d[0] - a[0]) / w, (d[1] - a[1]) / w]);
        let (n, m) = (((l + 2.0 * more) / 0.5).ceil() as usize, ((w + 2.0 * more) / 0.5).ceil() as usize);
        (0..=n).flat_map(|i| (0..=m).map(move |j| ((l + 2.0 * more) * i as f64 / n as f64 - more, (w + 2.0 * more) * j as f64 / m as f64 - more)))
            .map(|(x, y)| [a[0] + u[0] * x + v[0] * y, a[1] + u[1] * x + v[1] * y]).collect()
    }
}

/// Middle and size of a box, lying in its own slope `pitch`, whose upper side runs through `a` and `b`.
fn slope(a: [f64; 3], b: [f64; 3], wide: f64) -> (f64, [f64; 3], [f64; 3]) {
    let (run, rise) = (b[0] - a[0], b[2] - a[2]);
    let pitch = rise.atan2(run);
    let (x, z) = ((a[0] + b[0]) / 2.0, (a[2] + b[2]) / 2.0);
    (pitch, [x * pitch.cos() + z * pitch.sin(), (a[1] + b[1]) / 2.0, -x * pitch.sin() + z * pitch.cos() - 0.15], [run.hypot(rise) + 0.2, wide, 0.3])
}

impl Ways {
    pub fn place(&self, net: &Net, base: f64, d: &mut Dress) -> usize {
        for (name, at, z, u, size) in &net.pieces {
            d.stand(name, *at, base + z, *u, *size);
            let shape = &self.shapes[name.as_str()];
            let lies = |p: &P| { let (x, y) = (p[0] * size[0], p[1] * size[1]); [at[0] + u[0] * x - u[1] * y, at[1] + u[1] * x + u[0] * y] };
            if let Some(ring) = floor(name, shape.x, shape.y) { d.plate(&ring.iter().map(lies).collect::<Vec<_>>(), base + z - 0.3, base + z) }
            for (a, b) in walls(name, shape.x, shape.y) {
                let (a, b) = (lies(&a), lies(&b));
                let l = crate::dist(a, b).max(1e-6);
                let (dx, dy) = ((b[1] - a[1]) / l * 0.3, -(b[0] - a[0]) / l * 0.3);
                d.plate(&[a, b, [b[0] + dx, b[1] + dy], [a[0] + dx, a[1] + dy]], base + z + shape.z[0].min(0.0), base + z + WALL);
            }
            for (a, b, wide) in &shape.ramps {
                let s = |p: &[f64; 3]| [p[0] * size[0], p[1] * size[1], p[2]];
                let (pitch, m, box_) = slope(s(a), s(b), wide * size[1]);
                d.solid(*at, base + z, *u, pitch, m, box_);
            }
        }
        net.pieces.len()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn the_slope_runs_through_both_ends() {
        let (a, b) = ([0.0, 0.0, -1.5], [3.0, 0.0, -3.0]);
        let (pitch, m, s) = slope(a, b, 4.5);
        // The middle of its upper side, turned back into the world.
        let (x, h) = (m[0], m[2] + s[2] / 2.0);
        let (wx, wz) = (x * pitch.cos() - h * pitch.sin(), x * pitch.sin() + h * pitch.cos());
        assert!((wx - 1.5).abs() < 1e-9 && (wz + 2.25).abs() < 1e-9, "{wx} {wz}");
        assert!(pitch < 0.0 && s[0] > 3.35);
    }
    #[test]
    fn a_net_on_uneven_ground_is_not_laid() {
        let mouth = |x: f64, z: f64| Mouth { at: [x, 0.0], z, hole: vec![[x, 0.0], [x + 11.0, 0.0], [x + 11.0, 4.7], [x, 4.7]] };
        let hill = |p: P| 10.0 + p[0] * 0.05;
        let net = |z: f64| Net { id: "n".into(), mouths: vec![mouth(0.0, 0.0), mouth(20.0, z)], pieces: vec![] };
        assert!(net(0.0).base(&hill).is_err());
        assert!((net(0.95).base(&hill).unwrap() - 10.025).abs() < 1e-9);
        let spots = net(0.0).mouths[0].spots(0.5);
        assert!(spots.iter().any(|p| p[0] < -0.4 && p[1] > 5.1) && spots.iter().all(|p| p[0] > -0.6 && p[0] < 11.6));
    }
    #[test]
    fn every_corner_has_a_floor_up_to_its_joints_and_its_outer_walls() {
        // The sizes of the real pieces (Underpass.json). A bend of 90 degrees is a square on its tip, the smaller ones and the parts of a crossing are triangles.
        let inside = |p: P, r: &[P]| { let mut r = r.to_vec(); if crate::osm::area(&r) < 0.0 { r.reverse() } crate::osm::inside(p, &r) };
        let square = floor("SandTurn90", [-3.182, 3.182], [-6.364, 0.0]).unwrap();
        for p in [[0.0, -0.2], [0.0, -6.0], [2.9, -3.18], [-2.9, -3.18], [1.5, -4.5]] { assert!(inside(p, &square), "{p:?}") }
        // Its joints are as long as the way is wide.
        assert!((crate::dist(square[0], square[1]) - 4.5).abs() < 0.01);
        let bend = floor("GreyTurn30B", [-1.165, 1.165], [-4.347, 0.0]).unwrap();
        for p in [[0.0, -0.3], [1.0, -4.2], [-1.0, -4.2]] { assert!(inside(p, &bend), "{p:?}") }
        let arm = floor("SandArm", [0.0, 2.25], [-2.25, 2.25]).unwrap();
        for p in [[0.2, 0.0], [2.2, 2.1], [2.2, -2.1]] { assert!(inside(p, &arm), "{p:?}") }
        assert!(floor("SandPassage", [0.0, 4.0], [-2.25, 2.25]).is_none());
        // The walls stand outside: their thickness lies to the right of the way they run.
        for (name, x, y, middle) in [("SandTurn90", [-3.182, 3.182], [-6.364, 0.0], [0.0, -3.182]), ("SandFlightIn", [0.0, 3.0], [-2.25, 2.25], [1.5, 0.0])] {
            let w = walls(name, x, y);
            assert_eq!(w.len(), 2);
            for (a, b) in w { assert!((b[0] - a[0]) * (middle[1] - a[1]) - (b[1] - a[1]) * (middle[0] - a[0]) > 0.0, "{name} {a:?} {b:?}") }
        }
    }
    #[test]
    fn an_opening_across_a_slope_or_a_ceiling_over_the_street_is_not_laid() {
        let net = |z: f64| Net { id: "n".into(), mouths: vec![Mouth { at: [0.0, 0.0], z: 0.0, hole: vec![[0.0, -2.3], [11.0, -2.3], [11.0, 2.3], [0.0, 2.3]] }], pieces: vec![("SandPassage".into(), [20.0, 0.0], z, [1.0, 0.0], [1.0, 1.0])] };
        assert!(net(-4.5).base(&|_| 10.0).is_ok());
        assert!(net(-4.5).base(&|p| 10.0 - p[0] * 0.1).is_err());
        assert!(net(-3.0).base(&|_| 10.0).is_err());
    }
}
