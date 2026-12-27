//! Where people walk: lines along the pavements on both sides of the streets, over the squares and the ways in parks, clear of trees, lamps, kiosks and parked cars, and from
//! pavement to pavement over the zebra crossings. The game puts its walkers on them (BakuPeople.cpp).
use crate::osm::Road;
use crate::things::Taken;
use crate::{chance, dist, mix, Net};

type P = [f64; 2];
const STEP: f64 = 3.0;

pub struct Walk {
    /// Every 3 m; the height is that of the pavement.
    pub line: Vec<[f64; 3]>,
    /// How many people belong here, against a quiet street. Below nothing: a zebra crossing. Nobody lives on one, they come over it from the pavements at its ends.
    pub busy: f64,
    /// The walk that goes on at its start and at its end, and whether one comes in at the start of that one.
    pub on: [Option<(usize, bool)>; 2],
}

/// Stripes over a street: their middle, the way across it, one long, and how far it is to the kerb.
pub struct Zebra { pub mid: P, pub across: P, pub half: f64 }

pub struct Ways<'a> {
    /// Can one walk here, on a pavement, a square or a way through a park?
    pub open: &'a dyn Fn(P) -> bool,
    pub paved: &'a dyn Fn(P) -> f64, pub ground: &'a dyn Fn(P) -> f64, pub road: &'a dyn Fn(P) -> bool, pub standing: &'a Taken, pub trees: &'a Taken,
    /// Does a house stand here, or so near that a shoulder touches it? In the old centre the pavement of the map goes on under the houses.
    pub wall: &'a dyn Fn(P) -> bool,
    /// Is this the centre, and are there shops?
    pub centre: &'a dyn Fn(P) -> bool, pub shops: &'a dyn Fn(P) -> bool,
    /// Does somebody live or work within some 40 m? Beside a road through empty land nearly nobody walks.
    pub homes: &'a dyn Fn(P) -> bool,
}

impl Ways<'_> {
    fn free(&self, p: P) -> bool { (self.paved)(p) > 0.0 && self.standing.free(p, 0.32) && self.trees.free(p, 0.35) && !(self.wall)(p) }

    fn clear(&self, p: P) -> bool { (self.open)(p) && !(self.road)(p) && self.standing.free(p, 0.32) && self.trees.free(p, 0.35) && !(self.wall)(p) }
    fn stands(&self, p: P) -> [f64; 3] { [p[0], p[1], (self.ground)(p) + (self.paved)(p)] }

    /// One line beside `l`, `off` to its right and never more than `room` away from there.
    fn trail(&self, l: &[P], off: f64, room: f64, busy: f64, out: &mut Vec<Walk>) {
        let mut line: Vec<[f64; 3]> = vec![];
        let mut end = |line: &mut Vec<[f64; 3]>| if line.len() >= 5 { out.push(Walk { line: std::mem::take(line), busy, on: [None; 2] }) } else { line.clear() };
        let mut now = off;
        for s in l.windows(2) {
            let d = dist(s[0], s[1]);
            if d < 0.3 { continue }
            let right = [(s[1][1] - s[0][1]) / d, -(s[1][0] - s[0][0]) / d];
            let n = (d / STEP).ceil() as usize;
            for k in 0..=n {
                let c = mix(s[0], s[1], k as f64 / n as f64);
                let at = |o: f64| [c[0] + right[0] * o, c[1] + right[1] * o];
                let next = [0.0, 0.4, -0.4, 0.8, -0.8, 1.3, -1.3, 1.9, -1.9].into_iter().map(|by| now + by).filter(|o| (o - off).abs() <= room).find(|o| self.clear(at(*o)));
                let Some(o) = next else { end(&mut line); now = off; continue };
                let p = at(o);
                if let Some(q) = line.last() {
                    let gap = dist([q[0], q[1]], p);
                    if gap < 0.8 { continue }
                    if gap > 3.0 * STEP || (1..4).any(|j| { let s = mix([q[0], q[1]], p, j as f64 / 4.0); !(self.open)(s) || (self.road)(s) || (self.wall)(s) }) { end(&mut line) }
                }
                now = o;
                line.push(self.stands(p));
            }
        }
        end(&mut line);
    }

    /// Over the ways for walkers and their squares, where no car drives. `paths` with their width.
    fn strolls(&self, paths: &[(Vec<P>, f64)], squares: &[Vec<P>], out: &mut Vec<Walk>) {
        let here = |p: P| if (self.centre)(p) { 1.9 } else { 1.0 } * if (self.shops)(p) { 1.4 } else { 1.0 };
        for (l, width) in paths {
            if l.len() < 2 { continue }
            let mid = l[l.len() / 2];
            // A street for walkers is full of them, on both sides; a way in a park has one line.
            if *width >= 5.0 { for off in [-1.7, 1.7] { self.trail(l, off, 1.3, 2.2 * here(mid), out) } } else { self.trail(l, 0.0, width / 2.0 - 0.3, 0.8 * here(mid), out) }
        }
        for q in squares {
            let area = crate::osm::area(q).abs();
            if area < 300.0 { continue }
            // Straight over the square, from one place at its edge to another.
            let n = (area / 350.0).ceil().min(14.0) as u64;
            for i in 0..n {
                let edge = |salt: u64| { let k = (chance(q[0], 700 + salt) * q.len() as f64) as usize % q.len(); mix(q[k], q[(k + 1) % q.len()], chance(q[0], 800 + salt)) };
                let (a, b) = (edge(2 * i), edge(2 * i + 1));
                if dist(a, b) > 15.0 { self.trail(&[mix(a, b, 0.04), mix(a, b, 0.96)], 0.0, 4.0, 1.7 * here(a), out) }
            }
        }
    }

    /// From pavement to pavement. Both halves of a wide street are crossed in one go when nothing to stand on lies between them.
    fn over(&self, zebras: &[Zebra], out: &mut Vec<Walk>) {
        let first = out.len();
        for z in zebras {
            let at = |o: f64| [z.mid[0] + z.across[0] * o, z.mid[1] + z.across[1] * o];
            let side = |sign: f64| (0..52).map(|k| z.half + 0.55 + k as f64 * 0.3).find(|o| self.free(at(sign * o)) && !(self.road)(at(sign * o))).map(|o| sign * o);
            let (Some(a), Some(b)) = (side(-1.0), side(1.0)) else { continue };
            let n = ((b - a) / 1.0).ceil() as usize;
            let line: Vec<P> = (0..=n).map(|k| at(a + (b - a) * k as f64 / n as f64)).collect();
            // Over earth and grass nobody is sent, and not through a wall.
            if line.iter().any(|p| (self.wall)(*p) || !self.standing.free(*p, 0.2)) || line.iter().filter(|p| !(self.road)(**p) && (self.paved)(**p) <= 0.0).count() > 4 { continue }
            if out[first..].iter().any(|w| { let (p, q) = (w.line[0], w.line[w.line.len() - 1]); let d = |x: [f64; 3], y: P| dist([x[0], x[1]], y); d(p, line[0]).min(d(q, line[0])) < 3.0 && d(p, line[n]).min(d(q, line[n])) < 3.0 }) { continue }
            out.push(Walk { line: line.into_iter().map(|p| self.stands(p)).collect(), busy: -1.0, on: [None; 2] });
        }
    }

    pub fn walks(&self, roads: &[Road], net: &Net, wide: &[Vec<f64>], paths: &[(Vec<P>, f64)], squares: &[Vec<P>], zebras: &[Zebra]) -> Vec<Walk> {
        let mut out: Vec<Walk> = vec![];
        for ((r, l), w) in roads.iter().zip(&net.roads).zip(wide) {
            let much = match r.kind.as_str() { "primary" | "secondary" | "tertiary" | "pedestrian" => 1.8, "residential" | "unclassified" | "living_street" => 1.0, "trunk" => 0.5, _ => continue };
            if r.level != 0 { continue }
            for side in [1.0, -1.0] {
                let mut line: Vec<[f64; 3]> = vec![];
                let mut off = 1.4;
                let mut end = |line: &mut Vec<[f64; 3]>| {
                    if line.len() >= 6 {
                        let mid = line[line.len() / 2]; let mid = [mid[0], mid[1]];
                        let seen: Vec<bool> = line.iter().step_by(4).map(|p| (self.homes)([p[0], p[1]])).collect();
                        let lived = 0.04 + 0.96 * seen.iter().filter(|x| **x).count() as f64 / seen.len() as f64;
                        let busy = much * lived * if (self.centre)(mid) { 2.2 } else { 1.0 } * if (self.shops)(mid) { 1.8 } else { 1.0 } * (0.6 + 0.8 * chance(mid, 911));
                        out.push(Walk { line: std::mem::take(line), busy, on: [None; 2] });
                    } else { line.clear() }
                };
                for i in 0..l.len().saturating_sub(1) {
                    let (a, b) = (net.p[l[i]], net.p[l[i + 1]]);
                    let d = dist(a, b);
                    if d < 0.3 { continue }
                    let right = [(b[1] - a[1]) / d * side, -(b[0] - a[0]) / d * side];
                    let n = (d / STEP).ceil() as usize;
                    for k in 0..n {
                        let (c, half) = (mix(a, b, k as f64 / n as f64), w[i]);
                        let at = |o: f64| [c[0] + right[0] * (half + o), c[1] + right[1] * (half + o)];
                        // He goes on as far from the kerb as he did, or steps aside a little.
                        let next = [0.0, 0.4, -0.4, 0.8, -0.8, 1.2, 1.7, 2.3].into_iter().map(|by| off + by).filter(|o| *o >= 0.55 && *o < 5.0).find(|o| self.free(at(*o)));
                        let Some(o) = next else { end(&mut line); off = 1.4; continue };
                        let p = at(o);
                        // Round a corner of the street two spots may lie on top of each other or far apart.
                        if let Some(q) = line.last() {
                            let gap = dist([q[0], q[1]], p);
                            if gap < 0.8 { continue }
                            if gap > 3.0 * STEP || (1..4).any(|j| { let s = mix([q[0], q[1]], p, j as f64 / 4.0); (self.road)(s) || (self.paved)(s) <= 0.0 || (self.wall)(s) }) { end(&mut line) }
                        }
                        off = o;
                        line.push([p[0], p[1], (self.ground)(p) + (self.paved)(p)]);
                    }
                }
                end(&mut line);
            }
        }
        self.strolls(paths, squares, &mut out);
        self.join(&mut out);
        self.over(zebras, &mut out);
        out
    }

    /// Two ends that lie close together on the same pavement are one way.
    fn join(&self, walks: &mut [Walk]) {
        let key = |p: P| ((p[0] / 14.0).floor() as i32, (p[1] / 14.0).floor() as i32);
        let tip = |w: &Walk, e: usize| { let q = if e == 0 { w.line[0] } else { w.line[w.line.len() - 1] }; [q[0], q[1]] };
        let mut near: std::collections::HashMap<(i32, i32), Vec<(usize, usize)>> = Default::default();
        for (i, w) in walks.iter().enumerate() { for e in 0..2 { near.entry(key(tip(w, e))).or_default().push((i, e)) } }
        let mut pairs = vec![];
        for (i, w) in walks.iter().enumerate() { for e in 0..2 {
            let (p, k) = (tip(w, e), key(tip(w, e)));
            for x in -1..=1 { for y in -1..=1 { for (j, f) in near.get(&(k.0 + x, k.1 + y)).into_iter().flatten() {
                if (*j, *f) <= (i, e) || *j == i { continue }
                let q = tip(&walks[*j], *f);
                let d = dist(p, q);
                if d < 13.0 && (1..12).all(|s| { let s = mix(p, q, s as f64 / 12.0); !(self.road)(s) && (self.open)(s) && !(self.wall)(s) }) { pairs.push((d, i, e, *j, *f)) }
            } } }
        } }
        pairs.sort_by(|a, b| a.0.total_cmp(&b.0));
        for (_, i, e, j, f) in pairs { if walks[i].on[e].is_none() && walks[j].on[f].is_none() { walks[i].on[e] = Some((j, f == 0)); walks[j].on[f] = Some((i, e == 0)) } }
    }
}

/// How many, how many spots; then for each: its first spot, how many, how busy, what goes on at both ends (twice the number of the walk, plus one when one comes in at its end; -1 for none); then the spots, x y z.
pub fn write(walks: &[Walk]) -> Vec<u8> {
    let mut out = vec![];
    let all: usize = walks.iter().map(|w| w.line.len()).sum();
    out.extend((walks.len() as i32).to_le_bytes()); out.extend((all as i32).to_le_bytes());
    let mut first = 0i32;
    for w in walks {
        out.extend(first.to_le_bytes()); out.extend((w.line.len() as i32).to_le_bytes()); out.extend((w.busy as f32).to_le_bytes());
        for on in w.on { out.extend(on.map_or(-1, |(j, start)| j as i32 * 2 + !start as i32).to_le_bytes()) }
        first += w.line.len() as i32;
    }
    for p in walks.iter().flat_map(|w| &w.line) { for v in p { out.extend((*v as f32).to_le_bytes()) } }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn ends_on_one_pavement_are_joined_and_those_across_a_road_are_not() {
        let (none, trees) = (Taken::default(), Taken::default());
        let ways = Ways { open: &|_| true, paved: &|_| 0.15, ground: &|_| 0.0, road: &|p| p[0] > 21.0 && p[0] < 24.0, standing: &none, trees: &trees, wall: &|_| false, centre: &|_| false, homes: &|_| true, shops: &|_| false };
        let line = |a: f64, b: f64| Walk { line: vec![[a, 0.0, 0.0], [b, 0.0, 0.0]], busy: 1.0, on: [None; 2] };
        let mut w = vec![line(0.0, 10.0), line(14.0, 20.0), line(25.0, 40.0)];
        ways.join(&mut w);
        assert_eq!((w[0].on, w[1].on, w[2].on), ([None, Some((1, true))], [Some((0, false)), None], [None, None]));
        let bytes = write(&w);
        assert_eq!(bytes.len(), 8 + 3 * 20 + 6 * 12);
        assert_eq!(i32::from_le_bytes(bytes[8 + 16..8 + 20].try_into().unwrap()), 2);
    }

    #[test]
    fn nobody_walks_through_the_corner_of_a_house() {
        // A street of 60 m, 6 m wide. On one side a house leaves 1 m of the pavement, then a thin wall crosses it between two spots.
        let (none, trees) = (Taken::default(), Taken::default());
        let house = |p: P| (20.0..40.0).contains(&p[0]) && p[1] > 4.0 || (49.0..50.0).contains(&p[0]) && p[1] > 0.0;
        let ways = Ways { open: &|_| true, paved: &|_| 0.15, ground: &|_| 0.0, road: &|p| p[1].abs() < 3.0, standing: &none, trees: &trees, wall: &house, centre: &|_| false, homes: &|_| true, shops: &|_| false };
        let road = Road { id: 0, nodes: vec![], kind: "residential".into(), name: String::new(), sign: String::new(), width: 6.0, lanes: 2, dir: 0, level: 0, setts: false, ramp: false };
        let net = Net { p: vec![[0.0, 0.0], [60.0, 0.0]], z: vec![0.0; 2], roads: vec![vec![0, 1]], up: vec![0.0; 2] };
        let walks = ways.walks(&[road], &net, &[vec![3.0]], &[], &[], &[]);
        let left: Vec<_> = walks.iter().filter(|w| w.line[0][1] > 0.0).collect();
        assert!(left.iter().any(|w| w.line.iter().any(|p| (25.0..35.0).contains(&p[0]))), "he passes the house on what is left of the pavement");
        for w in &walks { for s in w.line.windows(2) { for k in 0..=20 { let t = k as f64 / 20.0; let p = [s[0][0] + (s[1][0] - s[0][0]) * t, s[0][1] + (s[1][1] - s[0][1]) * t]; assert!(!house(p), "through the wall at {p:?}") } } }
    }

    #[test]
    fn a_zebra_goes_from_pavement_to_pavement_and_never_into_a_wall_or_onto_grass() {
        // A street along x, 6 m wide, with 3 m of pavement on both sides; a house stands on one of them from 40 m on, and from 80 m on there is grass instead of pavement.
        let (none, trees) = (Taken::default(), Taken::default());
        let ways = Ways { open: &|_| false, paved: &|p| if p[1].abs() > 3.0 && p[1].abs() < 6.0 && p[0] < 80.0 { 0.12 } else { 0.0 }, ground: &|_| 0.0, road: &|p| p[1].abs() < 3.0, standing: &none, trees: &trees,
            wall: &|p| p[0] > 40.0 && p[0] < 60.0 && p[1] > 3.0, centre: &|_| false, homes: &|_| true, shops: &|_| false };
        let zebra = |x: f64| Zebra { mid: [x, 0.0], across: [0.0, 1.0], half: 3.0 };
        let walks = ways.walks(&[], &Net { p: vec![], z: vec![], roads: vec![], up: vec![] }, &[], &[], &[], &[zebra(20.0), zebra(50.0), zebra(90.0)]);
        assert_eq!(walks.len(), 1);
        let (a, b) = (walks[0].line[0], walks[0].line[walks[0].line.len() - 1]);
        assert!(walks[0].busy < 0.0 && a[1] < -3.4 && b[1] > 3.4 && a[2] == 0.12 && b[2] == 0.12, "{a:?} {b:?}");
        assert!(walks[0].line.windows(2).all(|s| dist([s[0][0], s[0][1]], [s[1][0], s[1][1]]) <= 1.01));
    }

    #[test]
    fn a_way_through_a_park_goes_round_a_lamp_and_a_street_for_walkers_has_two_sides() {
        let (mut lamp, trees) = (Taken::default(), Taken::default());
        lamp.add([15.0, 0.0], 0.2);
        let ways = Ways { open: &|p| p[1].abs() < 3.0, paved: &|_| 0.0, ground: &|_| 0.0, road: &|_| false, standing: &lamp, trees: &trees, wall: &|_| false, centre: &|_| false, homes: &|_| true, shops: &|_| false };
        let line = vec![[0.0, 0.0], [60.0, 0.0]];
        let none = Net { p: vec![], z: vec![], roads: vec![], up: vec![] };
        let park = ways.walks(&[], &none, &[], &[(line.clone(), 2.4)], &[], &[]);
        assert_eq!(park.len(), 1);
        assert!(park[0].line.iter().all(|p| dist([p[0], p[1]], [15.0, 0.0]) > 0.5) && park[0].line.len() > 15);
        assert_eq!(ways.walks(&[], &none, &[], &[(line, 6.0)], &[], &[]).len(), 2);
    }
}
