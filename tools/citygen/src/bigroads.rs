//! What stands on the big roads: crash rails and concrete walls between the two directions, tall lamps, the yellow line beside them.
//! mapdata/bigroads.json says which road has what, read from photos. The shapes are in art/bigroads/BigRoads.glb.
use crate::{dist, drape_by, ground::Ground, kit::Piece, level, mix, osm::{Map, P}, real::Real, things, Net, Tiles};
use std::collections::{BTreeMap, HashMap};

#[derive(Clone, Copy, PartialEq, Debug)]
enum Middle { Keep, Nothing, Kerb, Rail, Wall, Filled(&'static str) }
struct Rule { streets: Vec<String>, area: Option<[f64; 4]>, middle: Middle, lamp: [Option<&'static str>; 2], apart: f64, yellow: [bool; 2], edge: bool, earth: bool }

impl Rule {
    /// The lamp that goes with the ones in the middle where only one road is to be lit.
    fn single(&self) -> &'static str { if self.lamp.iter().flatten().any(|s| s.starts_with("LampRoad") && *s != "LampRoadFour") { "LampRoadOne" } else { "LampTwin" } }
}

/// The other direction beside a spot of a road: which road that is, and how wide the strip between the two is.
#[derive(Clone, Copy)]
struct Other { road: usize, gap: f64, /// The gap most of this stretch has: it says what stands there.
    typical: f64 }

/// A step of a road on the ground, for asking what lies where. `up`: how far it is above the ground, the lower of its two ends.
struct Bit { a: P, b: P, half: [f64; 2], road: usize, k: usize, up: f64 }
const SQUARE: f64 = 30.0;
fn square(p: P) -> (i64, i64) { ((p[0] / SQUARE).floor() as i64, (p[1] / SQUARE).floor() as i64) }

#[derive(Default)]
pub struct Big {
    rules: Vec<Rule>,
    /// For each point of each road: its entry in the list, the way one drives there, and the other direction.
    of: Vec<Vec<Option<usize>>>, way: Vec<Vec<P>>, other: Vec<Vec<Option<Other>>>,
    bits: Vec<Bit>, near: HashMap<(i64, i64), Vec<usize>>, line: Vec<Vec<P>>, wide: Vec<Vec<f64>>, flat: Vec<Vec<bool>>,
    /// Filled strips that were built: the middle of each piece, the way it runs, half its length and its width from the middle.
    filled: HashMap<(i64, i64), Vec<(P, P, f64, f64)>>,
    /// Spots along what was built here, so nothing else is put into it.
    pub spots: Vec<P>,
    pub metres: BTreeMap<&'static str, f64>,
}

/// How far the zero line of a shape stands off the edge of its lane. Its front is still 0.1 to 0.2 m clear of the lane.
const RAIL_OFF: f64 = 0.5;
const WALL_OFF: f64 = 0.45;
/// Where two rails stand back to back, each this far from the middle: else they ran through each other.
const BACKS: f64 = 0.1;
const LOW: f64 = 0.585;
const PIECE: f64 = 4.0;
/// Shorter than this nobody sets up a rail or a wall that stands alone.
const ROW: f64 = 30.0;

/// How far a shape reaches: along the road, towards its road, and away from it.
fn foot(part: &str) -> Option<([f64; 2], f64, f64)> {
    Some(match part {
        "CrashRail" => ([-2.0, 2.0], 0.283, 0.06), "CrashRailEndA" => ([0.0, 2.0], 0.283, 0.136), "CrashRailEndB" => ([-2.0, 0.0], 0.283, 0.136),
        "CrashWall" => ([-2.0, 2.0], 0.30, 0.30), "CrashWallEnd" => ([0.0, 2.0], 0.30, 0.30),
        "MedianWall" => ([-2.0, 2.0], 0.35, 0.0), "MedianPaved" | "MedianGreen" => ([-2.0, 2.0], 0.0, 2.0),
        _ => return None,
    })
}
/// Spots all over the ground a placed shape covers. A shape's own x runs along `u`, its back lies to the left of `u`.
fn covers(p: &Piece) -> Option<Vec<P>> {
    let (x, front, back) = foot(p.part)?;
    let t = p.turn.to_radians();
    let u = [t.cos(), -t.sin()];
    let mut all = vec![];
    for i in 0..=8 { for y in [-front, (back - front) / 2.0, back] {
        let (a, b) = ((x[0] + (x[1] - x[0]) * i as f64 / 8.0) * p.size[0] * p.pitch.to_radians().cos(), y * p.size[1]);
        all.push([p.at[0] + u[0] * a - u[1] * b, p.at[1] + u[1] * a + u[0] * b]);
    } }
    Some(all)
}

impl Big {
    pub fn read(path: &str, m: &Map, net: &Net, wide: &[Vec<f64>]) -> Big {
        let doc: serde_json::Value = serde_json::from_slice(&std::fs::read(path).expect("read bigroads.json")).expect("bigroads as JSON");
        let shape = |v: &serde_json::Value| v.as_str().map(|s| ["LampRoadOne", "LampRoadTwo", "LampRoadTee", "LampRoadFour", "LampTwin", "LampOne"].into_iter().find(|x| *x == s).unwrap_or_else(|| panic!("bigroads.json: no lamp {s}")));
        let rules: Vec<Rule> = doc["roads"].as_array().expect("roads").iter().map(|x| {
            let yellow = x["yellow"].as_str().unwrap_or("none");
            Rule {
                streets: x["streets"].as_array().expect("streets").iter().filter_map(|s| s.as_str()).map(String::from).collect(),
                area: x["area"].as_array().map(|a| [0, 1, 2, 3].map(|k| a[k].as_f64().expect("a number"))),
                middle: match x["middle"].as_str().unwrap_or("") { "as before" => Middle::Keep, "nothing" => Middle::Nothing, "kerb" => Middle::Kerb, "rail" => Middle::Rail, "wall" => Middle::Wall,
                    "filled" => Middle::Filled("MedianPaved"), "filled-green" => Middle::Filled("MedianGreen"), s => panic!("bigroads.json: no middle {s}") },
                lamp: [shape(&x["lamps"]["middle"]), shape(&x["lamps"]["side"])], apart: x["lamps"]["apart"].as_f64().unwrap_or(30.0),
                yellow: [yellow == "inner" || yellow == "both", yellow == "outer" || yellow == "both"], edge: x["edge"] == "rail", earth: x["earth"] == true,
            }
        }).collect();
        let mut b = Big { rules, ..Default::default() };
        for (road, l) in net.roads.iter().enumerate() {
            let line: Vec<P> = l.iter().map(|i| net.p[*i]).collect();
            let back = if m.roads[road].dir < 0 { -1.0 } else { 1.0 };
            b.way.push((0..line.len()).map(|i| {
                let (p, q) = (line[i.saturating_sub(1)], line[(i + 1).min(line.len() - 1)]);
                let d = dist(p, q).max(1e-6) * back;
                [(q[0] - p[0]) / d, (q[1] - p[1]) / d]
            }).collect());
            b.flat.push(l.iter().map(|i| net.up[*i] == 0.0).collect());
            for k in 0..line.len().saturating_sub(1) {
                b.near.entry(square(mix(line[k], line[k + 1], 0.5))).or_default().push(b.bits.len());
                b.bits.push(Bit { a: line[k], b: line[k + 1], half: [wide[road][k], wide[road][k + 1]], road, k, up: { let (u, v) = (net.up[l[k]], net.up[l[k + 1]]); if u.min(v) < 0.0 { u.min(v) } else { u.min(v).max(0.0) } } });
            }
            b.line.push(line);
        }
        b.wide = wide.to_vec();
        let big = |r: usize| m.roads[r].dir != 0 && matches!(m.roads[r].kind.as_str(), "motorway" | "trunk" | "primary");
        b.of = b.line.iter().enumerate().map(|(r, l)| l.iter().map(|p| {
            if !big(r) || m.roads[r].name.is_empty() { return None }
            b.rules.iter().position(|x| x.streets.contains(&m.roads[r].name) && x.area.is_none_or(|a| p[0] >= a[0] && p[1] >= a[1] && p[0] <= a[2] && p[1] <= a[3]))
        }).collect()).collect();
        // Slip roads and side roads have no name: they look like the listed road beside them.
        // One of them has one look from end to end, and hands it on to the next two pieces of the same slip road.
        let nameless: Vec<usize> = (0..b.line.len()).filter(|r| big(*r) && m.roads[*r].name.is_empty()).collect();
        let from: Vec<Option<usize>> = nameless.iter().map(|r| b.line[*r].iter().flat_map(|p| b.around(*p, 2).filter_map(|x| Some((crate::to_wall(*p, x.a, x.b), b.of[x.road][x.k]?))).collect::<Vec<_>>())
            .filter(|x| x.0 < 40.0).min_by(|x, y| x.0.total_cmp(&y.0)).map(|x| x.1)).collect();
        for (r, f) in nameless.iter().zip(from) { let n = b.line[*r].len(); b.of[*r] = vec![f; n] }
        for _ in 0..2 {
            let mut ends: HashMap<i64, usize> = HashMap::new();
            for r in &nameless { if let Some(Some(k)) = b.of[*r].first() { for n in [m.roads[*r].nodes[0], m.roads[*r].nodes[m.roads[*r].nodes.len() - 1]] { ends.insert(n, *k); } } }
            for r in &nameless { if b.of[*r].first() == Some(&None) { if let Some(k) = [m.roads[*r].nodes[0], m.roads[*r].nodes[m.roads[*r].nodes.len() - 1]].iter().find_map(|n| ends.get(n)) { let n = b.line[*r].len(); b.of[*r] = vec![Some(*k); n] } } }
        }
        b.other = (0..b.line.len()).map(|r| (0..b.line[r].len()).map(|i| b.beside(m, r, i)).collect()).collect();
        // One odd point must not bend a rail: every gap is the middle one of five.
        b.other = b.other.iter().map(|l| (0..l.len()).map(|i| l[i].map(|o| {
            let mut g: Vec<f64> = l[i.saturating_sub(2)..(i + 3).min(l.len())].iter().flatten().map(|x| x.gap).collect();
            g.sort_by(f64::total_cmp);
            Other { gap: g[g.len() / 2].min(o.gap), ..o }
        })).collect()).collect();
        // One stretch has one kind of separator, chosen once: by the gap at each point it changed wherever that crossed a limit.
        for l in &mut b.other { for run in l.chunk_by_mut(|a, b| a.is_some() == b.is_some()).filter(|r| r[0].is_some()) {
            let mut g: Vec<f64> = run.iter().flatten().map(|x| x.gap).collect();
            g.sort_by(f64::total_cmp);
            for x in run.iter_mut().flatten() { x.typical = g[g.len() / 2] }
        } }
        b
    }

    fn around(&self, p: P, far: i64) -> impl Iterator<Item = &Bit> {
        let c = square(p);
        (-far..=far).flat_map(move |x| (-far..=far).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| self.near.get(&c)).flatten().map(|i| &self.bits[*i])
    }
    fn rule(&self, r: usize, i: usize) -> Option<&Rule> { self.of[r][i].map(|k| &self.rules[k]) }
    /// How far a spot is from the nearest lane at ground level, below 0: on it. What passes well above does not count, nor what runs in a tunnel below: at every underpass the rails had a gap for it. `not`: a road that is not asked.
    fn off_lanes(&self, p: P, not: Option<usize>) -> f64 {
        self.around(p, 1).filter(|x| (-3.5..3.0).contains(&x.up) && Some(x.road) != not).map(|x| {
            let d = dist(x.a, x.b).max(1e-6);
            let t = (((p[0] - x.a[0]) * (x.b[0] - x.a[0]) + (p[1] - x.a[1]) * (x.b[1] - x.a[1])) / (d * d)).clamp(0.0, 1.0);
            dist(p, mix(x.a, x.b, t)) - (x.half[0] + (x.half[1] - x.half[0]) * t)
        }).fold(20.0, f64::min)
    }
    /// The other direction of the same road, to the left of the driver, if nothing else lies between.
    fn beside(&self, m: &Map, r: usize, i: usize) -> Option<Other> {
        let mine = self.rule(r, i)?;
        if mine.middle == Middle::Keep || !self.flat[r][i] || m.roads[r].kind == "service" { return None }
        let (p, u) = (self.line[r][i], self.way[r][i]);
        let left = [-u[1], u[0]];
        // A road in a tunnel below or on a bridge above lies between them only on the map.
        let (far, x, t) = self.around(p, 2).filter(|x| x.road != r && (-3.5..3.0).contains(&x.up)).filter_map(|x| {
            let e = [x.b[0] - x.a[0], x.b[1] - x.a[1]];
            let n = left[0] * e[1] - left[1] * e[0];
            if n.abs() < 1e-9 { return None }
            let w = [x.a[0] - p[0], x.a[1] - p[1]];
            let (s, t) = ((w[0] * e[1] - w[1] * e[0]) / n, (w[0] * left[1] - w[1] * left[0]) / n);
            (s > 0.5 && (-0.02..=1.02).contains(&t)).then_some((s, x, t))
        }).min_by(|a, b| a.0.total_cmp(&b.0))?;
        let v = self.way[x.road][x.k];
        let theirs = self.rule(x.road, x.k)?;
        let same = m.roads[x.road].dir != 0 && theirs.middle == mine.middle
            // The map leaves out the name of some halves. A slip road of one lane is no half.
            && (m.roads[x.road].name.is_empty() == m.roads[r].name.is_empty() || (m.roads[x.road].lanes > 1 && m.roads[r].lanes > 1));
        if !same || u[0] * v[0] + u[1] * v[1] > -0.94 || !self.flat[x.road][x.k] || !self.flat[x.road][x.k + 1] { return None }
        let gap = far - self.wide[r][i] - (x.half[0] + (x.half[1] - x.half[0]) * t);
        ((0.6..=20.0).contains(&gap)).then_some(Other { road: x.road, gap, typical: gap })
    }

    /// No pavement beside this road: earth.
    pub fn bare(&self, r: usize) -> bool { let l = &self.of[r]; !l.is_empty() && l.iter().filter(|k| k.is_some_and(|k| self.rules[k].earth)).count() * 2 > l.len() }
    /// The earth beside and between such roads, where nobody parks.
    pub fn verge(&self, p: P) -> bool { self.around(p, 1).any(|x| self.rule(x.road, x.k).is_some_and(|r| r.earth) && crate::to_wall(p, x.a, x.b) < x.half[0] + 6.0) }
    /// The lamps of this spot are placed here, nobody has to guess them.
    pub fn lights(&self, r: usize, i: usize) -> bool { self.rule(r, i).is_some_and(|x| x.middle != Middle::Keep) }
    /// How high a filled strip lies above its road.
    pub fn raise(&self, p: P) -> f64 {
        let c = square(p);
        let on = (-1..=1).flat_map(|x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| self.filled.get(&c)).flatten().any(|(q, u, long, wide)| {
            let w = [p[0] - q[0], p[1] - q[1]];
            let (a, b) = (w[0] * u[0] + w[1] * u[1], -w[0] * u[1] + w[1] * u[0]);
            a.abs() <= *long && (-0.05..=*wide).contains(&b)
        });
        if on { LOW } else { 0.0 }
    }

    /// The shape of a lamp somebody saw at `p` beside road `r`, and its true place when it stands between the directions: there is no other room for it.
    pub fn lamp(&self, r: usize, p: P) -> Option<(&'static str, Option<P>)> {
        let i = (0..self.line[r].len()).min_by(|a, b| dist(self.line[r][*a], p).total_cmp(&dist(self.line[r][*b], p)))?;
        let x = self.rule(r, i).filter(|x| x.middle != Middle::Keep)?;
        let (q, u) = (self.line[r][i], self.way[r][i]);
        let left = -(p[0] - q[0]) * u[1] + (p[1] - q[1]) * u[0];
        match self.other[r][i].filter(|o| left > 0.0 && o.gap <= 14.0) {
            Some(o) => {
                let c = self.wide[r][i] + o.gap / 2.0;
                let along = (p[0] - q[0]) * u[0] + (p[1] - q[1]) * u[1];
                Some((x.lamp[0].or(x.lamp[1]).unwrap_or(x.single()), Some([q[0] + u[0] * along - u[1] * c, q[1] + u[1] * along + u[0] * c])))
            }
            None => Some((x.lamp[1].unwrap_or(x.single()), None)),
        }
    }

    /// Puts down the rails and walls. `hard`: a house, water or a path for walkers. `paved`: how high the pavement lies.
    pub fn build(&mut self, out: &mut Vec<Piece>, g: &Ground, m: &Map, hard: &dyn Fn(P) -> bool, paved: &dyn Fn(P) -> f64) {
        // Zebras, in squares: the strip between the directions is open there.
        let mut zebra: HashMap<(i64, i64), Vec<P>> = HashMap::new();
        for p in &m.crossings { zebra.entry(square(*p)).or_default().push(*p) }
        let crossed = |p: P, u: P| { let c = square(p); (-1..=1).any(|x| (-1..=1).any(|y| zebra.get(&(c.0 + x, c.1 + y)).into_iter().flatten().any(|q| {
            let w = [q[0] - p[0], q[1] - p[1]];
            (w[0] * u[0] + w[1] * u[1]).abs() < 4.5 && (-w[0] * u[1] + w[1] * u[0]).abs() < 16.0
        }))) };
        if std::env::var("BIG_WHY").is_ok() { self.why(m) }
        // Lines that something stands on: the shape, the filling behind it, whether its front looks against the way one drives there, its spots with the width to fill.
        type Line = (&'static str, Option<&'static str>, Vec<(P, f64)>);
        let mut lines: Vec<Line> = vec![];
        for r in 0..self.line.len() {
            let n = self.line[r].len();
            if n < 2 { continue }
            let order: Vec<usize> = if m.roads[r].dir < 0 { (0..n).rev().collect() } else { (0..n).collect() };
            let mut run: Option<Line> = None;
            for &i in &order {
                let (q, u, w) = (self.line[r][i], self.way[r][i], self.wide[r][i]);
                let spot = |o: f64| [q[0] - u[1] * o, q[1] + u[0] * o];
                let kind = self.other[r][i].and_then(|o| Some(match self.rule(r, i)?.middle {
                    // Too narrow for the rails of both halves: one wall for both.
                    Middle::Rail if o.typical < 1.3 => return (o.gap >= 0.7 && r < o.road).then(|| ("CrashWall", None, spot(w + o.gap / 2.0), 0.0)),
                    Middle::Rail if o.typical >= 0.8 && o.gap >= 0.6 => ("CrashRail", None, spot(w + RAIL_OFF.min(o.gap / 2.0 - BACKS)), 0.0),
                    Middle::Filled(top) if (1.4..=9.0).contains(&o.typical) && o.gap >= 1.2 => ("MedianWall", Some(top), spot(w + WALL_OFF), o.gap / 2.0 - WALL_OFF + 0.07),
                    Middle::Wall | Middle::Filled(_) if o.typical >= 1.4 && o.gap >= 1.2 => ("CrashWall", None, spot(w + WALL_OFF), 0.0),
                    Middle::Wall | Middle::Filled(_) if o.typical < 1.4 && o.gap >= 0.7 && r < o.road => ("CrashWall", None, spot(w + o.gap / 2.0), 0.0),
                    _ => return None,
                }));
                match kind {
                    Some((part, top, p, fill)) if run.as_ref().is_some_and(|x| x.0 == part && x.1 == top && x.2.last().is_some_and(|l| dist(l.0, p) < 12.0)) => run.as_mut().unwrap().2.push((p, fill)),
                    _ => { lines.extend(run.take()); run = kind.map(|(part, top, p, fill)| (part, top, vec![(p, fill)])) }
                }
            }
            lines.extend(run);
            // The rail on the outer side looks to the left, so it runs against the traffic.
            let mut run = vec![];
            for &i in order.iter().rev() {
                let (q, u, w) = (self.line[r][i], self.way[r][i], self.wide[r][i] + RAIL_OFF);
                if self.flat[r][i] && self.rule(r, i).is_some_and(|x| x.edge) { run.push(([q[0] + u[1] * w, q[1] - u[0] * w], 0.0)) } else if !run.is_empty() { lines.push(("CrashRail", None, std::mem::take(&mut run))) }
            }
            if !run.is_empty() { lines.push(("CrashRail", None, run)) }
        }
        // Pieces of about 4 m that touch each other, each as steep as the ground under it. What would stand in the way is left out.
        let place = |part: &'static str, a: P, b: P, size: [f64; 2]| {
            let d = dist(a, b);
            let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
            let h = |p: P| g.at(p) + paved(p);
            let mut x = Piece::new(part, [(a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (h(a) + h(b)) / 2.0], (-u[1]).atan2(u[0]).to_degrees());
            x.pitch = ((h(b) - h(a)) / d).atan().to_degrees();
            x.size = [size[0] / x.pitch.to_radians().cos(), size[1], 1.0];
            x
        };
        // On a lane, on a path or in a house nothing stands. The lowest edge of a filled strip may touch the other half.
        let fits = |x: &Piece| covers(x).unwrap().into_iter().all(|p| self.off_lanes(p, None) > 0.05 && !hard(p) && !g.is_sea(p));
        let mut chains: Vec<(Vec<Piece>, Vec<Piece>, P, P, f64)> = vec![];
        for (part, top, l) in &lines {
            let mut far = vec![0.0];
            for w in l.windows(2) { far.push(far[far.len() - 1] + dist(w[0].0, w[1].0)) }
            let long = far[far.len() - 1];
            if long < 1.5 { continue }
            let at = |s: f64| { let k = (far.partition_point(|v| *v <= s).max(1) - 1).min(l.len() - 2); let t = ((s - far[k]) / (far[k + 1] - far[k]).max(1e-6)).clamp(0.0, 1.0); (mix(l[k].0, l[k + 1].0, t), l[k].1 + (l[k + 1].1 - l[k].1) * t) };
            let n = (long / PIECE).round().max(1.0) as usize;
            let mut chain: Option<(Vec<Piece>, Vec<Piece>, P, P, f64)> = None;
            for k in 0..n {
                let ((a, fa), (b, fb)) = (at(long * k as f64 / n as f64), at(long * (k + 1) as f64 / n as f64));
                let d = dist(a, b);
                if d < 0.5 { chains.extend(chain.take()); continue }
                let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
                // Where the gap is so narrow that a rail touches the lane, it goes nearer to the middle, as little as it must: right in the middle it would run through the rail of the other half.
                let nearer = |by: f64| { let q = |p: P| [p[0] - u[1] * by, p[1] + u[0] * by]; place(part, q(a), q(b), [d / PIECE, 1.0]) };
                let steps: &[f64] = if *part == "CrashRail" { &[0.0, 0.03, 0.06, BACKS] } else { &[0.0] };
                let wall = steps.iter().map(|by| nearer(*by)).find(|x| fits(x)).unwrap_or_else(|| nearer(0.0));
                // The filling begins inside its wall, so no crack shows. Where the other half of the road is suddenly wider, it gets narrower.
                let back = |p: P| [p[0] + u[1] * 0.07, p[1] - u[0] * 0.07];
                let fill = top.and_then(|top| [1.0, 0.8, 0.6, 0.4].into_iter().map(|k| place(top, back(a), back(b), [d / PIECE, (fa + fb) / 4.0 * k])).find(|x| fits(x)));
                let fine = !crossed(mix(a, b, 0.5), u) && fits(&wall) && fill.is_some() == top.is_some();
                if !fine { chains.extend(chain.take()); continue }
                let c = chain.get_or_insert_with(|| (vec![], vec![], a, b, 0.0));
                c.0.push(wall);
                c.1.extend(fill);
                c.3 = b;
                c.4 += d;
            }
            chains.extend(chain);
        }
        // Streets come in short pieces: a chain goes on where another one of its kind begins.
        let ends: Vec<(&str, P)> = chains.iter().flat_map(|c| [(c.0[0].part, c.2), (c.0[0].part, c.3)]).collect();
        let joined = |k: usize, p: P| ends.iter().enumerate().any(|(j, (part, q))| j / 2 != k && *part == chains[k].0[0].part && dist(*q, p) < 2.5);
        // All that hangs together counts as one row.
        let mut row: Vec<usize> = (0..chains.len()).collect();
        fn head(row: &mut [usize], mut k: usize) -> usize { while row[k] != k { row[k] = row[row[k]]; k = row[k] } k }
        for k in 0..chains.len() { for p in [chains[k].2, chains[k].3] { for (j, (part, q)) in ends.iter().enumerate() { if j / 2 != k && *part == chains[k].0[0].part && dist(*q, p) < 2.5 { let (a, b) = (head(&mut row, k), head(&mut row, j / 2)); row[a] = b } } } }
        let mut long: HashMap<usize, f64> = HashMap::new();
        for k in 0..chains.len() { *long.entry(head(&mut row, k)).or_default() += chains[k].4 }
        let keep: Vec<bool> = (0..chains.len()).map(|k| long[&head(&mut row, k)] > ROW).collect();
        let open: Vec<[bool; 2]> = (0..chains.len()).map(|k| [!joined(k, chains[k].2), !joined(k, chains[k].3)]).collect();
        let mut tails = vec![];
        for (k, c) in chains.iter_mut().enumerate().filter(|(k, _)| keep[*k]) { for last in [false, true] {
            if !open[k][last as usize] { continue }
            // Where an end piece has no room the row stops a little earlier.
            for _ in 0..4 {
                let Some(by) = (if last { c.0.last() } else { c.0.first() }) else { break };
                let p = if last { c.3 } else { c.2 };
                let u = { let t = by.turn.to_radians(); [t.cos(), -t.sin()] };
                let x = if by.part == "MedianWall" {
                    // A filled strip gets a wall across its end, up to the middle: the other half brings its own.
                    let far = (if last { c.1.last() } else { c.1.first() }).map_or(0.0, |f| 2.0 * f.size[1]);
                    let q = [p[0] - u[1] * far, p[1] + u[0] * far];
                    if far < 0.2 { break }
                    if last { place("MedianWall", p, q, [far / PIECE, 1.0]) } else { place("MedianWall", q, p, [far / PIECE, 1.0]) }
                } else {
                    let part = match (by.part, last) { ("CrashRail", true) => "CrashRailEndA", ("CrashRail", false) => "CrashRailEndB", _ => "CrashWallEnd" };
                    let mut x = Piece::new(part, [p[0], p[1], g.at(p) + paved(p)], by.turn);
                    x.pitch = by.pitch;
                    if part == "CrashWallEnd" && !last { x.turn += 180.0; x.pitch = -x.pitch }
                    x
                };
                if fits(&x) { tails.push(x); break }
                if c.0.len() < 8 { break }
                let l = 2.0 * by.size[0] * by.pitch.to_radians().cos();
                let mid = [by.at[0], by.at[1]];
                if last { c.3 = [mid[0] - u[0] * l, mid[1] - u[1] * l]; c.0.pop(); c.1.pop(); } else { c.2 = [mid[0] + u[0] * l, mid[1] + u[1] * l]; c.0.remove(0); if !c.1.is_empty() { c.1.remove(0); } }
                c.4 -= 2.0 * l;
            }
        } }
        let mut filled: HashMap<(i64, i64), Vec<(P, P, f64, f64)>> = HashMap::new();
        for (c, _) in chains.into_iter().zip(keep).filter(|x| x.1) {
            *self.metres.entry(c.0[0].part).or_default() += c.4;
            for x in &c.1 {
                let t = x.turn.to_radians();
                filled.entry(square([x.at[0], x.at[1]])).or_default().push(([x.at[0], x.at[1]], [t.cos(), -t.sin()], 2.0 * x.size[0] + 0.05, 2.0 * x.size[1] + 0.05));
            }
            tails.extend(c.0);
            tails.extend(c.1);
        }
        self.filled = filled;
        self.spots = tails.iter().filter_map(covers).flatten().collect();
        out.extend(tails);
    }

    /// BIG_WHY=1: for each entry with a rail or wall, metres of road in all, on the ground, and beside the other direction.
    fn why(&self, m: &Map) {
        for (k, x) in self.rules.iter().enumerate().filter(|(_, x)| !matches!(x.middle, Middle::Keep | Middle::Nothing)) {
            let mut n = [0.0; 3];
            for r in 0..self.line.len() { for i in 1..self.line[r].len() { if self.of[r][i] == Some(k) && !m.roads[r].name.is_empty() {
                let d = dist(self.line[r][i - 1], self.line[r][i]);
                n[0] += d;
                if self.flat[r][i] { n[1] += d; if self.other[r][i].is_some() { n[2] += d } }
            } } }
            println!("why: {} {:?} {:?}: {:.0} m, on the ground {:.0}, beside the other direction {:.0}", x.streets[0], x.area.map(|a| a[1]), x.middle, n[0], n[1], n[2]);
        }
    }

    /// The lamps no photo gave a place: in the middle and on the outer side, as far apart as on the photos. `lit`: the lamps that were seen. Gives how many.
    pub fn light(&self, out: &mut Vec<Piece>, taken: &mut things::Taken, lit: &[P], g: &Ground, open: &dyn Fn(P, f64) -> bool, paved: &dyn Fn(P) -> f64) -> BTreeMap<&'static str, usize> {
        // What stands already, middle and side apart: a lamp in the middle does not light the outer side.
        let mut there: [HashMap<(i64, i64), Vec<P>>; 2] = Default::default();
        let key = |p: P| ((p[0] / 50.0).floor() as i64, (p[1] / 50.0).floor() as i64);
        for p in lit {
            let Some(x) = self.around(*p, 1).min_by(|a, b| crate::to_wall(*p, a.a, a.b).total_cmp(&crate::to_wall(*p, b.a, b.b))) else { continue };
            let (q, u) = (self.line[x.road][x.k], self.way[x.road][x.k]);
            let inner = self.other[x.road][x.k].is_some() && -(p[0] - q[0]) * u[1] + (p[1] - q[1]) * u[0] > 0.0;
            there[!inner as usize].entry(key(*p)).or_default().push(*p);
        }
        let mut made = BTreeMap::new();
        for r in 0..self.line.len() { for i in 0..self.line[r].len() {
            let Some(x) = self.rule(r, i).filter(|x| x.middle != Middle::Keep) else { continue };
            if !self.flat[r][i] { continue }
            let (q, u, w, apart) = (self.line[r][i], self.way[r][i], self.wide[r][i], x.apart);
            let edge = if x.edge { 0.6 } else { 0.0 };
            for side in 0..2 {
                // One row in the middle lights both directions. A wider strip has a row for each, and a slip road has its lamps on the outer side.
                let (part, o) = match (x.lamp[side], self.other[r][i]) {
                    (Some(part), Some(o)) if side == 0 && (0.7..=14.0).contains(&o.gap) => (part, w + o.gap / 2.0),
                    (Some(_), Some(o)) if side == 0 && o.gap > 14.0 => (x.single(), w + 0.65),
                    (Some(part), _) if side == 1 => (part, -(w + 0.65 + edge)),
                    (None, None) if side == 1 && x.lamp[0].is_some() => (x.single(), -(w + 0.65 + edge)),
                    _ => continue,
                };
                let p = [q[0] - u[1] * o, q[1] + u[0] * o];
                let k = key(p);
                // A lamp of the same row, not one across the road.
                let close = (-1..=1).any(|a| (-1..=1).any(|b| there[side].get(&(k.0 + a, k.1 + b)).into_iter().flatten().any(|s| dist(*s, p) < apart * 0.93 && (-(s[0] - p[0]) * u[1] + (s[1] - p[1]) * u[0]).abs() < 7.0)));
                if close || self.off_lanes(p, None) < 0.25 || !open(p, 0.3) || !taken.free(p, 0.3) { continue }
                there[side].entry(k).or_default().push(p);
                taken.add(p, 0.25);
                // The arm reaches over the road it stands beside.
                let look = if o > 0.0 { [u[1], -u[0]] } else { [-u[1], u[0]] };
                out.push(things::piece(part, p, g.at(p) + paved(p), look));
                *made.entry(part).or_default() += 1;
            }
        } }
        made
    }

    /// The yellow line at the inner or outer edge of the lanes. Gives its metres.
    pub fn yellow(&self, t: &mut Tiles, g: &Ground, m: &Map, net: &Net, lifts: &[level::Lift; 2], real: &Real) -> f64 {
        let mut long = 0.0;
        for r in 0..self.line.len() { for i in 0..self.line[r].len().saturating_sub(1) {
            let Some(x) = self.rule(r, i) else { continue };
            if x.yellow == [false; 2] || real.painted(r, real.along(r, i)) { continue }
            let (a, b) = (self.line[r][i], self.line[r][i + 1]);
            if m.crossings.iter().any(|c| dist(*c, a) < 4.0 || dist(*c, b) < 4.0) { continue }
            for inner in [true, false] {
                if !x.yellow[!inner as usize] || (inner && self.other[r][i].is_none()) { continue }
                let side = if inner { 1.0 } else { -1.0 };
                let spot = |k: usize, o: f64| { let (q, u) = (self.line[r][k], self.way[r][k]); [q[0] - u[1] * o * side, q[1] + u[0] * o * side] };
                let edge = |k: usize| self.wide[r][k] - 0.22;
                // Where another road comes in there is no edge.
                if [i, i + 1].iter().any(|k| self.off_lanes(spot(*k, edge(*k)), Some(r)) < 0.3) { continue }
                let mut shape = [spot(i, edge(i) - 0.15), spot(i + 1, edge(i + 1) - 0.15), spot(i + 1, edge(i + 1)), spot(i, edge(i))];
                if crate::osm::area(&shape) < 0.0 { shape.reverse() }
                let up = net.up[net.roads[r][i]] + net.up[net.roads[r][i + 1]];
                let own = ([i, i + 1].map(|k| g.at(net.p[net.roads[r][k]])).iter().sum::<f64>() + up) / 2.0;
                let lift = |p: P| crate::LINE_UP + if up < 0.0 { lifts[0].of(p, own) } else if up > 0.0 { lifts[1].of(p, own) } else { 0.0 };
                let to = t.of(a, crate::LINES);
                drape_by(to, g, &shape, &lift, false);
                to.paint([0.44, 0.29, 0.055]);
                long += dist(a, b);
            }
        } }
        long
    }
}

/// A lamp or a pole with wires: it stands beside the road, never on it.
pub fn post(part: &str) -> bool { (part.starts_with("Lamp") && part != "LampWall") || part.starts_with("Pole") }

/// All lanes with their width and how high they lie above or below the ground.
pub struct Lanes(HashMap<(i64, i64), Vec<(P, P, f64, f64, f64)>>);
impl Lanes {
    pub fn new(net: &Net, wide: &[Vec<f64>]) -> Self {
        let mut near: HashMap<(i64, i64), Vec<_>> = HashMap::new();
        for (l, w) in net.roads.iter().zip(wide) { for k in 0..l.len().saturating_sub(1) {
            let (a, b) = (l[k], l[k + 1]);
            let c = square(mix(net.p[a], net.p[b], 0.5));
            for x in -1..=1 { for y in -1..=1 { near.entry((c.0 + x, c.1 + y)).or_default().push((net.p[a], net.p[b], w[k].min(w[k + 1]), net.up[a], net.up[b])) } }
        } }
        Lanes(near)
    }
    /// Does something with its foot at height `at` stand on a lane? A bridge high above or a tunnel below is another place.
    pub fn on(&self, p: P, at: f64, g: &Ground) -> bool {
        self.0.get(&square(p)).into_iter().flatten().any(|(a, b, half, za, zb)| {
            let z = g.at(p) + if za.abs() < zb.abs() { za } else { zb };
            crate::to_wall(p, *a, *b) < half - 0.02 && z - at < 3.0 && z - at > -2.5
        })
    }
}

/// Every rail, wall and lamp of ours that stands on a lane, whatever street that lane belongs to: what it is and where. Asked of the finished pieces and
/// the painted streets, not of the way they were made.
pub fn on_lanes(pieces: &[Piece], g: &Ground, lanes: &Lanes, road: &dyn Fn(P) -> bool) -> Vec<(&'static str, P, [f64; 3])> {
    let mut bad = vec![];
    for x in pieces {
        let spots = match covers(x) { Some(s) => s, None if post(x.part) => vec![[x.at[0], x.at[1]]], None => continue };
        let hit = spots.into_iter().find(|p| road(*p) || lanes.on(*p, x.at[2], g));
        if let Some(p) = hit { bad.push((x.part, p, x.at)) }
    }
    bad
}
