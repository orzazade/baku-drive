//! How each street looks: its paving, kerb stone, wear and yellow line. The scout read it off open street photos
//! (mapdata/streets.json); streets nobody photographed take the look of their part of town.
use crate::osm::{Frame, Map, Road, P};
use crate::surface::Skin;
use crate::things::Streets;
use crate::{Tiles, COBBLES, GRASS, GROUND, HOUSES, KERBS, LINES, PAVES_AT, ROADS, ROOFS, WALLS_AT, WATER};
use std::collections::HashMap;

/// Kinds of paving. Where two meet, the first in this list wins.
pub const PAVES: [&str; 9] = ["waves", "setts", "granite", "hexagon", "check", "brick", "slab", "tar", "quay"];
/// Paving nobody saw. Setts, brick, slab and tar are the middle of 894 stretches read from photos (`mapdata/roads/read`): grey with a little warmth, never brown.
const PLAIN: [[f64; 3]; 9] = [[72.0, 70.0, 72.0], [154.0, 148.0, 137.0], [140.0, 138.0, 134.0], [168.0, 160.0, 146.0], [170.0, 167.0, 160.0], [145.0, 137.0, 127.0], [167.0, 159.0, 148.0], [139.0, 131.0, 122.0], [171.0, 170.0, 165.0]];

/// How often a pavement nobody saw gets each kind: the shares of 354 stretches of big streets and 95 of small ones read from photos.
const MAIN: [(f64, usize); 5] = [(0.50, 5), (0.26, 7), (0.11, 6), (0.08, 4), (0.05, 2)];
const SIDE: [(f64, usize); 5] = [(0.33, 7), (0.28, 5), (0.28, 6), (0.06, 4), (0.05, 2)];

#[derive(Clone)]
pub struct Look { pub pave: usize, pub tint: [f32; 3], pub kerb: [f32; 3], pub cobbles: bool, pub worn: f32, pub yellow: bool, pub trees: String, pub houses: String }
pub struct Looks { names: HashMap<String, Look>, driven: HashMap<String, Look>, areas: Vec<(P, P, Look)>, main: [(f64, Look); 5], side: [(f64, Look); 5] }

pub fn linear(c: [f64; 3]) -> [f32; 3] { c.map(|v| { let v = v / 255.0; (if v < 0.04045 { v / 12.92 } else { ((v + 0.055) / 1.055).powf(2.4) }) as f32 }) }

fn look(v: &serde_json::Value) -> Look {
    let text = |k: &str| v[k].as_str().unwrap_or("").to_lowercase();
    let rgb = |k: &str| v[k].as_array().filter(|a| a.len() == 3).map(|a| [0, 1, 2].map(|i| a[i].as_f64().unwrap_or(128.0)));
    let (road, pave) = (text("road"), text("pavement"));
    let has = |w: &[&str]| w.iter().any(|w| road.contains(w));
    let pave = if pave.contains("waves") { 0 } else if pave.contains("setts") { 1 } else if pave.contains("granite") { 2 } else if pave.contains("hexagon") { 3 }
        else if pave.contains("check") || pave.contains("diamond") { 4 } else if pave.contains("brick") || pave.contains("parquet") { 5 } else if pave.contains("limestone") || pave.contains("slab") { 6 }
        else if pave.is_empty() { 2 } else { 7 };
    Look {
        pave, tint: linear(rgb("pavement_rgb").unwrap_or(PLAIN[pave])), kerb: linear(rgb("kerb_rgb").unwrap_or([140.0, 136.0, 128.0])),
        cobbles: road.contains("setts") && !road.contains("asphalt"),
        worn: if has(&["pothole", "broken"]) { 0.95 } else if has(&["patch", "crack", "dusty"]) { 0.75 } else if has(&["light wear", "some wear"]) { 0.35 } else if has(&["worn"]) { 0.6 } else if has(&["smooth", "fresh", "new"]) { 0.15 } else { 0.45 },
        yellow: text("paint").contains("yellow"), trees: text("trees"), houses: text("houses"),
    }
}

impl Looks {
    pub fn read(path: &str, f: &Frame) -> Self {
        let d: serde_json::Value = serde_json::from_slice(&std::fs::read(path).expect("read streets.json")).expect("streets.json as JSON");
        let mut areas: Vec<(P, P, Look)> = d["areas"].as_array().expect("areas").iter().map(|a| {
            let n = |k: &str| a[k].as_f64().unwrap_or_else(|| panic!("an area without {k}"));
            (f.to_m(n("south"), n("west")), f.to_m(n("north"), n("east")), look(a))
        }).collect();
        // The smallest area that holds a spot knows it best.
        areas.sort_by(|a, b| ((a.1[0] - a.0[0]) * (a.1[1] - a.0[1])).total_cmp(&((b.1[0] - b.0[0]) * (b.1[1] - b.0[1]))));
        let plain = |pave: usize, worn: f32, yellow: bool| Look { pave, tint: linear(PLAIN[pave]), kerb: linear([140.0, 136.0, 128.0]), cobbles: false, worn, yellow, trees: String::new(), houses: String::new() };
        Looks { driven: d["streets"].as_object().expect("streets").iter().map(|(k, v)| (k.clone(), look(v))).filter(|x| x.1.pave == 0).map(|(k, l)| (k, Look { pave: 2, tint: linear(PLAIN[2]), ..l })).collect(),
            names: d["streets"].as_object().expect("streets").iter().map(|(k, v)| (k.clone(), look(v))).collect(), areas,
            main: MAIN.map(|(share, pave)| (share, plain(pave, 0.35, false))), side: SIDE.map(|(share, pave)| (share, plain(pave, 0.7, false))) }
    }
    pub fn of(&self, r: &Road, at: P) -> &Look {
        // The arcs lie only where people walk: on the photos of the rest of Nizami Street the pavement is plain grey stone.
        if !matches!(r.kind.as_str(), "pedestrian" | "footway") { if let Some(l) = self.driven.get(&r.name) { return l } }
        if let Some(l) = self.names.get(&r.name) { return l }
        let main = matches!(r.kind.trim_end_matches("_link"), "motorway" | "trunk" | "primary" | "secondary");
        // The box of the Old City with its setts reaches over the avenue below it; no wide street without a name of its own is laid with setts.
        if let Some(a) = self.areas.iter().find(|a| (0..2).all(|k| at[k] >= a.0[k] && at[k] <= a.1[k])) { return if main && a.2.cobbles { Self::pick(&self.main, r, at) } else { &a.2 } }
        Self::pick(if main { &self.main } else { &self.side }, r, at)
    }
    /// One street keeps one paving, over its whole length. A street without a name keeps it for some 300 m.
    fn pick<'a>(from: &'a [(f64, Look)], r: &Road, at: P) -> &'a Look {
        let seed = if r.name.is_empty() { [(at[0] / 300.0).floor(), (at[1] / 300.0).floor()] } else { let h = r.name.bytes().fold(7u32, |h, b| h.wrapping_mul(31).wrapping_add(b as u32)); [(h >> 16) as f64, (h & 0xffff) as f64] };
        let mut left = crate::chance(seed, 77);
        for (share, look) in from { if left < *share { return look } left -= share }
        &from[0].1
    }
}

/// Streets with a name the map knows, for the report.
pub fn known(l: &Looks, m: &Map) -> usize { l.names.keys().filter(|n| m.roads.iter().any(|r| r.name == **n)).count() }

/// How much of a town a spot lies in: beside a street in the middle of it a piece of ground the map says nothing about is old asphalt and no field, also where no house
/// stands near, as before the Government House. Told by the floor space within 300 m: 0.7 and more of the land in the centre, 0.2 where low houses stand in gardens.
struct Town { cols: usize, rows: usize, x0: f64, y0: f64, v: Vec<f32> }
impl Town {
    const CELL: f64 = 50.0;
    fn of(m: &Map, from: (f64, f64), size: (f64, f64)) -> Town {
        let (cols, rows) = ((size.0 / Self::CELL) as usize + 1, (size.1 / Self::CELL) as usize + 1);
        let mut floors = vec![0f64; cols * rows];
        for b in m.buildings.iter().filter(|b| !b.outer.is_empty()) {
            let (x, y) = ((b.outer[0][0] - from.0) / Self::CELL, (b.outer[0][1] - from.1) / Self::CELL);
            if x < 0.0 || y < 0.0 || x as usize >= cols || y as usize >= rows { continue }
            floors[y as usize * cols + x as usize] += crate::osm::area(&b.outer).abs() * (b.height.unwrap_or(6.0) / 3.3).max(1.0);
        }
        let v = (0..cols * rows).map(|k| {
            let (i, j, mut sum, mut n) = ((k % cols) as i64, (k / cols) as i64, 0.0, 0.0);
            for b in -6..=6i64 { for a in -6..=6i64 {
                if a * a + b * b > 36 || i + a < 0 || j + b < 0 || i + a >= cols as i64 || j + b >= rows as i64 { continue }
                sum += floors[(j + b) as usize * cols + (i + a) as usize];
                n += Self::CELL * Self::CELL;
            } }
            ((sum / n - 0.5) / 0.25).clamp(0.0, 1.0) as f32
        }).collect();
        Town { cols, rows, x0: from.0, y0: from.1, v }
    }
    fn at(&self, p: P) -> f32 {
        let (x, y) = (((p[0] - self.x0) / Self::CELL - 0.5).clamp(0.0, self.cols as f64 - 1.001), ((p[1] - self.y0) / Self::CELL - 0.5).clamp(0.0, self.rows as f64 - 1.001));
        let (i, j, a, b) = (x as usize, y as usize, x.fract() as f32, y.fract() as f32);
        let at = |i: usize, j: usize| self.v[j.min(self.rows - 1) * self.cols + i.min(self.cols - 1)];
        (at(i, j) * (1.0 - a) + at(i + 1, j) * a) * (1.0 - b) + (at(i, j + 1) * (1.0 - a) + at(i + 1, j + 1) * a) * b
    }
}

/// Where the ground lies bare, as a map of dots 1 m apart: one set of bits for each tile.
struct Bare { cols: usize, rows: usize, x0: f64, y0: f64, t: Vec<Vec<u64>> }
impl Bare {
    const N: usize = crate::TILE as usize;
    fn of(t: &Tiles) -> Self {
        let mut b = Bare { cols: t.cols, rows: t.rows, x0: t.x0, y0: t.y0, t: vec![vec![]; t.t.len()] };
        crate::side_by_side(b.t.iter_mut().enumerate(), |(k, bits)| {
            let m = &t.t[k][GROUND];
            if m.v.is_empty() { return }
            *bits = vec![0u64; (Self::N * Self::N).div_ceil(64)];
            let (x0, y0) = (t.x0 + (k % t.cols) as f64 * crate::TILE, t.y0 + (k / t.cols) as f64 * crate::TILE);
            for i in m.i.chunks_exact(3) {
                let p = [0, 1, 2].map(|n| { let v = m.v[i[n] as usize]; [v[0] as f64 - x0, v[1] as f64 - y0] });
                let span = |a: usize| { let (lo, hi) = p.iter().fold((f64::MAX, f64::MIN), |s, q| (s.0.min(q[a]), s.1.max(q[a]))); ((lo - 0.5).ceil().max(0.0) as usize, (hi - 0.5).floor().min(Self::N as f64 - 1.0) as i64) };
                let ((i0, i1), (j0, j1)) = (span(0), span(1));
                for j in j0 as i64..=j1 { for i in i0 as i64..=i1 {
                    let q = [i as f64 + 0.5, j as f64 + 0.5];
                    let side = |a: P, b: P| (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
                    let s = [side(p[0], p[1]), side(p[1], p[2]), side(p[2], p[0])];
                    if s.iter().all(|v| *v >= -1e-9) || s.iter().all(|v| *v <= 1e-9) { let n = j as usize * Self::N + i as usize; bits[n / 64] |= 1 << (n % 64) }
                } }
            }
        });
        b
    }
    fn at(&self, x: i64, y: i64) -> bool {
        let n = Self::N as i64;
        if x < 0 || y < 0 || x >= self.cols as i64 * n || y >= self.rows as i64 * n { return false }
        let bits = &self.t[(y / n) as usize * self.cols + (x / n) as usize];
        let k = ((y % n) * n + x % n) as usize;
        !bits.is_empty() && bits[k / 64] >> (k % 64) & 1 == 1
    }
    /// 1 at the edge of bare ground, 0 from 4 m on.
    fn near(&self, p: P) -> f32 {
        let (x, y) = (p[0] - self.x0, p[1] - self.y0);
        let (i, j) = (x.floor() as i64, y.floor() as i64);
        let mut least = 5.0f64;
        for b in j - 4..=j + 4 { for a in i - 4..=i + 4 {
            let d = (a as f64 + 0.5 - x).hypot(b as f64 + 0.5 - y);
            if d < least && self.at(a, b) { least = d }
        } }
        (1.0 - (least - 0.8) / 3.4).clamp(0.0, 1.0) as f32
    }
}

/// One colour for two things that are never in one place: above a half how deep the ground lies under a bridge, below a half how green it is.
fn shade(roof: f32, lush: f32) -> f32 { if roof > 0.0 { 0.5 + 0.5 * roof.min(1.0) } else { 0.5 - 0.5 * lush } }

/// Gives every piece of the ground its place in the paving and its colour. Along a street, paving runs with the street.
/// Roads: uv = metres along and across from the middle, colour = wear, how far from a crossing (0 to 1), half the width / 16. An open square: 0 and 1.
pub fn dress(t: &mut Tiles, s: &Streets, looks: &Looks, m: &Map, skin: &Skin, photo: &crate::real::Real, decks: &crate::level::Lift, fame: &[(P, P)], green: &crate::sky::Green) {
    // Round a famous building, 25 m further than its slabs, lies old asphalt and no field: 1 there, less towards the edge.
    let fame = |p: P| fame.iter().map(|(lo, hi)| { let out = [0, 1].map(|k| (lo[k] - p[k]).max(p[k] - hi[k]).max(0.0)); 1.0 - ((out[0].hypot(out[1]) - 15.0) / 10.0).clamp(0.0, 1.0) as f32 }).fold(0f32, f32::max);
    // How much of the ground around a spot is built up: yards between houses are concrete, open land is dust. A soft map of 10 m squares.
    let (w, h) = ((t.cols as f64 * crate::TILE / 10.0) as usize + 1, (t.rows as f64 * crate::TILE / 10.0) as usize + 1);
    let (x0, y0) = (t.x0, t.y0);
    let mut built = vec![0f32; w * h];
    let town = Town::of(m, (x0, y0), (t.cols as f64 * crate::TILE, t.rows as f64 * crate::TILE));
    crate::side_by_side(built.chunks_mut(w).enumerate(), |(j, row)| for (i, v) in row.iter_mut().enumerate() {
        let p = [x0 + i as f64 * 10.0, y0 + j as f64 * 10.0];
        let n = skin.house.near([p[0] - 14.0, p[1] - 14.0], [p[0] + 14.0, p[1] + 14.0]).len();
        *v = (n as f32 / 2.0).min(1.0).max(fame(p)).max(town.at(p));
    });
    let soft = |built: &[f32], p: P| {
        let (x, y) = (((p[0] - x0) / 10.0).clamp(0.0, w as f64 - 1.001), ((p[1] - y0) / 10.0).clamp(0.0, h as f64 - 1.001));
        let (i, j, a, b) = (x as usize, y as usize, x.fract() as f32, y.fract() as f32);
        let at = |i: usize, j: usize| built[(j.min(h - 1)) * w + i.min(w - 1)];
        (at(i, j) * (1.0 - a) + at(i + 1, j) * a) * (1.0 - b) + (at(i, j + 1) * (1.0 - a) + at(i + 1, j + 1) * a) * b
    };
    // How worn the asphalt is, as a soft map too: where streets meet, one goes over into the other without an edge.
    let mut worn = vec![0f32; w * h];
    crate::side_by_side(worn.chunks_mut(w).enumerate(), |(j, row)| for (i, v) in row.iter_mut().enumerate() {
        let p = [x0 + i as f64 * 10.0, y0 + j as f64 * 10.0];
        *v = s.lane(p).filter(|x| x.off < 30.0).map_or(-1.0, |x| {
            let along = x.run + (p[0] - x.a[0]) * x.u[0] + (p[1] - x.a[1]) * x.u[1];
            photo.worn(x.road, along).unwrap_or_else(|| looks.of(&m.roads[x.road], x.a).worn)
        })
    });
    for _ in 0..2 {
        worn = (0..w * h).map(|k| {
            let (i, j) = (k % w, k / w);
            let near = (j.saturating_sub(1)..=(j + 1).min(h - 1)).flat_map(|b| (i.saturating_sub(1)..=(i + 1).min(w - 1)).map(move |a| b * w + a)).map(|k| worn[k]).filter(|v| *v >= 0.0);
            let (n, all) = near.fold((0.0, 0.0), |s, v| (s.0 + 1.0, s.1 + v));
            if n > 0.0 { all / n } else { -1.0 }
        }).collect();
    }
    for v in &mut worn { *v = v.max(0.0) }
    // How near the next street or yard way is: beside it the yard is paved, further off earth comes through.
    let mut trod = vec![0f32; w * h];
    crate::side_by_side(trod.chunks_mut(w).enumerate(), |(j, row)| for (i, v) in row.iter_mut().enumerate() {
        let p = [x0 + i as f64 * 10.0, y0 + j as f64 * 10.0];
        *v = s.lane(p).map_or(0.0, |x| (1.0 - (x.off as f32 - 8.0) / 10.0).clamp(0.0, 1.0)).max(fame(p));
    });
    let flat = |v: &[f32; 3]| [v[0] as f64, v[1] as f64];
    // Pools and fountains have a pale blue-green floor close under the water, lakes don't: the third colour tells the paint. On ground and grass it tells how deep a spot lies under a bridge: no rain, no sun, only dust.
    let pools: Vec<(P, P)> = m.water.iter().filter(|r| crate::osm::area(r).abs() < 4000.0).map(|r| crate::osm::ends(r)).collect();
    let pool = |p: P| pools.iter().any(|(lo, hi)| (0..2).all(|k| p[k] > lo[k] - 0.5 && p[k] < hi[k] + 0.5)) as u8 as f32;
    let bare = Bare::of(t);
    crate::side_by_side(t.t.iter_mut(), |tile| for (kind, mesh) in tile.iter_mut().enumerate() {
        let (mut uv, mut col): (Vec<[f32; 2]>, Vec<[f32; 3]>);
        if mesh.v.is_empty() { continue }
        let paving = (PAVES_AT..WALLS_AT).contains(&kind);
        if kind == GRASS {
            // How green the satellite saw it; how near the bare ground is: there a lawn frays out, between houses it is kept and ends more sharply.
            uv = mesh.v.iter().map(|v| [v[0], v[1]]).collect();
            col = mesh.v.iter().map(|v| { let (p, b) = (flat(v), soft(&built, flat(v))); [green.lush(p), bare.near(p) * (1.3 - b).clamp(0.45, 1.0), decks.roofs(p) as f32] }).collect();
        } else if [GROUND, WATER, LINES].contains(&kind) {
            uv = mesh.v.iter().map(|v| [v[0], v[1]]).collect();
            col = if kind == LINES { mesh.c.clone() } else { mesh.v.iter().map(|v| [soft(&built, flat(v)), soft(&trod, flat(v)), if kind == WATER { pool(flat(v)) } else { let p = flat(v); shade(decks.roofs(p) as f32, green.lush(p)) }]).collect() };
        } else if kind == HOUSES || kind == ROOFS {
            // Plain stone walls and flat roofs: metres along the wall and up, or metres on the map.
            uv = mesh.v.iter().zip(&mesh.n).map(|(v, n)| if n[2].abs() > 0.7 { [v[0], v[1]] } else { let l = n[0].hypot(n[1]).max(1e-6); [(v[1] * n[0] - v[0] * n[1]) / l, v[2]] }).collect();
            col = mesh.c.clone();
        } else if paving || [ROADS, COBBLES, KERBS].contains(&kind) {
            uv = mesh.v.iter().map(|v| [v[0], v[1]]).collect();
            col = vec![[0.5; 3]; mesh.v.len()];
            let mut c = 0;
            while c < mesh.i.len() {
                // One flat piece: triangles that share their first corner.
                let (first, mut last) = (mesh.i[c], mesh.i[c]);
                while c < mesh.i.len() && mesh.i[c] == first { last = last.max(mesh.i[c + 1]).max(mesh.i[c + 2]); c += 3 }
                let part = first as usize..=last as usize;
                let n = part.clone().count() as f64;
                let mid = part.clone().map(|i| flat(&mesh.v[i])).fold([0.0, 0.0], |a, p| [a[0] + p[0] / n, a[1] + p[1] / n]);
                // An open square is no street: no gutter, no lanes. Half width 1 and "at a crossing" 0 tell the paint so.
                if kind == ROADS && (m.asphalt.iter().any(|a| crate::osm::inside(mid, a)) || skin.open.near(mid, mid).iter().any(|s| crate::osm::inside(mid, &crate::surface::rings(s)[0]))) {
                    for i in part { col[i] = [0.45, 0.0, 1.0] }
                    continue;
                }
                if let Some((_, rgb)) = m.tints.iter().filter(|_| paving).find(|(line, _)| crate::osm::inside(mid, line)) {
                    for i in part { col[i] = linear(*rgb) }
                    continue;
                }
                let street = s.lane(mid).filter(|x| x.off < if paving { 9.0 } else { 30.0 });
                for i in part {
                    let p = flat(&mesh.v[i]);
                    let Some(x) = &street else { if paving { col[i] = linear(PLAIN[kind - PAVES_AT]) } continue };
                    let look = looks.of(&m.roads[x.road], x.a);
                    let d = [p[0] - x.a[0], p[1] - x.a[1]];
                    let (along, across) = (x.run + d[0] * x.u[0] + d[1] * x.u[1], -d[0] * x.u[1] + d[1] * x.u[0]);
                    // The stones by the sea follow the compass, whatever street runs beside them.
                    if !(paving && PAVES[kind - PAVES_AT] == "quay") { uv[i] = [along as f32, if kind == KERBS { mesh.v[i][2] } else { across as f32 }] }
                    col[i] = if kind == KERBS { look.kerb } else if paving { if look.pave == kind - PAVES_AT { look.tint } else { linear(PLAIN[kind - PAVES_AT]) } } else {
                        [soft(&worn, p), s.open(p) as f32, (x.half / 16.0).min(1.0) as f32]
                    };
                }
            }
        } else { continue }
        mesh.uv = uv;
        mesh.c = col;
    })
}

/// The paving of walks and squares away from streets: old stones in the Old City, dark waves around Fountain Square, big slabs elsewhere.
pub fn walk(p: P, f: &Frame) -> usize {
    let near = |lat: f64, lon: f64, r: f64| crate::dist(p, f.to_m(lat, lon)) < r;
    if near(40.3662, 49.8335, 240.0) { 1 } else if arcs(p, f, 0.0) { 0 } else { 2 }
}
/// Whether a spot lies on the Fountains Square or beside the walking zone of Nizami Street, where photos show the big arcs. `more` metres around count too.
pub fn arcs(p: P, f: &Frame, more: f64) -> bool {
    let zone = [(40.37227, 49.83778), (40.37333, 49.8417), (40.3735, 49.84252), (40.37395, 49.84404), (40.37468, 49.84628)].map(|q| f.to_m(q.0, q.1));
    crate::dist(p, f.to_m(40.3713, 49.8369)) < 190.0 + more || zone.windows(2).any(|w| crate::to_wall(p, w[0], w[1]) < 45.0 + more)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn the_middle_of_a_town_is_no_field_and_a_village_is() {
        let house = |x: f64, y: f64, w: f64, high: f64| crate::osm::Building { id: 1, outer: vec![[x, y], [x + w, y], [x + w, y + w], [x, y + w]], holes: vec![], height: Some(high), sat: None, flats: false };
        let row = |w: f64, high: f64, step: usize| { let mut m = Map::default(); for i in (0..2000).step_by(step) { for j in (0..2000).step_by(step) { if (i as f64 - 1000.0).hypot(j as f64 - 1000.0) > 90.0 { m.buildings.push(house(i as f64, j as f64, w, high)) } } } m };
        let (town, village) = (Town::of(&row(30.0, 15.0, 60), (0.0, 0.0), (2000.0, 2000.0)), Town::of(&row(10.0, 4.0, 30), (0.0, 0.0), (2000.0, 2000.0)));
        assert!(town.at([1000.0, 1000.0]) > 0.9 && village.at([1000.0, 1000.0]) < 0.1, "{} {}", town.at([1000.0, 1000.0]), village.at([1000.0, 1000.0]));
    }
    #[test]
    fn a_lawn_knows_where_the_bare_ground_begins() {
        let mut t = Tiles { cols: 2, rows: 1, x0: -100.0, y0: 0.0, t: (0..2).map(|_| (0..=HOUSES).map(|_| Default::default()).collect()).collect(), region: None };
        let m = &mut t.t[1][GROUND];
        for v in [[405.0, 0.0, 0.0], [500.0, 0.0, 0.0], [500.0, 90.0, 0.0], [405.0, 90.0, 0.0]] { m.v.push(v) }
        m.i = vec![0, 1, 2, 0, 2, 3];
        let b = Bare::of(&t);
        assert!(b.near([404.9, 30.0]) > 0.95 && b.near([398.0, 30.0]) == 0.0 && b.near([450.0, 30.0]) == 1.0 && b.near([-50.0, 30.0]) == 0.0);
        let mid = b.near([403.0, 30.0]);
        assert!(mid > 0.3 && mid < 0.8, "{mid}");
    }
}
