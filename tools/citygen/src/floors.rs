//! Places with floors on several heights, terraces and long stairs, that come as one model: the ground stays under every floor and meets those one walks onto.
//! `mapdata/heroes/*-floors.json` says where the floors lie and which ways of OpenStreetMap the model takes the place of. The outlines come from the `floors.json` of the model; which of them are walked onto (`meets`) is marked by hand.
use crate::ground::{Ground, CELL};
use crate::osm::{Frame, P};
use serde_json::Value;

/// `up`: the height of the floor, `foot`: how far its walls go down, `meets`: one comes onto it from the ground beside it.
struct Floor { shape: Vec<P>, up: f64, foot: f64, meets: bool }
/// A way of the map that goes, whole or only north of a latitude and east of a longitude.
pub type Gone = (i64, Option<P>);
#[derive(Default)]
pub struct Floors { list: Vec<Floor>, pub gone: Vec<Gone> }

pub fn read<'a>(paths: impl Iterator<Item = &'a str>, f: &Frame) -> Floors {
    let mut all = Floors::default();
    for path in paths {
        let v: Value = serde_json::from_slice(&std::fs::read(path).expect(path)).expect(path);
        let zero = v["z"].as_f64().expect("z of the floors");
        for x in v["floors"].as_array().into_iter().flatten() {
            let shape = x["outline"].as_array().unwrap().iter().map(|p| f.to_m(p[0].as_f64().unwrap(), p[1].as_f64().unwrap())).collect();
            // Of a flight of stairs its lower end counts.
            let up = zero + x["down_to"].as_f64().or(x["up"].as_f64()).expect("up of a floor");
            all.list.push(Floor { shape, up, foot: x["foot"].as_f64().unwrap_or(2.8), meets: x["meets"].as_bool().unwrap_or(false) });
        }
        for x in v["gone"].as_array().into_iter().flatten() { all.gone.push((x["way"].as_i64().unwrap(), x["north_of"].as_f64().map(|n| [n, x["east_of"].as_f64().unwrap_or(0.0)]))) }
    }
    all
}

/// How far a spot is from a floor; 0 on it.
fn off(p: P, shape: &[P]) -> f64 {
    if crate::osm::inside(p, shape) { return 0.0 }
    (0..shape.len()).map(|a| crate::to_wall(p, shape[a], shape[(a + 1) % shape.len()])).fold(f64::MAX, f64::min)
}

/// The most and the least the ground may be at `far` metres from a floor of height `up`.
fn room(far: f64, up: f64, foot: f64) -> (f64, f64) {
    if far == 0.0 { return (up - 0.5, up - foot) }
    // One cell of the ground beside a floor still belongs to it: the ground between two of its dots is a straight line.
    let out = (far - CELL).max(0.0);
    // Above the floor it may rise only behind the next dot too, or the slope beside it shows inside at a corner.
    (up - 0.1 + (out - CELL * 0.5).max(0.0) * 0.5, up - foot - out * 0.6)
}

impl Floors {
    /// Streets beside a model move the ground once more after `lay`: what came up through a floor goes down again. Only inside the floors, or the street gets a dip.
    pub fn keep(&self, g: &mut Ground) -> (usize, f64) {
        let (mut spots, mut far) = (0, 0f64);
        for s in &self.list {
            let (lo, hi) = crate::osm::ends(&s.shape);
            for j in 0..g.ny { for i in 0..g.nx {
                let (k, p) = (j * g.nx + i, [g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL]);
                if (0..2).any(|a| p[a] < lo[a] || p[a] > hi[a]) || !crate::osm::inside(p, &s.shape) { continue }
                let down = g.z[k] as f64 - (s.up - 0.5);
                if down > 0.0 { g.z[k] = (s.up - 0.5) as f32; spots += 1; far = far.max(down) }
            } }
        }
        (spots, far)
    }

    /// Returns how many spots of the ground moved, and the most one did.
    pub fn lay(&self, g: &mut Ground) -> (usize, f64) {
        const REACH: f64 = 40.0;
        let was = g.z.clone();
        // First up to the walls and onto the edges one walks over, then down under every floor.
        for round in 0..3 {
            for s in &self.list {
                if round == 1 && !s.meets { continue }
                let (lo, hi) = crate::osm::ends(&s.shape);
                let cell = |v: f64, from: f64, n: usize| (((v - from) / CELL).max(0.0) as usize).min(n - 1);
                for j in cell(lo[1] - REACH, g.y0, g.ny)..=cell(hi[1] + REACH, g.y0, g.ny) { for i in cell(lo[0] - REACH, g.x0, g.nx)..=cell(hi[0] + REACH, g.x0, g.nx) {
                    let (k, p) = (j * g.nx + i, [g.x0 + i as f64 * CELL, g.y0 + j as f64 * CELL]);
                    if g.sea[k] { continue }
                    let far = off(p, &s.shape);
                    if far > REACH { continue }
                    let (most, least) = room(far, s.up, s.foot);
                    let z = g.z[k] as f64;
                    g.z[k] = match round {
                        0 => z.max(least),
                        1 => { let t = (1.0 - (far - CELL).max(0.0) / 15.0).clamp(0.0, 1.0); z + (s.up - 0.1 - z) * t * t * (3.0 - 2.0 * t) }
                        _ => z.min(most),
                    } as f32;
                } }
            }
        }
        let moved: Vec<f64> = was.iter().zip(&g.z).map(|(a, b)| (a - b).abs() as f64).filter(|d| *d > 0.05).collect();
        (moved.len(), moved.into_iter().fold(0.0, f64::max))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_ground_stays_under_a_floor_and_reaches_its_walls() {
        let (most, least) = room(0.0, 66.0, 9.3);
        assert!(most < 66.0 && least > 56.0 && least < most);
        // Beside it no higher than the floor, and no lower than where its walls end.
        let (most, least) = room(3.0, 66.0, 9.3);
        assert!(most < 66.0 && least >= 56.6);
        // Far off anything goes.
        let (most, least) = room(40.0, 66.0, 9.3);
        assert!(most > 80.0 && least < 40.0);
    }
}
