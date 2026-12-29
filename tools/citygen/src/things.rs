//! What stands along the streets: lamps, traffic lights, road signs, benches, bins, lids. Mapillary saw most of them in street photos
//! (mapdata/source/mapillary-things-*.json.gz), so they stand where they really stand. A photo's place is 3 to 5 m off, so each thing is
//! pushed to the kerb it belongs to. Parked cars are ours: nobody counted them.
use crate::kit::Piece;
use crate::osm::{Frame, Map, P};
use crate::{chance, dist, ground::Ground, mix, Net};
use std::collections::{BTreeMap, HashMap};

pub struct Thing { pub kind: String, pub at: P, pub faces: Option<P> }

pub fn read(path: &str, f: &Frame) -> Vec<Thing> {
    use std::io::Read;
    let mut s = String::new();
    flate2::read::GzDecoder::new(std::fs::File::open(path).expect("open things")).read_to_string(&mut s).expect("unpack things");
    let v: serde_json::Value = serde_json::from_str(&s).expect("read things");
    v["things"].as_array().expect("list of things").iter().map(|t| {
        let a = t[3].as_f64().unwrap_or(-1.0);
        Thing { kind: t[0].as_str().unwrap_or("").into(), at: f.to_m(t[1].as_f64().unwrap_or(0.0), t[2].as_f64().unwrap_or(0.0)),
            faces: (a >= 0.0).then(|| [a.to_radians().sin(), a.to_radians().cos()]) }
    }).collect()
}

/// Where a kind of thing belongs, and how far from another one of its kind it has to be to count as a second one.
#[derive(Clone, Copy, PartialEq)]
enum Spot { Kerb(f64), Road, Free }
fn part_of(kind: &str) -> Option<(&'static str, Spot, f64)> {
    // "regulatory--go-straight--g1": the last bit only numbers the drawing.
    let k = kind.rsplit_once("--g").filter(|(_, n)| n.parse::<u32>().is_ok()).map_or(kind, |(k, _)| k);
    Some(match k {
        "object--street-light" => ("Lamp", Spot::Kerb(0.5), 9.0),
        "object--support--utility-pole" => ("PoleConcrete", Spot::Kerb(0.6), 9.0),
        "object--bench" => ("Bench", Spot::Free, 2.6),
        "object--trash-can" => ("BinOrange", Spot::Free, 4.0),
        "object--junction-box" => ("JunctionBox", Spot::Free, 3.0),
        "object--manhole" => ("ManholeLid", Spot::Road, 2.5),
        "object--catch-basin" => ("StreetDrain", Spot::Road, 2.5),
        "object--sign--advertisement" => ("LightBox", Spot::Kerb(1.2), 25.0),
        "information--general-directions" | "object--traffic-sign--direction-front" => ("SignDirections", Spot::Kerb(1.4), 30.0),
        "information--parking" | "object--traffic-sign--information-parking" => ("SignParking", Spot::Kerb(0.35), 9.0),
        "information--pedestrians-crossing" => ("SignCrossing", Spot::Kerb(0.35), 9.0),
        "warning--pedestrians-crossing" => ("SignWarnCrossing", Spot::Kerb(0.35), 9.0),
        "regulatory--no-stopping" => ("SignNoStopping", Spot::Kerb(0.35), 9.0),
        "regulatory--no-parking" => ("SignNoParking", Spot::Kerb(0.35), 9.0),
        "regulatory--no-entry" => ("SignNoEntry", Spot::Kerb(0.35), 9.0),
        "regulatory--stop" => ("SignStop", Spot::Kerb(0.35), 9.0),
        "regulatory--yield" => ("SignYield", Spot::Kerb(0.35), 9.0),
        "regulatory--priority-road" => ("SignPriority", Spot::Kerb(0.35), 9.0),
        "regulatory--go-straight" => ("SignStraight", Spot::Kerb(0.35), 9.0),
        "regulatory--go-straight-or-turn-right" => ("SignStraightRight", Spot::Kerb(0.35), 9.0),
        "regulatory--go-straight-or-turn-left" => ("SignStraightLeft", Spot::Kerb(0.35), 9.0),
        "regulatory--one-way-straight" | "regulatory--one-way-left" | "regulatory--one-way-right" => ("SignOneWay", Spot::Kerb(0.35), 9.0),
        "regulatory--turn-left" => ("SignLeft", Spot::Kerb(0.35), 9.0),
        "regulatory--pass-on-either-side" => ("SignPassEither", Spot::Kerb(0.35), 9.0),
        "regulatory--keep-right" => ("SignKeepRight", Spot::Kerb(0.35), 9.0),
        _ => return None,
    })
}

/// A piece of street on the ground: from, to, half its width, which street.
struct Bit { a: P, b: P, half: f64, road: usize, run: f64 }
/// `joints`: for every street, how far along it others join, and how wide those are.
pub struct Streets { bits: Vec<Bit>, near: HashMap<(i64, i64), Vec<usize>>, joints: Vec<Vec<(f64, f64)>> }
/// The street a spot belongs to: a point on its middle line, its direction, half its width, how far along that point is, and how far the spot is off its edge.
pub struct Lane { pub a: P, pub u: P, pub half: f64, pub run: f64, pub off: f64, pub road: usize }
const SQUARE: f64 = 30.0;
fn square(p: P) -> (i64, i64) { ((p[0] / SQUARE).floor() as i64, (p[1] / SQUARE).floor() as i64) }
impl Streets {
    pub fn new(m: &Map, net: &Net, wide: &[Vec<f64>], arms: &[(f64, usize)]) -> Self {
        let (mut bits, mut near, mut joints) = (vec![], HashMap::<_, Vec<usize>>::new(), vec![]);
        for (road, l) in net.roads.iter().enumerate() {
            let (mut run, mut joint) = (0.0, vec![]);
            for (k, i) in l.iter().enumerate() {
                if k > 0 { run += dist(net.p[l[k - 1]], net.p[*i]) }
                if arms[*i].1 > 2 { joint.push((run, arms[*i].0)) }
            }
            joints.push(joint);
            let mut run = 0.0;
            if m.roads[road].level != 0 { continue }
            for (k, s) in l.windows(2).enumerate() {
                let (a, b) = (net.p[s[0]], net.p[s[1]]);
                let long = dist(a, b);
                run += long;
                if long < 0.01 { continue }
                near.entry(square(mix(a, b, 0.5))).or_default().push(bits.len());
                bits.push(Bit { a, b, half: (wide[road][k] + wide[road][k + 1]) / 2.0, road, run: run - long });
            }
        }
        Streets { bits, near, joints }
    }
    pub fn lane(&self, p: P) -> Option<Lane> {
        self.around(p).map(|b| {
            let d = dist(b.a, b.b);
            let u = [(b.b[0] - b.a[0]) / d, (b.b[1] - b.a[1]) / d];
            let t = ((p[0] - b.a[0]) * u[0] + (p[1] - b.a[1]) * u[1]).clamp(0.0, d);
            Lane { a: b.a, u, half: b.half, run: b.run, off: dist(p, [b.a[0] + u[0] * t, b.a[1] + u[1] * t]) - b.half, road: b.road }
        }).min_by(|a, b| a.off.total_cmp(&b.off))
    }
    /// 0 inside a crossing, 1 from about 6 m behind its edge.
    pub fn from_crossing(&self, road: usize, along: f64) -> f64 {
        self.joints[road].iter().map(|(at, reach)| (((at - along).abs() - reach) / 6.0).clamp(0.0, 1.0)).fold(1.0, f64::min)
    }
    /// The same for any spot on the road, over all streets it lies on. So it has no edge where one street ends on another.
    pub fn open(&self, p: P) -> f64 {
        self.around(p).filter_map(|b| {
            let d = dist(b.a, b.b);
            let u = [(b.b[0] - b.a[0]) / d, (b.b[1] - b.a[1]) / d];
            let t = (p[0] - b.a[0]) * u[0] + (p[1] - b.a[1]) * u[1];
            let c = t.clamp(0.0, d);
            (dist(p, [b.a[0] + u[0] * c, b.a[1] + u[1] * c]) < b.half + 0.5).then(|| self.from_crossing(b.road, b.run + t))
        }).fold(1.0, f64::min)
    }
    fn around(&self, p: P) -> impl Iterator<Item = &Bit> {
        let c = square(p);
        (-1..=1).flat_map(move |x| (-1..=1).map(move |y| (c.0 + x, c.1 + y))).filter_map(|c| self.near.get(&c)).flatten().map(|i| &self.bits[*i])
    }
    /// The street whose edge is nearest: nearest spot on its middle line, its direction, half its width, how far `p` is from its edge.
    fn at(&self, p: P, ok: &dyn Fn(usize) -> bool) -> Option<(P, P, f64, f64, usize)> {
        self.around(p).filter(|b| ok(b.road)).map(|b| {
            let d = dist(b.a, b.b);
            let u = [(b.b[0] - b.a[0]) / d, (b.b[1] - b.a[1]) / d];
            let t = ((p[0] - b.a[0]) * u[0] + (p[1] - b.a[1]) * u[1]).clamp(0.0, d);
            let q = [b.a[0] + u[0] * t, b.a[1] + u[1] * t];
            (q, u, b.half, dist(p, q) - b.half, b.road)
        }).min_by(|a, b| a.3.total_cmp(&b.3))
    }
    /// How far a spot is from the edge of the nearest other street. Below 0: on it.
    fn off_others(&self, p: P, mine: usize) -> f64 { self.at(p, &|r| r != mine).map_or(99.0, |x| x.3) }
}

/// What is already standing somewhere.
#[derive(Default)]
pub struct Taken(HashMap<(i64, i64), Vec<(P, f64)>>);
impl Taken {
    fn key(p: P) -> (i64, i64) { ((p[0] / 10.0).floor() as i64, (p[1] / 10.0).floor() as i64) }
    pub fn add(&mut self, p: P, room: f64) { self.0.entry(Self::key(p)).or_default().push((p, room)) }
    /// Nothing within `room` of the spot, counted from edge to edge. Good up to 10 m.
    pub fn free(&self, p: P, room: f64) -> bool {
        let c = Self::key(p);
        !(-1..=1).any(|x| (-1..=1).any(|y| self.0.get(&(c.0 + x, c.1 + y)).is_some_and(|v| v.iter().any(|(q, r)| dist(*q, p) < room + r))))
    }
}

/// `look`: the way the front of a piece faces.
pub fn piece(part: &'static str, p: P, z: f64, look: P) -> Piece {
    let right = [-look[1], look[0]];
    Piece::new(part, [p[0], p[1], z], (-right[1]).atan2(right[0]).to_degrees())
}

/// Puts everything Mapillary saw to its place. `free`: not in a house or on a road. Gives the lamps and what could not be placed.
pub fn place(out: &mut Vec<Piece>, taken: &mut Taken, seen: &[Thing], s: &Streets, m: &Map, g: &Ground, stops: &mut [crate::lights::Stop], free: &dyn Fn(P, f64) -> bool, paved: &dyn Fn(P) -> f64, big: &crate::bigroads::Big, kinds: &crate::lamps::Lamps) -> (Vec<P>, BTreeMap<&'static str, [usize; 2]>) {
    let mut count: BTreeMap<&'static str, [usize; 2]> = BTreeMap::new();
    let mut lamps = vec![];
    // Traffic lights stand at every stop line. The map knows the crossings better than the photos do.
    for (k, s) in stops.iter_mut().enumerate() {
        let way = s.way;
        let right = [way[1], -way[0]];
        // Beside its line on the right; or a little before it or further out; or on the left. Without a lamp nobody would know why the cars wait: then they don't.
        let spots = [1.0, -1.0].into_iter().flat_map(|side| [0.45, 0.9, 1.4].into_iter().flat_map(move |out| [0.0, 1.5, 3.0, 5.0, 7.0].map(move |back| (side, out, back))))
            .map(|(side, out, back)| [0, 1].map(|i| s.line[i] + right[i] * side * (s.wide + out) - way[i] * back));
        let found = std::iter::once(s.post).chain(spots).find(|p| free(*p, 0.05) && taken.free(*p, 0.2));
        if let Some(p) = found { s.post = p } else { s.stands = false }
        let p = &s.post;
        let c = count.entry("LightPost").or_default();
        if !s.stands { c[1] += 1; continue }
        c[0] += 1;
        taken.add(*p, 0.5);
        // Every third one hangs over the road.
        let mut light = piece(if k % 3 == 0 { "LightArm" } else { "LightPost" }, *p, g.at(*p) + paved(*p), [-way[0], -way[1]]);
        // Its material reads from the colour of the copy when it is green.
        light.colour = [s.shift as f32, s.green as f32, 0.0];
        out.push(light);
    }
    let mut same: HashMap<&'static str, Taken> = HashMap::new();
    for t in seen {
        let Some((part, spot, apart)) = part_of(&t.kind) else { continue };
        let c = count.entry(part).or_default();
        // In a park, away from every street, there are no wires: what looked like their pole was the post of a lamp.
        let garden = part == "PoleConcrete" && s.at(t.at, &|r| m.roads[r].kind != "service").is_none_or(|x| x.3 > 7.0) && m.greens.iter().zip(&m.leafy).any(|(p, leafy)| *leafy > 0.2 && crate::osm::inside(t.at, p));
        let (part, apart) = if garden { ("Lamp", 12.0) } else { (part, apart) };
        let mine = same.entry(part).or_default();
        if !mine.free(t.at, apart) { continue }
        mine.add(t.at, 0.0);
        let near = s.at(t.at, &|_| true);
        let mut put = None;
        // On the big roads photos tell which lamp it is, and one between the directions stands in the middle of the strip.
        let known = near.filter(|x| part == "Lamp" && x.3 < 7.0).and_then(|x| big.lamp(x.4, t.at));
        match (spot, near) {
            (Spot::Kerb(_), Some((_, u, ..))) if known.is_some_and(|k| k.1.is_some()) => {
                put = known.and_then(|k| k.1).filter(|p| free(*p, 0.02) && !lamps.iter().any(|l| dist(*l, *p) < 14.0)).map(|p| (p, [u[1], -u[0]]));
            }
            (Spot::Kerb(back), Some((q, u, half, off, _))) if off < 7.0 => {
                // The side it was seen on. A sign belongs on the right of the driver it faces.
                let mut side = if (t.at[0] - q[0]) * -u[1] + (t.at[1] - q[1]) * u[0] < 0.0 { -1.0 } else { 1.0 };
                let mut look = [u[1] * side, -u[0] * side];
                if part.starts_with("Sign") || part == "LightBox" {
                    let towards = t.faces.map_or(side, |f| if f[0] * u[0] + f[1] * u[1] > 0.0 { 1.0 } else { -1.0 });
                    look = [u[0] * towards, u[1] * towards];
                    if part != "LightBox" && off.abs() < 3.0 { side = towards }
                }
                for step in [0.0, 1.5, -1.5, 3.0, -3.0, 5.0, -5.0] {
                    let o = side * (half + back);
                    let p = [q[0] + u[0] * step - u[1] * o, q[1] + u[1] * step + u[0] * o];
                    if free(p, 0.02) && taken.free(p, 0.35) { put = Some((p, look)); break }
                }
            }
            (Spot::Road, Some((q, u, half, off, _))) if off < 1.5 => {
                let o = ((t.at[0] - q[0]) * -u[1] + (t.at[1] - q[1]) * u[0]).clamp(0.5 - half, half - 0.5);
                let o = if part == "StreetDrain" { (half - 0.25).copysign(o) } else { o };
                put = Some(([q[0] - u[1] * o, q[1] + u[0] * o], [u[1], -u[0]]));
            }
            (_, near) => {
                // In a park, on a square or a wide pavement. What was seen on the road steps back to its kerb.
                let mut p = t.at;
                let mut look = t.faces.unwrap_or([0.0, -1.0]);
                if let Some((q, u, half, off, _)) = near {
                    let side = if (p[0] - q[0]) * -u[1] + (p[1] - q[1]) * u[0] < 0.0 { -1.0 } else { 1.0 };
                    if off < 0.8 { let o = side * (half + 0.9); p = [q[0] - u[1] * o, q[1] + u[0] * o] }
                    if off < 6.0 { look = [u[1] * side, -u[0] * side] }
                }
                if free(p, 0.3) && taken.free(p, 0.5) { put = Some((p, look)) }
            }
        }
        let Some((p, look)) = put else { c[1] += 1; continue };
        c[0] += 1;
        let (mut part, mut size) = (part, 1.0);
        if part == "Lamp" {
            // Photos say which lamp a street has (`lamps.rs`). The old lyre lamp stands in parks and on squares.
            (part, size) = match (known, near.filter(|x| x.3 < 7.0)) {
                (Some((kind, _)), _) => (kind, 1.0),
                (_, None) => ("Lyre", 1.0),
                (_, Some((_, _, half, _, road))) => {
                    let k = m.roads[road].kind.as_str();
                    kinds.part(road, k, matches!(k, "motorway" | "trunk" | "primary" | "secondary") || half > 4.4, p)
                }
            };
            lamps.push(p);
        }
        if spot != Spot::Road { taken.add(p, if part == "LightBox" || part == "SignDirections" { 0.9 } else { 0.25 }) }
        out.push(Piece { size: [size; 3], ..piece(part, p, g.at(p) + if spot == Spot::Road { 0.004 } else { paved(p) }, look) });
    }
    (lamps, count)
}

/// Half as deep as a shelter with its roof, and what lies at least between it and a street.
const SHELTER: f64 = 0.7;
pub const BESIDE: f64 = 1.5;

/// Bus stops stand at the kerb nearest to where the map has them: a shelter, its sign, and often a kiosk beside it. All sides of a shelter keep `BESIDE` from every street (a lane behind it counts too), not only from its own at
/// that spot: at -1734 -1535 one stood with its roof over the kerb of a bend, and a car stuck in it. Where that leaves no room there is only the sign, as at many stops of the city.
/// `free`: is there room of that size, with so much from the asphalt?
pub fn bus_stops(out: &mut Vec<Piece>, taken: &mut Taken, stops: &[P], s: &Streets, g: &Ground, free: &dyn Fn(P, f64, f64) -> bool, paved: &dyn Fn(P) -> f64) -> [usize; 2] {
    let (mut made, mut signs) = (0, 0);
    for stop in stops {
        let Some(x) = s.lane(*stop).filter(|x| x.off < 14.0) else { continue };
        let side = if (stop[0] - x.a[0]) * -x.u[1] + (stop[1] - x.a[1]) * x.u[0] < 0.0 { -1.0 } else { 1.0 };
        let along = (stop[0] - x.a[0]) * x.u[0] + (stop[1] - x.a[1]) * x.u[1];
        let spot = |a: f64, back: f64| { let o = side * (x.half + back); [x.a[0] + x.u[0] * (along + a) - x.u[1] * o, x.a[1] + x.u[1] * (along + a) + x.u[0] * o] };
        let look = [x.u[1] * side, -x.u[0] * side];
        let sign = |shift: f64, out: &mut Vec<Piece>, taken: &mut Taken| {
            let q = spot(shift, 0.5);
            let ok = free(q, 0.05, 0.05) && taken.free(q, 0.2);
            if ok { taken.add(q, 0.2); out.push(piece("SignBusStop", q, g.at(q) + paved(q), [x.u[0] * side, x.u[1] * side])) }
            ok
        };
        let places = [0.0, 0.6, 1.2].into_iter().flat_map(|more| [0.0, 4.0, -4.0, 8.0, -8.0, 12.0, -12.0].map(|shift| (shift, SHELTER + BESIDE + 0.05 + more)));
        let fits = |&(shift, back): &(f64, f64)| free(spot(shift, back), 0.9, 0.4) && [-2.0, -1.0, 0.0, 1.0, 2.0].iter().all(|a| {
            let p = spot(shift + a, back);
            free(p, 0.3, 0.3) && taken.free(p, 0.9)
        }) && [-2.6, -1.3, 0.0, 1.3, 2.6].iter().all(|a| [back - SHELTER, back + SHELTER].iter().all(|b| free(spot(shift + a, *b), 0.0, BESIDE)));
        let Some((shift, back)) = places.clone().find(fits) else {
            if [0.0, 4.0, -4.0, 8.0, -8.0].into_iter().any(|shift| sign(shift, out, taken)) { signs += 1 }
            continue
        };
        let p = spot(shift, back);
        out.push(piece("BusStop", p, g.at(p) + paved(p), look));
        for a in [-2.0, 0.0, 2.0] { taken.add(spot(shift + a, back), 0.9) }
        sign(shift + side * 3.2, out, taken);
        let k = spot(shift - 5.4, back + 0.6);
        if chance(p, 91) < 0.4 && free(k, 1.6, 1.3 + BESIDE) && taken.free(k, 1.6) { taken.add(k, 1.6); out.push(piece("Kiosk", k, g.at(k) + paved(k), look)) }
        made += 1;
    }
    [made, signs]
}

/// A low stone wall and a cut hedge behind it on both sides of a walk, as photos show them. `walks`: line and width. Gives the metres of hedge.
pub fn beside(out: &mut Vec<Piece>, taken: &Taken, walks: &[&(Vec<P>, f64)], g: &Ground, hard: &dyn Fn(P) -> bool, low: &mut Vec<Vec<P>>) -> f64 {
    let mut sum = 0.0;
    for (line, wide) in walks.iter().map(|w| (&w.0, w.1)) { for side in [-1.0, 1.0] {
        let mut run: Vec<P> = vec![];
        let mut end = |run: &mut Vec<P>| if run.len() > 1 { low.push(std::mem::take(run)) } else { run.clear() };
        for w in line.windows(2) {
            let d = dist(w[0], w[1]);
            if d < 0.5 { continue }
            let u = [(w[1][0] - w[0][0]) / d, (w[1][1] - w[0][1]) / d];
            let n = (d / 2.0).round().max(1.0);
            for k in 0..n as usize {
                let at = |e: f64, off: f64| { let m = mix(w[0], w[1], (k as f64 + 0.5 + e) / n); let o = (wide / 2.0 + off) * side; [m[0] - u[1] * o, m[1] + u[0] * o] };
                let p = at(0.0, 1.3);
                // Where another walk comes in, or something stands, both stop.
                if !taken.free(p, 0.7) || [-0.6, 0.0, 0.6].iter().any(|e| hard(at(*e, 1.3)) || hard(at(*e, 0.35))) { end(&mut run); continue }
                for e in [-0.5, 0.5] { let q = at(e, 0.35); if run.last().is_none_or(|l| dist(*l, q) > 0.5) { run.push(q) } }
                let mut piece = Piece::new("HedgePiece", [p[0], p[1], g.at(p)], (-u[1]).atan2(u[0]).to_degrees());
                piece.size[0] = d / n / 2.0;
                out.push(piece);
                sum += d / n;
            }
        }
        end(&mut run);
    } }
    sum
}

/// A row beside a big road runs along that road on one soft line, however crooked the edge of the park is in the map: `l` in, the rows that are left out. A short piece across, at the end of a strip,
/// and what is too short to be a row, goes. Away from big roads it stays as it is.
fn beside_road(l: &[P], s: &Streets, big: &dyn Fn(usize) -> bool) -> Vec<Vec<P>> {
    const NEAR: f64 = 9.0;
    const LEAST: f64 = 8.0;
    let long = |l: &[P]| l.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>();
    // For each spot: does it run along a big road, how far off its edge, and the way off the road.
    let look: Vec<Option<(bool, f64, P)>> = (0..l.len()).map(|i| {
        let x = s.lane(l[i]).filter(|x| x.off < NEAR && big(x.road))?;
        let (a, b) = (l[i.saturating_sub(1)], l[(i + 1).min(l.len() - 1)]);
        let d = dist(a, b).max(1e-6);
        let side = if (l[i][0] - x.a[0]) * -x.u[1] + (l[i][1] - x.a[1]) * x.u[0] < 0.0 { -1.0 } else { 1.0 };
        Some((((b[0] - a[0]) * x.u[0] + (b[1] - a[1]) * x.u[1]).abs() / d > 0.85, x.off, [-x.u[1] * side, x.u[0] * side]))
    }).collect();
    let mut out = vec![];
    let mut i = 0;
    while i < l.len() {
        let kind = look[i].map(|x| x.0);
        let mut j = i + 1;
        while j < l.len() && look[j].map(|x| x.0) == kind && (kind != Some(true) || { let (a, b) = (look[j - 1].unwrap().2, look[j].unwrap().2); a[0] * b[0] + a[1] * b[1] > 0.5 }) { j += 1 }
        let part = &l[i..j];
        if kind == Some(true) {
            let off: Vec<f64> = look[i..j].iter().map(|x| x.unwrap().1).collect();
            let soft = crate::twins::softly(&off, &vec![1.0; off.len()], 500.0);
            let row: Vec<P> = part.iter().zip(&look[i..j]).zip(soft).map(|((p, x), to)| { let (_, off, n) = x.unwrap(); let by = (to.max(0.9) - off).clamp(-2.0, 2.0); [p[0] + n[0] * by, p[1] + n[1] * by] }).collect();
            if long(&row) >= LEAST { out.push(row) }
        } else if kind.is_none() || long(part) >= LEAST {
            if part.len() > 1 { out.push(part.to_vec()) }
        }
        i = j;
    }
    out
}

/// Clipped hedges around lawns and parks, open where a path comes in. `hard`: paved, wet or built on.
/// `low`: lines for a low stone wall. The parks at the big streets stand behind one, the hedge then grows behind the wall.
pub fn hedges(out: &mut Vec<Piece>, taken: &Taken, greens: &[Vec<P>], s: &Streets, g: &Ground, hard: &dyn Fn(P) -> bool, big: &dyn Fn(usize) -> bool, sure: &[P], low: &mut Vec<Vec<P>>) -> usize {
    let before = out.len();
    for ring in greens {
        let area = crate::osm::area(ring);
        // Most of the parks, and only where a street runs past: nobody sees the others.
        // `sure`: a spot in each park whose hedge and wall are on a photograph.
        let sure = sure.iter().any(|p| crate::osm::inside(*p, ring));
        if area.abs() < 500.0 || !sure && chance(ring[0], 92) > 0.85 { continue }
        let walled = sure || area.abs() > 1500.0 && chance(ring[0], 93) < 0.7;
        let (mut line, mut skipped): (Vec<P>, f64) = (vec![], 0.0);
        let (mut rows, mut row, walls): (Vec<Vec<P>>, Vec<P>, usize) = (vec![], vec![], low.len());
        let inward = if area > 0.0 { 1.0 } else { -1.0 };
        for i in 0..ring.len() {
            let (a, b) = (ring[i], ring[(i + 1) % ring.len()]);
            let d = dist(a, b);
            // A few short edges are a corner, a long row of them is a bend: no straight wall across it.
            if d < 2.0 { skipped += d; if skipped > 2.0 { if line.len() > 1 { low.push(std::mem::take(&mut line)) } else { line.clear() } } continue }
            skipped = 0.0;
            let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
            let n = (d / 2.0).round().max(1.0);
            // Where the pavement is so wide that it lies over the edge of the park, the hedge stands behind it, as far in as most of this side needs.
            let out_of = |q: P| [q[0] - u[1] * 0.7 * inward, q[1] + u[0] * 0.7 * inward];
            let clear = |back: f64| (0..n as usize).filter(|k| { let q = mix(a, b, (*k as f64 + 0.5) / n); !hard(out_of([q[0] - u[1] * back * inward, q[1] + u[0] * back * inward])) }).count() as f64 >= 0.6 * n;
            let back = if sure { (0..=16).map(|k| k as f64 * 0.5).find(|b| clear(*b)).unwrap_or(0.0) } else { 0.0 };
            for k in 0..n as usize {
                let m = mix(a, b, (k as f64 + 0.5) / n);
                let m = [m[0] - u[1] * back * inward, m[1] + u[0] * back * inward];
                let lane = s.lane(m);
                let wall = walled && lane.as_ref().is_some_and(|x| x.off < 16.0 && big(x.road));
                let deep = if wall { 1.25 } else { 0.7 };
                let p = [m[0] - u[1] * deep * inward, m[1] + u[0] * deep * inward];
                let end = |e: f64| [p[0] + u[0] * e, p[1] + u[1] * e];
                if s.lane(p).is_none_or(|x| x.off > 16.0 || x.off < 0.8) || g.is_sea(p) || !taken.free(p, 0.7) || [-1.4, 0.0, 1.4].iter().any(|e| hard(end(*e))) { if line.len() > 1 { low.push(std::mem::take(&mut line)) } else { line.clear() } continue }
                let wall = wall && ![-0.5, 0.0, 0.5].iter().any(|e| hard([m[0] - u[1] * 0.3 * inward + u[0] * e * d / n, m[1] + u[0] * 0.3 * inward + u[1] * e * d / n]));
                if wall { for e in [-0.5, 0.5] { let q = [m[0] - u[1] * 0.3 * inward + u[0] * e * d / n, m[1] + u[0] * 0.3 * inward + u[1] * e * d / n]; if line.last().is_none_or(|l| dist(*l, q) > 0.5) { line.push(q) } } }
                else if line.len() > 1 { low.push(std::mem::take(&mut line)) } else { line.clear() }
                let (from, to) = (end(-d / n / 2.0), end(d / n / 2.0));
                if row.last().is_none_or(|l| dist(*l, from) > 1.5) { rows.push(std::mem::take(&mut row)); row.push(from) }
                row.push(to);
            }
        }
        if line.len() > 1 { low.push(line) }
        rows.push(row);
        for row in rows.iter().flat_map(|r| beside_road(r, s, big)) { for w in row.windows(2) {
            let (d, m) = (dist(w[0], w[1]), mix(w[0], w[1], 0.5));
            if d < 0.3 || hard(m) || !taken.free(m, 0.5) { continue }
            let mut piece = Piece::new("HedgePiece", [m[0], m[1], g.at(m)], (-(w[1][1] - w[0][1])).atan2(w[1][0] - w[0][0]).to_degrees());
            piece.size[0] = d / 2.0;
            out.push(piece);
        } }
        let walls = low.split_off(walls);
        low.extend(walls.iter().flat_map(|l| beside_road(l, s, big)));
    }
    out.len() - before
}

/// Parked cars along the kerbs.
/// A street keeps `LANE` metres free between the rows, or it can't be driven with keys: the player's car is 2 m wide.
/// Where two rows would leave less, cars stand on one side only, on the side a photo shows or on one we pick for the whole street.
const LANE: f64 = 4.4;
/// How many of the cars that photos show at the kerbs and along the yard ways stand there, 0 to 1. None: with them the streets are too narrow to drive,
/// so cars stand in car parks only.
const BY_THE_WAY: f64 = 0.0;
pub fn park(taken: &mut Taken, s: &Streets, m: &Map, net: &Net, wide: &[Vec<f64>], g: &Ground, arms: &[(f64, usize)], kinds: &Kinds, free: &dyn Fn(P, f64) -> bool, paved: &dyn Fn(P) -> f64, real: &crate::real::Real, lived: &dyn Fn(P) -> bool) -> Vec<Piece> {
    let (mut cars, sizes) = (vec![], &kinds.sizes);
    for (road, l) in net.roads.iter().enumerate() {
        let r = &m.roads[road];
        // How full the kerbs are.
        let full = match r.kind.as_str() { "residential" | "unclassified" | "living_street" => 0.78, "tertiary" => 0.72, "secondary" => 0.55, "service" => 0.45, _ => 0.0 };
        if r.level != 0 || l.len() < 3 || chance(net.p[l[0]], 97) >= BY_THE_WAY { continue }
        let line: Vec<P> = l.iter().map(|i| net.p[*i]).collect();
        let mut run = vec![0.0];
        for w in line.windows(2) { run.push(run[run.len() - 1] + dist(w[0], w[1])) }
        let long = run[run.len() - 1];
        // Where other streets join. Nobody parks in a crossing.
        let joints: Vec<(f64, f64)> = l.iter().enumerate().filter(|(_, i)| arms[**i].1 > 2).map(|(k, i)| (run[k], arms[*i].0 + 4.5)).collect();
        let one = match (real.parked(road, real.along(road, 0), 1.0), real.parked(road, real.along(road, 0), -1.0)) {
            (Some(true), Some(false)) => 1.0,
            (Some(false), Some(true)) => -1.0,
            _ => if chance(line[0], 91) < 0.5 { 1.0 } else { -1.0 },
        };
        for side in [-1.0, 1.0] {
            let mut x = 5.0 + 4.0 * chance(line[0], if side > 0.0 { 80 } else { 90 });
            while x < long - 5.0 {
                let k = (run.partition_point(|v| *v <= x) - 1).min(line.len() - 2);
                let u = { let d = dist(line[k], line[k + 1]).max(1e-6); [(line[k + 1][0] - line[k][0]) / d, (line[k + 1][1] - line[k][1]) / d] };
                let mid = mix(line[k], line[k + 1], (x - run[k]) / (run[k + 1] - run[k]).max(1e-6));
                let part = kinds.pick(chance(mid, 81));
                let (length, width, _) = sizes[part];
                let step = length + 0.5 + 1.1 * chance(mid, 82);
                let here = x + length / 2.0;
                x += step;
                // Full and empty stretches of about 25 m.
                let stretch = [(mid[0] / 25.0).floor(), (mid[1] / 25.0).floor()];
                // What a photo shows about this side goes before the guess.
                let full = match real.parked(road, real.along(road, k), side) { Some(true) => 1.0, Some(false) => continue, None => full };
                // Along open fields nobody leaves a car.
                if real.parked(road, real.along(road, k), side).is_none() && !lived(mid) { continue }
                if full == 0.0 || chance(stretch, 83 + (side > 0.0) as u64) > full + 0.12 || chance(mid, 84) > 0.93 { continue }
                if here + length / 2.0 > long - 4.0 || joints.iter().any(|(at, room)| (at - here).abs() < room + length / 2.0) { continue }
                // Nobody parks on the ramp of a tunnel or a bridge: there the road leaves the ground, and a car at its kerb would hang in the air.
                if [k, k + 1].iter().any(|k| net.up[l[*k]].abs() > 0.15) { continue }
                let half = wide[road][k].min(wide[road][k + 1]);
                // At the kerb if the street is wide enough, else two wheels on the pavement, else not at all.
                let (kerb, over) = (half - 0.15 - width / 2.0, half + 0.9 - width / 2.0);
                // What stays free when the other row stands the same way, and when there is no other row.
                let (two, alone) = (|off: f64| 2.0 * off - width >= LANE, |off: f64| half + off - width / 2.0 >= LANE);
                let climbs = r.kind != "service";
                let (off, up) = if two(kerb) { (kerb, false) } else if climbs && two(over) { (over, true) }
                    else if side != one { continue }
                    else if alone(kerb) { (kerb, false) } else if climbs && alone(over) { (over, true) } else { continue };
                let wobble = 0.12 * (chance(mid, 85) - 0.5);
                let c = mix(line[k], line[k + 1], (here - run[k]) / (run[k + 1] - run[k]).max(1e-6));
                let c = [c[0] - u[1] * side * (off + wobble), c[1] + u[0] * side * (off + wobble)];
                let spot = |a: f64, b: f64| [c[0] + u[0] * a - u[1] * b, c[1] + u[1] * a + u[0] * b];
                let (a, b) = (length / 2.0 - 0.8, width / 2.0 - 0.1);
                let ends = [spot(a, -b), spot(a, b), spot(-a, -b), spot(-a, b), spot(0.0, side * width / 2.0)];
                // Clear of houses, walls, lamps, and of every other street.
                if ends.iter().chain([&c]).any(|p| s.off_others(*p, road) < 0.6) { continue }
                if up && ends.iter().any(|p| !free(*p, 0.05) && paved(*p) == 0.0 && dist(*p, c) > 0.01 && s.at(*p, &|r| r == road).is_none_or(|q| q.3 > 0.0)) { continue }
                if [-a, -a / 3.0, a / 3.0, a].iter().any(|v| !taken.free(spot(*v, 0.0), width / 2.0 - 0.05)) { continue }
                let z = |p: P| g.at(p) + if s.at(p, &|r| r == road).is_some_and(|q| q.3 > 0.0) { paved(p) } else { 0.0 };
                for v in [-a, -a / 3.0, a / 3.0, a] { taken.add(spot(v, 0.0), width / 2.0) }
                // On the right side cars look along the street, on the left side against it. One in twelve does as it likes.
                let ahead = (side < 0.0) != (chance(mid, 86) < 0.08) || r.dir > 0;
                let f = if ahead { 1.0 } else { -1.0 };
                cars.push(kinds.stand(part, c, [u[0] * f, u[1] * f], &z));
            }
        }
    }
    cars
}

/// Cars in the yards: on the open ground beside a yard way, nose to the wall or along the way, and in marked bays.
/// The way itself is as narrow as a car, so nobody stands on it. Most cars stand by the big blocks (`busy`), a few by the small houses.
pub fn park_yards(taken: &mut Taken, m: &Map, net: &Net, wide: &[Vec<f64>], g: &Ground, arms: &[(f64, usize)], kinds: &Kinds, bare: &dyn Fn(P) -> bool, busy: &dyn Fn(P) -> bool, lots: &[Vec<P>]) -> Vec<Piece> {
    let mut cars = vec![];
    // Puts one down if its whole body stands on open ground, is not on a steep bank and touches nothing.
    let mut put = |c: P, look: P, part: usize| {
        let (length, width, _) = kinds.sizes[part];
        let spot = |a: f64, b: f64| [c[0] + look[0] * a - look[1] * b, c[1] + look[1] * a + look[0] * b];
        let (a, b) = (length / 2.0, width / 2.0);
        if ![-1.0, -0.5, 0.0, 0.5, 1.0].iter().all(|k| bare(spot(a * k, b)) && bare(spot(a * k, -b))) { return }
        let body = [-1.0, -0.34, 0.34, 1.0].map(|k| spot(k * (a - 0.8), 0.0));
        if body.iter().any(|p| !taken.free(*p, b + 0.05)) { return }
        let car = kinds.stand(part, c, look, &|p| g.at(p));
        if car.pitch.abs() > 7.0 || car.roll.abs() > 7.0 { return }
        for p in body { taken.add(p, b) }
        cars.push(car);
    };
    let which = |p: P| kinds.pick(chance(p, 81));
    for lot in lots.iter().filter(|l| l.len() >= 4) {
        let k = (0..lot.len()).max_by(|a, b| { let long = |k: usize| dist(lot[k], lot[(k + 1) % lot.len()]); long(*a).total_cmp(&long(*b)) }).unwrap();
        let (a, b) = (lot[k], lot[(k + 1) % lot.len()]);
        let u = { let d = dist(a, b).max(1e-6); [(b[0] - a[0]) / d, (b[1] - a[1]) / d] };
        let mid = lot.iter().fold([0.0, 0.0], |s, p| [s[0] + p[0] / lot.len() as f64, s[1] + p[1] / lot.len() as f64]);
        let bays = (dist(a, b) / 2.5 + 0.2).floor() as i32;
        for n in 0..bays {
            let along = (n as f64 - (bays - 1) as f64 / 2.0) * 2.5;
            let c = [mid[0] + u[0] * along, mid[1] + u[1] * along];
            if chance(c, 95) > 0.75 { continue }
            let f = if chance(c, 96) < 0.5 { 1.0 } else { -1.0 };
            put(c, [-u[1] * f, u[0] * f], which(c));
        }
    }
    for (road, l) in net.roads.iter().enumerate() {
        let r = &m.roads[road];
        if r.kind != "service" || r.level != 0 || l.len() < 3 || chance(net.p[l[0]], 97) >= BY_THE_WAY { continue }
        let line: Vec<P> = l.iter().map(|i| net.p[*i]).collect();
        let mut run = vec![0.0];
        for w in line.windows(2) { run.push(run[run.len() - 1] + dist(w[0], w[1])) }
        let long = run[run.len() - 1];
        let joints: Vec<(f64, f64)> = l.iter().enumerate().filter(|(_, i)| arms[**i].1 > 2).map(|(k, i)| (run[k], arms[*i].0 + 3.5)).collect();
        for side in [-1.0, 1.0] {
            let mut x = 3.0 + 3.0 * chance(line[0], if side > 0.0 { 92 } else { 93 });
            while x < long - 3.0 {
                let k = (run.partition_point(|v| *v <= x) - 1).min(line.len() - 2);
                let u = { let d = dist(line[k], line[k + 1]).max(1e-6); [(line[k + 1][0] - line[k][0]) / d, (line[k + 1][1] - line[k][1]) / d] };
                let mid = mix(line[k], line[k + 1], (x - run[k]) / (run[k + 1] - run[k]).max(1e-6));
                // Together in groups of about 20 m, as people leave them.
                let group = [(mid[0] / 20.0).floor() + side * 0.25, (mid[1] / 20.0).floor()];
                if chance(group, 97) > if busy(mid) { 0.27 } else { 0.05 } { x += 6.0; continue }
                let part = which(mid);
                let (length, width, _) = kinds.sizes[part];
                let nose = chance(group, 98) < 0.6;
                let (step, deep) = if nose { (width + 0.8 + 0.4 * chance(mid, 82), length) } else { (length + 0.6 + 1.0 * chance(mid, 82), width) };
                let here = x + step / 2.0;
                x += step;
                if chance(mid, 84) > 0.8 || joints.iter().any(|(at, room)| (at - here).abs() < room + step / 2.0) { continue }
                let off = wide[road][k].max(wide[road][k + 1]) + 0.4 + 0.3 * chance(mid, 85) + deep / 2.0;
                let c = [mid[0] + u[0] * step / 2.0 - u[1] * side * off, mid[1] + u[1] * step / 2.0 + u[0] * side * off];
                let f = if chance(mid, 86) < 0.7 { side } else { -side };
                put(c, if nose { [-u[1] * f, u[0] * f] } else { [u[0] * -f, u[1] * -f] }, part);
            }
        }
    }
    cars
}

/// The kinds of car: name, length, width and share, and the paints with how common each is.
pub struct Kinds { pub names: Vec<&'static str>, pub sizes: Vec<(f64, f64, f64)>, pub paints: Vec<[f64; 3]>, pub common: Vec<f64>,
    /// The paints of a kind that has its own, and how common each is: the sports cars.
    pub own: Vec<Option<(Vec<[f64; 3]>, Vec<f64>)>> }
impl Kinds {
    /// Which of them, by its share; `x` is 0 to 1.
    fn pick(&self, x: f64) -> usize {
        let mut left = x * self.sizes.iter().map(|s| s.2).sum::<f64>();
        self.sizes.iter().position(|s| { left -= s.2; left < 0.0 }).unwrap_or(self.sizes.len() - 1)
    }
    /// Any car, by its place.
    pub fn one(&self, c: P, look: P, z: &dyn Fn(P) -> f64) -> Piece { self.stand(self.pick(chance(c, 81)), c, look, z) }
    /// One car on its wheels: `c` its middle, `look` where the nose points, `z` the height of the ground.
    fn stand(&self, part: usize, c: P, look: P, z: &dyn Fn(P) -> f64) -> Piece {
        let (a, b) = (self.sizes[part].0 / 2.0 - 0.8, self.sizes[part].1 / 2.0 - 0.1);
        let spot = |a: f64, b: f64| z([c[0] + look[0] * a - look[1] * b, c[1] + look[1] * a + look[0] * b]);
        let [fr, fl, br, bl] = [spot(a, -b), spot(a, b), spot(-a, -b), spot(-a, b)];
        let right = [-look[1], look[0]];
        let pitch = ((fr + fl - br - bl) / 2.0 / (2.0 * a)).atan().to_degrees();
        let roll = ((fr + br - fl - bl) / 2.0 / (2.0 * b)).atan().to_degrees();
        // The nose is Unreal's +Y, so nose up is a turn around X, and Unreal counts both the other way round.
        let mut car = Piece::new(self.names[part], [c[0], c[1], (fr + fl + br + bl) / 4.0], (-right[1]).atan2(right[0]).to_degrees());
        (car.pitch, car.roll) = (-roll, -pitch);
        let (paints, common) = self.own.get(part).and_then(|o| o.as_ref()).map_or((&self.paints, &self.common), |o| (&o.0, &o.1));
        let mut left = chance(c, 87) * common.iter().sum::<f64>();
        let paint = common.iter().position(|w| { left -= w; left < 0.0 }).unwrap_or(common.len() - 1);
        // Baku is a dusty town: few cars are as clean as their paint.
        let clean = 0.74 + 0.24 * chance(c, 88) as f32;
        car.colour = crate::looks::linear(paints[paint]).map(|v| v * clean);
        car
    }
}

/// From art/cars/cars.json, or our own list until that is there. The bus does not park along the kerb.
pub fn car_kinds(doc: Option<&serde_json::Value>) -> Kinds {
    let Some(d) = doc else {
        return Kinds { names: vec!["SovietSaloon", "BigSaloon", "SmallSaloon", "Offroader"], sizes: vec![(4.13, 1.62, 22.0), (4.74, 1.74, 18.0), (4.40, 1.70, 40.0), (4.80, 1.90, 20.0)],
            paints: vec![[240.0, 240.0, 236.0], [28.0, 29.0, 32.0], [170.0, 172.0, 174.0]], common: vec![40.0, 25.0, 35.0], own: vec![] }
    };
    let n = |v: &serde_json::Value, k: &str| v[k].as_f64().unwrap_or_else(|| panic!("cars.json: a car or paint without {k}"));
    let cars: Vec<_> = d["pieces"].as_object().expect("cars.json: pieces").iter().filter(|(_, v)| n(v, "length") < 7.0).collect();
    let paints = |v: &serde_json::Value| v.as_array().map(|all| (all.iter().map(|p| [0, 1, 2].map(|k| p["srgb"][k].as_f64().expect("cars.json: srgb"))).collect::<Vec<_>>(), all.iter().map(|p| n(p, "weight")).collect::<Vec<_>>()));
    let (all, common) = paints(&d["colours"]).expect("cars.json: colours");
    Kinds { names: cars.iter().map(|x| &*Box::leak(x.0.clone().into_boxed_str())).collect(), sizes: cars.iter().map(|(_, v)| (n(v, "length"), n(v, "width"), n(v, "parkedPercent"))).collect(),
        paints: all, common, own: cars.iter().map(|(_, v)| paints(&v["colours"])).collect() }
}
