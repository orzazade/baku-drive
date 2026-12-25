//! The airport: runways, taxiways, aprons and car parks as flat asphalt with their lines, and cars on the car parks. Where they lie says the map; how wide a
//! runway and a taxiway are too, or the usual size of a big airport. The lines are the usual ones of every airport, none was read from a photo.
use crate::{chance, dist, drape_by, ground::Ground, kit::Piece, mix, osm::{self, Air, Map, P}, surface::{poly, rings, Skin}, things::{Kinds, Taken}, to_wall, Net, Tiles, LINES, LINE_UP};

/// The terminals: their models are made elsewhere. Until one stands in a `places.json` with this number in `replaces`, its ground stays empty.
/// Terminal 1 with its six bridges, Terminal 2.
pub const COMING: [i64; 8] = [372129341, 637637410, 637637411, 637637412, 637637413, 637637415, 637637416, 19352764];
/// The road before Terminal 1, where people get out.
pub const DOOR: (f64, f64) = (40.46466, 50.05240);

const WHITE: [f32; 3] = [0.72, 0.72, 0.68];
const YELLOW: [f32; 3] = [0.62, 0.36, 0.03];
/// A place on a car park: its length and its width.
const BAY: (f64, f64) = (5.0, 2.5);

/// A line as wide as it is, in pieces that overlap a little, with round joints.
fn strip(l: &[P], half: f64) -> Vec<Vec<P>> {
    let mut all = vec![];
    for (k, w) in l.windows(2).enumerate() {
        let d = dist(w[0], w[1]);
        if d < 0.05 { continue }
        let o = [-(w[1][1] - w[0][1]) / d * half, (w[1][0] - w[0][0]) / d * half];
        all.push(vec![[w[0][0] - o[0], w[0][1] - o[1]], [w[1][0] - o[0], w[1][1] - o[1]], [w[1][0] + o[0], w[1][1] + o[1]], [w[0][0] + o[0], w[0][1] + o[1]]]);
        if k > 0 { all.push((0..20).map(|i| { let a = i as f64 / 20.0 * std::f64::consts::TAU; [w[0][0] + half * a.cos(), w[0][1] + half * a.sin()] }).collect()) }
    }
    all
}
fn half(a: &Air) -> f64 { a.width.unwrap_or(match a.kind.as_str() { "runway" => 45.0, "taxiway" => 23.0, _ => 16.0 }) / 2.0 }

/// Everything planes roll on, as flat shapes.
pub fn fields(m: &Map) -> Vec<Vec<P>> {
    m.air.iter().flat_map(|a| match a.kind.as_str() { "apron" => vec![a.line.clone()], "runway" | "taxiway" | "taxilane" => strip(&a.line, half(a)), _ => vec![] }).collect()
}
/// Lays them, and the car parks, as open asphalt.
pub fn lay(skin: &mut Skin, m: &Map) {
    for r in fields(m).iter().chain(&m.parks) { skin.road.add(poly(r, &[])); skin.open.add(poly(r, &[])) }
}

/// The strokes of a number, on a field 3 wide and 9 high.
fn strokes(c: char) -> &'static [[f64; 4]] {
    match c {
        '0' => &[[0.0, 0.0, 3.0, 0.0], [3.0, 0.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0], [0.0, 9.0, 0.0, 0.0]],
        '1' => &[[1.5, 0.0, 1.5, 9.0], [1.5, 9.0, 0.4, 7.4]],
        '2' => &[[3.0, 0.0, 0.0, 0.0], [0.0, 0.0, 3.0, 6.0], [3.0, 6.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0]],
        '3' => &[[0.0, 0.0, 3.0, 0.0], [3.0, 0.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0], [0.8, 4.8, 3.0, 4.8]],
        '4' => &[[2.2, 0.0, 2.2, 9.0], [2.2, 9.0, 0.0, 3.0], [0.0, 3.0, 3.2, 3.0]],
        '5' => &[[0.0, 0.0, 3.0, 0.0], [3.0, 0.0, 3.0, 5.2], [3.0, 5.2, 0.0, 5.2], [0.0, 5.2, 0.0, 9.0], [0.0, 9.0, 3.0, 9.0]],
        '6' => &[[0.0, 0.0, 3.0, 0.0], [3.0, 0.0, 3.0, 5.0], [3.0, 5.0, 0.0, 5.0], [0.0, 0.0, 0.0, 9.0], [0.0, 9.0, 3.0, 9.0]],
        '7' => &[[0.8, 0.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0]],
        '8' => &[[0.0, 0.0, 3.0, 0.0], [3.0, 0.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0], [0.0, 9.0, 0.0, 0.0], [0.0, 4.6, 3.0, 4.6]],
        _ => &[[3.0, 0.0, 3.0, 9.0], [3.0, 9.0, 0.0, 9.0], [0.0, 9.0, 0.0, 4.0], [0.0, 4.0, 3.0, 4.0]],
    }
}
/// The number a pilot reads who lands that way, `18` from north to south: of the two in the name the one that is nearer.
fn number(name: &str, u: P) -> Option<String> {
    let deg = u[0].atan2(u[1]).to_degrees().rem_euclid(360.0);
    name.split('/').filter_map(|n| n.trim().parse::<f64>().ok()).min_by(|a, b| { let off = |v: f64| { let d = (v * 10.0 - deg).abs() % 360.0; d.min(360.0 - d) }; off(*a).total_cmp(&off(*b)) }).map(|n| format!("{n:02}"))
}

pub struct Pen<'a> { pub t: &'a mut Tiles, pub g: &'a Ground, pub metres: f64 }
impl Pen<'_> {
    /// A painted bar. What does not lie on the map is left out.
    fn bar(&mut self, a: P, b: P, wide: f64, colour: [f32; 3]) {
        let long = dist(a, b);
        let n = (long / 20.0).ceil().max(1.0) as usize;
        for k in 0..n {
            let (p, q) = (mix(a, b, k as f64 / n as f64), mix(a, b, (k + 1) as f64 / n as f64));
            if long < 0.05 || !self.g.holds(p, 2.0) || !self.g.holds(q, 2.0) { continue }
            let o = [-(b[1] - a[1]) / long * wide / 2.0, (b[0] - a[0]) / long * wide / 2.0];
            let to = self.t.of(mix(p, q, 0.5), LINES);
            drape_by(to, self.g, &[[p[0] - o[0], p[1] - o[1]], [q[0] - o[0], q[1] - o[1]], [q[0] + o[0], q[1] + o[1]], [p[0] + o[0], p[1] + o[1]]], &|_| LINE_UP, false);
            to.paint(colour);
            self.metres += long / n as f64;
        }
    }
    fn runway(&mut self, a: &Air) {
        let (h, (from, to)) = (half(a), (a.line[0], a.line[a.line.len() - 1]));
        let long = dist(from, to);
        let u = [(to[0] - from[0]) / long, (to[1] - from[1]) / long];
        let at = |s: f64, o: f64| [from[0] + u[0] * s - u[1] * o, from[1] + u[1] * s + u[0] * o];
        for side in [-1.0, 1.0] { self.bar(at(0.0, side * (h - 1.2)), at(long, side * (h - 1.2)), 0.9, WHITE) }
        // Along the middle 30 m of paint and 20 m without.
        let mut s = 72.0;
        while s + 30.0 < long - 72.0 { self.bar(at(s, 0.0), at(s + 30.0, 0.0), 0.9, WHITE); s += 50.0 }
        for back in [false, true] {
            let spot = |s: f64, o: f64| if back { at(long - s, -o) } else { at(s, o) };
            let way = if back { [-u[0], -u[1]] } else { u };
            // The bars at the beginning: twelve on 45 m, sixteen on 60 m.
            let bars = if h > 28.0 { 8 } else if h > 20.0 { 6 } else { 4 };
            for k in 0..bars { for side in [-1.0, 1.0] { let o = side * (2.7 + 3.6 * k as f64 * (h - 4.5) / (3.6 * (bars as f64 - 0.25) + 1.0)); self.bar(spot(6.0, o), spot(36.0, o), 1.8, WHITE) } }
            if let Some(n) = number(&a.name, way) {
                for (k, c) in n.chars().enumerate() { for l in strokes(c) {
                    // Read by who comes in: up is ahead, the first figure stands on the left.
                    let q = |x: f64, y: f64| spot(48.0 + y * 1.6, (1 - k as i32 * 2) as f64 * 4.2 + 2.4 - x * 1.6);
                    self.bar(q(l[0], l[1]), q(l[2], l[3]), 1.3, WHITE);
                } }
            }
            // Where the wheels should touch.
            if long > 2400.0 {
                for side in [-1.0, 1.0] { self.bar(spot(400.0, side * 14.0), spot(460.0, side * 14.0), 8.0, WHITE); for s in [150.0, 300.0, 600.0, 750.0] { for k in 0..if s < 200.0 { 3 } else if s < 700.0 { 2 } else { 1 } { let o = side * (10.0 + 3.3 * k as f64); self.bar(spot(s, o), spot(s + 22.5, o), 1.8, WHITE) } } }
            }
        }
    }
    /// The lines of the airfield.
    pub fn airfield(&mut self, m: &Map) {
        for a in &m.air { match a.kind.as_str() {
            "runway" if a.line.len() > 1 => self.runway(a),
            "taxiway" | "taxilane" | "parking_position" => for w in a.line.windows(2) { self.bar(w[0], w[1], 0.3, YELLOW) },
            _ => (),
        } }
    }
}

/// The places of a car park: the middle of each and the way out of it. Along the lanes the map has in it, or, where it has none, along lanes of our own.
fn bays(ring: &[P], roads: &[(P, P, f64)]) -> Vec<(P, P)> {
    let (lo, hi) = osm::ends(ring);
    let near: Vec<&(P, P, f64)> = roads.iter().filter(|s| s.0[0].max(s.1[0]) > lo[0] - 9.0 && s.0[0].min(s.1[0]) < hi[0] + 9.0 && s.0[1].max(s.1[1]) > lo[1] - 9.0 && s.0[1].min(s.1[1]) < hi[1] + 9.0).collect();
    let mut lanes: Vec<(P, P, f64)> = near.iter().filter(|s| osm::inside(mix(s.0, s.1, 0.5), ring)).map(|s| **s).collect();
    if lanes.is_empty() {
        let k = (0..ring.len()).max_by(|a, b| { let long = |k: usize| dist(ring[k], ring[(k + 1) % ring.len()]); long(*a).total_cmp(&long(*b)) }).unwrap();
        let (a, b) = (ring[k], ring[(k + 1) % ring.len()]);
        let d = dist(a, b).max(1e-6);
        let (u, inward) = ([(b[0] - a[0]) / d, (b[1] - a[1]) / d], if osm::area(ring) > 0.0 { 1.0 } else { -1.0 });
        let across = |p: P| (-(p[0] - a[0]) * u[1] + (p[1] - a[1]) * u[0]) * inward;
        let along = |p: P| (p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1];
        let (deep, from, to) = ring.iter().fold((0.0, f64::MAX, f64::MIN), |e: (f64, f64, f64), p| (e.0.max(across(*p)), e.1.min(along(*p)), e.2.max(along(*p))));
        let mut o = 8.6;
        while o < deep - 3.0 {
            let q = |s: f64| [a[0] + u[0] * s - u[1] * o * inward, a[1] + u[1] * s + u[0] * o * inward];
            // In short pieces, as the map has them: the ends of a crooked place stay free.
            lanes.push((q(from), q(to), 3.0));
            o += 17.2;
        }
    }
    let mut out: Vec<(P, P)> = vec![];
    let mut taken = Taken::default();
    for (a, b, half) in &lanes {
        let d = dist(*a, *b);
        let n = (d / BAY.1).floor() as usize;
        if n == 0 { continue }
        let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
        for k in 0..n { for side in [-1.0, 1.0] {
            let (s, o) = ((d - n as f64 * BAY.1) / 2.0 + (k as f64 + 0.5) * BAY.1, side * (half.max(2.6) + 0.3 + BAY.0 / 2.0));
            let c = [a[0] + u[0] * s - u[1] * o, a[1] + u[1] * s + u[0] * o];
            let way = [u[1] * side, -u[0] * side];
            let spot = |x: f64, y: f64| [c[0] + way[0] * x - way[1] * y, c[1] + way[1] * x + way[0] * y];
            let body = [(-2.4, -1.2), (-2.4, 1.2), (2.4, -1.2), (2.4, 1.2), (0.0, 0.0)].map(|(x, y)| spot(x, y));
            if !body.iter().all(|p| osm::inside(*p, ring) && near.iter().all(|s| to_wall(*p, s.0, s.1) > s.2 - 0.05)) { continue }
            if ![-1.25, 1.25].iter().all(|x| taken.free(spot(*x, 0.0), 1.15)) { continue }
            for x in [-1.25, 1.25] { taken.add(spot(x, 0.0), 1.15) }
            out.push((c, way));
        } }
    }
    out
}

/// White lines between the places of the car parks, and cars on some of them. Gives the cars and how many places there are.
pub fn park(pen: &mut Pen, m: &Map, net: &Net, skin: &Skin, standing: &mut Taken, kinds: &Kinds) -> (Vec<Piece>, usize) {
    let roads: Vec<(P, P, f64)> = m.roads.iter().zip(&net.roads).filter(|(r, _)| r.level == 0).flat_map(|(r, l)| l.windows(2).map(|s| (net.p[s[0]], net.p[s[1]], r.width / 2.0)).collect::<Vec<_>>()).collect();
    let (mut cars, mut n) = (vec![], 0);
    for ring in m.parks.iter().filter(|r| r.len() > 2) {
        // The net has a point every 5 m: places are counted along whole lanes, not along each of its steps.
        for (c, way) in bays(ring, &whole(&roads)) {
            if !pen.g.holds(c, 4.0) || skin.house.near([c[0] - 3.0, c[1] - 3.0], [c[0] + 3.0, c[1] + 3.0]).iter().any(|s| { let r = &rings(s)[0]; osm::inside(c, r) || (0..r.len()).any(|i| to_wall(c, r[i], r[(i + 1) % r.len()]) < 2.6) }) { continue }
            n += 1;
            let spot = |x: f64, y: f64| [c[0] + way[0] * x - way[1] * y, c[1] + way[1] * x + way[0] * y];
            for y in [-1.25, 1.25] { pen.bar(spot(-2.5, y), spot(2.5, y), 0.12, WHITE) }
            if chance(c, 97) > 0.45 || !standing.free(c, 1.2) { continue }
            let nose = if chance(c, 98) < 0.6 { [-way[0], -way[1]] } else { way };
            standing.add(c, 1.2);
            cars.push(kinds.one(c, nose, &|p| pen.g.at(p)));
        }
    }
    (cars, n)
}
/// Steps of a street that run on straight, as one.
fn whole(steps: &[(P, P, f64)]) -> Vec<(P, P, f64)> {
    let mut all: Vec<(P, P, f64)> = vec![];
    for s in steps {
        if let Some(l) = all.last_mut() {
            let (a, b) = ([l.1[0] - l.0[0], l.1[1] - l.0[1]], [s.1[0] - s.0[0], s.1[1] - s.0[1]]);
            let (d, e) = (a[0].hypot(a[1]).max(1e-9), b[0].hypot(b[1]).max(1e-9));
            if l.1 == s.0 && l.2 == s.2 && (a[0] * b[0] + a[1] * b[1]) / d / e > 0.9995 { l.1 = s.1; continue }
        }
        all.push(*s);
    }
    all
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn a_runway_has_the_right_number_at_each_end() {
        assert_eq!(number("16/34", [0.23, -0.97]).as_deref(), Some("16"));
        assert_eq!(number("16/34", [-0.23, 0.97]).as_deref(), Some("34"));
        assert_eq!(number("08/26", [1.0, 0.1]).as_deref(), Some("08"));
        assert_eq!(number("", [1.0, 0.0]), None);
    }
    #[test]
    fn places_on_a_car_park_lie_beside_its_lane_and_apart() {
        let ring = [[0.0, 0.0], [60.0, 0.0], [60.0, 17.0], [0.0, 17.0]];
        for lanes in [vec![([-10.0, 8.5], [70.0, 8.5], 2.3)], vec![]] {
            let all = bays(&ring, &lanes);
            assert!((40..=48).contains(&all.len()), "{}", all.len());
            for (i, (c, way)) in all.iter().enumerate() {
                assert!(osm::inside(*c, &ring) && (c[1] - 8.5).abs() > 4.0 && way[1] * (8.5 - c[1]) > 0.0);
                for (d, _) in &all[..i] { assert!(dist(*c, *d) > 2.4) }
            }
        }
    }
}
