//! Streets the way photos show them (mapdata/roads): where the kerbs really run, what is painted on the road, what the pavement is made of.
use crate::{dist, drape_by, ground::Ground, kit::Piece, looks::linear, mix, osm::{self, Map}, things, Net, Tiles, P};
use serde_json::Value;
use std::collections::HashMap;

/// A stretch of street that somebody read. `line`: the map's street as it was drawn on the sheet, before anything moved. `half`: half its width there.
/// `sure`: the photos agreed on how high the camera hung, or at least on what the road looks like, so metres on the sheet are metres. Where the
/// height could be checked, the 3D points had it right within 12% for most: half a metre at a kerb 4 m away.
pub struct Stretch { from: f64, long: f64, line: usize, half: f64, doc: Value, sure: bool }
impl Stretch {
    /// Where something beside the middle really is. When the sheet's metres are not sure, what lies between the kerbs still does: it goes to the
    /// same share of the map's road.
    fn side(&self, o: f64, s: f64) -> Option<f64> {
        if self.sure { return Some(o) }
        let t = s / self.long.max(1.0);
        let (a, b) = (value(&self.doc["left"], t)?, value(&self.doc["right"], t)?);
        let k = (o - a) / (b - a).max(1.0);
        (-0.1..=1.1).contains(&k).then(|| (k * 2.0 - 1.0) * self.half)
    }
}
#[derive(Default)]
pub struct Real { pub all: Vec<Stretch>, lines: Vec<Vec<P>>, far: Vec<Vec<f64>>, of: HashMap<usize, Vec<usize>> }

fn num(v: &Value) -> Option<f64> { v.as_f64() }
fn list(v: &Value) -> impl Iterator<Item = &Value> { v.as_array().into_iter().flatten() }
fn text(v: &Value) -> &str { v.as_str().unwrap_or("") }
fn two(v: &Value) -> Option<(f64, f64)> { Some((num(&v[0])?, num(&v[1])?)) }
fn rgb(v: &Value) -> Option<[f32; 3]> { let s = v.as_str()?.strip_prefix('#')?; let n = u32::from_str_radix(s, 16).ok()?; Some(linear([(n >> 16) as f64, (n >> 8 & 255) as f64, (n & 255) as f64])) }

/// One number, or several spread evenly along the piece: the value at the share `t` of its length.
fn value(v: &Value, t: f64) -> Option<f64> {
    if let Some(n) = num(v) { return Some(n) }
    let a: Vec<f64> = list(v).filter_map(num).collect();
    if a.len() < 2 { return a.first().copied() }
    let k = t.clamp(0.0, 1.0) * (a.len() - 1) as f64;
    let i = (k as usize).min(a.len() - 2);
    Some(a[i] + (a[i + 1] - a[i]) * (k - i as f64))
}

/// Along a line of points: the spot, the way it goes there. The same rule as in photocity's over.rs, so a place on a sheet is the same place here.
fn along(l: &[P], mut s: f64) -> P {
    for (k, w) in l.windows(2).enumerate() { let d = dist(w[0], w[1]); if s <= d || k + 2 == l.len() { return mix(w[0], w[1], s / d.max(1e-6)) } s -= d }
    l[0]
}
/// How far along a line a spot on it is, if it is on the line.
fn on(l: &[P], q: P) -> Option<f64> {
    let (mut s, mut best) = (0.0, (1.5, None));
    for w in l.windows(2) {
        let d = dist(w[0], w[1]);
        let t = (((q[0] - w[0][0]) * (w[1][0] - w[0][0]) + (q[1] - w[0][1]) * (w[1][1] - w[0][1])) / (d * d).max(1e-9)).clamp(0.0, 1.0);
        let off = dist(mix(w[0], w[1], t), q);
        if off < best.0 { best = (off, Some(s + t * d)) }
        s += d;
    }
    best.1
}
fn spot(l: &[P], s: f64, o: f64) -> P {
    let (a, b, p) = (along(l, s - 2.0), along(l, s + 2.0), along(l, s));
    let d = dist(a, b).max(1e-6);
    let d = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
    [p[0] + d[1] * o, p[1] - d[0] * o]
}

const WHITE: [f32; 3] = [0.72, 0.72, 0.68];
const YELLOW: [f32; 3] = [0.44, 0.29, 0.055];

/// What is painted on a lane, drawn for a driver who looks ahead: x forward, y to the right, 4.6 m long in all.
pub fn arrow(of: &str) -> Vec<Vec<(f64, f64)>> {
    if of == "bus" || of == "text" || of == "bike" { return vec![vec![(-0.9, -0.7), (-0.6, -0.7), (-0.6, 0.7), (-0.9, 0.7)], vec![(0.6, -0.7), (0.9, -0.7), (0.9, 0.7), (0.6, 0.7)]] }
    let mut v = if of.contains("ahead") { vec![vec![(-2.3, -0.08), (0.7, -0.08), (0.7, 0.08), (-2.3, 0.08)], vec![(0.7, -0.32), (2.3, 0.0), (0.7, 0.32)]] } else { vec![vec![(-2.3, -0.08), (0.5, -0.08), (0.5, 0.08), (-2.3, 0.08)]] };
    for (word, y) in [("left", -1.0), ("right", 1.0), ("uturn", -1.0)] { if of.ends_with(word) {
        v.push(vec![(-0.3, 0.0), (0.1, 0.0), (1.0, 0.55 * y), (0.75, 0.62 * y)]);
        v.push(vec![(0.35, 0.72 * y), (1.35, 0.42 * y), (1.75, 1.15 * y)]);
    } }
    v
}

impl Real {
    /// `folder`: mapdata/roads with sheets.jsonl and read/. To be read before the net is changed.
    pub fn read(folder: &str, m: &Map, net: &Net) -> Real {
        let lines = |p: std::path::PathBuf| -> Vec<Value> { std::fs::read_to_string(p).unwrap_or_default().lines().filter_map(|l| serde_json::from_str(l).ok()).collect() };
        let folder = std::path::Path::new(folder);
        let sheets: HashMap<String, Value> = lines(folder.join("sheets.jsonl")).into_iter().map(|s| (text(&s["sheet"]).to_string(), s)).collect();
        let mut files: Vec<_> = std::fs::read_dir(folder.join("read")).into_iter().flatten().filter_map(|f| Some(f.ok()?.path())).filter(|p| p.extension().is_some_and(|e| e == "jsonl")).collect();
        files.sort();
        let mut r = Real { lines: net.roads.iter().map(|l| l.iter().map(|i| net.p[*i]).collect()).collect(), ..Default::default() };
        r.far = r.lines.iter().map(|l| { let mut s = vec![0.0; l.len()]; for i in 1..l.len() { s[i] = s[i - 1] + dist(l[i - 1], l[i]) } s }).collect();
        let mut ids: HashMap<i64, Vec<usize>> = HashMap::new();
        for (k, q) in m.roads.iter().enumerate() { ids.entry(q.id).or_default().push(k) }
        for doc in files.into_iter().flat_map(lines) {
            let Some(s) = sheets.get(text(&doc["road"])) else { continue };
            if text(&doc["see"]) == "no" { continue }
            let (from, long, a) = (num(&s["from"]).unwrap_or(0.0), num(&s["long"]).unwrap_or(0.0), two(&s["a"]).unwrap_or((1e9, 1e9)));
            // The map may have changed since the sheet was made: only a street that still goes through both ends of the stretch counts, wherever it begins now.
            let b = two(&s["b"]).unwrap_or((1e9, 1e9));
            let Some((road, from)) = ids.get(&s["road"].as_i64().unwrap_or(0)).into_iter().flatten().find_map(|k| {
                let from = Some(from).filter(|f| r.lines[*k].len() > 1 && dist(along(&r.lines[*k], *f), [a.0, a.1]) < 1.5).or_else(|| on(&r.lines[*k], [a.0, a.1]))?;
                (dist(along(&r.lines[*k], from + long), [b.0, b.1]) < 3.0).then_some((*k, from))
            }) else { continue };
            r.of.entry(road).or_default().push(r.all.len());
            r.all.push(Stretch { from, long, line: road, half: m.roads[road].width / 2.0, sure: num(&s["sure"]).unwrap_or(0.0) > 0.02 || num(&s["clear"]).unwrap_or(0.0) >= 0.55, doc });
        }
        r
    }

    /// The stretch that knows about a spot of a street.
    pub fn at(&self, road: usize, s: f64) -> Option<&Stretch> { self.of.get(&road)?.iter().map(|k| &self.all[*k]).find(|q| s >= q.from - 0.01 && s <= q.from + q.long + 0.01) }

    /// Every point of the net goes to the middle between the real kerbs, and gets the real width. `wide`: half the width at each point of each street.
    /// Gives the metres of street that got real kerbs, and how far the points moved on average.
    pub fn fit(&self, m: &Map, net: &mut Net, wide: &mut [Vec<f64>]) -> (f64, f64) {
        // House walls in 25 m squares: a street never goes into a house, whatever a reader wrote.
        let key = |p: P| ((p[0] / 25.0).floor() as i64, (p[1] / 25.0).floor() as i64);
        let mut walls: HashMap<(i64, i64), Vec<(P, P)>> = HashMap::new();
        for b in &m.buildings { for i in 0..b.outer.len() {
            let (a, c) = (b.outer[i], b.outer[(i + 1) % b.outer.len()]);
            let (lo, hi) = osm::ends(&[a, c]);
            for x in key(lo).0..=key(hi).0 { for y in key(lo).1..=key(hi).1 { walls.entry((x, y)).or_default().push((a, c)) } }
        } }
        let room = |p: P, d: P| -> f64 {
            let k = key(p);
            (-1..=1).flat_map(|x| (-1..=1).map(move |y| (k.0 + x, k.1 + y))).filter_map(|c| walls.get(&c)).flatten().filter_map(|(a, b)| {
                let (e, w) = ([b[0] - a[0], b[1] - a[1]], [a[0] - p[0], a[1] - p[1]]);
                let n = d[0] * e[1] - d[1] * e[0];
                if n.abs() < 1e-9 { return None }
                let (t, u) = ((w[0] * e[1] - w[1] * e[0]) / n, (w[0] * d[1] - w[1] * d[0]) / n);
                (t > 0.0 && (0.0..=1.0).contains(&u)).then_some(t)
            }).fold(24.0, f64::min)
        };
        let (mut metres, mut moves, mut sum) = (0.0, HashMap::<usize, (P, f64)>::new(), (0.0, 0.0));
        for (k, idx) in net.roads.iter().enumerate() {
            if !self.of.contains_key(&k) || m.roads[k].level != 0 { continue }
            let l = &self.lines[k];
            let s = &self.far[k];
            // Middle and half width where both kerbs, or one of them, were seen.
            let mut know: Vec<Option<(f64, f64)>> = (0..l.len()).map(|i| {
                let q = self.at(k, s[i]).filter(|q| q.sure)?;
                let t = (s[i] - q.from) / q.long.max(1.0);
                let out = |side: f64| { let e = spot(l, s[i], side); [e[0] - l[i][0], e[1] - l[i][1]] };
                let (left, right) = (value(&q.doc["left"], t), value(&q.doc["right"], t));
                let (left, right) = match (left, right) { (Some(a), Some(b)) => (a, b), (Some(a), None) => (a, a + 2.0 * wide[k][i]), (None, Some(b)) => (b - 2.0 * wide[k][i], b), _ => return None };
                let (left, right) = (left.max(0.7 - room(l[i], out(-1.0))), right.min(room(l[i], out(1.0)) - 0.7));
                (right - left > 2.6 && right > -4.0 && left < 4.0).then_some(((left + right) / 2.0, (right - left) / 2.0))
            }).collect();
            metres += (1..l.len()).filter(|i| know[*i].is_some()).map(|i| s[i] - s[i - 1]).sum::<f64>();
            // Between two known points up to 45 m apart it runs straight from one to the other; past the last one it goes back to the map within 25 m.
            let seen: Vec<usize> = (0..l.len()).filter(|i| know[*i].is_some()).collect();
            if seen.is_empty() { continue }
            for w in seen.windows(2) { if w[1] - w[0] > 1 && s[w[1]] - s[w[0]] < 45.0 { let (a, b) = (know[w[0]].unwrap(), know[w[1]].unwrap()); for i in w[0] + 1..w[1] { let t = (s[i] - s[w[0]]) / (s[w[1]] - s[w[0]]); know[i] = Some((a.0 + (b.0 - a.0) * t, a.1 + (b.1 - a.1) * t)) } } }
            let fixed = know.clone();
            for i in 0..l.len() { if fixed[i].is_none() {
                let (d, j) = (0..l.len()).filter(|j| fixed[*j].is_some()).map(|j| ((s[i] - s[j]).abs(), j)).min_by(|a, b| a.0.total_cmp(&b.0)).unwrap();
                let (c, h) = fixed[j].unwrap(); let fade = (c.abs() * 12.0).max(25.0);
                if d < fade { let t = d / fade; know[i] = Some((c * (1.0 - t), h + (wide[k][i] - h) * t)) }
            } }
            // Readers and photos jump by some decimetres from sheet to sheet, a kerb does not.
            for _ in 0..3 {
                let old = know.clone();
                for i in 1..l.len().saturating_sub(1) { if let (Some(a), Some(b), Some(c)) = (old[i - 1], old[i], old[i + 1]) { know[i] = Some(((a.0 + 2.0 * b.0 + c.0) / 4.0, (a.1 + 2.0 * b.1 + c.1) / 4.0)) } }
            }
            // Two photos can disagree by metres. A street swings aside by 8 cm a metre at most, and grows wider by 12, so such a jump is spread over its length.
            for _ in 0..40 {
                for i in 1..l.len() { if let (Some(a), Some(b)) = (know[i - 1], know[i]) {
                    let step = s[i] - s[i - 1];
                    let over = |d: f64, most: f64| d.signum() * (d.abs() - most * step).max(0.0) / 2.0;
                    let (c, h) = (over(b.0 - a.0, 0.08), over(b.1 - a.1, 0.12));
                    (know[i - 1], know[i]) = (Some((a.0 + c, a.1 + h)), Some((b.0 - c, b.1 - h)));
                } }
            }
            for i in 0..l.len() {
                let Some((c, h)) = know[i] else { continue };
                let c = c.clamp(-5.0, 5.0);
                let to = spot(l, s[i], c);
                let e = moves.entry(idx[i]).or_insert(([0.0; 2], 0.0));
                // Where streets meet each has its say.
                *e = ([e.0[0] + to[0] - l[i][0], e.0[1] + to[1] - l[i][1]], e.1 + 1.0);
                wide[k][i] = h;
                sum = (sum.0 + c.abs(), sum.1 + 1.0);
            }
        }
        // A crossing pulls on every street that meets there: the same 8 cm a metre goes for all of them, so none gets a kink.
        let mut shift = vec![[0.0; 2]; net.p.len()];
        for (i, (d, n)) in moves { shift[i] = [d[0] / n, d[1] / n] }
        for _ in 0..40 { for l in &net.roads { for w in l.windows(2) {
            let (a, b) = (shift[w[0]], shift[w[1]]);
            let (d, step) = (dist(a, b), dist(net.p[w[0]], net.p[w[1]]));
            if d <= 0.08 * step { continue }
            let k = (d - 0.08 * step) / d / 2.0;
            let by = [(b[0] - a[0]) * k, (b[1] - a[1]) * k];
            shift[w[0]] = [a[0] + by[0], a[1] + by[1]];
            shift[w[1]] = [b[0] - by[0], b[1] - by[1]];
        } } }
        for (p, d) in net.p.iter_mut().zip(&shift) { *p = [p[0] + d[0], p[1] + d[1]] }
        (metres, if sum.1 > 0.0 { sum.0 / sum.1 } else { 0.0 })
    }

    /// How far along its street a point of the net lies.
    pub fn along(&self, road: usize, i: usize) -> f64 { self.far[road][i] }

    /// Kind and width of the pavement beside a spot of a street, `side` 1 for left and -1 for right, as in `sides`.
    pub fn walk(&self, road: usize, s: f64, side: f64) -> Option<(usize, Option<f64>)> {
        let q = self.at(road, s)?;
        let w = list(&q.doc["walk"]).find(|w| text(&w["side"]) == if side > 0.0 { "left" } else { "right" })?;
        let kind = match text(&w["of"]) { // Readers write "waves" for small bricks with wavy edges. The big arcs of Nizami Street are not among what they read.
            "setts" => 1, "granite" => 2, "hexagon" => 3, "check" => 4, "brick" | "waves" => 5, "slab" | "concrete" => 6, _ => 7 };
        Some((kind, num(&w["w"]).filter(|w| (0.6..14.0).contains(w))))
    }
    /// How worn the asphalt is here, from 0 new to 1 broken, if a reader saw it.
    pub fn worn(&self, road: usize, s: f64) -> Option<f32> { self.at(road, s)?.doc["worn"].as_i64().map(|w| [0.08, 0.35, 0.75, 0.95][w.clamp(0, 3) as usize]) }

    /// Whether what is painted on this spot is known from photos, so nothing is to be made up: a clear view, or one that names lines.
    pub fn painted(&self, road: usize, s: f64) -> bool { self.at(road, s).is_some_and(|q| {
        let lines = list(&q.doc["lines"]).next().is_some();
        (text(&q.doc["see"]) == "good" || lines) && (!lines || q.side(0.0, s - q.from).is_some())
    }) }

    /// Paints what the readers saw. Gives metres of line and arrows, and adds the crossings to `zebras`.
    pub fn paint(&self, t: &mut Tiles, pieces: &mut Vec<Piece>, g: &Ground, up: f64, zebras: &mut Vec<crate::walks::Zebra>) -> (f64, usize) {
        let (mut metres, mut arrows) = (0.0, 0);
        for q in &self.all {
            let l = &self.lines[q.line];
            // A spot whose place is not known is not a number, and `shape` leaves out what has such a corner.
            let on = |s: f64, o: f64| q.side(o, s).map_or([f64::NAN; 2], |o| spot(l, q.from + s, o));
            let mut shape = |p: &[P], colour: [f32; 3], up: f64| {
                if p.iter().any(|p| p[0].is_nan()) { return }
                let mut p = p.to_vec();
                if osm::area(&p) < 0.0 { p.reverse() }
                if osm::area(&p) < 0.002 { return }
                let to = t.of(p[0], crate::LINES);
                drape_by(to, g, &p, &|_| up, false);
                to.paint(colour);
            };
            // Mended asphalt lies under everything else.
            for o in list(&q.doc["patch"]) {
                let (Some(s), Some(w), Some(c)) = (two(&o["s"]), two(&o["o"]), rgb(&o["tone"])) else { continue };
                shape(&[on(s.0, w.0), on(s.1, w.0), on(s.1, w.1), on(s.0, w.1)], c, up * 0.4);
            }
            // Old train rails sunk in the asphalt: two of steel, 1.52 m apart, each with its dark groove inside.
            for o in list(&q.doc["strip"]).filter(|o| text(&o["of"]) == "track") {
                let Some(w) = two(&o["o"]) else { continue };
                let n = (q.long / 2.5).ceil().max(1.0);
                for k in 0..n as usize { for side in [-1.0, 1.0] {
                    let (a, b) = (q.long * k as f64 / n, q.long * (k + 1) as f64 / n);
                    let mut bar = |x: f64, half: f64, colour: [f32; 3]| { let x = (w.0 + w.1) / 2.0 + side * x; shape(&[on(a, x - half), on(b, x - half), on(b, x + half), on(a, x + half)], colour, up) };
                    bar(0.80, 0.036, [0.23, 0.21, 0.19]);
                    bar(0.735, 0.029, [0.025, 0.022, 0.02]);
                } }
            }
            for o in list(&q.doc["lines"]) {
                let colour = if text(&o["colour"]) == "yellow" { YELLOW } else { WHITE };
                let (from, to) = (num(&o["from"]).unwrap_or(0.0).max(0.0), num(&o["to"]).unwrap_or(q.long).min(q.long));
                let mut bar = |a: f64, b: f64, side: f64, half: f64| {
                    let n = ((b - a) / 2.5).ceil().max(1.0) as usize;
                    for k in 0..n {
                        let (a, b) = (a + (b - a) * k as f64 / n as f64, a + (b - a) * (k + 1) as f64 / n as f64);
                        let (Some(x), Some(y)) = (value(&o["o"], a / q.long), value(&o["o"], b / q.long)) else { return };
                        shape(&[on(a, x + side - half), on(b, y + side - half), on(b, y + side + half), on(a, x + side + half)], colour, up);
                    }
                    metres += b - a;
                };
                match (text(&o["of"]), two(&o["dash"])) {
                    ("dash", d) => {
                        let (long, gap) = d.unwrap_or((3.0, 5.0));
                        let round = (long + gap).max(0.8);
                        let first = num(&o["first"]).unwrap_or(gap / 2.0);
                        let mut s = first - ((first - from) / round).ceil() * round;
                        while s < to { if s + long > from { bar(s.max(from), (s + long).min(to), 0.0, 0.07) } s += round }
                    }
                    ("double", _) => { bar(from, to, -0.13, 0.06); bar(from, to, 0.13, 0.06) }
                    _ => bar(from, to, 0.0, 0.065),
                }
            }
            for o in list(&q.doc["zebra"]) {
                let (Some(s), Some(w)) = (two(&o["s"]), two(&o["o"])) else { continue };
                // From the first stripe to the last, over the middle of them.
                let (a, b) = (on((s.0 + s.1) / 2.0, w.0), on((s.0 + s.1) / 2.0, w.1));
                let wide = dist(a, b);
                if wide > 2.0 { zebras.push(crate::walks::Zebra { mid: crate::mix(a, b, 0.5), across: [(b[0] - a[0]) / wide, (b[1] - a[1]) / wide], half: wide / 2.0 }) }
                let n = ((w.1 - w.0) / 1.0).round().max(1.0) as usize;
                let step = (w.1 - w.0) / n as f64;
                for k in 0..n {
                    let a = w.0 + step * k as f64;
                    shape(&[on(s.0, a), on(s.1, a), on(s.1, a + step * 0.5), on(s.0, a + step * 0.5)], WHITE, up);
                    if text(&o["colour"]) == "yellow" { shape(&[on(s.0, a + step * 0.5), on(s.1, a + step * 0.5), on(s.1, a + step), on(s.0, a + step)], YELLOW, up) }
                }
            }
            for o in list(&q.doc["stop"]) { if let (Some(s), Some(w)) = (num(&o["s"]), two(&o["o"])) { shape(&[on(s - 0.2, w.0), on(s + 0.2, w.0), on(s + 0.2, w.1), on(s - 0.2, w.1)], WHITE, up) } }
            for o in list(&q.doc["hatch"]) {
                let (Some(s), Some(w)) = (two(&o["s"]), two(&o["o"])) else { continue };
                let colour = if text(&o["colour"]) == "yellow" { YELLOW } else { WHITE };
                for (a, b, c, d) in [(s.0, s.1, w.0, w.0 + 0.12), (s.0, s.1, w.1 - 0.12, w.1), (s.0, s.0 + 0.12, w.0, w.1), (s.1 - 0.12, s.1, w.0, w.1)] { shape(&[on(a, c), on(b, c), on(b, d), on(a, d)], colour, up) }
                let high = w.1 - w.0;
                let mut a = s.0 - high;
                // Slanted bars, cut off where the area ends.
                while a < s.1 {
                    let (lo, hi) = ((s.0 - a).max(0.0), (s.1 - a - 0.3).min(high));
                    if hi - lo > 0.2 { shape(&[on(a + lo, w.0 + lo), on(a + lo + 0.3, w.0 + lo), on(a + hi + 0.3, w.0 + hi), on(a + hi, w.0 + hi)], colour, up) }
                    a += 1.5;
                }
            }
            for o in list(&q.doc["arrow"]) {
                let (Some(s), Some(w), way) = (num(&o["s"]), num(&o["o"]), if num(&o["way"]) == Some(-1.0) { -1.0 } else { 1.0 }) else { continue };
                let of = text(&o["of"]);
                arrows += 1;
                for p in arrow(of) { shape(&p.iter().map(|(x, y)| on(s + x * way, w + y * way)).collect::<Vec<P>>(), WHITE, up) }
            }
            for o in list(&q.doc["hump"]) {
                let Some(s) = num(&o["s"]) else { continue };
                let (Some(a), Some(b)) = (value(&q.doc["left"], s / q.long), value(&q.doc["right"], s / q.long)) else { continue };
                if text(&o["of"]) != "black-yellow" { continue }
                let n = ((b - a - 0.6) / 0.5).floor().max(1.0) as usize;
                for k in 0..n { let x = a + 0.3 + 0.5 * k as f64; shape(&[on(s - 0.25, x), on(s + 0.25, x), on(s + 0.25, x + 0.5), on(s - 0.25, x + 0.5)], if k % 2 == 0 { YELLOW } else { [0.02; 3] }, up) }
            }
            for o in list(&q.doc["lid"]) {
                let (Some(s), Some(w)) = (num(&o[1]), num(&o[2])) else { continue };
                let (p, a, b) = (on(s, w), on(s - 1.0, w), on(s + 1.0, w));
                if p[0].is_nan() || a[0].is_nan() || b[0].is_nan() { continue }
                let d = dist(a, b).max(1e-6);
                pieces.push(things::piece(if text(&o[0]) == "drain" { "StreetDrain" } else { "ManholeLid" }, p, g.at(p), [(b[0] - a[0]) / d, (b[1] - a[1]) / d]));
            }
        }
        (metres, arrows)
    }

    /// What stands on the pavements: the word, the spot, and the way it looks (to the road).
    pub fn stand(&self) -> Vec<(String, P, P)> {
        self.all.iter().flat_map(|q| list(&q.doc["stand"]).filter_map(move |o| {
            let (s, w) = (num(&o[1])?, num(&o[2])?);
            let l = &self.lines[q.line];
            let (p, mid) = (spot(l, q.from + s, q.side(w, s)?), spot(l, q.from + s, 0.0));
            let d = dist(p, mid).max(0.1);
            Some((text(&o[0]).to_string(), p, [(mid[0] - p[0]) / d, (mid[1] - p[1]) / d]))
        })).collect()
    }

    /// Whether cars park on this side (1 left, -1 right). Nothing when no photo tells.
    pub fn parked(&self, road: usize, s: f64, side: f64) -> Option<bool> {
        let q = self.at(road, s)?;
        let here = list(&q.doc["parked"]).any(|p| text(&p["side"]) == if side > 0.0 { "left" } else { "right" });
        (here || text(&q.doc["see"]) == "good").then_some(here)
    }

    /// Railings and hedges along the street, in pieces: the part, the spot, the way it runs, how much it is stretched.
    pub fn fences(&self) -> Vec<(&'static str, P, P, f64)> {
        let mut all = vec![];
        for q in &self.all { for o in list(&q.doc["strip"]) {
            let (part, each) = match text(&o["of"]) { "rail" => ("FenceIron", 2.0), "hedge" => ("HedgePiece", 2.0), _ => continue };
            let Some(w) = two(&o["o"]) else { continue };
            let n = (q.long / each).round().max(1.0) as usize;
            for k in 0..n {
                let s = q.long * (k as f64 + 0.5) / n as f64;
                let Some(o) = q.side((w.0 + w.1) / 2.0, s) else { continue };
                let l = &self.lines[q.line];
                let (p, a, b) = (spot(l, q.from + s, o), spot(l, q.from + s - 0.5, o), spot(l, q.from + s + 0.5, o));
                let d = dist(a, b).max(1e-6);
                all.push((part, p, [(b[0] - a[0]) / d, (b[1] - a[1]) / d], q.long / n as f64 / each));
            }
        } }
        all
    }

    /// Strips of grass (true) or bare earth along the street.
    pub fn beds(&self) -> Vec<(Vec<P>, bool)> {
        self.all.iter().flat_map(|q| list(&q.doc["strip"]).filter_map(move |o| {
            let green = match text(&o["of"]) { "grass" | "flowers" | "hedge" => true, "earth" => false, _ => return None };
            let w = two(&o["o"])?;
            if !(0.4..12.0).contains(&(w.1 - w.0).abs()) { return None }
            let edge = |o: f64| (0..=4).filter_map(|k| { let s = q.long * k as f64 / 4.0; Some(spot(&self.lines[q.line], q.from + s, q.side(o, s)?)) }).collect::<Vec<_>>();
            let (mut ring, mut back) = (edge(w.0), edge(w.1));
            back.reverse();
            ring.extend(back);
            (ring.len() == 10).then_some((ring, green))
        })).collect()
    }

    /// The map's streets as they were before anything moved, for the tool that makes the sheets.
    pub fn line(&self, road: usize) -> &[P] { &self.lines[road] }
}
