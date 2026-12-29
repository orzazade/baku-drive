//! What lies on the lanes and right beside them, taken out of the finished tiles: all that `bin/roads.rs` has to know of them. The map maker writes
//! it down (`roadside.bin`) while it makes them: with SUMS=1 the tiles are gone afterwards, and in a load those that lie in the game already are left as a head without shapes.
use std::collections::HashMap;

pub const ROAD: u8 = 0;
pub const COBBLES: u8 = 1;
pub const LINES: u8 = 2;
pub const GROUND: u8 = 3;
pub const GRASS: u8 = 4;
pub const PAVE: u8 = 5;
pub const KERB: u8 = 6;
pub const HOUSE: u8 = 7;
pub const UNSEEN: u8 = 8;
/// A triangle: what it belongs to and its three corners, metres, x east, y north, z up.
pub type Tri = (u8, [[f32; 3]; 3]);

/// From where to where a model reaches: along, to the left, up.
pub type Extent = [[f64; 2]; 3];
/// What is written at the head of a model file. A file that is not there is no reason to look at less: it says which one.
fn head(path: &std::path::Path) -> Result<serde_json::Value, String> {
    let b = std::fs::read(path).map_err(|e| format!("the model file {} cannot be read: {e}", path.display()))?;
    let long = b.get(12..16).map_or(0, |n| u32::from_le_bytes(n.try_into().unwrap()) as usize);
    serde_json::from_slice(b.get(20..20 + long).unwrap_or(&[])).map_err(|e| format!("the model file {} is broken: {e}", path.display()))
}
/// Models that are not looked at because they are no things but parts of a house: what hangs on its front, and whole houses built stone by stone.
#[allow(dead_code)]
pub fn of_a_house(art: &std::path::Path) -> Result<impl Fn(&str) -> bool, String> {
    let mut on = std::collections::HashSet::new();
    for file in ["Glass", "Soviet5", "Soviet9", "Stalin", "Tower", "Yard"] { for m in head(&art.join(format!("fronts/{file}.glb")))?["meshes"].as_array().into_iter().flatten() { on.insert(m["name"].as_str().unwrap_or("").to_string()); } }
    let whole = art.join("heroes");
    Ok(move |part: &str| on.contains(part) || whole.join(format!("{part}.glb")).exists())
}
/// The boxes of all models, by the name a copy has in the city.
pub fn boxes(art: &std::path::Path) -> Result<HashMap<String, Extent>, String> {
    const FILES: [(&str, &str); 26] = [("astra/Bays", ""), ("astra/Promenade", ""), ("street/Street", ""), ("cars/Cars", ""), ("trees/Trees", ""), ("seafront/Shore", ""), ("oldcity/OldCity", ""), ("oldcity/Wall", ""), ("shops/Shops", "Shop"),
        ("parts/openings/Openings", "Own"), ("parts/balconies/Balconies", "Own"), ("parts/stone/Stone", "Own"), ("bigroads/BigRoads", ""), ("spans/Bridges", "Span"), ("spans/Tunnels", "Tube"), ("spans/RoadWalls", "Side"), ("spans/StreetLife", "Life"),
        ("spans/FootBridges", "Over"), ("spans/Quay", ""), ("spans/KioskPress", "Life"), ("spans/KioskPainters", "Life"), ("spans/KioskHood", "Life"), ("spans/KioskSweets", "Life"), ("spans/KioskThings", "Life"), ("yards/Yards", ""), ("spans/Underpass", "Under")];
    let mut out = HashMap::new();
    for (file, first) in FILES {
        let doc = head(&art.join(format!("{file}.glb")))?;
        for m in doc["meshes"].as_array().into_iter().flatten() {
            let mut e = [[f64::MAX, f64::MIN]; 3];
            for p in m["primitives"].as_array().into_iter().flatten() {
                let a = &doc["accessors"][p["attributes"]["POSITION"].as_u64().unwrap() as usize];
                // Their height is y, their z runs to the right.
                for (k, from, sign) in [(0, 0, 1.0), (1, 2, -1.0), (2, 1, 1.0)] { for end in ["min", "max"] { let v = a[end][from].as_f64().unwrap_or(0.0) * sign; e[k] = [e[k][0].min(v), e[k][1].max(v)] } }
            }
            let name = m["name"].as_str().unwrap_or("");
            // A car does not feel a crown, only the trunk; a lamp is its post. The same sizes as in tools/unreal_city.py.
            for (post, wide) in [("Lamp", 0.40), ("Light", 0.30), ("Pole", 0.36), ("Lyre", 0.34), ("Plane", 0.58), ("Eldar", 0.40), ("Olive", 0.44), ("Cypress", 0.40), ("Mulberry", 0.58), ("Acacia", 0.38), ("Palm", 0.44), ("Sign", 0.14), ("Park", 0.20), ("SpeedCamera", 0.34), ("CafeUmbrella", 0.12)] {
                if name.starts_with(post) && name != "LightBox" && !name.starts_with("PalmPlanter") { e[0] = [-wide / 2.0, wide / 2.0]; e[1] = e[0]; e[2][0] = 0.0 }
            }
            if file == "cars/Cars" { let k = if e[0][1] - e[0][0] < e[1][1] - e[1][0] { 0 } else { 1 }; e[k] = [e[k][0] + 0.15, e[k][1] - 0.15] }
            out.insert(format!("{first}{name}"), e);
        }
    }
    Ok(out)
}
/// Not to be hit: over the head, flat, or solid by boxes of its own in the tiles.
pub fn passes(part: &str) -> bool { ["Wire", "GasPipe", "Span", "Tube", "Side", "Over", "Under", "Stat", "Mart", "Fount", "Roof", "LifeLaneArch", "LifeSignArch", "LifeTree", "ManholeLid", "TreePit", "LampWall", "Metro"].iter().any(|n| part.starts_with(n)) }
/// The rails and walls along big roads.
#[allow(dead_code)]
pub fn rail(part: &str) -> bool { ["Crash", "Median", "Noise", "Barrier"].iter().any(|n| part.starts_with(n)) || part.ends_with("Rail") }

/// What a shape of a tile is, by its name. Water and letters are nothing to a car.
#[allow(dead_code)]
pub fn kind(name: &str) -> Option<u8> {
    Some(match name.split('_').next().unwrap_or("") {
        "roads" => ROAD, "cobbles" => COBBLES, "lines" => LINES, "ground" => GROUND, "grass" => GRASS, "kerbs" => KERB, "unseen" => UNSEEN, "water" | "letters" | "roofs" => return None,
        n if n.starts_with("pave") => PAVE,
        "houses" => HOUSE, n if n.starts_with("wall") || n.starts_with("skin") => HOUSE,
        _ => return None,
    })
}

/// Squares of 2 m that a lane touches, with the heights of the lanes there.
/// The last number says whether a car on the lane can touch what stands in the square.
pub struct Mask(HashMap<(i32, i32), (f32, f32, bool)>);
const SQUARE: f64 = 2.0;
/// So far beside a lane and so far below and above it counts.
const ASIDE: f64 = 2.5;
const BELOW: f32 = 2.0;
const ABOVE: f32 = 6.5;
impl Mask {
    /// `streets`: points with their height, and half the width at each.
    pub fn new<'a>(streets: impl Iterator<Item = (&'a [[f64; 3]], &'a [f64])>) -> Mask {
        let mut m: HashMap<(i32, i32), (f32, f32, bool)> = HashMap::new();
        for (l, half) in streets { for i in 0..l.len().saturating_sub(1) {
            let (a, b, r) = (l[i], l[i + 1], half[i].max(half[i + 1]) + ASIDE);
            let k = |v: f64| (v / SQUARE).floor() as i32;
            let (zl, zh) = (a[2].min(b[2]) as f32, a[2].max(b[2]) as f32);
            for x in k(a[0].min(b[0]) - r)..=k(a[0].max(b[0]) + r) { for y in k(a[1].min(b[1]) - r)..=k(a[1].max(b[1]) + r) {
                let c = [(x as f64 + 0.5) * SQUARE, (y as f64 + 0.5) * SQUARE];
                let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
                let t = (((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0);
                let d = (c[0] - a[0] - dx * t).hypot(c[1] - a[1] - dy * t);
                if d > r + 0.7 * SQUARE { continue }
                let e = m.entry((x, y)).or_insert((zl, zh, false));
                *e = (e.0.min(zl), e.1.max(zh), e.2 || d < r - ASIDE + 0.8 + 0.7 * SQUARE);
            } }
        } }
        Mask(m)
    }
    pub fn holds(&self, kind: u8, t: &[[f32; 3]; 3]) -> bool {
        let k = |v: f32| (v as f64 / SQUARE).floor() as i32;
        let end = |a: usize| (t[0][a].min(t[1][a]).min(t[2][a]), t[0][a].max(t[1][a]).max(t[2][a]));
        let ((x0, x1), (y0, y1), (z0, z1)) = (end(0), end(1), end(2));
        (k(x0)..=k(x1)).any(|x| (k(y0)..=k(y1)).any(|y| self.0.get(&(x, y)).is_some_and(|z| z1 > z.0 - BELOW && z0 < z.1 + ABOVE && (z.2 || kind < HOUSE))))
    }
}

/// All triangles of a tile that count. A file of ours: one buffer, plain numbers (mesh.rs).
#[allow(dead_code)]
pub fn read(glb: &[u8], mask: &Mask, out: &mut Vec<Tri>) {
    let n = |at: usize| u32::from_le_bytes(glb[at..at + 4].try_into().unwrap()) as usize;
    let long = n(12);
    let doc: serde_json::Value = serde_json::from_slice(&glb[20..20 + long]).expect("a tile");
    let bin = &glb[28 + long..];
    let float = |at: usize| f32::from_le_bytes(bin[at..at + 4].try_into().unwrap());
    let start = |acc: &serde_json::Value| doc["bufferViews"][acc["bufferView"].as_u64().unwrap() as usize]["byteOffset"].as_u64().unwrap_or(0) as usize;
    for node in doc["nodes"].as_array().expect("nodes") {
        let Some(kind) = kind(node["name"].as_str().unwrap_or("")) else { continue };
        let at = [0, 2].map(|k| node["translation"][k].as_f64().unwrap_or(0.0) as f32);
        for p in doc["meshes"][node["mesh"].as_u64().unwrap() as usize]["primitives"].as_array().expect("primitives") {
            let acc = |v: &serde_json::Value| &doc["accessors"][v.as_u64().unwrap() as usize];
            let (v, i) = (start(acc(&p["attributes"]["POSITION"])), acc(&p["indices"]));
            let (first, count) = (start(i), i["count"].as_u64().unwrap() as usize);
            for t in 0..count / 3 {
                let c = [0, 1, 2].map(|k| { let q = v + 12 * u32::from_le_bytes(bin[first + 4 * (3 * t + k)..first + 4 * (3 * t + k) + 4].try_into().unwrap()) as usize;
                    [float(q) + at[0], -(float(q + 8) + at[1]), float(q + 4)] });
                if mask.holds(kind, &c) { out.push((kind, c)) }
            }
        }
    }
}

/// The triangles of one tile as bytes, to the centimetre: how many, three whole metres to count from, then for each its kind and nine numbers.
#[allow(dead_code)]
pub fn pack(all: &[Tri]) -> Vec<u8> {
    // Two bytes reach 655 m, and what begins in a tile may end far outside: in squares of 400 m.
    let mut parts: std::collections::BTreeMap<(i32, i32), Vec<Tri>> = Default::default();
    for (i, t) in all.iter().enumerate() {
        // One that is very long goes alone, or it pulls the zero of its square away from all others.
        let long = (0..2).any(|a| t.1.iter().map(|c| c[a]).fold(f32::MIN, f32::max) - t.1.iter().map(|c| c[a]).fold(f32::MAX, f32::min) > 120.0);
        parts.entry(if long { (i32::MAX, i as i32) } else { ((t.1[0][0] / 400.0).floor() as i32, (t.1[0][1] / 400.0).floor() as i32) }).or_default().push(*t)
    }
    parts.values().flat_map(|p| part(p)).collect()
}
fn part(all: &[Tri]) -> Vec<u8> {
    let from: [i32; 3] = std::array::from_fn(|a| all.iter().flat_map(|t| t.1.iter().map(move |c| c[a])).fold(f32::MAX, f32::min).floor() as i32);
    let mut out = Vec::with_capacity(16 + 19 * all.len());
    out.extend((all.len() as u32).to_le_bytes());
    for v in from { out.extend(v.to_le_bytes()) }
    for (kind, t) in all { out.push(*kind); for c in t { for a in 0..3 { out.extend((((c[a] as f64 - from[a] as f64) * 100.0).round().clamp(0.0, 65535.0) as u16).to_le_bytes()) } } }
    out
}
/// All of them again.
#[allow(dead_code)]
pub fn unpack(mut b: &[u8]) -> Vec<Tri> {
    let mut out = vec![];
    while b.len() > 16 {
        let n = |at: usize| u32::from_le_bytes(b[at..at + 4].try_into().unwrap());
        let (count, from) = (n(0) as usize, [4, 8, 12].map(|at| n(at) as i32));
        for t in b[16..16 + 19 * count].chunks_exact(19) { out.push((t[0], std::array::from_fn(|i| std::array::from_fn(|a| { let at = 1 + 6 * i + 2 * a; from[a] as f32 + u16::from_le_bytes([t[at], t[at + 1]]) as f32 / 100.0 })))) }
        b = &b[16 + 19 * count..];
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn what_was_packed_comes_back() {
        let a: Vec<Tri> = vec![(ROAD, [[-4000.25, 12.5, -29.31], [-3990.0, 12.5, 4.0], [-4000.25, 20.0, 4.02]]), (UNSEEN, [[-3800.0, 300.0, 9.99], [-3790.0, 312.5, 4.0], [-3800.0, 320.0, 4.02]])];
        // Two ends of a tile of 1 km.
        let far: Vec<Tri> = vec![(ROAD, [[900.0, 5.0, 1.0], [905.0, 5.0, 1.0], [900.0, 9.0, 1.0]])];
        let both: Vec<Tri> = vec![(ROAD, [[5.0, 5.0, 1.0], [9.0, 5.0, 1.0], [5.0, 9.0, 1.0]]), far[0]];
        assert!((unpack(&pack(&both))[1].1[0][0] - 900.0).abs() < 0.01, "the far end of a tile is bent back");
        let back = unpack(&[pack(&a), pack(&[]), pack(&a[1..]), pack(&far)].concat());
        assert_eq!(back.len(), 4);
        for (x, y) in a.iter().chain(&a[1..]).chain(&far).zip(&back) { assert_eq!(x.0, y.0); for (p, q) in x.1.iter().flatten().zip(y.1.iter().flatten()) { assert!((p - q).abs() < 0.006, "{p} {q}") } }
    }
}
