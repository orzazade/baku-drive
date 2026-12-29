//! What the tunnels have to keep away from: the ground, the roads below it and the ways for people.
use crate::plan::{dist, P};
use serde_json::Value;
use std::collections::HashMap;

/// Metres on the map of the city, the same numbers as in osm.rs.
pub fn to_m(lat: f64, lon: f64) -> P {
    let l = 40.37f64.to_radians();
    [(lon - 49.8425) * (111412.84 * l.cos() - 93.5 * (3.0 * l).cos()), (lat - 40.37) * (111132.954 - 559.822 * (2.0 * l).cos() + 1.175 * (4.0 * l).cos())]
}

pub struct World { lo: P, step: f64, cols: usize, h: Vec<f32>, /// Floors under the ground: place and height.
    pub low: Vec<(P, f64)>, grid: HashMap<(i64, i64), Vec<usize>> }

impl World {
    pub fn read(city: &str, repo: &str) -> World {
        let load = |f: String| -> Value { serde_json::from_slice(&std::fs::read(&f).unwrap_or_else(|e| panic!("{f}: {e}"))).unwrap_or_else(|e| panic!("{f}: {e}")) };
        let raw: Vec<f32> = std::fs::read(format!("{city}/ground.bin")).expect("ground.bin").chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect();
        let mut w = World { lo: [raw[0] as f64, raw[1] as f64], step: raw[2] as f64, cols: raw[3] as usize, h: raw[4..].to_vec(), low: vec![], grid: HashMap::new() };
        // Roads in a tunnel: city.json has the heights, roads.json in the same order says which they are.
        let (info, roads) = (load(format!("{city}/city.json")), load(format!("{city}/roads.json")));
        let (streets, roads) = (info["streets"].as_array().expect("streets"), roads.as_array().expect("roads"));
        assert_eq!(streets.len(), roads.len(), "city.json and roads.json are of two different runs");
        for (s, r) in streets.iter().zip(roads) {
            if r["level"].as_i64().unwrap_or(0) >= 0 { continue }
            let half = r["width"].as_f64().unwrap_or(7.0) / 2.0;
            let line: Vec<[f64; 3]> = s["line"].as_array().unwrap().iter().map(|p| [0, 1, 2].map(|k| p[k].as_f64().unwrap())).collect();
            for q in line.windows(2) {
                let l = dist([q[0][0], q[0][1]], [q[1][0], q[1][1]]).max(0.01);
                let side = [-(q[1][1] - q[0][1]) / l, (q[1][0] - q[0][0]) / l];
                for k in [-half, 0.0, half] { w.low.push(([q[0][0] + side[0] * k, q[0][1] + side[1] * k], q[0][2])) }
            }
        }
        let nets = load(format!("{repo}/underpass/places.json"));
        let nets: Vec<&Value> = match &nets { Value::Array(a) => a.iter().collect(), o => o["nets"].as_array().map(|a| a.iter().collect()).unwrap_or_else(|| o.as_object().unwrap().values().collect()) };
        for n in nets {
            let o = to_m(n["lat"].as_f64().expect("lat"), n["lon"].as_f64().expect("lon"));
            let at = |v: &Value, k: usize| [o[0] + v[k].as_f64().unwrap(), o[1] + v[k + 1].as_f64().unwrap()];
            let rise: Vec<f64> = n["mouths"].as_array().unwrap().iter().map(|m| w.ground(at(&m["at"], 0)) - m["z"].as_f64().unwrap_or(0.0)).collect();
            if rise.is_empty() { continue }
            let base = rise.iter().sum::<f64>() / rise.len() as f64;
            for p in n["pieces"].as_array().unwrap() { let z = p[3].as_f64().unwrap(); if z < -1.0 { let q = at(p, 1); for d in [[0.0, 0.0], [2.5, 0.0], [-2.5, 0.0], [0.0, 2.5], [0.0, -2.5]] { w.low.push(([q[0] + d[0], q[1] + d[1]], base + z)) } } }
        }
        for (k, l) in w.low.iter().enumerate() { w.grid.entry(cell(l.0)).or_default().push(k) }
        w
    }
    /// Whether the game has ground there.
    pub fn has(&self, p: P) -> bool {
        let far = [(self.cols - 1) as f64 * self.step, (self.h.len() / self.cols - 1) as f64 * self.step];
        (0..2).all(|k| p[k] > self.lo[k] && p[k] < self.lo[k] + far[k])
    }
    /// Past the edge the ground goes on as it was there.
    pub fn ground(&self, p: P) -> f64 {
        let rows = self.h.len() / self.cols;
        let (u, v) = (((p[0] - self.lo[0]) / self.step).clamp(0.0, self.cols as f64 - 1.001), ((p[1] - self.lo[1]) / self.step).clamp(0.0, rows as f64 - 1.001));
        let (i, j) = (u as usize, v as usize);
        let (s, t) = (u - i as f64, v - j as f64);
        let h = |i: usize, j: usize| self.h[j * self.cols + i] as f64;
        (h(i, j) * (1.0 - s) + h(i + 1, j) * s) * (1.0 - t) + (h(i, j + 1) * (1.0 - s) + h(i + 1, j + 1) * s) * t
    }
    pub fn low_near(&self, p: P, r: f64) -> Vec<f64> {
        let (a, b) = (cell([p[0] - r, p[1] - r]), cell([p[0] + r, p[1] + r]));
        (a.0..=b.0).flat_map(|i| (a.1..=b.1).map(move |j| (i, j))).filter_map(|c| self.grid.get(&c)).flatten().filter(|&&k| dist(self.low[k].0, p) < r).map(|&k| self.low[k].1).collect()
    }
}
fn cell(p: P) -> (i64, i64) { ((p[0] / 25.0).floor() as i64, (p[1] / 25.0).floor() as i64) }
