//! The ways under the street, from the repo baku-buildings (`underpass/`): stairs in the pavement, tiled passages, crossings, doors to the hall of the metro.
//! They are laid there, on heights that tools/underpass_ground.py took from this city; here they only find their height, cut the pavement and get something to walk on.
use crate::osm::P;
use crate::spans::Dress;
use std::collections::HashMap;

/// `z`: the height of its street edge over the net's zero. `hole`: the ground that goes.
pub struct Mouth { pub at: P, pub z: f64, pub hole: Vec<P> }
/// `asked`: where the list of the city has its stairs, also those that found no place.
pub struct Net { pub id: String, pub asked: Vec<P>, pub mouths: Vec<Mouth>, pieces: Vec<(String, P, f64, P, [f64; 2])> }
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

/// The space of one piece of a passage or a stair: seen from above, and from below its floor to above its ceiling. Nothing else of the city may stand in it.
/// `low`, `high`: between them people walk there, from half a metre over the lowest step to a head's height over the highest.
pub struct Room { pub ring: [P; 4], pub z0: f64, pub z1: f64, low: f64, high: f64 }
impl Room {
    /// From where to where the line runs through it, metres from `a`.
    pub fn along(&self, a: P, b: P) -> Option<[f64; 2]> {
        let long = crate::dist(a, b);
        if long < 1e-6 { return None }
        let turn = crate::osm::area(&self.ring).signum();
        let (mut from, mut to) = (0.0_f64, long);
        for i in 0..4 {
            let (p, q) = (self.ring[i], self.ring[(i + 1) % 4]);
            // How far inside of this edge each end lies.
            let in_ = |s: P| turn * ((q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]));
            let (u, v) = (in_(a), in_(b));
            if u <= 0.0 && v <= 0.0 { return None }
            let at = long * u / (u - v);
            if u < 0.0 { from = from.max(at) } else if v < 0.0 { to = to.min(at) }
        }
        (to - from > 0.02).then_some([from, to])
    }
    /// The height of the chest of those who walk there.
    pub fn middle(&self) -> f64 { (self.low + self.high) / 2.0 }
    /// How much of the triangle stands where people walk through it, m². What lies up to half a metre from its sides, its floor or its ceiling does not count.
    pub fn hit(&self, tri: [[f64; 3]; 3]) -> f64 {
        let (low, high) = (self.low, self.high);
        if tri.iter().all(|p| p[2] < low) || tri.iter().all(|p| p[2] > high) { return 0.0 }
        let turn = crate::osm::area(&self.ring).signum();
        let mut left: Vec<[f64; 3]> = tri.to_vec();
        let mut cut = |inside: &dyn Fn(&[f64; 3]) -> f64| {
            let was = std::mem::take(&mut left);
            for i in 0..was.len() {
                let (p, q) = (was[i], was[(i + 1) % was.len()]);
                let (u, v) = (inside(&p), inside(&q));
                if u >= 0.0 { left.push(p) }
                if u * v < 0.0 { let t = u / (u - v); left.push([0, 1, 2].map(|k| p[k] + (q[k] - p[k]) * t)) }
            }
        };
        cut(&|p| p[2] - low);
        cut(&|p| high - p[2]);
        for i in 0..4 {
            let (a, b) = (self.ring[i], self.ring[(i + 1) % 4]);
            let long = crate::dist(a, b).max(1e-9);
            // Along the way its ends are open: only the long sides have a wall.
            let wall = if i % 2 == 0 { 0.65 } else { 0.15 };
            cut(&|p| turn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / long - wall);
        }
        (1..left.len().saturating_sub(1)).map(|i| {
            let (u, v) = ([0, 1, 2].map(|k| left[i][k] - left[0][k]), [0, 1, 2].map(|k| left[i + 1][k] - left[0][k]));
            let c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
            (c[0] * c[0] + c[1] * c[1] + c[2] * c[2]).sqrt() / 2.0
        }).sum()
    }
}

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
            asked: n["asked"].as_array().into_iter().flatten().map(spot).collect(),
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
        let mut base = (low + high) / 2.0;
        // Where a ceiling would look out of the street, the whole net goes down, as long as every mouth is still one step from its pavement.
        let roof = |base: f64| self.floor().map(|(p, z)| base + z + ROOF - ground(p)).fold(0.0, f64::max);
        if roof(base) <= STEP - (high - low) / 2.0 { base -= roof(base) }
        // The walls round an opening stand on the pavement, and no ceiling looks out of it.
        let skew = self.mouths.iter().flat_map(|m| m.hole.iter().map(|p| (ground(*p) - base - m.z).abs())).fold(0.0, f64::max);
        let out = roof(base) - 1e-9;
        if skew > SKEW { Err(skew) } else if out > 0.0 { Err(out) } else { Ok(base) }
    }
    /// How much higher the ground should be, and where, so that all its stairs come out at the street: they were planned for ground that lay some decimetres otherwise. Nothing where they fit, or where
    /// more is missing than anybody would shift.
    fn wants(&self, ground: &dyn Fn(P) -> f64) -> Vec<(P, f64)> {
        const LOOSE: f64 = 0.15;
        match self.base(ground) { Err(by) if by > 0.0 && by < 1.6 => (), _ => return vec![] }
        let mut at: Vec<f64> = self.mouths.iter().map(|m| ground(m.at) - m.z).collect();
        at.sort_by(f64::total_cmp);
        let base = (at[0] + at[at.len() - 1]) / 2.0;
        let mouths = self.mouths.iter().flat_map(|m| m.hole.iter().chain([&m.at]).map(|p| (*p, ground(*p) - base - m.z))).map(|(p, e)| (p, e.clamp(-LOOSE, LOOSE) - e));
        mouths.chain(self.floor().map(|(p, z)| (p, (base + z + ROOF + 0.1 - ground(p)).max(0.0))).filter(|x| x.1 > 0.0)).collect()
    }
    /// Spots along its passages with the height of the floor there (a name over a stair is no floor), for whoever asks if a tunnel for cars runs through it.
    pub fn floor(&self) -> impl Iterator<Item = (P, f64)> + '_ { self.pieces.iter().filter(|p| p.2 < -1.0 && !p.0.starts_with("Name")).map(|p| (p.1, p.2)) }
    /// Where its signs with the red M stand: nothing may hide them.
    pub fn signs(&self) -> impl Iterator<Item = P> + '_ { self.pieces.iter().filter(|p| p.0.ends_with("SignMetro")).map(|p| p.1) }
    /// The same with their numbers, for `put`, which stands one somewhere else (its height over the zero of the net).
    pub fn posts(&self) -> Vec<(usize, P)> { self.pieces.iter().enumerate().filter(|p| p.1.0.ends_with("SignMetro")).map(|(k, p)| (k, p.1)).collect() }
    pub fn put(&mut self, k: usize, at: P, z: f64) { (self.pieces[k].1, self.pieces[k].2) = (at, z) }
}

impl Ways {
    /// The ground goes up or down a little round the stairs that would not come out at the street, softly over 50 m, so no wheel feels it. Gives how many nets fit then, how many still do not, and
    /// the most the ground moved. `kerb`: how much higher the pavement lies than the ground, `still`: ground that stays, under a model.
    pub fn level_out(&self, g: &mut crate::ground::Ground, kerb: &dyn Fn(P) -> f64, still: &dyn Fn(P) -> bool) -> ([usize; 2], f64) {
        const FAR: f64 = 50.0;
        let (mut done, mut most) = ([0, 0], 0f64);
        for net in &self.nets {
            if net.mouths.is_empty() || net.mouths.iter().any(|m| !g.holds(m.at, 20.0)) { continue }
            let before: Vec<(P, f64)> = net.wants(&|p| g.at(p) + kerb(p));
            if before.is_empty() { continue }
            let was = g.z.clone();
            for _ in 0..3 {
                let wants = net.wants(&|p| g.at(p) + kerb(p));
                if wants.is_empty() { break }
                let (lo, hi) = crate::osm::ends(&wants.iter().map(|w| w.0).collect::<Vec<_>>());
                let c = |v: f64, o: f64, n: usize| (((v - o) / crate::ground::CELL).max(0.0) as usize).min(n - 1);
                for j in c(lo[1] - FAR, g.y0, g.ny)..=c(hi[1] + FAR, g.y0, g.ny) { for i in c(lo[0] - FAR, g.x0, g.nx)..=c(hi[0] + FAR, g.x0, g.nx) {
                    let k = j * g.nx + i;
                    if g.sea[k] { continue }
                    let q = [g.x0 + i as f64 * crate::ground::CELL, g.y0 + j as f64 * crate::ground::CELL];
                    if still(q) { continue }
                    let (mut sum, mut den, mut near) = (0.0, 0.0, f64::MAX);
                    for (p, by) in &wants { let d = crate::dist(*p, q); let w = 1.0 / (d * d + 16.0); sum += w * by; den += w; near = near.min(d) }
                    let f = (1.0 - (near - 5.0) / (FAR - 5.0)).clamp(0.0, 1.0);
                    g.z[k] += (sum / den * f * f * (3.0 - 2.0 * f)) as f32;
                } }
            }
            if net.base(&|p| g.at(p) + kerb(p)).is_ok() { done[0] += 1; for (a, b) in g.z.iter().zip(&was) { most = most.max((a - b).abs() as f64) } } else { done[1] += 1; g.z = was }
        }
        (done, most)
    }
}

impl Mouth {
    /// Spots on the ground before its first step, half a metre apart, up to `far` metres.
    pub fn before(&self, far: f64) -> Vec<P> {
        let [a, b, d] = [self.hole[0], self.hole[1], self.hole[3]];
        let (l, w) = (crate::dist(a, b), crate::dist(a, d));
        (1..=(far / 0.5) as usize).flat_map(|i| (0..=(w / 0.5) as usize).map(move |j| (i as f64 * -0.5 / l, j as f64 * 0.5 / w)))
            .map(|(x, y)| [0, 1].map(|k| a[k] + (b[k] - a[k]) * x + (d[k] - a[k]) * y)).collect()
    }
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
    /// The space all its passages and stairs need.
    pub fn rooms<'a>(&'a self, net: &'a Net, base: f64) -> impl Iterator<Item = Room> + 'a {
        const THINGS: [&str; 9] = ["Name", "Sign", "Shop", "Stall", "Kiosk", "Hub", "Rail", "Roof", "Lamp"];
        net.pieces.iter().filter(|p| !THINGS.iter().any(|t| p.0.starts_with(t))).map(move |(name, at, z, u, size)| {
            let s = &self.shapes[name.as_str()];
            let more = 0.15;
            let (x, y) = ([s.x[0] * size[0] - more, s.x[1] * size[0] + more], [s.y[0] * size[1] - more, s.y[1] * size[1] + more]);
            let ring = [[x[0], y[0]], [x[1], y[0]], [x[1], y[1]], [x[0], y[1]]].map(|[x, y]| [at[0] + u[0] * x - u[1] * y, at[1] + u[1] * x + u[0] * y]);
            // The open stairs have the height of the street as their zero, whatever they go down to; the piece in front of them stands in the ground.
            let deep = s.z[0].min(0.0);
            let open = deep < -1.25 && !name.contains("FlightIn");
            let top = if open { deep + 0.1 + if name.contains("Flight") { 1.5 } else { 0.0 } } else { 0.0 };
            let foot = if name.contains("Mouth") { 0.0 } else if open { top } else { deep };
            Room { ring, z0: base + z + deep - 0.35, z1: base + z + ROOF, low: base + z + foot + 0.5, high: base + z + top + 2.0 }
        })
    }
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
    fn what_stands_in_a_passage_is_found_and_a_wall_across_it_is_let_through() {
        // A passage of 4 m along x, its floor 4.5 m under the street; the sizes of the real piece.
        let shape = |x: P, z: P| Shape { ramps: vec![], x, y: [-2.25, 2.25], z };
        let ways = Ways { nets: vec![], shapes: HashMap::from([("GreyPassage".to_string(), shape([0.0, 4.0], [0.0, 2.9])), ("GreyFlight2".to_string(), shape([0.0, 3.0], [-3.1, 0.9]))]) };
        let net = |name: &str, z: f64| Net { id: "n".into(), asked: vec![], mouths: vec![], pieces: vec![(name.into(), [10.0, 5.0], z, [1.0, 0.0], [1.0, 1.0])] };
        let n = net("GreyPassage", -4.5);
        let r = ways.rooms(&n, 100.0).next().unwrap();
        let x = r.along([12.0, 0.0], [12.0, 20.0]).unwrap();
        assert!((x[0] - 2.6).abs() < 1e-9 && (x[1] - 7.4).abs() < 1e-9, "{x:?}");
        assert!(r.along([15.0, 0.0], [15.0, 20.0]).is_none() && r.along([12.0, 0.0], [12.0, 2.0]).is_none());
        // The house wall from street to 6 m down stands in it, the same wall that ends 1 m under the street does not, nor one beside it.
        let wall = |x: f64, z0: f64| [[x, 0.0, z0], [x, 20.0, z0], [x, 0.0, 130.0]];
        assert!(r.hit(wall(12.0, 94.0)) > 2.0 && r.hit(wall(12.0, 99.0)) == 0.0 && r.hit(wall(15.0, 94.0)) == 0.0);
        // Over the open stairs nothing may lie at the height of the street, a roof may.
        let n = net("GreyFlight2", 0.0);
        let r = ways.rooms(&n, 100.0).next().unwrap();
        let floor = |z: f64| [[0.0, 0.0, z], [30.0, 0.0, z], [0.0, 30.0, z]];
        assert!(r.hit(floor(100.0)) > 5.0 && r.hit(floor(102.4)) == 0.0 && r.hit(floor(97.0)) == 0.0);
    }
    #[test]
    fn a_net_on_uneven_ground_is_not_laid() {
        let mouth = |x: f64, z: f64| Mouth { at: [x, 0.0], z, hole: vec![[x, 0.0], [x + 11.0, 0.0], [x + 11.0, 4.7], [x, 4.7]] };
        let hill = |p: P| 10.0 + p[0] * 0.05;
        let net = |z: f64| Net { id: "n".into(), asked: vec![], mouths: vec![mouth(0.0, 0.0), mouth(20.0, z)], pieces: vec![] };
        assert!(net(0.0).base(&hill).is_err());
        assert!((net(0.95).base(&hill).unwrap() - 10.025).abs() < 1e-9);
        let spots = net(0.0).mouths[0].spots(0.5);
        let before = net(0.0).mouths[0].before(4.0);
        assert!(before.iter().all(|p| p[0] < 0.0 && p[0] > -4.1 && p[1] >= 0.0 && p[1] < 4.8) && before.iter().any(|p| p[0] < -3.9 && p[1] > 4.4));
        assert!(spots.iter().any(|p| p[0] < -0.4 && p[1] > 5.1) && spots.iter().all(|p| p[0] > -0.6 && p[0] < 11.6));
    }
    #[test]
    fn the_ground_comes_to_the_stairs_when_a_little_is_missing() {
        let mouth = |x: f64, y: f64| Mouth { at: [x, y], z: 0.0, hole: vec![[x, y], [x + 8.0, y], [x + 8.0, y + 3.0], [x, y + 3.0]] };
        let net = |far: f64| Net { id: "n".into(), asked: vec![], mouths: vec![mouth(150.0, 150.0), mouth(150.0, 150.0 + far)], pieces: vec![] };
        // The land climbs with 3 % along y.
        let mut g = crate::ground::Ground::slope(90, 0.03);
        let ways = Ways { nets: vec![net(30.0)], ..Default::default() };
        assert!(ways.nets[0].base(&|p| g.at(p)).is_err());
        let ([fit, not], most) = ways.level_out(&mut g, &|_| 0.0, &|_| false);
        assert!(fit == 1 && not == 0 && most < 0.6, "{fit} {not} {most}");
        assert!(ways.nets[0].base(&|p| g.at(p)).is_ok());
        // Nothing far away moved, and nowhere it got steep.
        assert!((g.at([150.0, 60.0]) - 1.8).abs() < 1e-3);
        for y in 60..240 { assert!((g.at([152.0, y as f64 + 1.0]) - g.at([152.0, y as f64])).abs() < 0.07, "steep at {y}") }
        // A hill of 3 m is left alone.
        assert_eq!(Ways { nets: vec![net(100.0)], ..Default::default() }.level_out(&mut g, &|_| 0.0, &|_| false).0, [0, 0]);
    }
    #[test]
    fn a_net_goes_down_a_step_when_its_ceiling_looks_out_and_no_further() {
        let mouth = |x: f64| Mouth { at: [x, 0.0], z: 0.0, hole: vec![[x, 0.0], [x + 4.0, 0.0], [x + 4.0, 4.7], [x, 4.7]] };
        let net = |name: &str, z: f64| Net { id: "n".into(), asked: vec![], mouths: vec![mouth(0.0), mouth(20.0)], pieces: vec![(name.into(), [10.0, 0.0], z, [1.0, 0.0], [1.0, 1.0])] };
        let flat = |_: P| 10.0;
        // The shortest stair: its roof begins 3 m under the street and is 3.05 m high.
        assert!((net("GreyFlightIn2", -3.0).base(&flat).unwrap() - 9.95).abs() < 1e-6);
        assert!((net("GreyPassage", -4.5).base(&flat).unwrap() - 10.0).abs() < 1e-6);
        assert!(net("GreyPassage", -2.7).base(&flat).is_err());
        assert!((net("NamePassage", -1.2).base(&flat).unwrap() - 10.0).abs() < 1e-6);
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
        let net = |z: f64| Net { id: "n".into(), asked: vec![], mouths: vec![Mouth { at: [0.0, 0.0], z: 0.0, hole: vec![[0.0, -2.3], [11.0, -2.3], [11.0, 2.3], [0.0, 2.3]] }], pieces: vec![("SandPassage".into(), [20.0, 0.0], z, [1.0, 0.0], [1.0, 1.0])] };
        assert!(net(-4.5).base(&|_| 10.0).is_ok());
        assert!(net(-4.5).base(&|p| 10.0 - p[0] * 0.1).is_err());
        assert!(net(-2.7).base(&|_| 10.0).is_err());
    }
}
