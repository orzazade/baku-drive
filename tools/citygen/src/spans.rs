//! What a driver sees of a bridge and of a tunnel: facings, railings, beams and pillars, walls of cast panels, roofs with lamps, stone fronts. `level.rs`
//! says where a road leaves the ground and where its edges are; here pieces of about 5 m are laid along those edges. The pieces are models
//! (art/spans, made by the repo baku-buildings), each with plain boxes that a car runs into: those go into a shape of their own that nobody sees.
use crate::ground::Ground;
use crate::kit::Piece;
use crate::level::{wall as plain_wall, Lift, Plan, ROOF};
use crate::osm::P;
use crate::{dist, mix, Tiles, UNSEEN};
#[path = "over.rs"]
pub mod over;
use std::collections::HashMap;

/// What lies at the edge of a road that is not on the ground.
#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Side { Deck, Foot, Cut, Tunnel }
/// One spot of an edge: where, how high the road is there, how high the ground is.
#[derive(Clone, Copy, Debug)]
pub struct Spot { pub p: P, pub road: f64, pub ground: f64 }
/// An edge, with the road on its left and the outside on its right.
#[derive(Clone, Debug)]
pub struct Rim { pub side: Side, pub sheet: usize, pub line: Vec<Spot> }

/// A bridge is open from this height on; below it stands on walls.
pub const OPEN: f64 = 3.0;
/// The road is as wide as before: the kerb walk of a tunnel wall stands outside of it, but for this much.
const TOE: f64 = 0.2;
/// The top of a ramp wall over the ground beside it.
const CAP: f64 = 0.12;

struct Part { name: &'static str, low: [f64; 3], top: [f64; 3], /// How far it reaches to its left.
    high: f64, long: f64, hits: Vec<([f64; 3], [f64; 3])>, /// What stands on every joint of a row, and lengths with other stones.
    post: Option<String>, others: Vec<String> }
/// How one tunnel looks. Names of families: `wall` "WallRelief" stands for WallReliefA, WallReliefB.
#[derive(Clone, Debug)]
struct Look { from: P, to: P, portal: String, wall: String, left: Option<String>, ceiling: String, lamp: String, wing: String, yellow: bool }
#[derive(Default)]
pub struct Kit { parts: HashMap<String, Part>, looks: Vec<Look>, bridges: Vec<(P, P, Style)>, /// One of a kind: the piece, its middle, its turn from east against the clock.
    single: Vec<(String, P, f64)>, pub foot: Vec<(P, P, i64)>, pub stairs: Vec<(P, f64, String)>, /// Walls beside big roads that a photo or the map knows: the piece, its line with the road on its right.
    pub walls: Vec<(String, Vec<P>)> }

fn three(v: &serde_json::Value) -> [f64; 3] { [0, 1, 2].map(|k| v[k].as_f64().unwrap_or(0.0)) }
fn text(v: &serde_json::Value) -> Option<String> { v.as_str().map(str::to_string) }
/// "WallReliefA" is one of the family "WallRelief", "PortalConcrete11" the one for 11 m.
fn family(s: &str) -> String { s.trim_end_matches(|c: char| c.is_ascii_digit()).trim_end_matches(['A', 'B', 'C', 'D']).to_string() }

impl Kit {
    /// The folder art/spans: `Bridges.json` and `Tunnels.json` with the sizes, `TunnelPlaces.json` with the places. Nothing there: all stays plain.
    pub fn read(folder: &str, to_m: &dyn Fn(f64, f64) -> P) -> Kit {
        let read = |n: &str| std::fs::read_to_string(format!("{folder}/{n}")).ok().map(|s| serde_json::from_str::<serde_json::Value>(&s).unwrap_or_else(|e| panic!("{folder}/{n}: {e}")));
        let mut kit = Kit::default();
        for (file, first) in [("Bridges.json", "Span"), ("Tunnels.json", "Tube"), ("RoadWalls.json", "Side"), ("FootBridges.json", "Over"), ("Statues.json", "Stat"), ("Martyrs.json", "Mart"), ("Fountains.json", "Fount"), ("Underpass.json", "Under")] {
            // Some makers write a list, others a table by name.
            let pieces: Vec<(String, serde_json::Value)> = match read(file) {
                Some(serde_json::Value::Object(o)) => o.into_iter().collect(),
                Some(serde_json::Value::Array(l)) => l.into_iter().map(|v| (text(&v["name"]).unwrap_or_else(|| panic!("{file}: a piece with no name")), v)).collect(),
                _ => vec![],
            };
            for (name, v) in &pieces {
                let side = |i: usize| ["x", "y", "z"].map(|k| v["size"][k][i].as_f64().unwrap_or(0.0));
                let (low, high) = if v["size"].is_object() { (side(0), side(1)) } else if v["box"].is_array() { (three(&v["box"][0]), three(&v["box"][1])) } else { (three(&v["low"]), three(&v["high"])) };
                let long = v["length"].as_f64().or(v["repeats"].as_f64()).unwrap_or(high[0] - low[0]);
                let hits = v["hit"].as_array().cloned().unwrap_or_else(|| v["hit"].is_object().then(|| v["hit"].clone()).into_iter().collect()).iter().map(|h| (three(&h["middle"]), three(&h["size"]))).collect();
                assert!(!kit.parts.contains_key(name), "{file}: there are two pieces called {name}");
                kit.parts.insert(name.clone(), Part { name: Box::leak(format!("{first}{name}").into_boxed_str()), low, top: high, high: high[1], long, hits, post: text(&v["post"]), others: v["variants"].as_array().into_iter().flatten().filter_map(text).collect() });
            }
        }
        for v in read("TunnelPlaces.json").as_ref().and_then(|v| v.as_array()).into_iter().flatten() {
            let at = to_m(v["at"][0].as_f64().unwrap(), v["at"][1].as_f64().unwrap());
            if let Some(piece) = text(&v["piece"]) { kit.stairs.push((at, v["down"].as_f64().unwrap_or(0.0), piece)); continue }
            let name = |k: &str, or: &str| family(&text(&v[k]).unwrap_or(or.to_string()));
            kit.looks.push(Look { from: at, to: to_m(v["to"][0].as_f64().unwrap(), v["to"][1].as_f64().unwrap()), portal: name("portal", "PortalConcrete"), wall: name("wall", "WallRelief"),
                left: text(&v["wall_left"]).map(|w| family(&w)), ceiling: name("ceiling", "CeilingBeams"), lamp: text(&v["lamp_piece"]).unwrap_or("LampsStrip".into()), wing: name("wing", "WingConcrete"), yellow: v["lamps"] == "yellow" });
        }
        for v in read("BridgePlaces.json").as_ref().and_then(|v| v.as_array()).into_iter().flatten() {
            let end = |k: &str| to_m(v[k][0].as_f64().unwrap(), v[k][1].as_f64().unwrap());
            if v["kind"] == "foot" { kit.foot.push((end("at"), end("to"), v["osm"].as_i64().unwrap_or(0))); continue }
            let name = |k: &str, or: &str| text(&v[k]).unwrap_or(or.to_string());
            let rail = name("parapet", "ParapetLace");
            let last = if rail == "ParapetLily" { "ParapetEndCream" } else { "ParapetEnd" };
            kit.bridges.push((end("at"), end("to"), Style { edge: name("edge", "EdgeWing"), end: last.into(), box_girder: v["underside"] == "BoxMiddle", foot: name("abutment", "AbutmentStone"), pillar: family(&name("pillar", "PillarFlare8")), rail }));
            if let Some(s) = text(&v["special"]) { kit.single.push((s, end("special_at"), v["special_turn"].as_f64().unwrap_or(0.0))) }
        }
        for v in read("RoadWallPlaces.json").as_ref().and_then(|v| v.as_array()).into_iter().flatten() {
            let kind = text(&v["kind"]).unwrap_or_default();
            // Steps on a hill have to fit its slope: not yet.
            if kind == "StairFlight" { continue }
            kit.walls.push((kind, v["line"].as_array().into_iter().flatten().map(|q| to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect()));
        }
        kit
    }
    pub fn is_empty(&self) -> bool { self.parts.is_empty() }
    fn has(&self, n: &str) -> bool { self.parts.contains_key(n) }
    /// The members of a family, WallReliefA and WallReliefB, or the one piece of that name.
    fn all(&self, family: &str) -> Vec<String> {
        let v: Vec<String> = ["A", "B", "C", "D"].iter().map(|l| format!("{family}{l}")).filter(|n| self.has(n)).collect();
        if v.is_empty() && self.has(family) { vec![family.to_string()] } else { v }
    }
    /// The one of a family that fits an opening best, and how much it has to be stretched.
    fn fits(&self, family: &str, wide: f64) -> Option<(String, f64)> {
        [8.0, 11.0, 13.0, 15.0].iter().map(|w| (format!("{family}{w}"), wide / w)).filter(|x| self.has(&x.0)).min_by(|a, b| a.1.ln().abs().total_cmp(&b.1.ln().abs()))
    }
    /// How the tunnel at `p` looks: as its photo, or as most of its length.
    fn look(&self, p: P, long: f64) -> Look {
        let far = |l: &Look| crate::to_wall(p, l.from, l.to);
        if let Some(l) = self.looks.iter().filter(|l| far(l) < 60.0).min_by(|a, b| far(a).total_cmp(&far(b))) { return l.clone() }
        let n = |s: &str| s.to_string();
        if long < 100.0 { Look { from: p, to: p, portal: n("PortalConcrete"), wall: n("WallConcrete"), left: None, ceiling: n("CeilingBeams"), lamp: n("LampsSquare"), wing: n("WingConcrete"), yellow: false } }
        else { Look { from: p, to: p, portal: n("PortalConcrete"), wall: n("WallRelief"), left: None, ceiling: n("CeilingBeams"), lamp: n("LampsStrip"), wing: n("WingRelief"), yellow: false } }
    }
}

/// How one bridge looks: all its spans and both its sides alike.
#[derive(Clone, Debug)]
struct Style { edge: String, rail: String, end: String, box_girder: bool, foot: String, pillar: String }
/// The line `y` metres to the left. In a bend both pieces that meet there use the same spot, or the gap between them shows as a dark triangle under the deck.
fn beside(line: &[Spot], y: f64) -> Vec<P> {
    (0..line.len()).map(|i| {
        let (p, a, b) = (line[i].p, line[i.saturating_sub(1)].p, line[(i + 1).min(line.len() - 1)].p);
        let (u, v) = (if i > 0 { way(a, p) } else { way(p, b) }, if i + 1 < line.len() { way(p, b) } else { way(a, p) });
        // Longer in the corner, as with a picture frame; a hairpin gets no spike.
        let k = 1.0 / (1.0 + u[0] * v[0] + u[1] * v[1]).max(0.5);
        [p[0] - (u[1] + v[1]) * k * y, p[1] + (u[0] + v[0]) * k * y]
    }).collect()
}
/// How much longer the pieces between these points have to be at their two ends, or a bend leaves a wedge open between them. A piece reaches `left` and `right` metres
/// to the sides of the line: where it bends to the left its right side parts, and the other way round.
fn overlaps(line: &[P], left: f64, right: f64) -> Vec<[f64; 2]> {
    let at: Vec<f64> = (0..line.len()).map(|i| {
        if i == 0 || i + 1 == line.len() || dist(line[i - 1], line[i]) < 0.05 || dist(line[i], line[i + 1]) < 0.05 { return 0.0 }
        let (u, v) = (way(line[i - 1], line[i]), way(line[i], line[i + 1]));
        let turn = (u[0] * v[1] - u[1] * v[0]).atan2(u[0] * v[0] + u[1] * v[1]);
        (if turn > 0.0 { right } else { left }) * (turn.abs().min(0.8) / 2.0).tan()
    }).collect();
    at.windows(2).map(|w| [w[0], w[1]]).collect()
}
/// A bridge without a photo. The big junctions are box girders with thin edges, ramps and motorways beams side by side behind upright panels.
fn style(long: f64, n: usize) -> Style {
    let s = |edge: &str, rail: &str, box_girder: bool, foot: &str, pillar: &str| Style { edge: edge.into(), rail: rail.into(), end: "ParapetEnd".into(), box_girder, foot: foot.into(), pillar: pillar.into() };
    if long > 260.0 { s("EdgeWing", ["ParapetLace", "ParapetLace", "ParapetStar"][n % 3], true, "AbutmentStone", "PillarFlare") }
    else if long > 90.0 { s("EdgePanel", ["ParapetPipe", "ParapetLace"][n % 2], false, "AbutmentStone", "PillarRound") }
    else { s("EdgePanel", ["ParapetPipe", "ParapetLoops"][n % 2], false, "AbutmentConcrete", "PillarRound") }
}

fn way(a: P, b: P) -> P { let d = dist(a, b).max(1e-9); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] }
fn between(a: Spot, b: Spot, t: f64) -> Spot { Spot { p: mix(a.p, b.p, t), road: a.road + (b.road - a.road) * t, ground: a.ground + (b.ground - a.ground) * t } }

/// Lines without a real corner in them. The edges come out of joined shapes and have small steps: only what is still a corner at 30 cm counts.
fn runs(line: &[Spot]) -> Vec<Vec<Spot>> {
    fn thin(l: &[Spot], a: usize, b: usize, keep: &mut Vec<usize>) {
        let far = (a + 1..b).map(|i| (i, crate::to_wall(l[i].p, l[a].p, l[b].p))).max_by(|x, y| x.1.total_cmp(&y.1));
        if let Some((i, d)) = far { if d > 0.3 { thin(l, a, i, keep); keep.push(i); thin(l, i, b, keep) } }
    }
    if line.len() < 2 { return vec![] }
    let mut keep = vec![0];
    // A ring that closes has no line from its first to its last spot: cut it in two.
    if dist(line[0].p, line[line.len() - 1].p) < 0.5 { let m = line.len() / 2; thin(line, 0, m, &mut keep); keep.push(m); thin(line, m, line.len() - 1, &mut keep) } else { thin(line, 0, line.len() - 1, &mut keep) }
    keep.push(line.len() - 1);
    let mut out = vec![];
    let mut from = 0;
    for w in keep.windows(3) {
        let (u, v) = (way(line[w[0]].p, line[w[1]].p), way(line[w[1]].p, line[w[2]].p));
        if u[0] * v[0] + u[1] * v[1] < 0.7 { out.push(line[from..=w[1]].to_vec()); from = w[1] }
    }
    out.push(line[from..].to_vec());
    out
}

/// The line in equal steps of about `every` metres.
fn steps(line: &[Spot], every: f64) -> Vec<Spot> {
    let mut far = vec![0.0];
    for w in line.windows(2) { far.push(far[far.len() - 1] + dist(w[0].p, w[1].p)) }
    let long = far[far.len() - 1];
    let n = (long / every).round().max(1.0) as usize;
    let mut k = 0;
    (0..=n).map(|i| {
        let d = long * i as f64 / n as f64;
        while k + 2 < far.len() && far[k + 1] < d { k += 1 }
        between(line[k], line[k + 1], ((d - far[k]) / (far[k + 1] - far[k]).max(1e-9)).clamp(0.0, 1.0))
    }).collect()
}
fn length(line: &[Spot]) -> f64 { line.windows(2).map(|w| dist(w[0].p, w[1].p)).sum() }
/// The line moved `by` metres to its right.
fn moved(line: &[Spot], by: f64) -> Vec<Spot> {
    (0..line.len()).map(|i| {
        let (a, b) = (line[i.saturating_sub(1)].p, line[(i + 1).min(line.len() - 1)].p);
        let u = way(a, b);
        Spot { p: [line[i].p[0] + u[1] * by, line[i].p[1] - u[0] * by], ..line[i] }
    }).collect()
}

/// Is there an open cut or a tunnel at `p`?
/// The same by another distance at each spot.
fn shifted(line: &[Spot], by: &[f64]) -> Vec<Spot> {
    (0..line.len()).map(|i| moved(&line[i.saturating_sub(1)..(i + 2).min(line.len())], by[i])[i.min(1)]).collect()
}
/// How far to the outside a wall may stand at each spot of the edge, `far` at most: half of what is left to the next tunnel, and never a jump.
fn set_back(run: &[Spot], far: f64, taken: &dyn Fn(P) -> bool) -> Vec<f64> {
    let mut room = vec![far; run.len()];
    let mut by = 0.3;
    while by < 2.0 * far + 0.3 { for (k, q) in shifted(run, &vec![by; run.len()]).iter().enumerate() { if room[k] == far && taken(q.p) { room[k] = ((by - 0.3) / 2.0).clamp(0.0, far - 0.02) } } by += 0.15 }
    for way in [false, true] { for n in 1..run.len() { let (i, k) = if way { (run.len() - 1 - n, run.len() - n) } else { (n, n - 1) }; let d = crate::dist(run[i].p, run[k].p); room[i] = room[i].min(room[k] + 0.1 * d) } }
    room
}
fn deep(plan: &Plan, p: P) -> bool { plan.down.near(p, p).iter().any(|s| crate::osm::inside(p, &crate::surface::rings(s)[0])) }

pub struct Dress<'a> { pub kit: &'a Kit, pub t: &'a mut Tiles, pub g: &'a Ground, pub out: &'a mut Vec<Piece>, pub metres: [f64; 4], pub stood: [usize; 3], pub asphalt: Option<Asphalt> }

/// The asphalt of the roads off the ground as it is laid, in squares of 4 m: what stands under one road may not come through the next. Where ramps meet up on a bridge, stones
/// and a whole pillar stood in the lanes.
#[derive(Default)]
pub struct Asphalt(HashMap<(i32, i32), Vec<[[f32; 3]; 3]>>);
impl Asphalt {
    pub fn add(&mut self, t: [[f32; 3]; 3]) {
        let k = |v: f32| (v / 4.0).floor() as i32;
        let end = |a: usize| (k(t[0][a].min(t[1][a]).min(t[2][a])), k(t[0][a].max(t[1][a]).max(t[2][a])));
        for x in end(0).0..=end(0).1 { for y in end(1).0..=end(1).1 { self.0.entry((x, y)).or_default().push(t) } }
    }
    /// The parts of an edge that are one. Where asphalt goes on beside it at the same height, two pieces of road only meet: a wall there stood in the middle of a junction.
    fn edges(&self, line: &[Spot]) -> Vec<Vec<Spot>> {
        let mut open: Vec<(bool, f64)> = line.windows(2).map(|w| {
            let (u, m, z) = (way(w[0].p, w[1].p), mix(w[0].p, w[1].p, 0.5), (w[0].road + w[1].road) / 2.0);
            // `over` counts from 1.3 m below to a hand above: half a metre up is where it is level, give or take.
            let level = [0.35, 0.8].iter().all(|k| { let h = self.over([m[0] + u[1] * k, m[1] - u[0] * k], z + 0.5); h > 0.1 && h < 1.0 });
            // Another road less than a railing's height over it: the railing would come out of that one.
            let buried = [0.0, 0.3].iter().all(|k| { let h = self.over([m[0] + u[1] * k, m[1] - u[0] * k], z + 1.5); h > 0.05 && h < 1.25 });
            (level || buried, dist(w[0].p, w[1].p))
        }).collect();
        // No opening and no piece of railing is shorter than a car.
        for (what, least) in [(true, 4.0), (false, 4.0)] {
            let mut i = 0;
            while i < open.len() {
                let n = open[i..].iter().take_while(|o| o.0 == open[i].0).count();
                if open[i].0 == what && n < open.len() && open[i..i + n].iter().map(|o| o.1).sum::<f64>() < least { for o in &mut open[i..i + n] { o.0 = !what } }
                i += n;
            }
        }
        let mut out: Vec<Vec<Spot>> = vec![vec![]];
        for (w, (open, _)) in line.windows(2).zip(open) {
            let last = out.last_mut().expect("a part");
            if open { if !last.is_empty() { out.push(vec![]) } continue }
            if last.is_empty() { last.push(w[0]) }
            last.push(w[1]);
        }
        out.retain(|l| l.len() > 1);
        out
    }
    /// How far something that is `z` high at `p` comes out of the lowest asphalt there, if that is no more than 1.3 m below it: a deck further down is another storey.
    fn over(&self, p: P, z: f64) -> f64 {
        let k = |v: f64| (v / 4.0).floor() as i32;
        self.0.get(&(k(p[0]), k(p[1]))).into_iter().flatten().filter_map(|t| {
            let q = |i: usize| [t[i][0] as f64, t[i][1] as f64];
            let (a, b, c) = (q(0), q(1), q(2));
            let d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
            if d.abs() < 1e-9 { return None }
            let u = ((p[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (p[1] - a[1])) / d;
            let w = ((b[0] - a[0]) * (p[1] - a[1]) - (p[0] - a[0]) * (b[1] - a[1])) / d;
            if u < 0.0 || w < 0.0 || u + w > 1.0 { return None }
            let h = z - (t[0][2] as f64 + u * (t[1][2] - t[0][2]) as f64 + w * (t[2][2] - t[0][2]) as f64);
            (h > -0.03 && h < 1.3).then_some(h + 0.05)
        }).fold(0.0, f64::max)
    }
}
impl Dress<'_> {
    /// One piece at a spot, its x along `u`.
    pub fn stand(&mut self, name: &str, at: P, z: f64, u: P, size: [f64; 2]) { let part = self.kit.parts.get(name).unwrap_or_else(|| panic!("no piece is called {name}")); self.set(part, at, z, u, 0.0, [size[0], size[1], 1.0]) }
    /// One piece between two points of a line. `up`: the height of its zero at both.
    fn lay(&mut self, name: &str, a: P, b: P, up: [f64; 2], across: f64, high: f64) {
        let Some(part) = self.kit.parts.get(name) else { return };
        let d = dist(a, b);
        if d < 0.05 { return }
        let pitch = ((up[1] - up[0]) / d).atan();
        self.set(part, mix(a, b, 0.5), (up[0] + up[1]) / 2.0, way(a, b), pitch, [d / pitch.cos() / part.long, across, high]);
    }
    /// The same, longer by `more` metres at both ends.
    fn lay_over(&mut self, name: &str, a: P, b: P, up: [f64; 2], across: f64, high: f64, more: [f64; 2]) {
        let d = dist(a, b).max(0.05);
        let q = |t: f64| (mix(a, b, t), up[0] + (up[1] - up[0]) * t);
        let (p, q) = (q(-more[0] / d), q(1.0 + more[1] / d));
        self.lay(name, p.0, q.0, [p.1, q.1], across, high)
    }
    fn set(&mut self, part: &Part, at: P, z: f64, u: P, pitch: f64, size: [f64; 3]) { self.set_as(part, &part.hits, at, z, u, pitch, size) }
    /// The same with other solid boxes than its own.
    fn set_as(&mut self, part: &Part, hits: &[([f64; 3], [f64; 3])], at: P, z: f64, u: P, pitch: f64, size: [f64; 3]) {
        let mut z = z;
        if let Some(a) = self.asphalt.as_ref().filter(|_| ["SpanAbutment", "SpanBox"].iter().any(|n| part.name.starts_with(n))) {
            let mut most = 0f64;
            for i in 0..=8 { for j in 0..=2 {
                let (x, y) = ((part.low[0] + (part.top[0] - part.low[0]) * i as f64 / 8.0) * size[0], (part.low[1] + (part.top[1] - part.low[1]) * j as f64 / 2.0) * size[1]);
                most = most.max(a.over([at[0] + u[0] * x - u[1] * y, at[1] + u[1] * x + u[0] * y], z + part.top[2] * size[2] + x * pitch.tan()));
            } }
            // A little too high it goes down a little, else it stands in a lane.
            if most > 0.65 { return }
            z -= most;
        }
        let mut x = Piece::new(part.name, [at[0], at[1], z], (-u[1]).atan2(u[0]).to_degrees());
        (x.pitch, x.size) = (pitch.to_degrees(), size);
        self.out.push(x);
        for (m, s) in hits { self.solid(at, z, u, pitch, [0, 1, 2].map(|k| m[k] * size[k]), [0, 1, 2].map(|k| s[k] * size[k])) }
    }
    /// Something solid of any outline, seen from above: between two heights.
    pub fn plate(&mut self, ring: &[P], low: f64, high: f64) {
        let mut r = ring.to_vec();
        if crate::osm::area(&r) < 0.0 { r.reverse() }
        let n = r.len();
        let q = |i: usize, z: f64| [r[i % n][0], r[i % n][1], z];
        let mesh = self.t.of(r[0], UNSEEN);
        for i in 1..n - 1 { mesh.tri(q(0, high), q(i, high), q(i + 1, high)); mesh.tri(q(0, low), q(i + 1, low), q(i, low)) }
        for i in 0..n { mesh.tri(q(i, low), q(i + 1, low), q(i + 1, high)); mesh.tri(q(i, low), q(i + 1, high), q(i, high)) }
        mesh.paint([1.0; 3]);
    }
    /// A box that a car runs into and nobody sees.
    pub fn solid(&mut self, at: P, z: f64, u: P, pitch: f64, m: [f64; 3], s: [f64; 3]) {
        let (sin, cos) = pitch.sin_cos();
        let q = |x: f64, y: f64, h: f64| {
            let (x, y, h) = (m[0] + x * s[0] / 2.0, m[1] + y * s[1] / 2.0, m[2] + h * s[2] / 2.0);
            let along = x * cos - h * sin;
            [at[0] + u[0] * along - u[1] * y, at[1] + u[1] * along + u[0] * y, z + x * sin + h * cos]
        };
        let c = [q(-1., -1., -1.), q(1., -1., -1.), q(1., 1., -1.), q(-1., 1., -1.), q(-1., -1., 1.), q(1., -1., 1.), q(1., 1., 1.), q(-1., 1., 1.)];
        let mesh = self.t.of(at, UNSEEN);
        for f in [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]] { mesh.tri(c[f[0]], c[f[1]], c[f[2]]); mesh.tri(c[f[0]], c[f[2]], c[f[3]]) }
        mesh.paint([1.0; 3]);
    }

    /// All edges, then what hangs under the decks and in the tunnels.
    pub fn all(&mut self, plan: &Plan, lifts: &[Lift; 2], free: &dyn Fn(P, f64) -> bool) {
        let mut long: HashMap<(bool, usize), f64> = HashMap::new();
        for r in &plan.rims { *long.entry((r.side == Side::Deck || r.side == Side::Foot, r.sheet)).or_default() += length(&r.line) / 2.0 }
        let of = |up: bool, sheet: usize| *long.get(&(up, sheet)).unwrap_or(&0.0);
        let styles = self.styles(&lifts[1], &|sheet| of(true, sheet));
        for r in &plan.rims { let parts = match &self.asphalt { Some(a) if r.side == Side::Deck || r.side == Side::Foot => a.edges(&r.line), _ => vec![r.line.clone()] }; for run in parts.iter().flat_map(|l| runs(l)) {
            let l = length(&run);
            // A scrap of an edge up on a bridge is a joint between two pieces of road, no place for a wall.
            if l < 0.6 && (r.side == Side::Deck || r.side == Side::Foot) { continue }
            if l < 1.2 { self.plain(r.side, &run); continue }
            self.metres[r.side as usize] += l;
            match r.side {
                Side::Deck | Side::Foot => { self.bridge_edge(r.side, &run, &styles[&r.sheet], &lifts[1], free) }
                Side::Tunnel => { let look = self.kit.look(run[run.len() / 2].p, of(false, r.sheet)); self.tunnel_wall(&run, &look, plan) }
                Side::Cut => { let look = self.kit.look(run[run.len() / 2].p, of(false, r.sheet)); self.ramp_wall(&run, &look, plan) }
            }
        } }
        self.under(lifts, &styles, free);
        self.singles(&lifts[1]);
        self.inside(plan, lifts, &of);
        self.fronts(plan, lifts, &of);
    }

    /// Every bridge looks as the table says for the place where most of it lies.
    fn styles(&self, lift: &Lift, long: &dyn Fn(usize) -> f64) -> HashMap<usize, Style> {
        let mut votes: HashMap<usize, (usize, HashMap<usize, usize>)> = HashMap::new();
        for (line, _, sheet) in lift.ways(self.g) {
            let v = votes.entry(sheet).or_default();
            for w in line.windows(2) {
                v.0 += 1;
                let (m, u) = (mix(w[0].p, w[1].p, 0.5), way(w[0].p, w[1].p));
                let best = self.kit.bridges.iter().enumerate().map(|(i, b)| (i, crate::to_wall(m, b.0, b.1), way(b.0, b.1))).filter(|b| b.1 < 30.0 && (b.2[0] * u[0] + b.2[1] * u[1]).abs() > 0.75).min_by(|a, b| a.1.total_cmp(&b.1));
                if let Some(b) = best { *v.1.entry(b.0).or_default() += 1 }
            }
        }
        votes.into_iter().map(|(sheet, (all, v))| {
            let best = v.into_iter().max_by_key(|b| (b.1, usize::MAX - b.0)).filter(|b| b.1 * 4 >= all);
            (sheet, best.map_or_else(|| style(long(sheet), sheet), |b| self.kit.bridges[b.0].2.clone()))
        }).collect()
    }
    /// The white pylon with its ropes: its deck lies 9 m over its zero.
    fn singles(&mut self, lift: &Lift) {
        for (name, at, turn) in &self.kit.single {
            let (Some(part), Some(z)) = (self.kit.parts.get(name), lift.highest(*at)) else { println!("{name}: no road over {at:.0?}"); continue };
            let a = turn.to_radians();
            self.set(part, *at, self.g.at(*at) + z - 9.0, [a.cos(), a.sin()], 0.0, [1.0; 3]);
        }
    }

    /// Too short for a piece: a plain wall.
    fn plain(&mut self, side: Side, run: &[Spot]) {
        if std::env::var("SPANS_WHY").is_ok() { println!("PLAIN {side:?} {:.0} {:.0} long {:.1}", run[0].p[0], run[0].p[1], length(run)) }
        for w in run.windows(2) {
            let (a, b) = (w[0], w[1]);
            let (lo, hi) = match side {
                Side::Deck => ([a.road - 1.5, b.road - 1.5], [a.road + 0.9, b.road + 0.9]),
                Side::Foot => ([a.ground - 0.5, b.ground - 0.5], [a.road + 0.9, b.road + 0.9]),
                Side::Cut => ([a.road - 0.2, b.road - 0.2], [a.ground + 0.9, b.ground + 0.9]),
                Side::Tunnel => ([a.road - 0.2, b.road - 0.2], [a.ground - 0.15, b.ground - 0.15]),
            };
            plain_wall(self.t, a.p, b.p, 0.3, lo, hi);
        }
    }

    fn bridge_edge(&mut self, side: Side, run: &[Spot], s: &Style, lift: &Lift, free: &dyn Fn(P, f64) -> bool) {
        let spots = steps(run, 5.0);
        let line: Vec<P> = spots.iter().map(|x| x.p).collect();
        // How far a piece reaches to the left and to the right of its own line.
        let wide = |n: &str| self.kit.parts.get(n).map_or([0.0; 2], |p| [p.high.max(0.0), (-p.low[1]).max(0.0)]);
        let (edge, rail) = (wide(&s.edge), wide(&s.rail));
        let (edge, rail) = (overlaps(&line, edge[0], edge[1]), overlaps(&line, 0.0, rail[0]));
        for (k, w) in spots.windows(2).enumerate() {
            let (a, b) = (w[0], w[1]);
            if side == Side::Deck { self.lay_over(&s.edge, a.p, b.p, [a.road, b.road], 1.0, 1.0, edge[k]) }
            // The driver looks at the railing from the other side.
            self.lay_over(&s.rail, b.p, a.p, [b.road, a.road], 1.0, 1.0, [rail[k][1], rail[k][0]]);
        }
        if side == Side::Foot {
            // The wall under a ramp: its top follows the road, its courses are as high as built, and what is too much stands in the ground.
            let every = self.kit.parts.get(&s.foot).map_or(4.0, |p| p.long);
            for w in steps(run, every).windows(2) {
                let [a, b] = [w[0], w[1]].map(|e| Spot { road: lift.cap(e.p, e.road), ..e });
                let high = ((a.road - a.ground).max(b.road - b.ground) / 6.0).clamp(0.5, 1.0);
                // Its cap stays a hand below the asphalt: over it, it was a kerb inside the lane.
                self.lay(&s.foot, a.p, b.p, [a.road - 6.2 * high - 0.08, b.road - 6.2 * high - 0.08], 1.0, high);
            }
            // Behind it plain concrete, so that no joint is a gap.
            for w in moved(run, -0.3).iter().map(|e| Spot { road: lift.cap(e.p, e.road), ..*e }).collect::<Vec<_>>().windows(2) {
                let most = self.asphalt.as_ref().map_or(0.0, |s| (0..=8).flat_map(|k| [0.0, 0.2].map(|y| (k as f64 / 8.0, y))).map(|(t, y)| { let (u, q) = (way(w[0].p, w[1].p), mix(w[0].p, w[1].p, t)); s.over([q[0] + u[1] * y, q[1] - u[0] * y], w[0].road + (w[1].road - w[0].road) * t - 0.05) }).fold(0.0, f64::max));
                plain_wall(self.t, w[0].p, w[1].p, 0.2, [w[0].ground - 0.5, w[1].ground - 0.5], [w[0].road - 0.05 - most, w[1].road - 0.05 - most])
            }
            // Where the railing begins stands a post.
            for (e, other) in [(spots[0], spots[1]), (spots[spots.len() - 1], spots[spots.len() - 2])] {
                if e.road - e.ground > 0.8 { continue }
                let u = if dist(e.p, spots[0].p) < 0.01 { way(other.p, e.p) } else { way(e.p, other.p) };
                if let Some(p) = self.kit.parts.get(&s.end) { self.set(p, e.p, e.road, u, 0.0, [1.0; 3]) }
                self.run_out(e.p, [-u[0], -u[1]], dist(e.p, spots[0].p) < 0.01, free);
            }
        }
    }

    /// Before the post the barrier sinks into the ground over 3 m, so that no car meets its blunt end. `out`: the way on from the post, `first`: the road lies left of it as one
    /// goes the other way. Not where another street, a house or a slope is.
    fn run_out(&mut self, e: P, out: P, first: bool, free: &dyn Fn(P, f64) -> bool) {
        let Some(part) = self.kit.parts.get("ParapetRamp") else { return };
        let aside = if first { [-out[1], out[0]] } else { [out[1], -out[0]] };
        let spot = |x: f64, y: f64| [e[0] + out[0] * x + aside[0] * y, e[1] + out[1] * x + aside[1] * y];
        let (a, b) = (spot(0.4, 0.26), spot(3.4, 0.26));
        let (za, zb) = (self.g.at(a), self.g.at(b));
        if (za - self.g.at(e)).abs() > 0.3 || (zb - za).abs() > 0.45 || ![0.6, 1.3, 2.0, 2.7, 3.3].iter().all(|x| free(spot(*x, 0.3), 0.2)) { return }
        // Its high end points along x, its body lies to the left of that.
        let u = [-out[0], -out[1]];
        let left = -u[1] * aside[0] + u[0] * aside[1];
        let m = spot(1.9, if left > 0.0 { 0.0 } else { 0.52 });
        self.set(part, m, (za + zb) / 2.0, u, ((za - zb) / 3.0).atan(), [1.0; 3]);
    }

    /// The kerb walk leaves the road as wide as it is.
    fn tunnel_wall(&mut self, run: &[Spot], look: &Look, plan: &Plan) {
        // As one looks at the wall from left to right.
        let other = |by: f64| moved(run, by).iter().step_by(3).any(|q| deep(plan, q.p));
        let mut wall = look.wall.clone();
        // The wall on the driver's left stands between the two directions.
        if let Some(l) = &look.left { if other(3.5) { wall = l.clone() } }
        let names = self.kit.all(&wall);
        let Some(first) = names.first().and_then(|n| self.kit.parts.get(n)) else { return self.plain(Side::Tunnel, run) };
        // So much to the outside, if no other tunnel is there.
        let far = -first.low[1] - TOE;
        // Each spot by itself: one narrow spot somewhere in the tunnel put the whole wall into the outer lane.
        let shift = set_back(run, far, &|p| deep(plan, p));
        let line = shifted(run, &shift).into_iter().rev().collect::<Vec<_>>();
        let spots = steps(&line, 5.0);
        let tight = shift.iter().any(|s| *s < far - 0.01);
        let kind = wall.trim_start_matches("Wall");
        for (i, w) in spots.windows(2).enumerate() {
            let (a, b) = (w[0], w[1]);
            let room = (a.ground - a.road).min(b.ground - b.road) - ROOF;
            let mut name = names[i % names.len()].clone();
            // Every 50 m a telephone, now and then a door. They take the place of the last of the row, so that the pictures of the others meet.
            let whole = (dist(a.p, b.p) / 5.0 - 1.0).abs() < 0.08;
            for (every, at, special) in [(12, 3, "Niche"), (36, 7, "Exit")] { let n = format!("{special}{kind}"); if whole && !tight && i % every == at && self.kit.has(&n) { name = n } }
            self.lay(&name, a.p, b.p, [a.road, b.road], 1.0, ((room + 0.15) / 5.25).clamp(0.5, 1.4));
        }
        // At the front the kerb walk or the barrier at its foot sinks into the road.
        let foot = if kind.starts_with("Metal") || kind.starts_with("Warm") { "EndBarrier" } else if kind.starts_with("Columns") { "EndLedge" } else { "EndWalk" };
        for (e, o, name) in [(spots[0], spots[1], "Left"), (spots[spots.len() - 1], spots[spots.len() - 2], "Right")] {
            let out = way(o.p, e.p);
            let q = |x: f64| [e.p[0] + out[0] * x, e.p[1] + out[1] * x];
            // Round a bend the tunnel goes on.
            if plan.roofed.near(q(0.7), q(0.7)).iter().any(|s| [-1.5, 1.5].iter().any(|y| crate::osm::inside([q(0.7)[0] - out[1] * y, q(0.7)[1] + out[0] * y], &crate::surface::rings(s)[0]))) { continue }
            let fall = (e.road - o.road) / dist(o.p, e.p).max(1.0) * 2.0;
            let (a, b, za, zb) = if name == "Left" { (q(2.0), e.p, e.road + fall, e.road) } else { (e.p, q(2.0), e.road, e.road + fall) };
            self.lay(&format!("{foot}{name}"), a, b, [za, zb], 1.0, 1.0);
        }
        // A niche is 60 cm deep.
        for w in shifted(run, &shift.iter().map(|s| if *s < far - 0.01 { s + 0.05 } else { s + 0.65 }).collect::<Vec<_>>()).windows(2) { plain_wall(self.t, w[0].p, w[1].p, if tight { 0.1 } else { 0.3 }, [w[0].road - 0.4, w[1].road - 0.4], [w[0].ground - 0.15, w[1].ground - 0.15]) }
    }

    fn ramp_wall(&mut self, run: &[Spot], look: &Look, plan: &Plan) {
        let line: Vec<Spot> = run.iter().rev().copied().collect();
        let spots = steps(&line, 5.0);
        for w in spots.windows(2) {
            let (a, b) = (w[0], w[1]);
            let high = ((a.ground - a.road).max(b.ground - b.road) + CAP) / 3.0;
            let high = high.max(1.0);
            self.lay(&look.wing, a.p, b.p, [a.ground + CAP - 3.0 * high, b.ground + CAP - 3.0 * high], 1.0, high);
        }
        // Where the row begins and ends at the level of the street stands a post.
        for e in [spots[0], spots[spots.len() - 1]] {
            if e.ground - e.road > 1.3 { continue }
            let u = way(spots[0].p, spots[spots.len() - 1].p);
            if let Some(p) = self.kit.parts.get(&format!("End{}", look.wing)) { self.set(p, [e.p[0] - u[1] * 0.15, e.p[1] + u[0] * 0.15], e.ground + CAP - 3.0, u, 0.0, [1.0; 3]) }
        }
        // An iron rail between stone posts keeps people from falling in.
        for w in steps(&moved(&line, -0.2), 5.0).windows(2) { if (w[0].ground - w[0].road).max(w[1].ground - w[1].road) > 0.9 { self.lay("RampRail", w[0].p, w[1].p, [w[0].ground + CAP, w[1].ground + CAP], 1.0, 1.0) } }
        // Plain concrete behind it, but not in another cut right beside this one.
        for (w, far) in moved(run, 0.42).windows(2).zip(moved(run, 1.0).windows(2)) { if !deep(plan, far[0].p) && !deep(plan, far[1].p) { plain_wall(self.t, w[0].p, w[1].p, 0.3, [w[0].road - 0.4, w[1].road - 0.4], [w[0].ground - 0.1, w[1].ground - 0.1]) } }
    }

    /// A wall beside a road, level piece by piece, with its posts. `free`: may a length stand between these two spots? Gives its metres.
    pub fn row(&mut self, kind: &str, line: &[P], free: &dyn Fn(P, P) -> bool) -> f64 {
        let kit = self.kit;
        let Some(part) = kit.parts.get(kind) else { return 0.0 };
        let (g, mut sum) = (self.g, 0.0);
        let spots: Vec<Spot> = line.iter().map(|p| Spot { p: *p, road: 0.0, ground: g.at(*p) }).collect();
        // A wall that holds back a hill is as high as the step in the ground; without a step it is low.
        let holds = kind.starts_with("Retain");
        let every = if kind == "WallBlock" { 4 } else { 1 };
        for run in runs(&spots) {
            if length(&run) < part.long * 0.5 { continue }
            let at: Vec<P> = steps(&run, part.long).iter().map(|s| s.p).collect();
            let mut last: Option<f64> = None;
            for (i, w) in at.windows(2).enumerate() {
                if !free(w[0], w[1]) {
                    if let Some(z) = last.take() { self.post(part, w[0], way(w[0], w[1]), z) }
                    continue;
                }
                let u = way(w[0], w[1]);
                let ground = (g.at(w[0]) + g.at(w[1])) / 2.0;
                let z = if holds {
                    let m = mix(w[0], w[1], 0.5);
                    let behind = [2.0, 4.0, 6.0].iter().map(|d| g.at([m[0] - u[1] * d, m[1] + u[0] * d])).fold(f64::MIN, f64::max);
                    (behind + 0.3).max(ground + 1.0).min(ground + 3.0) - 3.0
                } else { ground };
                let name = if part.others.is_empty() { kind } else { let k = (crate::chance(w[0], 611) * (part.others.len() + 1) as f64) as usize; if k == 0 { kind } else { &part.others[k - 1] } };
                self.lay(name, w[0], w[1], [z, z], 1.0, 1.0);
                if last.is_none() || i % every == 0 { self.post(part, w[0], u, last.map_or(z, |l| l.max(z))) }
                last = Some(z);
                sum += dist(w[0], w[1]);
            }
            if let Some(z) = last { self.post(part, at[at.len() - 1], way(at[at.len() - 2], at[at.len() - 1]), z) }
        }
        sum
    }
    fn post(&mut self, part: &Part, at: P, u: P, z: f64) {
        let kit = self.kit;
        if let Some(p) = part.post.as_ref().and_then(|n| kit.parts.get(n)) { self.set(p, at, z, u, 0.0, [1.0; 3]) }
    }

    /// Stairs down to a passage under the road, on the pavement as near to its true place as there is room. `room`: is a spot free of roads and houses?
    /// Gives the outline of the hole.
    pub fn stairs(kit: &Kit, room: &dyn Fn(P) -> bool) -> Vec<(P, P, String, [P; 4])> {
        let mut out: Vec<(P, P, String, [P; 4])> = vec![];
        for (at, down, piece) in &kit.stairs {
            if !kit.has(piece) { continue }
            let u = [down.to_radians().sin(), down.to_radians().cos()];
            let spot = |m: P, x: f64, y: f64| [m[0] + u[0] * x - u[1] * y, m[1] + u[1] * x + u[0] * y];
            let mut tries: Vec<(f64, f64)> = (-10..=10).flat_map(|i| (-12..=12).map(move |j| (i as f64 * 0.5, j as f64 * 0.5))).collect();
            tries.sort_by(|a, b| a.0.hypot(a.1).total_cmp(&b.0.hypot(b.1)));
            let fits = |m: P| (0..=19).all(|i| (0..=6).all(|j| room(spot(m, -4.7 + i as f64 * 0.5, -1.5 + j as f64 * 0.5))));
            let corners = |m: P| [spot(m, -4.2, -1.05), spot(m, 4.2, -1.05), spot(m, 4.2, 1.05), spot(m, -4.2, 1.05)];
            // The top step is the known spot, 4.2 m before the middle.
            let Some(m) = tries.iter().map(|(x, y)| spot(*at, 4.2 + x, *y)).find(|m| fits(*m) && out.iter().all(|o| dist(o.0, *m) > 6.0)) else { continue };
            out.push((m, u, piece.clone(), corners(m)));
        }
        out
    }

    /// A covered way over a big road: spans, supports, a landing and stairs at both ends. Gives the ground it takes, or nothing where there is no room.
    pub fn foot_bridge(&mut self, a: P, b: P, room: &dyn Fn(P) -> bool) -> Option<Vec<P>> {
        let kit = self.kit;
        let u = way(a, b);
        let field = |at: P, x: P, l: [f64; 2], w: f64| -> Vec<P> {
            let n = ((l[1] - l[0]) / 0.8).ceil() as i32;
            let k = (2.0 * w / 0.8).ceil() as i32;
            (0..=n).flat_map(|i| (0..=k).map(move |j| (i, j))).map(|(i, j)| { let (p, q) = (l[0] + (l[1] - l[0]) * i as f64 / n as f64, -w + 2.0 * w * j as f64 / k as f64); [at[0] + x[0] * p - x[1] * q, at[1] + x[1] * p + x[0] * q] }).collect()
        };
        // An end goes further out until its landing and its stairs have room.
        let end = |at: P, out: P| (-4..=14).map(|k| [at[0] + out[0] * k as f64, at[1] + out[1] * k as f64]).find_map(|p| {
            let land = field(p, out, [0.0, 5.0], 3.2);
            if !land.iter().all(|q| room(*q)) { return None }
            let side = |s: f64| ([p[0] + out[0] * 2.5 - out[1] * 3.0 * s, p[1] + out[1] * 2.5 + out[0] * 3.0 * s], [-out[1] * s, out[0] * s]);
            [side(1.0), side(-1.0), ([p[0] + out[0] * 5.0, p[1] + out[1] * 5.0], out)].into_iter().find_map(|(foot, x)| {
                let stair = field(foot, x, [0.3, 15.0], 2.0);
                stair.iter().all(|q| room(*q)).then(|| (p, foot, x, [land.clone(), stair].concat()))
            })
        });
        let (first, last) = (end(a, [-u[0], -u[1]])?, end(b, u)?);
        let z = self.g.at(first.0).max(self.g.at(last.0));
        // Where the ground is lower at one end, the stairs there are a little steeper. A storey lower, and the map is wrong about the place.
        let low = |e: &(P, P, P, Vec<P>)| (z - self.g.at([e.1[0] + e.2[0] * 13.2, e.1[1] + e.2[1] * 13.2])).max(0.0);
        let steep = [low(&first), low(&last)];
        if steep.iter().any(|v| *v > 1.3) { return None }
        let get = |n: &str| kit.parts.get(n);
        let (span, land, stair, support) = (get("FootSpan")?, get("FootLanding")?, get("FootStair")?, get("FootSupport")?);
        let l = dist(first.0, last.0);
        let n = (l / span.long).round().max(1.0) as usize;
        for k in 0..n { let (p, q) = (mix(first.0, last.0, k as f64 / n as f64), mix(first.0, last.0, (k + 1) as f64 / n as f64)); self.set(span, mix(p, q, 0.5), z, u, 0.0, [l / n as f64 / span.long, 1.0, 1.0]) }
        for (e, out, low) in [(&first, [-u[0], -u[1]], steep[0]), (&last, u, steep[1])] { self.set(land, e.0, z, out, 0.0, [1.0; 3]); self.set(stair, e.1, z - low, e.2, 0.0, [1.0, 1.0, (5.4 + low) / 5.4]) }
        let mut takes = [first.3, last.3].concat();
        let m = (l / 32.0).round().max(1.0) as usize;
        for k in 1..m {
            let near = (0..=8).flat_map(|i| [i as f64, -i as f64]).map(|d| { let t = k as f64 / m as f64 + d / l; mix(first.0, last.0, t) }).find(|p| field(*p, u, [-0.8, 0.8], 3.2).iter().all(|q| room(*q)));
            if let Some(p) = near { self.set(support, p, z, u, 0.0, [1.0; 3]); takes.extend(field(p, u, [-0.8, 0.8], 3.2)) }
        }
        Some(takes)
    }
    /// Stairs down to a way under the road. The steps are only to be seen: a car that gets in finds a slope below them and a floor at the end, not a hole in the world.
    pub fn stair(&mut self, m: P, u: P, piece: &str, z: f64) {
        let kit = self.kit;
        let Some(p) = kit.parts.get(piece) else { return };
        self.set(p, m, z, u, 0.0, [1.0; 3]);
        let (run, drop) = (8.1f64, -3.6f64);
        let pitch = drop.atan2(run);
        let (x, h) = (-4.2 + run / 2.0, drop / 2.0);
        self.solid(m, z, u, pitch, [x * pitch.cos() + h * pitch.sin(), 0.0, -x * pitch.sin() + h * pitch.cos() - 0.15], [run.hypot(drop) + 0.3, 2.3, 0.3]);
        self.solid(m, z, u, 0.0, [4.4, 0.0, drop - 0.15], [2.0, 2.3, 0.3]);
    }

    /// Beams and pillars under every road that is up, and the wall across where the earth under a ramp ends.
    fn under(&mut self, lifts: &[Lift; 2], styles: &HashMap<usize, Style>, free: &dyn Fn(P, f64) -> bool) {
        for (line, half, sheet) in lifts[1].ways(self.g) {
            let s = styles[&sheet].clone();
            let open = |x: &Spot| x.road - x.ground >= OPEN;
            let mut run: Vec<Spot> = vec![];
            for (i, x) in line.iter().enumerate() {
                if i > 0 && open(x) != open(&line[i - 1]) {
                    let (a, b) = (line[i - 1], *x);
                    let (ha, hb) = (a.road - a.ground, b.road - b.ground);
                    let e = between(a, b, ((OPEN - ha) / (hb - ha)).clamp(0.0, 1.0));
                    // Out of the earth, into the air.
                    let out = if open(x) { way(a.p, b.p) } else { way(b.p, a.p) };
                    self.end_wall(e, out, half, &s, &lifts[1]);
                    if open(x) { run.push(e) } else { run.push(e); self.span(&run, half, &s, lifts, sheet, free); run.clear() }
                }
                if open(x) { run.push(*x) }
            }
            if run.len() > 1 { self.span(&run, half, &s, lifts, sheet, free) }
        }
    }
    fn end_wall(&mut self, e: Spot, out: P, half: f64, s: &Style, lift: &Lift) {
        let across = [-out[1], out[0]];
        let (a, b) = ([e.p[0] - across[0] * half, e.p[1] - across[1] * half], [e.p[0] + across[0] * half, e.p[1] + across[1] * half]);
        let every = self.kit.parts.get(&s.foot).map_or(4.0, |p| p.long);
        let n = (2.0 * half / every).round().max(1.0) as usize;
        let z = e.road - 0.55 - 3.0;
        for k in 0..n {
            let (p, q) = (mix(a, b, k as f64 / n as f64), mix(a, b, (k + 1) as f64 / n as f64));
            let z = [p, mix(p, q, 0.5), q].iter().map(|p| lift.cap(*p, e.road)).fold(e.road, f64::min) - e.road + z;
            self.lay(&s.foot, p, q, [z, z], 1.0, 0.5)
        }
        // A pier at both corners, where wall and bridge meet, beside the asphalt. Where a ramp joins, the corner of one road lies in the lanes of the other: no pier there.
        if let Some(p) = self.kit.parts.get("AbutmentPier") {
            for (corner, side, look) in [(a, -1.0, [-out[0], -out[1]]), (b, 1.0, out)] {
                let off = |m: f64| [corner[0] + across[0] * side * m, corner[1] + across[1] * side * m];
                if ![0.5, 1.2].iter().any(|m| [-0.8, 0.0, 0.8].iter().any(|k| { let q = off(*m); lift.covers([q[0] + out[0] * k, q[1] + out[1] * k], e.road) })) { self.set(p, off(0.35), e.road - 6.0, look, 0.0, [1.0; 3]) }
            }
        }
        let back = |p: P| [p[0] - out[0] * 0.5, p[1] - out[1] * 0.5];
        // Where the road falls to one side it would come through there.
        let most = self.asphalt.as_ref().map_or(0.0, |s| (0..=8).flat_map(|k| [-0.4, 0.4].map(|x| (k, x))).map(|(k, x)| { let p = mix(back(a), back(b), k as f64 / 8.0); s.over([p[0] + out[0] * x, p[1] + out[1] * x], e.road - 0.3) }).fold(0.0, f64::max));
        plain_wall(self.t, back(b), back(a), 0.2, [e.ground - 0.5; 2], [e.road - 0.3 - most; 2]);
    }
    fn span(&mut self, run: &[Spot], half: f64, s: &Style, lifts: &[Lift; 2], sheet: usize, free: &dyn Fn(P, f64) -> bool) {
        if length(run) < 2.0 { return }
        let (part, room, deep) = if s.box_girder { ("BoxMiddle", 2.0 * half - 4.2, 1.6) } else { ("GirderBeam", 2.0 * half - 0.5, 1.45) };
        let n = (room / 2.0).round().max(1.0);
        let wide = room.max(0.5) / n;
        let line = steps(run, 5.0);
        for k in 0..n as usize {
            let row = beside(&line, -room / 2.0 + wide * (k as f64 + 0.5));
            let more = overlaps(&row, wide / 2.0, wide / 2.0);
            for ((w, p), more) in line.windows(2).zip(row.windows(2)).zip(more) { self.lay_over(part, p[0], p[1], [w[0].road, w[1].road], wide / 2.0, 1.0, more) }
        }
        // A steel comb across the road where the bridge begins and ends.
        for (e, o) in [(run[0], run[1]), (run[run.len() - 1], run[run.len() - 2])] {
            let u = way(o.p, e.p);
            // Only a piece of the map ends here, the bridge goes on.
            let next = [e.p[0] + u[0] * 2.5, e.p[1] + u[1] * 2.5];
            if lifts[1].highest(next).is_some_and(|z| z > OPEN + 0.1) && lifts[1].covers(next, e.road) { continue }
            let n = (2.0 * half).round();
            let at = |y: f64| [e.p[0] - u[1] * y, e.p[1] + u[0] * y];
            for k in 0..n as usize { self.lay("ExpansionJoint", at(half - 2.0 * half * k as f64 / n), at(half - 2.0 * half * (k + 1) as f64 / n), [e.road, e.road], 1.0, 1.0) }
        }
        // Pillars about every 24 m. Where a road below is in the way, a few metres on or back.
        let spots = steps(run, 24.0);
        for i in 1..spots.len().saturating_sub(1) {
            let u = way(spots[i - 1].p, spots[i + 1].p);
            let place = [0.0, 3.0, -3.0, 6.0, -6.0, 9.0, -9.0].iter().find_map(|by| {
                let p = [spots[i].p[0] + u[0] * by, spots[i].p[1] + u[1] * by];
                self.pillar(s, if s.box_girder { 2.0 * half - 3.4 } else { 2.0 * half - 0.6 }).into_iter().find(|(name, wide)| {
                    let part = &self.kit.parts[name.as_str()];
                    part.hits.iter().all(|(m, z)| { let q = [p[0] - u[1] * m[1] * wide, p[1] + u[0] * m[1] * wide]; free(q, z[0].max(z[1] * wide) / 2.0 + 0.4) && !lifts[1].passes_under(q, spots[i].road, 1.2) })
                }).map(|x| (p, x))
            });
            let Some((p, (name, wide))) = place else { self.stood[1] += 1; continue };
            let ground = self.g.at(p);
            let top = lifts[1].height(p, sheet).map_or(spots[i].road, |z| ground + z) - deep;
            if top - ground < 1.6 { continue }
            self.stood[0] += 1;
            let part = &self.kit.parts[name.as_str()];
            self.set(part, p, ground, u, 0.0, [1.0, wide, (top + 0.04 - ground) / 6.0]);
        }
    }
    /// Pillars for a deck so wide, the best first, and how much each is stretched across.
    fn pillar(&self, s: &Style, wide: f64) -> Vec<(String, f64)> {
        let mut v = vec![];
        for family in [s.pillar.as_str(), "PillarRound"] {
            if wide < 4.4 { break }
            let best = [8.0, 12.0, 16.0].iter().map(|w| (format!("{family}{w}"), wide / w)).filter(|x| self.kit.has(&x.0) && (0.55..1.35).contains(&x.1)).min_by(|a, b| a.1.ln().abs().total_cmp(&b.1.ln().abs()));
            v.extend(best);
        }
        if self.kit.has("PillarSquare") { v.push(("PillarSquare".into(), 1.0)) }
        v
    }

    /// The roof of a tunnel seen from below, with its lamps.
    fn inside(&mut self, plan: &Plan, lifts: &[Lift; 2], long: &dyn Fn(bool, usize) -> f64) {
        for (line, half, sheet) in lifts[0].ways(self.g) {
            let under = |x: &Spot| x.ground - x.road > 4.0 && plan.roofed.near(x.p, x.p).iter().any(|s| crate::osm::inside(x.p, &crate::surface::rings(s)[0]));
            let mut run: Vec<Spot> = vec![];
            for i in 0..=line.len() {
                if i < line.len() && under(&line[i]) { run.push(line[i]); continue }
                if run.len() > 1 && length(&run) > 3.0 { self.roof(&run, half, long(false, sheet)) }
                run.clear();
            }
        }
    }
    fn roof(&mut self, run: &[Spot], half: f64, long: f64) {
        let look = self.kit.look(run[run.len() / 2].p, long);
        let deep = self.kit.all(&look.wall).first().and_then(|n| self.kit.parts.get(n)).map_or(0.6, |p| -p.low[1] - TOE);
        let open = 2.0 * (half + deep);
        // Very wide: two side by side.
        let n = if open > 19.0 { 2 } else { 1 };
        let Some((name, wide)) = self.kit.fits(&look.ceiling, open / n as f64) else { return };
        let flat = if look.ceiling == "CeilingFlat" { 0.14 } else { 0.0 };
        let rows: Vec<(f64, f64)> = match look.lamp.as_str() { "LampsLong" => vec![(-open / 2.0 + 0.9, 0.0), (open / 2.0 - 0.9, 0.0)], _ => vec![(-open / 4.0, flat), (open / 4.0, flat)] };
        let line = steps(run, 5.0);
        let up: Vec<f64> = line.iter().map(|x| x.ground - ROOF).collect();
        for k in 0..n {
            let row = beside(&line, open * ((k as f64 + 0.5) / n as f64 - 0.5));
            let half = open / n as f64 / 2.0;
            for ((p, up), more) in row.windows(2).zip(up.windows(2)).zip(overlaps(&row, half, half)) { self.lay_over(&name, p[0], p[1], [up[0], up[1]], wide, 1.0, more) }
        }
        for (y, z) in &rows {
            let row = beside(&line, *y);
            for (p, up) in row.windows(2).zip(up.windows(2)) {
                self.lay(&look.lamp, p[0], p[1], [up[0] + z, up[1] + z], 1.0, 1.0);
                if look.yellow { if let Some(p) = self.out.last_mut() { p.colour = [1.0, 0.60, 0.22] } }
            }
        }
    }

    /// The front over each mouth. Two mouths side by side get what is between them closed, or one front for both.
    fn fronts(&mut self, plan: &Plan, lifts: &[Lift; 2], long: &dyn Fn(bool, usize) -> f64) {
        // Middle, the way out, half the opening, the road.
        let mouths: Vec<(P, P, f64, f64, Look)> = plan.ends.iter().filter_map(|(a, b)| {
            let (m, u) = (mix(*a, *b, 0.5), way(*b, *a));
            let found = lifts[0].lowest(m).filter(|x| x.0 < -3.6);
            // A low mouth: its beam is no thicker than the roof behind it.
            if found.is_none() { plain_wall(self.t, *a, *b, 0.4, [self.g.at(*a) - 0.2, self.g.at(*b) - 0.2], [self.g.at(*a) + 0.9, self.g.at(*b) + 0.9]) }
            found.map(|(z, sheet)| (m, [u[1], -u[0]], dist(*a, *b) / 2.0 - 0.3, self.g.at(m) + z, self.kit.look(m, long(false, sheet))))
        }).collect();
        let mut done = vec![false; mouths.len()];
        for i in 0..mouths.len() {
            if done[i] { continue }
            done[i] = true;
            let (m, out, half, road, look) = &mouths[i];
            // Along the front, with the way out on the right.
            let u = [-out[1], out[0]];
            let beside = (0..mouths.len()).filter(|j| *j != i).filter_map(|j| {
                let o = &mouths[j];
                let d = [o.0[0] - m[0], o.0[1] - m[1]];
                let (side, ahead) = (d[0] * u[0] + d[1] * u[1], d[0] * out[0] + d[1] * out[1]);
                (o.1[0] * out[0] + o.1[1] * out[1] > 0.9 && ahead.abs() < 3.0 && side.abs() < half + o.2 + 6.0).then_some((j, side))
            }).min_by(|a, b| a.1.abs().total_cmp(&b.1.abs()));
            let high = |road: f64, m: P| ((self.g.at(m) - road) / 6.0).clamp(0.7, 1.5);
            if look.portal.ends_with("Twin") {
                if let (Some((j, side)), Some((name, _))) = (beside.filter(|b| !done[b.0]), self.kit.fits(&look.portal, 2.0 * half)) {
                    let part = &self.kit.parts[&name];
                    // How far apart the middles of its two openings are.
                    let apart = part.hits.iter().map(|h| h.0[0].abs()).fold(0.0, f64::max) + 0.6;
                    let x = side.abs() / apart;
                    if (0.7..1.4).contains(&x) {
                        done[j] = true;
                        // In front of the mouth that is further out.
                        let d = [mouths[j].0[0] - m[0], mouths[j].0[1] - m[1]];
                        let (ahead, mid) = (d[0] * out[0] + d[1] * out[1], mix(*m, mouths[j].0, 0.5));
                        let p = [mid[0] + out[0] * ahead.abs() / 2.0, mid[1] + out[1] * ahead.abs() / 2.0];
                        self.stood[2] += 1;
                        self.set(part, p, (road + mouths[j].3) / 2.0, u, 0.0, [x, 1.0, high(*road, p)]);
                        continue;
                    }
                }
            }
            let family = look.portal.trim_end_matches("Twin");
            let Some((name, wide)) = [family, "PortalConcrete"].iter().find_map(|f| self.kit.fits(f, 2.0 * half + 0.2)) else { continue };
            self.stood[2] += 1;
            self.set(&self.kit.parts[&name], *m, *road, u, 0.0, [wide, 1.0, high(*road, *m)]);
            if let Some((j, side)) = beside {
                let gap = side.abs() - half - mouths[j].2 - 1.0;
                if side > 0.0 && gap > 0.25 {
                    let at = side - mouths[j].2 - 0.5 - gap / 2.0;
                    let p = [m[0] + u[0] * at, m[1] + u[1] * at];
                    if let Some(part) = self.kit.parts.get("PortalGap") { self.set(part, p, *road, u, 0.0, [gap + 0.2, 1.0, high(*road, p)]) }
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn spots(l: &[P]) -> Vec<Spot> { l.iter().map(|p| Spot { p: *p, road: p[0] * 0.05, ground: 0.0 }).collect() }

    #[test]
    fn a_line_beside_a_bend_keeps_its_distance() {
        let l = spots(&[[0., 0.], [10., 0.], [18.66, 5.0], [18.66, 15.0]]);
        for y in [-3.0, 3.0] {
            let b = beside(&l, y);
            for (w, v) in l.windows(2).zip(b.windows(2)) { for q in v { let u = way(w[0].p, w[1].p); assert!(((q[1] - w[0].p[1]) * u[0] - (q[0] - w[0].p[0]) * u[1] - y).abs() < 1e-3, "{q:?}") } }
        }
        // Straight back: no spike.
        assert!(dist(beside(&spots(&[[0., 0.], [5., 0.], [0., 0.1]]), 3.0)[1], [5., 0.]) < 6.1);
    }

    #[test]
    fn pieces_meet_on_the_outside_of_a_bend_too() {
        for (turn, side) in [(0.2f64, -1.0), (-0.2, 1.0)] {
            // The railing stands 0.6 m to the outside: without more length a wedge of 12 cm was open there.
            let l = [[0., 0.], [5., 0.], [5.0 + 5.0 * turn.cos(), 5.0 * turn.sin()]];
            let more = overlaps(&l, 0.6, 0.6);
            let (u, v) = (way(l[0], l[1]), way(l[1], l[2]));
            let end = |p: P, u: P, on: f64| [p[0] + u[0] * on - u[1] * side * 0.6, p[1] + u[1] * on + u[0] * side * 0.6];
            assert!(dist(end(l[1], u, 0.0), end(l[1], v, 0.0)) > 0.11);
            assert!(dist(end(l[1], u, more[0][1]), end(l[1], v, -more[1][0])) < 1e-9);
            assert_eq!((more[0][0], more[1][1]), (0.0, 0.0), "the two ends of the row stay where they are");
            // What reaches to the inside only needs nothing.
            let inner = if side < 0.0 { overlaps(&l, 0.6, 0.0) } else { overlaps(&l, 0.0, 0.6) };
            assert_eq!(inner[0][1], 0.0);
        }
    }

    #[test]
    fn small_steps_are_no_corner_and_a_real_one_is() {
        // 20 m on, a step of 20 cm, 20 m on, then round the corner.
        let l = spots(&[[0., 0.], [20., 0.], [20., 0.2], [40., 0.2], [40., 30.]]);
        let r = runs(&l);
        assert_eq!(r.len(), 2, "{r:?}");
        assert_eq!(r[0].last().unwrap().p, [40., 0.2]);
    }

    #[test]
    fn a_ring_that_closes_keeps_all_its_corners() {
        let l = spots(&[[0., 0.], [20., 0.], [20., 10.], [0., 10.], [0., 0.]]);
        assert_eq!(runs(&l).iter().map(|r| length(r)).sum::<f64>(), 60.0);
        assert_eq!(runs(&l).len(), 4);
    }

    #[test]
    fn steps_are_equal_and_end_where_the_line_ends() {
        let l = spots(&[[0., 0.], [3., 0.], [22., 0.]]);
        let s = steps(&l, 5.0);
        assert_eq!(s.len(), 5);
        for w in s.windows(2) { assert!((dist(w[0].p, w[1].p) - 5.5).abs() < 1e-9) }
        assert!((s[4].road - 1.1).abs() < 1e-9);
    }

    #[test]
    fn moved_goes_to_the_right() {
        let m = moved(&spots(&[[0., 0.], [10., 0.]]), 2.0);
        assert_eq!(m[0].p, [0., -2.0]);
    }

    #[test]
    fn a_stone_that_comes_through_the_next_road_is_known() {
        let mut a = Asphalt::default();
        a.add([[0.0, 0.0, 5.0], [10.0, 0.0, 5.0], [0.0, 10.0, 6.0]]);
        assert!((a.over([2.0, 5.0], 5.8) - 0.35).abs() < 1e-3);
        // An edge that has level asphalt on its right for 6 m, then nothing.
        let mut b = Asphalt::default();
        for t in [[[0.0, 0.0, 5.0], [6.0, -4.0, 5.0], [6.0, 0.0, 5.0]], [[0.0, 0.0, 5.0], [0.0, -4.0, 5.0], [6.0, -4.0, 5.0]]] { b.add(t) }
        let line: Vec<Spot> = (0..6).map(|i| Spot { p: [i as f64 * 3.0, 0.0], road: 5.0, ground: 0.0 }).collect();
        let e = b.edges(&line);
        let low: Vec<Spot> = line.iter().map(|s| Spot { p: [s.p[0], s.p[1] - 1.0], road: 4.2, ground: 0.0 }).collect();
        assert_eq!(b.edges(&low)[0][0].p[0], 6.0, "a railing comes out of the road above it");
        assert_eq!((e.len(), e[0][0].p[0], e[0].len()), (1, 6.0, 4));
        assert_eq!([a.over([2.0, 5.0], 5.4), a.over([2.0, 5.0], 9.0), a.over([8.0, 8.0], 5.8)], [0.0; 3]);
    }
    #[test]
    fn families() {
        assert_eq!(family("WallReliefA"), "WallRelief");
        assert_eq!(family("PortalYearsTwin13"), "PortalYearsTwin");
        assert_eq!(family("WingRelief"), "WingRelief");
    }
    /// One narrow spot 200 m on put every wall of a tunnel 65 cm into the outer lane.
    #[test]
    fn a_tunnel_wall_stands_back_wherever_it_has_room() {
        let run: Vec<Spot> = (0..60).map(|k| Spot { p: [k as f64 * 5.0, 0.0], road: 0.0, ground: 6.0 }).collect();
        let room = set_back(&run, 0.65, &|p| p[0] > 250.0 && p[1] < -0.8);
        assert!(room[..40].iter().all(|r| *r > 0.64), "{room:?}");
        assert!(room[55] < 0.4 && room.windows(2).all(|w| (w[0] - w[1]).abs() < 0.51), "{room:?}");
    }
}
