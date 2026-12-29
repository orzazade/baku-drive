//! The shapes that no repo has because they depend on the lines: rooms where tracks meet, the plates that close a change of tunnel, the bank and the platform in the open.
//! Written as one file of models in the form of the others: x along, y left, z up, colours in the corners, the paints by the names of metro/.
use crate::plan::{add, dist, dot, left, sub, unit, P};
use serde_json::{json, Value};

type V = [f64; 3];
/// Colours in the corners, linear, 0 to 255.
const GREY: [u8; 4] = [46, 41, 37, 255];
const PALE: [u8; 4] = [120, 116, 108, 255];
const STEEL: [u8; 4] = [90, 90, 92, 255];
const BRIGHT: [u8; 4] = [255, 255, 255, 255];
/// From the rail up: the floor of a room, its ceiling, the inside of a tunnel's roof.
const FLOOR: f64 = -0.2;
const ROOF: f64 = 4.1;

#[derive(Default)]
struct Skin { paint: &'static str, at: Vec<V>, up: Vec<V>, uv: Vec<P>, colour: Vec<[u8; 4]>, corners: Vec<u32> }
#[derive(Default)]
pub struct Model { pub name: String, skins: Vec<Skin>, hit: Vec<Value>, ramps: Vec<Value>, lights: Vec<Value> }

fn minus(a: V, b: V) -> V { [a[0] - b[0], a[1] - b[1], a[2] - b[2]] }
fn times(a: V, b: V) -> V { [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] }

impl Model {
    pub fn new(name: &str) -> Model { Model { name: name.into(), ..Default::default() } }
    /// A flat face; its corners run against the clock for who sees it.
    fn face(&mut self, paint: &'static str, colour: [u8; 4], c: &[V]) {
        let n = times(minus(c[1], c[0]), minus(c[2], c[0]));
        let l = n.iter().map(|v| v * v).sum::<f64>().sqrt().max(1e-12);
        let n = n.map(|v| v / l);
        // The pictures repeat every two metres: laid on from above or from the side.
        let uv = |p: V| if n[2].abs() > 0.7 { [p[0] / 2.0, p[1] / 2.0] } else { let t = unit([-n[1], n[0]]); [(p[0] * t[0] + p[1] * t[1]) / 2.0, p[2] / 2.0] };
        let k = match self.skins.iter().position(|s| s.paint == paint) { Some(k) => k, None => { self.skins.push(Skin { paint, ..Default::default() }); self.skins.len() - 1 } };
        let s = &mut self.skins[k];
        let first = s.at.len() as u32;
        for p in c { s.at.push(*p); s.up.push(n); s.uv.push(uv(*p)); s.colour.push(colour) }
        for i in 1..c.len() as u32 - 1 { s.corners.extend([first, first + i, first + i + 1]) }
    }
    fn brick(&mut self, paint: &'static str, colour: [u8; 4], lo: V, hi: V, solid: bool) {
        let p = |i: usize| [if i & 1 == 0 { lo[0] } else { hi[0] }, if i & 2 == 0 { lo[1] } else { hi[1] }, if i & 4 == 0 { lo[2] } else { hi[2] }];
        for q in [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]] { self.face(paint, colour, &q.map(p)) }
        if solid { self.hit.push({ let (mid, size) = ([0, 1, 2].map(|k| (lo[k] + hi[k]) / 2.0), [0, 1, 2].map(|k| hi[k] - lo[k])); json!({"middle": mid, "size": size}) }) }
    }
    pub fn told(&self) -> Value { json!({"hit": self.hit, "ramps": self.ramps, "lights": self.lights}) }
}

fn flat(p: V) -> P { [p[0], p[1]] }

/// A room: floor, ceiling and walls along its outline, open where a tunnel comes in, and the rails of every track. `at`: where its zero lies.
pub fn room(name: &str, room: &Value) -> (Model, V) {
    let line = |v: &Value| -> Vec<V> { v.as_array().unwrap().iter().map(|p| [0, 1, 2].map(|k| p[k].as_f64().unwrap())).collect() };
    let rings: Vec<Vec<V>> = room["rings"].as_array().unwrap().iter().map(line).collect();
    let tracks: Vec<Vec<V>> = room["tracks"].as_array().unwrap().iter().map(line).collect();
    let o = rings[0][0];
    let rings: Vec<Vec<V>> = rings.iter().map(|r| r.iter().map(|p| minus(*p, o)).collect()).collect();
    let tracks: Vec<Vec<V>> = tracks.iter().map(|r| r.iter().map(|p| minus(*p, o)).collect()).collect();
    let mut m = Model::new(name);
    // Outlines come one after the other: an outer one, then the pillars inside it. An outer one runs against the clock.
    let area = |r: &[V]| (0..r.len()).map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); a[0] * b[1] - a[1] * b[0] }).sum::<f64>();
    let mut i = 0;
    while i < rings.len() {
        let mut j = i + 1;
        while j < rings.len() && area(&rings[j]) < 0.0 { j += 1 }
        let all: Vec<V> = rings[i..j].concat();
        let holes: Vec<usize> = rings[i..j - 1].iter().scan(0, |n, r| { *n += r.len(); Some(*n) }).collect();
        let plain: Vec<f64> = all.iter().flat_map(|p| [p[0], p[1]]).collect();
        for c in earcutr::earcut(&plain, &holes, 2).expect("a floor").chunks(3) {
            let mut q = [all[c[0]], all[c[1]], all[c[2]]];
            if times(minus(q[1], q[0]), minus(q[2], q[0]))[2] < 0.0 { q.swap(1, 2) }
            m.face("Concrete", GREY, &q.map(|p| [p[0], p[1], p[2] + FLOOR]));
            m.face("Concrete", GREY, &[q[0], q[2], q[1]].map(|p| [p[0], p[1], p[2] + ROOF]));
        }
        i = j;
    }
    let doors: Vec<(P, P)> = tracks.iter().flat_map(|t| { let n = t.len(); [(flat(t[0]), unit(sub(flat(t[1]), flat(t[0])))), (flat(t[n - 1]), unit(sub(flat(t[n - 1]), flat(t[n - 2]))))] }).collect();
    // A dead end closes with a wall: there both tracks are one and nothing goes on.
    let closed = |p: P| room["what"] == "dead end" && tracks.len() == 2 && [(0, 0), (tracks[0].len() - 1, tracks[1].len() - 1)].iter().any(|e| dist(flat(tracks[0][e.0]), flat(tracks[1][e.1])) < 0.5 && dist(p, flat(tracks[0][e.0])) < 3.0);
    for r in &rings {
        let mut far = 0.0;
        for i in 0..r.len() {
            let (a, b) = (r[i], r[(i + 1) % r.len()]);
            let l = dist(flat(a), flat(b));
            if l < 1e-6 { continue }
            let mid = add(flat(a), sub(flat(b), flat(a)), 0.5);
            let along = unit(sub(flat(b), flat(a)));
            if !closed(mid) && doors.iter().any(|(p, d)| dist(mid, *p) < 2.6 && dot(sub(mid, *p), *d).abs() < 0.15 && dot(along, *d).abs() < 0.1) { continue }
            // The inside lies on the left.
            m.face("Concrete", GREY, &[[b[0], b[1], b[2] + FLOOR], [a[0], a[1], a[2] + FLOOR], [a[0], a[1], a[2] + ROOF], [b[0], b[1], b[2] + ROOF]]);
            far += l;
            if far > 10.0 && l > 0.7 {
                far = 0.0;
                let (n, s) = (left(along), 0.3);
                let c = |t: f64, z: f64, off: f64| { let q = add(add(mid, along, t), n, off); [q[0], q[1], (a[2] + b[2]) / 2.0 + z] };
                m.face("Lamp", BRIGHT, &[c(s, 2.4, 0.03), c(-s, 2.4, 0.03), c(-s, 2.52, 0.03), c(s, 2.52, 0.03)]);
                m.lights.push(json!({"at": c(0.0, 2.45, 0.08), "size": [0.6, 0.12], "warm": 3000, "lumen": 1600, "look": [n[0], n[1], -0.2]}));
            }
        }
    }
    for t in &tracks { for side in [-0.795, 0.795] { for w in t.windows(2) {
        let n = left(unit(sub(flat(w[1]), flat(w[0]))));
        let p = |k: usize, off: f64, z: f64| { let q = add(flat(w[k]), n, side + off); [q[0], q[1], w[k][2] + z] };
        m.face("Metal", STEEL, &[p(0, -0.036, 0.0), p(1, -0.036, 0.0), p(1, 0.036, 0.0), p(0, 0.036, 0.0)]);
        m.face("Metal", GREY, &[p(0, -0.036, FLOOR), p(1, -0.036, FLOOR), p(1, -0.036, 0.0), p(0, -0.036, 0.0)]);
        m.face("Metal", GREY, &[p(1, 0.036, FLOOR), p(0, 0.036, FLOOR), p(0, 0.036, 0.0), p(1, 0.036, 0.0)]);
    } } }
    (m, o)
}

/// The inside of a tunnel across the track, from the rail up.
fn inside(kind: &str) -> Vec<P> {
    match kind {
        "box" => vec![[-2.08, -0.85], [2.08, -0.85], [2.08, 3.88], [1.86, 4.1], [-1.86, 4.1], [-2.08, 3.88]],
        "room" => vec![[-2.4, -1.0], [2.4, -1.0], [2.4, 4.1], [-2.4, 4.1]],
        _ => (0..48).map(|i| { let t = i as f64 / 48.0 * std::f64::consts::TAU; [2.55 * t.cos(), 1.55 + 2.55 * t.sin()] }).collect(),
    }
}
/// A plate across the track with a hole that fits into both tunnels: x = 0 is its middle.
pub fn plate(a: &str, b: &str) -> Model {
    use geo::{BooleanOps, Coord, LineString, Polygon};
    let shape = |v: Vec<P>| Polygon::new(LineString::from(v.iter().map(|p| Coord { x: p[0], y: p[1] }).collect::<Vec<_>>()), vec![]);
    let hole = shape(inside(a)).intersection(&shape(inside(b)));
    let whole = shape(vec![[-3.0, -1.4], [3.0, -1.4], [3.0, 4.6], [-3.0, 4.6]]).difference(&hole);
    let mut m = Model::new(&format!("Plate_{a}_{b}"));
    for p in &whole.0 {
        let ring = |r: &LineString<f64>| r.0.iter().skip(1).map(|c| [c.x, c.y]).collect::<Vec<P>>();
        let mut all = ring(p.exterior());
        let mut holes = vec![];
        for r in p.interiors() { holes.push(all.len()); all.extend(ring(r)) }
        let plain: Vec<f64> = all.iter().flatten().copied().collect();
        for c in earcutr::earcut(&plain, &holes, 2).expect("a plate").chunks(3) {
            let mut q = [all[c[0]], all[c[1]], all[c[2]]];
            if crate::plan::cross(sub(q[1], q[0]), sub(q[2], q[0])) < 0.0 { q.swap(1, 2) }
            // Seen from +x, y runs to the right.
            m.face("Concrete", GREY, &q.map(|p| [0.05, p[0], p[1]]));
            m.face("Concrete", GREY, &[q[0], q[2], q[1]].map(|p| [-0.05, p[0], p[1]]));
        }
        for r in p.interiors() { let r = ring(r); for i in 0..r.len() { let (a, b) = (r[i], r[(i + 1) % r.len()]); m.face("Concrete", GREY, &[[-0.05, a[0], a[1]], [0.05, a[0], a[1]], [0.05, b[0], b[1]], [-0.05, b[0], b[1]]]) } }
    }
    m
}

/// The bank under tracks in the open: `line` middle, height of the rail, half of the gap between both tracks; `ground` how high the land is.
pub fn bank(name: &str, line: &[(V, P, f64)], ground: &dyn Fn(P) -> f64) -> (Model, V) {
    let o = line[0].0;
    let mut m = Model::new(name);
    let at = |i: usize, k: f64, z: Option<f64>| { let (p, d, h) = line[i]; let q = add(flat(p), left(d), k * (h + 2.8)); let z = z.map_or_else(|| ground(q).min(p[2] - 0.9) - 0.6, |z| p[2] + z); minus([q[0], q[1], z], o) };
    for i in 0..line.len() - 1 {
        m.face("Concrete", PALE, &[at(i, -1.0, Some(-0.86)), at(i + 1, -1.0, Some(-0.86)), at(i + 1, 1.0, Some(-0.86)), at(i, 1.0, Some(-0.86))]);
        m.face("Concrete", PALE, &[at(i, -1.0, None), at(i + 1, -1.0, None), at(i + 1, -1.0, Some(-0.86)), at(i, -1.0, Some(-0.86))]);
        m.face("Concrete", PALE, &[at(i + 1, 1.0, None), at(i, 1.0, None), at(i, 1.0, Some(-0.86)), at(i + 1, 1.0, Some(-0.86))]);
    }
    let n = line.len() - 1;
    m.face("Concrete", PALE, &[at(n, -1.0, None), at(n, 1.0, None), at(n, 1.0, Some(-0.86)), at(n, -1.0, Some(-0.86))]);
    (m, o)
}

/// Where the stairs of the platform in the open meet the street: middle of the lowest step.
pub const FOOT: V = [58.6, 7.45, 0.0];
/// The platform in the open, beside one track at y = 0, in the axes of its station: floor at 0, the street `down` below it.
pub fn platform(name: &str, length: f64, down: f64) -> Model {
    let mut m = Model::new(name);
    let (front, back) = (1.45, 6.45);
    m.brick("Granite", PALE, [0.0, front, -down - 0.6], [length, back, 0.0], true);
    m.face("Paint", [220, 170, 20, 255], &[[0.0, front + 0.5, 0.004], [length, front + 0.5, 0.004], [length, front + 0.62, 0.004], [0.0, front + 0.62, 0.004]]);
    // A roof on eight posts.
    let (a, b) = (length / 2.0 - 32.0, length / 2.0 + 32.0);
    m.brick("Paint", PALE, [a, front + 0.1, 3.3], [b, back + 0.2, 3.5], false);
    for i in 0..8 {
        let x = a + 4.0 + i as f64 * 8.0;
        m.brick("Metal", STEEL, [x - 0.11, 4.6, 0.0], [x + 0.11, 4.82, 3.3], true);
        m.brick("Lamp", BRIGHT, [x - 0.6, 3.2, 3.24], [x + 0.6, 3.34, 3.3], false);
        m.lights.push(json!({"at": [x, 3.27, 3.2], "size": [1.2, 0.14], "warm": 4000, "lumen": 2600, "look": [0.0, 0.0, -1.0]}));
    }
    // The stairs run along the back, with a rail; a wall of glass keeps people from the edge.
    let steps = (down / 0.16).ceil();
    let (rise, foot) = (down / steps, FOOT[0]);
    let head = foot - 0.3 * steps;
    for i in 0..steps as usize { let x = foot - 0.3 * (i + 1) as f64; m.brick("Granite", PALE, [x, back, -down - 0.6], [x + 0.3, back + 2.0, -down + rise * (i + 1) as f64], false) }
    m.brick("Granite", PALE, [head - 2.0, back, -down - 0.6], [head, back + 2.0, 0.0], true);
    m.ramps.push(json!({"from": [foot, FOOT[1], -down], "to": [head, FOOT[1], 0.0], "width": 2.0}));
    for (x0, x1, y) in [(0.0, head - 2.0, back - 0.05), (head, length, back - 0.05), (head - 2.0, head, back + 1.95)] { m.brick("Metal", STEEL, [x0, y, 1.0], [x1, y + 0.05, 1.06], false); m.hit.push(json!({"middle": [(x0 + x1) / 2.0, y + 0.02, 0.55], "size": [x1 - x0, 0.06, 1.1]})); let n = ((x1 - x0) / 2.0) as usize; for i in 0..=n { let x = x0 + (x1 - x0 - 0.05) * i as f64 / n.max(1) as f64; m.brick("Metal", STEEL, [x, y, 0.0], [x + 0.05, y + 0.05, 1.0], false) } }
    for x in [0.0, length - 0.06] { m.brick("Metal", STEEL, [x, front, 0.0], [x + 0.06, back, 1.1], true) }
    m
}

/// Writes all models into one file as the other ones are: y up, one mesh and one node for each.
pub fn write(path: &str, models: &[Model]) {
    let paints = ["Concrete", "Metal", "Lamp", "Granite", "Paint"];
    let mut data: Vec<u8> = vec![];
    let (mut views, mut reads, mut meshes) = (vec![], vec![], vec![]);
    let turn = |p: V| [p[0] as f32, p[2] as f32, -p[1] as f32];
    for m in models {
        let mut prims = vec![];
        for s in &m.skins {
            let mut put = |bytes: Vec<u8>, count: usize, kind: &str, part: u32, more: Value| { while data.len() % 4 != 0 { data.push(0) } views.push(json!({"buffer": 0, "byteOffset": data.len(), "byteLength": bytes.len()})); data.extend(bytes);
                let mut r = json!({"bufferView": views.len() - 1, "componentType": part, "count": count, "type": kind}); for (k, v) in more.as_object().unwrap() { r[k] = v.clone() } reads.push(r); reads.len() - 1 };
            let at: Vec<[f32; 3]> = s.at.iter().map(|p| turn(*p)).collect();
            let edge = |f: fn(f32, f32) -> f32, i: f32| (0..3).map(|k| at.iter().map(|p| p[k]).fold(i, f)).collect::<Vec<_>>();
            let floats = |v: Vec<f32>| v.into_iter().flat_map(f32::to_le_bytes).collect::<Vec<u8>>();
            let n = at.len();
            let limits = json!({"min": edge(f32::min, f32::MAX), "max": edge(f32::max, f32::MIN)});
            let a = put(floats(at.iter().flatten().copied().collect()), n, "VEC3", 5126, limits);
            let b = put(floats(s.up.iter().flat_map(|p| turn(*p)).collect()), n, "VEC3", 5126, json!({}));
            let c = put(floats(s.uv.iter().flat_map(|p| [p[0] as f32, p[1] as f32]).collect()), n, "VEC2", 5126, json!({}));
            let d = put(s.colour.concat(), n, "VEC4", 5121, json!({"normalized": true}));
            let e = put(s.corners.iter().flat_map(|i| i.to_le_bytes()).collect(), s.corners.len(), "SCALAR", 5125, json!({}));
            prims.push(json!({"attributes": {"POSITION": a, "NORMAL": b, "TEXCOORD_0": c, "COLOR_0": d}, "indices": e, "material": paints.iter().position(|p| *p == s.paint).expect("a known paint")}));
        }
        meshes.push(json!({"name": m.name, "primitives": prims}));
    }
    while data.len() % 4 != 0 { data.push(0) }
    let info = json!({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": (0..meshes.len()).collect::<Vec<_>>()}], "nodes": models.iter().enumerate().map(|(k, m)| json!({"name": m.name, "mesh": k})).collect::<Vec<_>>(), "meshes": meshes,
        "materials": (paints.map(|p| json!({"name": p, "pbrMetallicRoughness": {}}))), "accessors": reads, "bufferViews": views, "buffers": [{"byteLength": data.len()}]});
    let mut text = serde_json::to_vec(&info).unwrap();
    while text.len() % 4 != 0 { text.push(b' ') }
    let mut out = vec![];
    for v in [0x46546C67u32, 2, (28 + text.len() + data.len()) as u32, text.len() as u32, 0x4E4F534A] { out.extend(v.to_le_bytes()) }
    out.extend(text);
    for v in [data.len() as u32, 0x004E4942] { out.extend(v.to_le_bytes()) }
    out.extend(data);
    std::fs::write(path, out).expect("write the own models");
}
