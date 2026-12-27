//! The houses of the map, as the map tool wrote them, and quick questions about their walls.
use crate::Res;
use serde_json::Value;
use std::{collections::HashMap, path::Path};

pub type P = [f64; 2];
/// The same corners of the map as in the map tool.
const BOX: [f64; 4] = [40.355, 49.820, 40.385, 49.865];
const CELL: f64 = 20.0;

pub fn dist(a: P, b: P) -> f64 { (a[0] - b[0]).hypot(a[1] - b[1]) }
pub fn mix(a: P, b: P, t: f64) -> P { [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] }

fn scale() -> P {
    let l = ((BOX[0] + BOX[2]) / 2.0).to_radians();
    [111412.84 * l.cos() - 93.5 * (3.0 * l).cos(), 111132.954 - 559.822 * (2.0 * l).cos() + 1.175 * (4.0 * l).cos()]
}
/// From degrees to metres east and north of the middle of the map.
pub fn to_m(lat: f64, lon: f64) -> P { let k = scale(); [(lon - (BOX[1] + BOX[3]) / 2.0) * k[0], (lat - (BOX[0] + BOX[2]) / 2.0) * k[1]] }
/// And back: latitude, longitude.
pub fn to_deg(p: P) -> P { let k = scale(); [p[1] / k[1] + (BOX[0] + BOX[2]) / 2.0, p[0] / k[0] + (BOX[1] + BOX[3]) / 2.0] }

pub struct House { pub id: i64, pub kit: String, pub base: f64, pub top: f64, pub rings: Vec<Vec<P>>, pub walls: Vec<(P, P)>, pub nth: Vec<usize> }
pub struct Edge { pub a: P, pub b: P, pub house: usize }
pub struct City { pub houses: Vec<House>, pub edges: Vec<Edge>, grid: HashMap<(i32, i32), Vec<u32>>, ground: Vec<f32>, wide: usize, step: f64, from: P }

/// The numbers of these walls when `old` ones have theirs already.
fn names(walls: &[(P, P)], old: &[(usize, P, P)]) -> Vec<usize> {
    let mut free = old.iter().map(|o| o.0 + 1).max().unwrap_or(0);
    walls.iter().map(|w| old.iter().find(|o| dist(o.1, w.0) < 0.3 && dist(o.2, w.1) < 0.3).map_or_else(|| { free += 1; free - 1 }, |o| o.0)).collect()
}

fn cell(p: P) -> (i32, i32) { ((p[0] / CELL).floor() as i32, (p[1] / CELL).floor() as i32) }

impl City {
    /// `folder` holds houses.json and ground.bin.
    pub fn read(folder: &Path) -> Res<City> {
        let doc: Value = serde_json::from_slice(&std::fs::read(folder.join("houses.json"))?)?;
        let num = |v: &Value| v.as_f64().unwrap_or(0.0);
        let mut houses: Vec<House> = doc.as_array().ok_or("houses.json is not a list")?.iter().map(|h| House {
            id: h["id"].as_i64().unwrap_or(0), kit: h["kit"].as_str().unwrap_or("").into(), base: num(&h["base"]), top: num(&h["top"]),
            rings: h["rings"].as_array().into_iter().flatten().map(|r| r.as_array().into_iter().flatten().map(|p| [num(&p[0]), num(&p[1])]).collect()).collect(),
            walls: h["walls"].as_array().into_iter().flatten().map(|w| ([num(&w[0]), num(&w[1])], [num(&w[2]), num(&w[3])])).collect(),
            nth: vec![],
        }).collect();
        for h in &mut houses { h.nth = (0..h.walls.len()).collect() }
        let mut edges = vec![];
        for (k, h) in houses.iter().enumerate() { for r in &h.rings { for i in 0..r.len() {
            let (a, b) = (r[i], r[(i + 1) % r.len()]);
            if dist(a, b) > 0.05 { edges.push(Edge { a, b, house: k }) }
        } } }
        let mut grid: HashMap<(i32, i32), Vec<u32>> = HashMap::new();
        for (k, e) in edges.iter().enumerate() {
            let (lo, hi) = (cell([e.a[0].min(e.b[0]), e.a[1].min(e.b[1])]), cell([e.a[0].max(e.b[0]), e.a[1].max(e.b[1])]));
            for x in lo.0..=hi.0 { for y in lo.1..=hi.1 { grid.entry((x, y)).or_default().push(k as u32) } }
        }
        let raw = std::fs::read(folder.join("ground.bin"))?;
        let f: Vec<f32> = raw.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect();
        Ok(City { houses, edges, grid, wide: f[3] as usize, step: f[2] as f64, from: [f[0] as f64, f[1] as f64], ground: f[4..].to_vec() })
    }
    /// The number in `c<house>_<number>` is for ever: a wall that stands in the lists of `folder` (mapdata/fronts) keeps its own, a new one gets the next free number.
    /// The place in today's row of walls changes whenever a street, a height or a neighbour does, and then a reading would lie on another wall.
    pub fn keep_names(&mut self, folder: &Path) -> Res<()> {
        let mut had: HashMap<i64, Vec<(usize, P, P)>> = HashMap::new();
        for file in ["sheets.jsonl", "commons.jsonl"] { for l in std::fs::read_to_string(folder.join(file))?.lines() {
            let v: Value = serde_json::from_str(l)?;
            let Some((_, nth)) = v["sheet"].as_str().and_then(|n| n.strip_prefix('c')).and_then(|n| n.rsplit_once('_')) else { continue };
            let p = |k: &str| [v[k][0].as_f64().unwrap_or(f64::MAX), v[k][1].as_f64().unwrap_or(f64::MAX)];
            if let (Ok(nth), Some(house)) = (nth.parse(), v["house"].as_i64()) { had.entry(house).or_default().push((nth, p("a"), p("b"))) }
        } }
        for h in &mut self.houses { if let Some(old) = had.get(&h.id) { h.nth = names(&h.walls, old) } }
        Ok(())
    }
    /// Height of the ground.
    pub fn at(&self, p: P) -> f64 {
        let tall = self.ground.len() / self.wide;
        let (x, y) = (((p[0] - self.from[0]) / self.step).clamp(0.0, self.wide as f64 - 1.001), ((p[1] - self.from[1]) / self.step).clamp(0.0, tall as f64 - 1.001));
        let (i, j, u, v) = (x as usize, y as usize, x.fract(), y.fract());
        let g = |i: usize, j: usize| self.ground[j * self.wide + i] as f64;
        (g(i, j) * (1.0 - u) + g(i + 1, j) * u) * (1.0 - v) + (g(i, j + 1) * (1.0 - u) + g(i + 1, j + 1) * u) * v
    }
    pub fn near(&self, lo: P, hi: P) -> Vec<u32> {
        let (a, b) = (cell(lo), cell(hi));
        let mut all: Vec<u32> = (a.0..=b.0).flat_map(|x| (a.1..=b.1).map(move |y| (x, y))).filter_map(|c| self.grid.get(&c)).flatten().copied().collect();
        all.sort_unstable();
        all.dedup();
        all
    }
    /// True when a house stands between the eye and the spot. The last `skip` metres before the spot do not count.
    pub fn hidden(&self, eye: P, spot: P, skip: f64) -> bool {
        let d = dist(eye, spot);
        if d <= skip { return false }
        let end = mix(eye, spot, 1.0 - skip / d);
        let (lo, hi) = ([eye[0].min(end[0]), eye[1].min(end[1])], [eye[0].max(end[0]), eye[1].max(end[1])]);
        let side = |a: P, b: P, c: P| (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        self.near(lo, hi).iter().map(|k| &self.edges[*k as usize]).any(|e|
            side(eye, end, e.a) * side(eye, end, e.b) < 0.0 && side(e.a, e.b, eye) * side(e.a, e.b, end) < 0.0)
    }
    /// With heights: how low one can see at a spot, over the roofs of the houses in between. `own` is the house looked at.
    pub fn lowest(&self, eye: P, z: f64, spot: P, own: usize) -> f64 {
        let (lo, hi) = ([eye[0].min(spot[0]), eye[1].min(spot[1])], [eye[0].max(spot[0]), eye[1].max(spot[1])]);
        let d = [spot[0] - eye[0], spot[1] - eye[1]];
        self.near(lo, hi).iter().map(|k| &self.edges[*k as usize]).filter_map(|e| {
            let v = [e.b[0] - e.a[0], e.b[1] - e.a[1]];
            let cross = d[0] * v[1] - d[1] * v[0];
            if cross.abs() < 1e-9 { return None }
            let w = [e.a[0] - eye[0], e.a[1] - eye[1]];
            let (t, u) = ((w[0] * v[1] - w[1] * v[0]) / cross, (w[0] * d[1] - w[1] * d[0]) / cross);
            // The last bit before the spot is the wall itself.
            if !(0.0..=1.0).contains(&u) || t <= 0.01 || t >= if e.house == own { 0.99 } else { 1.0 } { return None }
            Some(z + (self.houses[e.house].top + 0.5 - z) / t)
        }).fold(f64::MIN, f64::max)
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn a_wall_keeps_its_name_when_a_new_one_stands_before_it() {
        // House 153876711 on 27 Dec 2026: a wall of 4.6 m came in front, and the names 0 and 1 moved to their neighbours.
        let (a, b, c, d) = ([0.0, 0.0], [21.7, 0.0], [21.7, 28.6], [0.0, 4.6]);
        let old = [(0, a, b), (1, b, c)];
        assert_eq!(super::names(&[(d, a), (a, b), (b, c)], &old), [2, 0, 1]);
        assert_eq!(super::names(&[(a, b), (b, [21.7, 20.0])], &old), [0, 2], "a wall that became shorter is another one");
        assert_eq!(super::names(&[(a, b), (b, c)], &[]), [0, 1]);
    }
}
