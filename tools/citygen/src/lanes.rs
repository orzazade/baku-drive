//! The houses along the lanes of the Old City (`row_houses` in mapdata/heroes/old-city-things.json, from `baku-buildings/old-city/plan.json`).
//! One model stands in many places, each time with its own length, depth and shade of stone.
use crate::{ground::Ground, osm::{Frame, P}};
use serde_json::Value;
use std::collections::HashMap;

/// `under`: the ground the house takes, nothing where one walks through below it. `turn` as Unreal counts it.
pub struct House { pub part: &'static str, pub at: [f64; 3], pub turn: f64, pub size: [f64; 3], pub tone: [f32; 3], pub under: Vec<P> }

/// Its walls go this deep below the street; where the hill falls further away it needs a foot.
pub const DEEP: f64 = 2.6;
/// On a steep lane the upper end of a front may lie this deep in the ground.
const SUNK: f64 = 0.8;

pub fn read<'a>(list: impl Iterator<Item = &'a Value>, f: &Frame, g: &Ground) -> Vec<House> {
    let mut names: HashMap<&str, &'static str> = HashMap::new();
    list.map(|x| {
        let n = |k: &str| x[k].as_f64().unwrap_or_else(|| panic!("row_houses: {k} of {x}"));
        let (m, t) = (f.to_m(n("lat"), n("lon")), n("turn").to_radians());
        let (out, right) = ([t.sin(), t.cos()], [-t.cos(), t.sin()]);
        let spot = |a: f64, o: f64| [m[0] + right[0] * a + out[0] * o, m[1] + right[1] * a + out[1] * o];
        let (half, deep) = (n("wide") / 2.0, n("deep"));
        // It stands on the lane before its door.
        let along = [-1.0, -0.5, 0.0, 0.5, 1.0].map(|k| g.at(spot(k * half, 0.6)));
        let z = along[2].max(along.into_iter().fold(f64::MIN, f64::max) - SUNK);
        let part = x["part"].as_str().expect("row_houses: part");
        let three = |k: &str| x[k].as_array().expect("row_houses: a list").iter().map(|v| v.as_f64().expect("a number")).collect::<Vec<_>>();
        let (s, c) = (three("stretch"), three("tone"));
        House { part: names.entry(part).or_insert_with(|| Box::leak(part.to_string().into_boxed_str())), at: [m[0], m[1], z], turn: (-right[1]).atan2(right[0]).to_degrees(), size: [s[0], s[1], 1.0], tone: [c[0] as f32, c[1] as f32, c[2] as f32],
            under: if x["open"] == true { vec![] } else { vec![spot(-half, 0.0), spot(half, 0.0), spot(half, -deep), spot(-half, -deep)] } }
    }).collect()
}
