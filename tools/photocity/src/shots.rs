//! The photos with their exact cameras, and the 3D points seen in them.
use crate::{city::{to_m, P}, Res};
use rayon::prelude::*;
use serde_json::Value;
use std::{collections::HashMap, io::Read, path::Path};

/// `turn` brings a direction (east, north, up) to the camera's (right, down, forward).
#[derive(Clone)]
pub struct Shot { pub id: String, pub seq: String, pub time: i64, pub at: P, pub z: f64, pub turn: [[f64; 3]; 3], pub lens: [f64; 3], pub size: [f64; 2], pub group: usize, pub who: String }
pub struct Cloud { pub points: Vec<[f32; 3]>, pub colours: Vec<[u8; 3]> }

pub fn turning(v: [f64; 3]) -> [[f64; 3]; 3] {
    let a = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().max(1e-12);
    let [x, y, z] = v.map(|c| c / a);
    let (s, c) = a.sin_cos();
    let k = 1.0 - c;
    [[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]]
}

impl Shot {
    /// Where a spot shows in the picture, in parts of its width and height, and how far in front of the camera it is.
    pub fn see(&self, at: P, z: f64, spot: P, up: f64) -> Option<([f64; 2], f64)> {
        let d = [spot[0] - at[0], spot[1] - at[1], up - z];
        let c = [0, 1, 2].map(|k| self.turn[k][0] * d[0] + self.turn[k][1] * d[1] + self.turn[k][2] * d[2]);
        if c[2] < 0.5 { return None }
        let (x, y) = (c[0] / c[2], c[1] / c[2]);
        let r = x * x + y * y;
        // Far outside the picture the lens formula folds back into it: from there on, farther out would mean nearer to the middle.
        if r > 6.0 || 1.0 + r * (3.0 * self.lens[1] + 5.0 * r * self.lens[2]) < 0.12 { return None }
        let bend = self.lens[0] * (1.0 + r * (self.lens[1] + r * self.lens[2])) * self.size[0].max(self.size[1]);
        Some(([0.5 + x * bend / self.size[0], 0.5 + y * bend / self.size[1]], c[2]))
    }
}

fn three(v: &Value) -> Option<[f64; 3]> { Some([v[0].as_f64()?, v[1].as_f64()?, v[2].as_f64()?]) }

/// All photos and all groups of points, in metres of our map. Heights are the photo group's own, about 0 at the road.
pub fn read(folder: &Path) -> Res<(Vec<Shot>, Vec<Cloud>)> {
    let mut files: Vec<_> = std::fs::read_dir(folder.join("cameras"))?.filter_map(|f| Some(f.ok()?.path())).collect();
    files.sort();
    let (mut names, mut shots) = (HashMap::new(), vec![]);
    for f in files {
        let v: Value = serde_json::from_slice(&std::fs::read(f)?)?;
        for i in v["data"].as_array().into_iter().flatten() {
            let next = names.len();
            let shot = (|| {
                if i["camera_type"].as_str()? != "perspective" { return None }
                let g = i["computed_geometry"]["coordinates"].as_array()?;
                Some(Shot {
                    id: i["id"].as_str()?.into(), seq: i["sequence"].as_str()?.into(), time: i["captured_at"].as_i64()? / 1000,
                    at: to_m(g[1].as_f64()?, g[0].as_f64()?), z: i["computed_altitude"].as_f64().unwrap_or(2.0), turn: turning(three(&i["computed_rotation"])?),
                    lens: three(&i["camera_parameters"])?, size: [i["width"].as_f64()?, i["height"].as_f64()?],
                    group: *names.entry(i["sfm_cluster"]["id"].as_str()?.to_string()).or_insert(next), who: i["creator"]["username"].as_str().unwrap_or("").into(),
                })
            })();
            shots.extend(shot);
        }
    }
    let mut order: Vec<(String, usize)> = names.into_iter().collect();
    order.sort_by_key(|n| n.1);
    let clouds = order.par_iter().map(|(name, _)| -> Res<Cloud> {
        let mut text = String::new();
        flate2::read::ZlibDecoder::new(std::fs::File::open(folder.join(format!("clouds/{name}.z")))?).read_to_string(&mut text)?;
        let v: Value = serde_json::from_str(&text)?;
        let v = if v.is_array() { &v[0] } else { &v };
        let l = &v["reference_lla"];
        let o = to_m(l["latitude"].as_f64().ok_or("no place")?, l["longitude"].as_f64().ok_or("no place")?);
        let (mut points, mut colours) = (vec![], vec![]);
        // serde_json keeps these sorted by name, so the order is always the same.
        for p in v["points"].as_object().into_iter().flatten().map(|p| p.1) {
            if let (Some(c), Some(k)) = (three(&p["coordinates"]), three(&p["color"])) {
                points.push([(o[0] + c[0]) as f32, (o[1] + c[1]) as f32, c[2] as f32]);
                colours.push(k.map(|x| x as u8));
            }
        }
        Ok(Cloud { points, colours })
    }).collect::<Vec<_>>();
    let lost: Vec<String> = clouds.iter().filter_map(|c| c.as_ref().err().map(|e| e.to_string())).collect();
    if !lost.is_empty() { println!("{} groups of points could not be read: {}", lost.len(), lost[0]) }
    Ok((shots, clouds.into_iter().map(|c| c.unwrap_or(Cloud { points: vec![], colours: vec![] })).collect()))
}
