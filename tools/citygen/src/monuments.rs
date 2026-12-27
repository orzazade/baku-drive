//! Statues, memorials and fountains, laid stone by stone in the repo baku-buildings: each a shape of its own, and a list of where they stand.
use crate::osm::P;
use crate::spans::Dress;
use crate::things::Taken;

/// The files in art/spans; `spans::Kit` reads the shapes themselves.
const SETS: [&str; 3] = ["Statues", "Martyrs", "Fountains"];

/// One of them, where it stands and which way its front looks. `base`: left, right, front, back of it in metres. `size`: how much longer and deeper than the shape. `guess`: only the map knows it, no photo.
pub struct Monument { pub part: String, pub at: P, pub look: P, pub base: [f64; 4], pub size: [f64; 2], pub guess: bool, pub set: &'static str }

/// `folder`: art/spans. A set that nobody has made yet is no mistake; a place for a shape that is not there is one.
pub fn read(folder: &str, to_m: &dyn Fn(f64, f64) -> P) -> Vec<Monument> {
    let load = |name: String| -> Option<serde_json::Value> { std::fs::read(format!("{folder}/{name}")).ok().map(|b| serde_json::from_slice(&b).unwrap_or_else(|e| panic!("{name}: {e}"))) };
    // The fountains that OpenStreetMap knows and nobody built after a photo have their own list, made by tools/fountains.py.
    let more = load("../../mapdata/fountains.json".into());
    let more = SETS.iter().filter(|s| **s == "Fountains").filter_map(|set| Some((set, load(format!("{set}.json"))?, more.clone()?)));
    SETS.iter().filter_map(|set| Some((set, load(format!("{set}.json"))?, load(format!("{set}Places.json"))?))).chain(more).flat_map(|(set, shapes, places)| {
        let shapes: Vec<(String, [f64; 4])> = shapes.as_array().unwrap_or_else(|| panic!("{set}.json is no list")).iter().map(|s| {
            let side = |k: &str, i: usize| s["size"][k][i].as_f64().unwrap_or_else(|| panic!("{set}.json: no size of {}", s["name"]));
            (s["name"].as_str().unwrap().to_string(), [side("x", 0), side("x", 1), side("y", 0), side("y", 1)])
        }).collect();
        places.as_array().unwrap_or_else(|| panic!("{set}Places.json is no list")).iter().map(|p| {
            let name = p["piece"].as_str().unwrap();
            let base = shapes.iter().find(|s| s.0 == name).unwrap_or_else(|| panic!("{set}Places.json: no shape is called {name}")).1;
            let turn = p["looks"].as_f64().unwrap_or(180.0).to_radians();
            let size = [0, 1].map(|k| p["size"][k].as_f64().unwrap_or(1.0));
            let base = [base[0] * size[0], base[1] * size[0], base[2] * size[1], base[3] * size[1]];
            Monument { part: name.to_string(), at: to_m(p["lat"].as_f64().unwrap(), p["lon"].as_f64().unwrap()), look: [turn.sin(), turn.cos()], base, size, guess: p["osm"].is_number(), set }
        }).collect::<Vec<_>>()
    }).collect()
}

impl Monument {
    fn x_side(&self) -> P { [-self.look[1], self.look[0]] }
    /// Is a basin of the map with this middle and size its own? One much larger is a lake it stands in.
    pub fn basin(&self, middle: P, size: f64) -> bool {
        let own = (self.base[1] - self.base[0]) * (self.base[3] - self.base[2]);
        self.set == "Fountains" && size < own * 1.8 && crate::dist(self.at, middle) < own.sqrt() / 2.0
    }
    /// Spots all over its foot, at most `step` metres apart.
    pub fn foot(&self, step: f64) -> Vec<P> {
        // The shape's -y looks along `look`, so its x is a quarter turn to the left of that.
        let (back, x_side) = ([-self.look[0], -self.look[1]], self.x_side());
        let [l, r, f, b] = self.base;
        let (n, m) = (((r - l) / step).ceil().max(1.0) as usize, ((b - f) / step).ceil().max(1.0) as usize);
        (0..=n).flat_map(|i| (0..=m).map(move |j| (l + (r - l) * i as f64 / n as f64, f + (b - f) * j as f64 / m as f64)))
            .map(|(x, y)| [self.at[0] + x_side[0] * x + back[0] * y, self.at[1] + x_side[1] * x + back[1] * y]).collect()
    }
}

/// Puts them up. The ground under one may fall: it stands on the highest spot under its foot, but no more than 60 cm above its middle; below that its own foot goes on down.
pub fn place(all: &[Monument], d: &mut Dress, standing: &mut Taken, paved: &dyn Fn(P) -> f64, taken: &dyn Fn(P) -> bool) -> usize {
    let mut left = 0;
    for k in all {
        // One the map puts into a house or on a street stands inside a mall, or is a mistake.
        let hits = k.foot(1.5).iter().filter(|p| taken(**p)).count();
        if hits > 0 { println!("{} at {:.0} {:.0}: {hits} spots of its foot in a house or on a street{}", k.part, k.at[0], k.at[1], if k.guess { ", left out" } else { "" }) }
        if hits > 0 && k.guess { left += 1; continue }
        let middle = d.g.at(k.at);
        let high = k.foot(2.0).iter().map(|p| d.g.at(*p)).fold(middle, f64::max).min(middle + 0.6);
        d.stand(&k.part, k.at, high + paved(k.at), k.x_side(), k.size);
        for p in k.foot(1.5) { standing.add(p, 0.8) }
    }
    all.len() - left
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_statue_that_looks_east_has_its_back_in_the_west() {
        let s = Monument { part: "Test".into(), at: [100.0, 50.0], look: [1.0, 0.0], base: [-1.0, 2.0, -3.0, 4.0], size: [1.0; 2], guess: false, set: "Statues" };
        let (lo, hi) = crate::osm::ends(&s.foot(10.0));
        // Three metres to the front, four to the back; the side x, two metres of it, lies to the north.
        assert!((hi[0] - 103.0).abs() < 1e-9 && (lo[0] - 96.0).abs() < 1e-9, "{lo:?} {hi:?}");
        assert!((hi[1] - 52.0).abs() < 1e-9 && (lo[1] - 49.0).abs() < 1e-9, "{lo:?} {hi:?}");
    }
}
