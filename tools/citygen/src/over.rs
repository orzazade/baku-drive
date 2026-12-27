//! Ways for people over the big roads, strung together from the pieces of the repo baku-buildings (footbridges/): a deck, a rotunda over the pillar between the
//! lanes, a head at each end and covered stairs down to the pavement. Where they stand says OpenStreetMap, which also knows most of the stairs.
use super::{way, Dress};
use crate::osm::{Map, Over, P};
use crate::{chance, dist, mix, Net};

/// Air for a lorry over the asphalt, and the thickest beam of the three kinds under the floor.
const CLEAR: f64 = 5.2;
const BEAM: f64 = 0.7;
/// Half the outer width of a bridge, metres of a deck piece, half of the piece over the pillar.
const HALF: f64 = 1.85;
const DECK: f64 = 4.0;
const MIDDLE: f64 = 4.0;
/// One flight: metres on, metres down. People rest after three of them at the latest.
const FLIGHT: [f64; 2] = [3.0, 1.5];
const REST: f64 = 1.5;

/// A road below: from where to where along the bridge, and how high it lies.
pub struct Under { from: f64, to: f64, z: f64, /// More than a way into a yard.
    street: bool }

/// How a bridge looks. The first two lists are read from photographs, the rest goes by the road.
fn look(o: &Over, under: &[Under]) -> &'static str {
    const DOME: [i64; 6] = [273279646, 273281557, 273281562, 273322036, 273322039, 273322042];
    const FLAT: [i64; 2] = [377101474, 377577952];
    let asphalt: f64 = under.iter().map(|u| u.to - u.from).sum();
    if DOME.contains(&o.id) { "Dome" } else if FLAT.contains(&o.id) { "Flat" } else if o.plain || asphalt < 14.0 { "Open" } else if chance(o.line[0], 91) < 0.55 { "Dome" } else { "Flat" }
}

/// The roads under the line from a to b. None: a road that is itself in the air crosses it.
pub fn under(m: &Map, net: &Net, wide: &[Vec<f64>], z: &dyn Fn(P) -> f64, a: P, b: P) -> Option<Vec<Under>> {
    let (u, long) = (way(a, b), dist(a, b));
    let mut all = vec![];
    for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide) {
        if r.level < 0 { continue }
        for i in 1..l.len() {
            let (p, q) = (net.p[l[i - 1]], net.p[l[i]]);
            if p[0].min(q[0]) > a[0].max(b[0]) || p[0].max(q[0]) < a[0].min(b[0]) || p[1].min(q[1]) > a[1].max(b[1]) || p[1].max(q[1]) < a[1].min(b[1]) { continue }
            let v = way(p, q);
            let turn = u[0] * v[1] - u[1] * v[0];
            if turn.abs() < 0.2 { continue }
            let (dx, dy) = (p[0] - a[0], p[1] - a[1]);
            let (s, t) = ((dx * v[1] - dy * v[0]) / turn, (dx * u[1] - dy * u[0]) / turn);
            if !(0.0..=long).contains(&s) || !(0.0..=dist(p, q)).contains(&t) { continue }
            if net.up[l[i - 1]].abs() > 0.5 || net.up[l[i]].abs() > 0.5 { return None }
            let half = w[i - 1].max(w[i]) / turn.abs();
            all.push(Under { from: s - half, to: s + half, z: z([a[0] + u[0] * s, a[1] + u[1] * s]), street: r.kind != "service" });
        }
    }
    Some(all)
}

/// A piece of a bent bridge, and how steep one may ride up.
const PIECE: f64 = 2.5;
const RIDE: f64 = 0.08;
/// How high a bent bridge lies, every `PIECE` metres from where it leaves the ground to where it meets it again: over each road with room for a lorry, else as low as
/// the slope lets it. None: there is no road, or it does not get down in time.
fn profile(long: f64, roads: &[Under], ground: &dyn Fn(f64) -> f64) -> Option<(f64, Vec<f64>)> {
    let need = |s: f64| roads.iter().map(|r| r.z + CLEAR + BEAM - RIDE * (r.from - 1.0 - s).max(s - r.to - 1.0).max(0.0)).fold(f64::MIN, f64::max);
    let (from, to) = (roads.iter().map(|r| r.from).fold(f64::MAX, f64::min), roads.iter().map(|r| r.to).fold(f64::MIN, f64::max));
    if roads.is_empty() || from < 0.0 || to > long { return None }
    let first = (0..=(from / PIECE) as usize).map(|k| from - k as f64 * PIECE).find(|s| need(*s) <= ground(*s) + 0.12)?;
    let n = (0..=((long - to) / PIECE) as usize).map(|k| ((to - first) / PIECE).ceil() as usize + k).find(|k| { let s = first + *k as f64 * PIECE; s <= long && need(s) <= ground(s) + 0.12 })?;
    // Rounded where the slope begins and ends, and never lower than the need.
    let raw: Vec<f64> = (0..=n).map(|k| { let s = first + k as f64 * PIECE; need(s).max(ground(s) + 0.1) }).collect();
    let soft = |k: usize| { let r = 3.min(k).min(n - k); (k - r..=k + r).map(|i| raw[i]).sum::<f64>() / (2 * r + 1) as f64 };
    let over_road = |s: f64| roads.iter().any(|r| s > r.from - 1.0 && s < r.to + 1.0);
    Some((first, (0..=n).map(|k| if over_road(first + k as f64 * PIECE) { raw[k] } else { soft(k).max(ground(first + k as f64 * PIECE) + 0.05) }).collect()))
}

/// Spots of a field that begins at `at` and goes `x`: `l` metres on, `w` to both sides.
fn field(at: P, x: P, l: [f64; 2], w: f64) -> Vec<P> {
    let (n, k) = (((l[1] - l[0]) / 0.8).ceil().max(1.0) as i32, (2.0 * w / 0.8).ceil() as i32);
    (0..=n).flat_map(|i| (0..=k).map(move |j| (i, j))).map(|(i, j)| { let (p, q) = (l[0] + (l[1] - l[0]) * i as f64 / n as f64, -w + 2.0 * w * j as f64 / k as f64); [at[0] + x[0] * p - x[1] * q, at[1] + x[1] * p + x[0] * q] }).collect()
}

/// An end with stairs: where the head begins, its name, where the first flight begins, which way it goes, how many there are and how deep the last one ends.
struct End { at: P, head: &'static str, top: P, down: P, flights: usize, drop: f64, takes: Vec<P> }

impl Dress<'_> {
    /// Metres along the stairs from the top to the way in.
    fn stair_length(n: usize) -> f64 { n as f64 * FLIGHT[0] + (n.saturating_sub(1) / 3) as f64 * REST }

    /// Whether people rest before flight `k` of `n`: the rests cut the stairs into even parts.
    fn rests(n: usize, k: usize) -> bool { let parts = n.saturating_sub(1) / 3 + 1; k > 0 && k * parts / n > (k - 1) * parts / n }

    /// Stairs at the end `at` of a bridge that comes along `out`, floor at `z`. `known`: where the map's own stairs lead.
    fn end(&self, at: P, out: P, z: f64, known: &[Vec<P>], room: &dyn Fn(P) -> bool) -> Option<End> {
        let left = [-out[1], out[0]];
        let mut ways = [("HeadLeft", left), ("HeadRight", [-left[0], -left[1]]), ("HeadOn", out)];
        let score = |d: P| known.iter().map(|l| { let v = way(l[0], l[l.len() - 1]); v[0] * d[0] + v[1] * d[1] }).fold(-1.0, f64::max);
        ways.sort_by(|a, b| score(b.1).total_cmp(&score(a.1)));
        // Further out, if there is no room for them here.
        (0..=10).flat_map(|k| [k as f64, -(k as f64)]).filter(|k| *k > -3.0).find_map(|k| {
            let p = [at[0] + out[0] * k, at[1] + out[1] * k];
            let begin = [p[0] - out[0] * 2.0, p[1] - out[1] * 2.0];
            let head = field(begin, out, [0.0, 4.0], HALF);
            if !head.iter().all(|q| room(*q)) { return None }
            ways.iter().find_map(|(name, d)| {
                let top = [p[0] + d[0] * 2.0, p[1] + d[1] * 2.0];
                // The ground at the foot says how many flights, and they say where the foot is.
                let (mut n, mut drop) = (4usize, 0.0);
                for _ in 0..4 {
                    let l = Self::stair_length(n) + 1.2;
                    drop = z - self.g.at([top[0] + d[0] * l, top[1] + d[1] * l]);
                    n = ((drop / FLIGHT[1] - 0.05).ceil().max(1.0) as usize).min(9);
                }
                if !(0.9..12.5).contains(&drop) { return None }
                let stair = field(top, *d, [0.3, Self::stair_length(n) + 3.0], HALF);
                stair.iter().all(|q| room(*q)).then(|| End { at: begin, head: name, top, down: *d, flights: n, drop, takes: [head.clone(), stair].concat() })
            })
        })
    }

    /// Puts one up. Gives the ground it takes and whether the map's own stairs are now part of it, or nothing where it finds no room.
    pub fn over(&mut self, o: &Over, below: &[Under], room: &dyn Fn(P) -> bool) -> Option<Vec<P>> {
        let kit = self.kit;
        let (a, b) = (o.line[0], o.line[o.line.len() - 1]);
        let u = way(a, b);
        let kind = look(o, below);
        let get = |n: &str| kit.parts.get(&format!("{kind}{n}"));
        let (deck, pillar, flight, rest, foot) = (get("Deck")?, get("Pillar")?, get("Flight")?, get("Rest")?, get("Foot")?);
        let (ga, gb) = (self.g.at(a), self.g.at(b));
        let deep = (0..=20).map(|k| self.g.at(mix(a, b, k as f64 / 20.0))).fold(f64::MAX, f64::min);
        // Over nothing but a dip it goes level from one side to the other.
        if below.is_empty() && deep > ga.min(gb) - 2.0 { return None }
        let z = below.iter().map(|r| r.z + CLEAR + BEAM).fold(ga.max(gb), f64::max);
        let back = [-u[0], -u[1]];
        let level = [z - ga < 0.7, z - gb < 0.7];
        let ends = [if level[0] { None } else { Some(self.end(a, back, z, &o.steps[0], room)?) }, if level[1] { None } else { Some(self.end(b, u, z, &o.steps[1], room)?) }];
        // Where the deck begins and ends.
        let (first, last) = (ends[0].as_ref().map_or([a[0] + back[0], a[1] + back[1]], |e| e.at), ends[1].as_ref().map_or([b[0] + u[0], b[1] + u[1]], |e| e.at));
        let long = dist(first, last);
        if long < 6.0 || (last[0] - first[0]) * u[0] + (last[1] - first[1]) * u[1] < 0.0 { return None }
        let at = |s: f64| mix(first, last, s / long);
        // A pillar stands between the lanes, never on one.
        let stands = |s: f64| field(at(s), u, [-0.9, 0.9], 1.4).iter().all(|q| room(*q));
        let near = |s: f64, reach: i32| (0..=reach).flat_map(|k| [k as f64 * 0.5, -k as f64 * 0.5]).map(|d| s + d).find(|s| *s > 6.0 && *s < long - 6.0 && stands(*s));
        let mut feet: Vec<f64> = vec![];
        if long > 24.0 { feet.extend(near(long / 2.0, (long * 0.5) as i32)) }
        let mut takes = vec![];
        let middle = feet.first().copied().filter(|s| *s > MIDDLE + 3.0 && *s < long - MIDDLE - 3.0).and_then(|s| Some((s, get("Middle")?)));
        // Longer ones need more of them.
        for k in 1..(long / 34.0).ceil() as usize {
            if let Some(s) = near(long * k as f64 / (long / 34.0).ceil(), 16) { if feet.iter().all(|f| (f - s).abs() > 14.0) { feet.push(s) } }
        }
        let runs = match middle { Some((s, part)) => { self.set(part, at(s), z, u, 0.0, [1.0; 3]); vec![[0.0, s - MIDDLE], [s + MIDDLE, long]] } _ => vec![[0.0, long]] };
        for [p, q] in &runs {
            let n = ((q - p) / DECK).round().max(1.0);
            for k in 0..n as usize { self.set(deck, at(p + (q - p) * k as f64 / n), z, u, 0.0, [(q - p) / n / DECK, 1.0, 1.0]) }
        }
        for s in &feet { self.set(pillar, at(*s), z, u, 0.0, [1.0; 3]); takes.extend(field(at(*s), u, [-0.9, 0.9], 1.4)) }
        for (e, out) in [(&ends[0], back), (&ends[1], u)] {
            let Some(e) = e else { continue };
            self.set(get(e.head)?, e.at, z, out, 0.0, [1.0; 3]);
            let (mut l, mut h) = (0.0, z);
            // The steps are a little lower than drawn, so that the last one ends on the ground.
            let low = e.drop / (e.flights as f64 * FLIGHT[1]);
            let spot = |l: f64| [e.top[0] + e.down[0] * l, e.top[1] + e.down[1] * l];
            for k in 0..e.flights {
                if Self::rests(e.flights, k) { self.set(rest, spot(l), h, e.down, 0.0, [1.0; 3]); l += REST }
                self.set(flight, spot(l), h, e.down, 0.0, [1.0, 1.0, low]);
                l += FLIGHT[0];
                h -= FLIGHT[1] * low;
            }
            self.set(foot, spot(l), h, e.down, 0.0, [1.0; 3]);
            takes.extend(e.takes.iter().copied());
        }
        // Now and then somebody hangs an advertisement over the lanes, for both directions.
        let wide = runs.iter().max_by(|a, b| (a[1] - a[0]).total_cmp(&(b[1] - b[0]))).unwrap();
        if kind != "Open" && wide[1] - wide[0] > 11.0 && chance(a, 92) < 0.4 {
            for (v, side) in [(u, 1.0), (back, -1.0)] {
                let Some(banner) = kit.parts.get(&format!("Banner{}", 1 + (chance(b, 93 + side as u64 % 7) * 2.999) as usize)) else { continue };
                let p = at((wide[0] + wide[1]) / 2.0);
                self.set(banner, [p[0] + u[1] * (HALF + 0.04) * side, p[1] - u[0] * (HALF + 0.04) * side], z + 0.12, v, 0.0, [1.0; 3]);
            }
        }
        // Lamps and trees that would stick through it stand elsewhere.
        takes.extend((0..=(long / 1.5) as usize).map(|k| at(k as f64 * 1.5)));
        Some(takes)
    }

    /// A bridge that bends, for bicycles and prams: no stairs, it climbs from the ground, over the roads and down again. `under`: the roads below one straight piece.
    /// None as well when it goes through a house, or only over a way into a yard: that is a footbridge of a garden, low over the grass.
    pub fn bent(&mut self, line: &[P], under: &dyn Fn(P, P) -> Option<Vec<Under>>, room: &dyn Fn(P) -> bool, house: &dyn Fn(P) -> bool) -> Option<Vec<P>> {
        let (deck, pillar) = (self.kit.parts.get("OpenDeck")?, self.kit.parts.get("OpenPillar")?);
        let mut roads: Vec<Under> = vec![];
        let mut far = vec![0.0];
        for s in line.windows(2) {
            let on = far[far.len() - 1];
            roads.extend(under(s[0], s[1])?.into_iter().map(|r| Under { from: r.from + on, to: r.to + on, ..r }));
            far.push(on + dist(s[0], s[1]));
        }
        if !roads.iter().any(|r| r.street) { return None }
        let at = |s: f64| { let i = far.partition_point(|f| *f < s).clamp(1, line.len() - 1); mix(line[i - 1], line[i], (s - far[i - 1]) / (far[i] - far[i - 1]).max(1e-6)) };
        let ground = |s: f64| self.g.at(at(s));
        let h = profile(far[far.len() - 1], &roads, &ground)?;
        let spot = |k: usize| at(h.0 + k as f64 * PIECE);
        if (0..h.1.len()).any(|k| house(spot(k))) { return None }
        // Its own solid box is one block up to the rail, good for a deck nobody can reach. Onto this one people walk: a floor and two rails.
        let hits = [([DECK / 2.0, 0.0, -0.31], [DECK, 2.8, 0.62]), ([DECK / 2.0, 1.34, 0.56], [DECK, 0.12, 1.12]), ([DECK / 2.0, -1.34, 0.56], [DECK, 0.12, 1.12])];
        let mut takes = vec![];
        for k in 1..h.1.len() {
            let (a, b, up) = (spot(k - 1), spot(k), [h.1[k - 1], h.1[k]]);
            let d = dist(a, b).max(1e-6);
            let lean = ((up[1] - up[0]) / d).atan();
            // A little longer than its place, so no gap opens on the outside of a bend.
            self.set_as(deck, &hits, a, up[0], way(a, b), lean, [(d + 0.12) / lean.cos() / DECK, 1.0, 1.0]);
            takes.extend([a, mix(a, b, 0.5)]);
        }
        let mut last = f64::MIN;
        for k in 1..h.1.len() - 1 {
            let (s, u) = (k as f64 * PIECE, way(spot(k - 1), spot(k + 1)));
            if s - last < 22.0 || h.1[k] - self.g.at(spot(k)) < 2.2 || !field(spot(k), u, [-0.9, 0.9], 1.4).iter().all(|q| room(*q)) { continue }
            self.set(pillar, spot(k), h.1[k], u, 0.0, [1.0; 3]);
            takes.extend(field(spot(k), u, [-0.9, 0.9], 1.4));
            last = s;
        }
        Some(takes)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_bent_bridge_clears_the_road_and_comes_down_at_both_ends() {
        let ground = |s: f64| (40.0 - s).max(0.0) * 0.1;
        let road = || [Under { from: 60.0, to: 90.0, z: 0.0, street: true }];
        let (first, h) = profile(260.0, &road(), &ground).unwrap();
        let s = |k: usize| first + k as f64 * PIECE;
        assert!((0..h.len()).filter(|k| (60.0..90.0).contains(&s(*k))).all(|k| h[k] >= CLEAR + BEAM - 1e-9));
        assert!(h.windows(2).all(|w| (w[1] - w[0]).abs() < 0.13 * PIECE), "{h:?}");
        assert!((h[0] - ground(first)).abs() < 0.4 && (h[h.len() - 1] - ground(s(h.len() - 1))).abs() < 0.4 && first > 0.0 && first < 40.0);
        // No room to come down, and nothing to cross.
        assert!(profile(110.0, &road(), &ground).is_none() && profile(260.0, &[], &ground).is_none());
    }
    #[test]
    fn people_rest_after_three_flights() {
        assert_eq!(Dress::stair_length(3), 9.0);
        assert_eq!(Dress::stair_length(4), 13.5);
        assert_eq!(Dress::stair_length(7), 24.0);
    }

    #[test]
    fn the_rests_cut_the_stairs_evenly() {
        let at = |n: usize| (0..n).filter(|k| Dress::rests(n, *k)).collect::<Vec<_>>();
        assert_eq!((at(3), at(4), at(5), at(7), at(9)), (vec![], vec![2], vec![3], vec![3, 5], vec![3, 6]));
        for n in 1..=9 { assert_eq!(at(n).len() as f64 * REST + n as f64 * FLIGHT[0], Dress::stair_length(n)) }
    }

    #[test]
    fn a_field_lies_ahead_and_to_both_sides() {
        let (lo, hi) = crate::osm::ends(&field([10.0, 20.0], [0.0, 1.0], [0.0, 4.0], 2.0));
        assert!((lo[0] - 8.0).abs() < 1e-9 && (hi[0] - 12.0).abs() < 1e-9 && (lo[1] - 20.0).abs() < 1e-9 && (hi[1] - 24.0).abs() < 1e-9, "{lo:?} {hi:?}");
    }
}
