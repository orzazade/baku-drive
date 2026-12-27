//! What stands on roofs, along the old city wall and at the water's edge.
use crate::ground::Ground;
use crate::kit::Piece;
use crate::osm::{self, P};
use crate::surface::rings;
use crate::{chance, dist, mix, to_wall};

/// Points a piece of 1 along a wall, with its front to `out`.
pub fn along(part: &'static str, at: [f64; 3], out: P, size: [f64; 3]) -> Piece {
    // Right of someone who looks at the front: see the note on turns in kit.rs.
    let right = [-out[1], out[0]];
    Piece { part, at, turn: (-right[1]).atan2(right[0]).to_degrees(), pitch: 0.0, roll: 0.0, size, colour: [1.0; 3] }
}

/// Everything the roof kit has: name, width, depth, and how often in low yards, soviet blocks, old and Stalin houses, towers, glass houses.
const THINGS: [(&str, f64, f64, [f64; 5]); 12] = [
    ("RoofTank", 1.3, 1.4, [8., 5., 2., 0., 0.]), ("RoofTankPair", 2.7, 1.4, [4., 3., 1., 0., 0.]), ("RoofStairHut", 3.0, 2.5, [1., 8., 6., 7., 3.]), ("RoofDish", 1.3, 1.1, [7., 7., 4., 2., 0.]),
    ("RoofDishGroup", 3.1, 0.8, [4., 6., 2., 1., 0.]), ("RoofAntenna", 2.1, 2.1, [8., 6., 3., 1., 0.]), ("RoofCoolerBig", 2.1, 1.0, [1., 3., 4., 9., 10.]), ("RoofVents", 2.4, 0.5, [2., 6., 4., 6., 7.]),
    ("RoofChimney", 1.3, 1.0, [8., 3., 7., 0., 0.]), ("RoofSolar", 2.1, 1.8, [2., 1., 0., 1., 0.]), ("RoofPigeons", 2.3, 1.4, [4., 2., 1., 0., 0.]), ("RoofWashingRoof", 4.1, 1.2, [6., 3., 1., 0., 0.])];

/// Tin roofs on houses that are a plain box, tanks, dishes and stair huts on flat ones. `top` is the height of the roof.
pub fn roof(out: &mut Vec<Piece>, shape: &geo::Polygon<f64>, top: f64, kit: &str) {
    let r = &rings(shape)[0];
    let area = osm::area(r).abs();
    let kind = match kit { "Yard" | "OldCity" => 0, "Soviet5" | "Soviet9" => 1, "Bays" | "Stalin" => 2, "Tower" => 3, _ => 4 };
    // The box around the house, along its longest wall.
    let Some(i) = (0..r.len()).max_by(|a, b| dist(r[*a], r[(a + 1) % r.len()]).total_cmp(&dist(r[*b], r[(b + 1) % r.len()]))) else { return };
    let (a, b) = (r[i], r[(i + 1) % r.len()]);
    let l = dist(a, b);
    let u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
    let v = [-u[1], u[0]];
    let flat = |p: &P| [(p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1], (p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]];
    let (lo, hi) = osm::ends(&r.iter().map(flat).collect::<Vec<_>>());
    let (wide, deep) = (hi[0] - lo[0], hi[1] - lo[1]);
    let luck = |k: u64| chance(r[0], 200 + k);
    let spot = |x: f64, y: f64| [a[0] + u[0] * x + v[0] * y, a[1] + u[1] * x + v[1] * y];
    let boxy = area / (wide * deep) > 0.88;
    if boxy && kind != 4 && deep > 4.0 && deep < 19.0 && wide < 60.0 && luck(1) < if kit == "OldCity" { 0.30 } else { [0.62, 0.30, 0.55, 0.0, 0.0][kind] } {
        let m = spot((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0);
        // Photos from above show the Old City flat and pale, with grey tin, a few red roofs and hardly a blue one.
        let part = match luck(2) * if kit == "OldCity" { 0.88 } else { 1.0 } { x if x < if kit == "OldCity" { 0.66 } else { 0.50 } => "RoofTinRoofGrey", x if x < 0.85 => "RoofTinRoof", _ => "RoofTinRoofBlue" };
        // The model is 10 m wide, 1.65 m high and 8 m deep, its foot is the edge of the roof.
        out.push(along(part, [m[0], m[1], top], v, [(wide + 0.7) / 10.0, (deep + 0.7) / 8.0, (deep / 8.0).clamp(0.6, 1.7)]));
        return;
    }
    let all: f64 = THINGS.iter().map(|t| t.3[kind]).sum();
    let n = (area / [70.0, 110.0, 130.0, 120.0, 160.0][kind]).round().clamp(if area > 45.0 { 1.0 } else { 0.0 }, 9.0) as u64;
    let mut had: Vec<P> = vec![];
    for k in 0..n { for turn in 0..5 {
        let p = spot(lo[0] + wide * luck(10 + k * 40 + turn * 2), lo[1] + deep * luck(11 + k * 40 + turn * 2));
        let mut x = luck(12 + k * 40) * all;
        let t = THINGS.iter().find(|t| { x -= t.3[kind]; x <= 0.0 }).unwrap_or(&THINGS[0]);
        let room = t.1.max(t.2) / 2.0 + 0.5;
        if !osm::inside(p, r) || (0..r.len()).any(|i| to_wall(p, r[i], r[(i + 1) % r.len()]) < room) || had.iter().any(|q| dist(*q, p) < room + 2.0) { continue }
        had.push(p);
        let s = if luck(13 + k * 40) < 0.5 { v } else { [-v[0], -v[1]] };
        out.push(along(t.0, [p[0], p[1], top], s, [1.0; 3]));
        break;
    } }
}

/// The wall around the Old City, from pieces of 4 m. Only its outer side gets them: they are as thick as the wall itself.
pub fn old_wall(out: &mut Vec<Piece>, g: &Ground, shape: &geo::Polygon<f64>, town: P) {
    let r = &rings(shape)[0];
    let ccw = osm::area(r) > 0.0;
    for i in 0..r.len() {
        let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
        if !ccw { std::mem::swap(&mut a, &mut b) }
        let d = dist(a, b);
        let face = [(b[1] - a[1]) / d, -(b[0] - a[0]) / d];
        let m = mix(a, b, 0.5);
        if d < 2.0 || (m[0] - town[0]) * face[0] + (m[1] - town[1]) * face[1] < 0.0 { continue }
        let n = (d / 4.0).round().max(1.0);
        for k in 0..n as usize {
            let p = mix(a, b, (k as f64 + 0.5) / n);
            let part = match chance(p, 220) { x if x < 0.45 => "WallRun", x if x < 0.8 => "WallRunB", _ => "WallRunC" };
            // Its zero is the middle of the foot, so it steps back by half its thickness.
            let q = [p[0] - face[0] * 0.75, p[1] - face[1] * 0.75];
            out.push(along(part, [q[0], q[1], g.at(p)], face, [d / n / 4.0, 1.0, 1.06]));
        }
    }
}

/// Rail and quay wall along the water, benches and planters behind them.
pub fn shore(out: &mut Vec<Piece>, g: &Ground, coast: &[Vec<P>], free: &dyn Fn(P) -> bool) -> f64 {
    let mut long = 0.0;
    for line in coast {
        // The coast in even steps of 2 m, one length of rail.
        let mut p: Vec<P> = vec![];
        let mut left = 0.0;
        for s in line.windows(2) {
            let d = dist(s[0], s[1]);
            let mut x = left;
            while x < d { p.push(mix(s[0], s[1], x / d)); x += 2.0 }
            left = x - d;
        }
        for (k, s) in p.windows(2).enumerate() {
            let m = mix(s[0], s[1], 0.5);
            let l = dist(s[0], s[1]);
            if l < 0.5 { continue }
            // Water lies to the right of a coast line in OpenStreetMap.
            let sea = [(s[1][1] - s[0][1]) / l, -(s[1][0] - s[0][0]) / l];
            let at = |away: f64| [m[0] - sea[0] * away, m[1] - sea[1] * away];
            if !g.holds(m, 3.0) || !g.is_sea([m[0] + sea[0] * 6.0, m[1] + sea[1] * 6.0]) || g.is_sea(at(7.0)) { continue }
            let z = g.at(at(3.0)).max(g.sea_level + 1.2);
            if !free(at(0.6)) { continue }
            let q = at(0.35);
            out.push(along("SeaRail", [q[0], q[1], z], sea, [l / 2.0, 1.0, 1.0]));
            if k % 2 == 0 { let q = [s[1][0], s[1][1]]; out.push(along("SeaWall", [q[0], q[1], z], sea, [1.02, 1.0, 1.0])) }
            long += l;
            let b = at(3.4);
            if k % 9 == 4 && free(b) && !g.is_sea(b) { out.push(along("BenchLong", [b[0], b[1], g.at(b) + crate::surface::KERB], sea, [1.0; 3])) }
            let b = at(6.0);
            if k % 18 == 0 && free(b) && !g.is_sea(b) { out.push(along("PalmPlanter", [b[0], b[1], g.at(b) + crate::surface::KERB], sea, [1.0; 3])) }
        }
    }
    long
}
