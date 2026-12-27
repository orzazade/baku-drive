//! Roads that leave the ground: underpasses go down, bridges go up. The ground itself stays as it is. A street that goes down gets
//! a cut with walls, and a roof where the map says tunnel. A street that goes up gets a deck, side walls and pillars.
use crate::ground::Ground;
use crate::osm::{self, Road, P};
use crate::spans::{Rim, Side, Spot, OPEN};
use crate::surface::{poly, rings, triangles, Layer};
use crate::{dist, drape_by, mix, Net, Tiles, HOUSES, ROADS};
use geo::{unary_union, Area, BooleanOps, Buffer};
use std::collections::{BinaryHeap, HashMap, HashSet, VecDeque};

/// One level: room for a truck, and the roof or deck.
const DEEP: f64 = 6.0;
pub const ROOF: f64 = 0.9;
/// Ramps climb this much. Real city ramps are 6 to 10%.
const RAMP: f64 = 0.09;
/// Hill and ramp together are not steeper than this, so where the hill falls too, the ramp gets longer.
const BOTH: f64 = 0.13;
/// Less than this counts as on the ground.
pub const FLAT: f64 = 0.02;
const CONCRETE: [f32; 3] = [0.36, 0.34, 0.31];

/// Two roads that touch are one surface as long as their heights differ by no more than this.
const SAME: f64 = 0.5;
/// Two roads this near each other, metres between their edges, cannot have different heights in one piece: there is no room for a wall.
const WALL: f64 = 1.2;

/// Streets that leave a point side by side share their asphalt until they are apart, so until there they have to be equally high. Without this a ramp
/// went down while it was still on the bridge. Gives pairs of points and how much they may differ.
fn side_by_side(net: &Net, near: &[Vec<(usize, f64)>], half: &[f64]) -> Vec<(usize, usize, f64)> {
    let mut out = vec![];
    for (j, arms) in near.iter().enumerate() {
        if arms.len() < 3 { continue }
        let from = |k: usize| dist(net.p[k], net.p[j]);
        let on = |k: usize| std::iter::once(k).chain(near[k].iter().map(|n| n.0).filter(move |n| from(*n) > from(k))).collect::<Vec<_>>();
        let (mut seen, mut next) = (HashSet::new(), vec![(j, j)]);
        while let Some((a, b)) = next.pop() {
            for u in on(a) { for v in on(b) {
                if u == v || u == j || v == j || !seen.insert((u.min(v), u.max(v))) { continue }
                let (o, p, q, du, dv) = (net.p[j], net.p[u], net.p[v], from(u), from(v));
                if du.max(dv) > 70.0 || (du - dv).abs() > 7.0 || (p[0] - o[0]) * (q[0] - o[0]) + (p[1] - o[1]) * (q[1] - o[1]) < 0.5 * du * dv { continue }
                let across = (dist(p, q).powi(2) - (du - dv).powi(2)).max(0.0).sqrt();
                if across > half[u] + half[v] + WALL / 2.0 { continue }
                out.push((u, v, RAMP * (du - dv).abs() + 0.01 * across));
                next.push((u, v));
            } }
        }
    }
    out
}

/// Where two streets cross on the map without a common point: (road, step) of both, and how far along each step.
type Cross = ([usize; 2], [usize; 2], [f64; 2]);
fn crossings(net: &Net) -> Vec<Cross> {
    let mut at: HashMap<(i64, i64), Vec<[usize; 2]>> = HashMap::new();
    let mut out = vec![];
    let k = |v: f64| (v / 25.0).floor() as i64;
    for (r, l) in net.roads.iter().enumerate() { for i in 1..l.len() {
        let (a, b) = (net.p[l[i - 1]], net.p[l[i]]);
        let mut known = HashSet::new();
        for x in k(a[0].min(b[0]))..=k(a[0].max(b[0])) { for y in k(a[1].min(b[1]))..=k(a[1].max(b[1])) {
            let here = at.entry((x, y)).or_default();
            for o in here.iter() {
                let s = &net.roads[o[0]][o[1] - 1..=o[1]];
                if s.contains(&l[i - 1]) || s.contains(&l[i]) || !known.insert(*o) { continue }
                if let Some(t) = cross(a, b, net.p[s[0]], net.p[s[1]]) { out.push(([r, i], *o, t)) }
            }
            here.push([r, i]);
        } }
    } }
    out
}
/// How far along `a`-`b` and `c`-`d` the two lines cross.
fn cross(a: P, b: P, c: P, d: P) -> Option<[f64; 2]> {
    let (u, v, w) = ([b[0] - a[0], b[1] - a[1]], [d[0] - c[0], d[1] - c[1]], [c[0] - a[0], c[1] - a[1]]);
    let den = u[0] * v[1] - u[1] * v[0];
    if den.abs() < 1e-9 { return None }
    let (s, t) = ((w[0] * v[1] - w[1] * v[0]) / den, (w[0] * u[1] - w[1] * u[0]) / den);
    ((0.0..=1.0).contains(&s) && (0.0..=1.0).contains(&t)).then_some([s, t])
}

/// A deck hangs over the ground by so many metres, so it copied every bump of the earth below it, and its edge waved up and down from far away. A real one is a
/// straight line with long bends. Short waves are smoothed out of the true heights; ramps meet the ground where they did.
/// Gives how far neighbours are off a straight line, before and after, in metres: the middle of all and the worst hundredth.
pub fn straighten(roads: &[Road], net: &mut Net, g: &Ground) -> [f64; 4] {
    let mut near = vec![vec![]; net.p.len()];
    let mut half = vec![0f64; net.p.len()];
    for (r, l) in roads.iter().zip(&net.roads) {
        for i in l { half[*i] = half[*i].max(r.width / 2.0) }
        for s in l.windows(2) { let d = dist(net.p[s[0]], net.p[s[1]]).max(0.5); near[s[0]].push((s[1], d)); near[s[1]].push((s[0], d)) }
    }
    let mut beside = vec![vec![]; net.p.len()];
    for (a, b, _) in side_by_side(net, &near, &half) { beside[a].push(b); beside[b].push(a) }
    let land: Vec<f64> = net.p.iter().map(|p| g.at(*p)).collect();
    let deck: Vec<usize> = (0..net.p.len()).filter(|i| net.up[*i] > 1.0).collect();
    let first: Vec<f64> = land.iter().zip(&net.up).map(|(z, up)| z + up).collect();
    let bent = |z: &[f64]| {
        let mut all: Vec<f64> = deck.iter().filter(|i| near[**i].len() == 2).map(|i| { let [(a, da), (b, db)] = near[*i][..] else { unreachable!() }; (z[*i] - (z[a] * db + z[b] * da) / (da + db)).abs() / da.max(db).max(2.0) * 5.0 }).collect();
        all.sort_by(f64::total_cmp);
        if all.is_empty() { [0.0; 2] } else { [all[all.len() / 2], all[all.len() * 99 / 100]] }
    };
    let pull = |old: &[f64], i: usize| {
        let (mut sum, mut den) = (0.0, 0.0);
        for (k, d) in &near[i] { sum += old[*k] / d; den += 1.0 / d }
        for k in &beside[i] { sum += old[*k] / 4.0; den += 0.25 }
        if den > 0.0 { sum / den - old[i] } else { 0.0 }
    };
    // Lorries below need their room: a deck comes down by half a metre at most. Where one street goes over another, the two come no closer than they were, or than 4.7 m.
    let (mut least, mut most): (Vec<f64>, Vec<f64>) = (first.iter().map(|z| z - 0.5).collect(), first.iter().map(|z| z + 2.0).collect());
    let over = crossings(net);
    let gap = |z: &[f64], (a, b, t): &Cross| { let high = |s: &[usize; 2], t: f64| { let l = &net.roads[s[0]]; z[l[s[1] - 1]] * (1.0 - t) + z[l[s[1]]] * t }; high(a, t[0]) - high(b, t[1]) };
    let mut held = vec![];
    for c in &over {
        let g = gap(&first, c);
        if g.abs() <= SAME { continue }
        let spare = ((g.abs() - 4.7) / 2.0).max(0.0);
        for (s, up) in [(&c.0, g > 0.0), (&c.1, g < 0.0)] { for i in [net.roads[s[0]][s[1] - 1], net.roads[s[0]][s[1]]] {
            if up { least[i] = least[i].max(first[i] - spare) } else { most[i] = most[i].min(first[i] + spare) }
            if net.up[i] > 1.0 { held.push(i) }
        } }
    }
    let (mut z, mut old) = (first.clone(), first.clone());
    // One step in, one step a little further out (Taubin): waves shorter than some 80 m go, long rises and the height itself stay.
    for _ in 0..3000 { for step in [0.6, -0.60145] {
        for &i in &deck { z[i] = old[i] + step * pull(&old, i) }
        for &i in &deck { old[i] = z[i] }
    } for &i in &held { old[i] = old[i].clamp(least[i], most[i]) } }
    for &i in &deck { old[i] = old[i].clamp(least[i], most[i]) }
    for _ in 0..12 {
        for &i in &deck { z[i] = (old[i] + 0.5 * pull(&old, i)).clamp(least[i], most[i]) }
        for &i in &deck { old[i] = z[i] }
    }
    // No ramp gets steeper by it than it was, or than a gentle one is.
    for _ in 0..60 { for &i in &held { z[i] = z[i].clamp(least[i], most[i]) } for &i in &deck { for (k, d) in &near[i] {
        let over = (z[i] - z[*k]).abs() - (first[i] - first[*k]).abs().max(0.06 * d);
        if over > 0.0 {
            let share = if net.up[*k] > 1.0 { 0.5 } else { 1.0 };
            let by = over * share * (z[i] - z[*k]).signum();
            z[i] -= by;
            if share < 1.0 { z[*k] += by }
        }
    } } }
    let tight = |z: &[f64]| over.iter().filter(|c| gap(&first, c).abs() > SAME && gap(z, c).abs() < 4.4).count();
    println!("streets one over the other with less than 4.4 m between: {} before the decks were straightened, {} after", tight(&first), tight(&z));
    let (a, b) = (bent(&first), bent(&z));
    for &i in &deck { net.up[i] = z[i] - land[i] }
    [a[0], a[1], b[0], b[1]]
}

/// How far every point of the street net is above (or below) the ground.
pub fn heights(roads: &[Road], net: &Net) -> Vec<f64> {
    let mut near = vec![vec![]; net.p.len()];
    let mut half = vec![0f64; net.p.len()];
    for (r, l) in roads.iter().zip(&net.roads) {
        for i in l { half[*i] = half[*i].max(r.width / 2.0) }
        for s in l.windows(2) { let d = dist(net.p[s[0]], net.p[s[1]]); near[s[0]].push((s[1], d)); near[s[1]].push((s[0], d)) }
    }
    let mut glued = vec![vec![]; net.p.len()];
    for (a, b, most) in side_by_side(net, &near, &half) { glued[a].push((b, most)); glued[b].push((a, most)) }
    let over = crossings(net);
    let mut out = vec![0.0; net.p.len()];
    for sign in [-1, 1] {
        // One level is enough for a road that crosses nothing but the ground, whatever number the map gives it.
        let mut base = vec![0f64; net.p.len()];
        for (r, l) in roads.iter().zip(&net.roads) { if r.level * sign > 0 { for i in l { base[*i] = DEEP } } }
        let mut v = vec![];
        for _ in 0..8 {
            v = base.clone();
            let mut heap: BinaryHeap<(u64, usize)> = v.iter().enumerate().filter(|x| *x.1 > 0.0).map(|(i, z)| ((z * 1e4) as u64, i)).collect();
            while let Some((z, i)) = heap.pop() {
                if (z as f64) < v[i] * 1e4 - 2.0 { continue }
                let ramp = near[i].iter().map(|&(k, d)| (k, (BOTH * d - sign as f64 * (net.z[i] - net.z[k])).clamp(0.03 * d, RAMP * d)));
                for (k, drop) in ramp.chain(glued[i].iter().copied()).collect::<Vec<_>>() {
                    let to = v[i] - drop;
                    if to > v[k] + 1e-3 { v[k] = to; heap.push(((to * 1e4) as u64, k)) }
                }
            }
            // A road that crosses another one off the ground has to clear that one too.
            let mut more = false;
            for (a, b, t) in &over {
                let ends = |s: &[usize; 2]| [net.roads[s[0]][s[1] - 1], net.roads[s[0]][s[1]]];
                let high = |s: &[usize; 2], t: f64| { let e = ends(s); v[e[0]] * (1.0 - t) + v[e[1]] * t };
                let (la, lb, ha, hb) = (roads[a[0]].level * sign, roads[b[0]].level * sign, high(a, t[0]), high(b, t[1]));
                let first = if la != lb { la > lb } else if (ha - hb).abs() > 1.0 { ha > hb } else { continue };
                let (top, zt, zl) = if first { (a, ha, hb) } else { (b, hb, ha) };
                if zl < 0.05 || zt > zl + DEEP - 0.05 || zl > 2.0 * DEEP { continue }
                for i in ends(top) { base[i] = base[i].max(zl + DEEP) }
                more = true;
            }
            if !more { break }
        }
        // Round off the top and the foot of the ramp.
        for _ in 0..6 {
            let old = v.clone();
            for i in 0..v.len() {
                let n = near[i].len() + glued[i].len();
                if n > 0 { v[i] = 0.5 * old[i] + 0.5 * near[i].iter().chain(&glued[i]).map(|k| old[k.0]).sum::<f64>() / n as f64 }
            }
        }
        for i in 0..v.len() { out[i] += v[i] * sign as f64 }
    }
    for z in &mut out { if z.abs() < FLAT { *z = 0.0 } }
    out
}

/// One step of a road off the ground: its middle line, how high its ends are over the ground, half its width.
pub struct Step { pub a: P, pub b: P, pub za: f64, pub zb: f64, pub half: f64, pub road: usize, pub ends: [usize; 2] }
impl Step {
    /// How far `p` is from the middle line, and the height there.
    fn at(&self, p: P) -> (f64, f64) {
        let (dx, dy) = (self.b[0] - self.a[0], self.b[1] - self.a[1]);
        let t = (((p[0] - self.a[0]) * dx + (p[1] - self.a[1]) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0);
        (dist(p, mix(self.a, self.b, t)), self.za + (self.zb - self.za) * t)
    }
    /// Metres between the edges of two steps (below 0: one lies over the other), and the heights of both where they are closest.
    fn to(&self, o: &Step) -> (f64, f64, f64) {
        let along = |s: &Step| { let d = dist(s.a, s.b).max(1e-6); [(s.b[0] - s.a[0]) / d, (s.b[1] - s.a[1]) / d] };
        let (u, v) = (along(self), along(o));
        let (m, n) = (mix(self.a, self.b, 0.5), mix(o.a, o.b, 0.5));
        let wide = |s: &Step, w: P, x: P| dist(s.a, s.b) / 2.0 * (w[0] * x[0] + w[1] * x[1]).abs() + s.half * (w[1] * x[0] - w[0] * x[1]).abs();
        let gap = [u, [-u[1], u[0]], v, [-v[1], v[0]]].iter().map(|x| ((n[0] - m[0]) * x[0] + (n[1] - m[1]) * x[1]).abs() - wide(self, u, *x) - wide(o, v, *x)).fold(f64::MIN, f64::max);
        if let Some([s, t]) = cross(self.a, self.b, o.a, o.b) { return (gap, self.za + (self.zb - self.za) * s, o.za + (o.zb - o.za) * t) }
        let ways = [(o.at(self.a), self.za, true), (o.at(self.b), self.zb, true), (self.at(o.a), o.za, false), (self.at(o.b), o.zb, false)];
        let ((_, z), own, mine) = ways.into_iter().min_by(|a, b| a.0.0.total_cmp(&b.0.0)).unwrap();
        if mine { (gap, own, z) } else { (gap, z, own) }
    }
}

/// The height over the ground of the roads that go up, or of those that go down. Where one goes over another there are two heights at one spot: they lie
/// on different sheets.
#[derive(Default)]
pub struct Lift { steps: Vec<Step>, sheet: Vec<usize>, sheets: usize, against: Vec<Vec<usize>>, at: HashMap<(i64, i64), Vec<u32>> }
impl Lift {
    const CELL: f64 = 25.0;
    fn new(steps: Vec<Step>) -> Self {
        let mut at: HashMap<(i64, i64), Vec<u32>> = HashMap::new();
        for (i, s) in steps.iter().enumerate() {
            let k = |v: f64| (v / Self::CELL).floor() as i64;
            for x in k(s.a[0].min(s.b[0]) - 20.0)..=k(s.a[0].max(s.b[0]) + 20.0) { for y in k(s.a[1].min(s.b[1]) - 20.0)..=k(s.a[1].max(s.b[1]) + 20.0) { at.entry((x, y)).or_default().push(i as u32) } }
        }
        let mut lift = Lift { steps, at, ..Default::default() };
        lift.lay_out();
        lift
    }
    fn around(&self, p: P) -> impl Iterator<Item = usize> + '_ { self.at.get(&((p[0] / Self::CELL).floor() as i64, (p[1] / Self::CELL).floor() as i64)).into_iter().flatten().map(|i| *i as usize) }
    /// Puts every step on a sheet. A sheet follows its road as far as it can and never holds two steps that are near each other at different heights.
    fn lay_out(&mut self) {
        let n = self.steps.len();
        let (mut against, mut with) = (vec![vec![]; n], vec![vec![]; n]);
        for (i, s) in self.steps.iter().enumerate() {
            for j in self.around(mix(s.a, s.b, 0.5)) {
                if j <= i { continue }
                let o = &self.steps[j];
                let one = s.ends.iter().any(|e| o.ends.contains(e));
                let (gap, zs, zo) = s.to(o);
                if one { with[i].push(j); with[j].push(i) }
                else if gap > WALL { continue }
                else if (zs - zo).abs() > SAME { against[i].push(j); against[j].push(i) }
                else if gap < 0.0 { with[i].push(j); with[j].push(i) }
            }
        }
        let mut order: Vec<usize> = (0..n).collect();
        let high = |i: usize| self.steps[i].za.abs().max(self.steps[i].zb.abs());
        order.sort_by(|a, b| high(*b).total_cmp(&high(*a)).then(a.cmp(b)));
        let (mut sheet, mut shut) = (vec![usize::MAX; n], vec![usize::MAX; n]);
        for first in order {
            if sheet[first] != usize::MAX { continue }
            let (mut ahead, mut aside) = (VecDeque::from([first]), VecDeque::new());
            while let Some(i) = ahead.pop_front().or_else(|| aside.pop_front()) {
                if sheet[i] != usize::MAX || shut[i] == self.sheets { continue }
                sheet[i] = self.sheets;
                for j in &against[i] { shut[*j] = self.sheets }
                for j in &with[i] { if self.steps[*j].road == self.steps[i].road { ahead.push_back(*j) } else { aside.push_back(*j) } }
            }
            self.sheets += 1;
        }
        (self.sheet, self.against) = (sheet, against);
    }
    /// The height at `p` of the road that is about `own` high there, smooth where two such roads touch.
    pub fn at(&self, p: P, own: f64) -> f64 {
        let (mut sum, mut den) = (0.0, 0.0);
        for i in self.around(p) {
            let (d, z) = self.steps[i].at(p);
            let w = (2.0 - (z - own).abs() / SAME).clamp(0.0, 1.0) / (0.01 + (d / self.steps[i].half).powi(6));
            sum += w * z;
            den += w;
        }
        if den > 1e-9 { sum / den } else { own }
    }
    /// The height of a sheet at `p`.
    fn on(&self, p: P, sheet: usize) -> f64 {
        let own = self.around(p).filter(|i| self.sheet[*i] == sheet).map(|i| { let (d, z) = self.steps[i].at(p); (d / self.steps[i].half, z) }).min_by(|a, b| a.0.total_cmp(&b.0));
        own.map_or(0.0, |o| self.at(p, o.1))
    }
    /// The height of a sheet at `p`, where it is.
    pub fn height(&self, p: P, sheet: usize) -> Option<f64> { self.around(p).any(|i| self.sheet[i] == sheet && self.steps[i].at(p).0 < self.steps[i].half + 1.0).then(|| self.on(p, sheet)) }
    /// The deepest road at `p`, and its sheet.
    pub fn lowest(&self, p: P) -> Option<(f64, usize)> {
        self.around(p).filter(|i| self.steps[*i].at(p).0 < self.steps[*i].half + 0.5).map(|i| (self.steps[i].at(p).1, self.sheet[i])).min_by(|a, b| a.0.total_cmp(&b.0))
    }
    /// The highest road at `p` or up to 12 m from it: a pylon may stand between two roads.
    pub fn highest(&self, p: P) -> Option<f64> { self.around(p).filter(|i| self.steps[*i].at(p).0 < self.steps[*i].half + 12.0).map(|i| self.steps[i].at(p).1).max_by(f64::total_cmp) }
    /// How deep `p` lies in the dry shade under a deck: 1 well inside, 0 a step outside of its edge. Low ramps stand on earth, there is nothing under them.
    pub fn roofs(&self, p: P) -> f64 { self.around(p).map(|i| { let (d, up) = self.steps[i].at(p); if up < 2.5 { 0.0 } else { ((self.steps[i].half + 1.0 - d) / 3.0).clamp(0.0, 1.0) } }).fold(0.0, f64::max) }
    /// Does a road lie at `p` at about this height over the ground?
    pub fn covers(&self, p: P, height: f64) -> bool { self.around(p).any(|i| { let s = &self.steps[i]; let (d, h) = s.at(p); d < s.half - 0.1 && (h - height).abs() < 1.2 }) }
    /// Does a road of this kind run below `road` (metres over the ground) within `gap` metres of `p`?
    pub fn passes_under(&self, p: P, road: f64, gap: f64) -> bool { self.around(p).any(|i| { let s = &self.steps[i]; let (d, low) = s.at(p); d < s.half + gap && low < road - 1.0 }) }
    /// Every road in here as a line, with half its width and its sheet.
    pub fn ways(&self, g: &Ground) -> Vec<(Vec<Spot>, f64, usize)> {
        let mut out: Vec<(Vec<Spot>, f64, usize)> = vec![];
        let spot = |p: P, sheet: usize| { let ground = g.at(p); Spot { p, road: ground + self.on(p, sheet), ground } };
        for (i, s) in self.steps.iter().enumerate() {
            let sheet = self.sheet[i];
            let goes_on = i > 0 && { let o = &self.steps[i - 1]; o.road == s.road && dist(o.b, s.a) < 1e-6 && self.sheet[i - 1] == sheet && (o.half - s.half).abs() < 0.4 };
            if !goes_on { out.push((vec![spot(s.a, sheet)], s.half, sheet)) }
            out.last_mut().unwrap().0.push(spot(s.b, sheet));
        }
        out
    }
    /// The heights of the roads of other sheets at `p`.
    fn others(&self, p: P, sheet: usize) -> impl Iterator<Item = f64> + '_ {
        self.around(p).filter(move |i| self.sheet[*i] != sheet).filter_map(move |i| { let (d, z) = self.steps[i].at(p); (d < self.steps[i].half).then_some(z) })
    }
}

#[derive(Default)]
/// `beside`: what comes now belongs to a strip beside the first box.
pub struct Plan { pub beside: bool, pub down: Layer, pub roofed: Layer, pub ends: Vec<(P, P)>, /// Are there models for the edges (spans.rs)? Then they are only written down here.
    pub dress: bool, pub rims: Vec<Rim>, pillars: Vec<(P, f64)>, steps: [Vec<Step>; 2], shapes: [Vec<Vec<geo::Polygon<f64>>>; 2], discs: [Vec<(usize, geo::Polygon<f64>)>; 2] }
impl Plan {
    /// One step of road, `tri`: its two triangles.
    pub fn add(&mut self, tri: &[[P; 3]; 2], s: Step, level: i32) {
        let up = (s.za + s.zb > 0.0) as usize;
        let shapes: Vec<_> = tri.iter().filter(|t| osm::area(*t).abs() > 1e-3).map(|t| poly(t, &[])).collect();
        for t in &shapes {
            if up == 0 { self.down.add_kind(t.clone(), self.beside as usize) }
            if level < 0 { self.roofed.add_kind(t.clone(), self.beside as usize) }
        }
        self.steps[up].push(s);
        self.shapes[up].push(shapes);
    }
    /// The round patch where streets meet at a point of the net.
    pub fn disc(&mut self, node: usize, c: &[P], up: bool) {
        if !up { self.down.add_kind(poly(c, &[]), self.beside as usize) }
        self.discs[up as usize].push((node, poly(c, &[])));
    }
    /// What lies on the lid of the longer tunnels, both tubes and the strip between them: a green strip, as between the lanes of a Baku avenue. The map says
    /// nothing about these places, and as bare earth the avenue looked cut off.
    pub fn lids(&self) -> Vec<geo::Polygon<f64>> {
        let whole = geo::MultiPolygon::new(merged(&self.roofed));
        whole.buffer(6.0).buffer(-5.0).0.into_iter().filter(|p| p.unsigned_area() > 1500.0).collect()
    }
    pub fn portal(&mut self, a: P, b: P) { self.ends.push((a, b)) }
    /// `z`: how high the road is that it carries.
    pub fn pillar(&mut self, p: P, z: f64) { self.pillars.push((p, z)) }
}

/// A wall from `a` to `b` with its inner face on that line and its body to the right of it. Heights are absolute.
pub fn wall(t: &mut Tiles, a: P, b: P, thick: f64, lo: [f64; 2], hi: [f64; 2]) { wall_in(t, a, b, thick, lo, hi, CONCRETE) }
pub fn wall_in(t: &mut Tiles, a: P, b: P, thick: f64, lo: [f64; 2], hi: [f64; 2], colour: [f32; 3]) {
    let d = dist(a, b);
    if d < 0.02 { return }
    let o = [(b[1] - a[1]) / d * thick, -(b[0] - a[0]) / d * thick];
    let q = |p: P, k: f64, z: f64| [p[0] + o[0] * k, p[1] + o[1] * k, z];
    let c = [q(a, 1.0, lo[0]), q(b, 1.0, lo[1]), q(b, 0.0, lo[1]), q(a, 0.0, lo[0]), q(a, 1.0, hi[0]), q(b, 1.0, hi[1]), q(b, 0.0, hi[1]), q(a, 0.0, hi[0])];
    let m = t.of(a, HOUSES);
    for f in [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]] { for k in [[f[0], f[1], f[2]], [f[0], f[2], f[3]]] { m.tri(c[k[0]], c[k[1]], c[k[2]]) } }
    m.paint(colour);
}

/// Where a street leaves the map: a row of red and white concrete blocks. `out`: the way the street goes on.
pub fn road_block(t: &mut Tiles, g: &Ground, p: P, out: P, half: f64) {
    let across = [-out[1], out[0]];
    let n = ((2.0 * half + 1.0) / 2.0).ceil() as i32;
    for k in 0..n {
        let at = |x: f64| [p[0] + across[0] * x, p[1] + across[1] * x];
        let x = (k as f64 - n as f64 / 2.0) * 2.0;
        // Two halves, one red and one white.
        for (h, c) in [(0.0, [0.45, 0.03, 0.02]), (0.9, [0.62, 0.60, 0.56])] {
            let (a, b) = (at(x + 0.1 + h), at(x + 0.1 + h + 0.9));
            let (za, zb) = (g.at(a), g.at(b));
            wall_in(t, a, b, 0.55, [za - 0.3, zb - 0.3], [za + 0.35, zb + 0.35], c);
            wall_in(t, a, b, 0.28, [za + 0.35, zb + 0.35], [za + 0.95, zb + 0.95], c);
        }
    }
}

/// The shapes of a layer, one with what they touch. Joining rounds to a share of the size of the whole. So the streets of the first box are joined as if
/// there were nothing beside it, and only what touches a street of a strip is joined again with it: a wider map moves no bridge in the city, not by a
/// millimetre.
fn merged(layer: &Layer) -> Vec<geo::Polygon<f64>> {
    let (home, mut more) = (unary_union(layer.of(0)).0, layer.of(1));
    if more.is_empty() { return home }
    let ends: Vec<(P, P)> = more.iter().map(|s| osm::ends(&rings(s)[0])).collect();
    let touches = |s: &geo::Polygon<f64>| {
        let (a, b) = osm::ends(&rings(s)[0]);
        ends.iter().any(|(p, q)| p[0] <= b[0] + 0.01 && q[0] >= a[0] - 0.01 && p[1] <= b[1] + 0.01 && q[1] >= a[1] - 0.01)
    };
    let (again, mut out): (Vec<_>, Vec<_>) = home.into_iter().partition(touches);
    more.extend(&again);
    out.extend(unary_union(more).0);
    out
}

/// Writes down two spots of an edge: behind the one before if they go on from there. `start`: where the rims of this ring begin; `along`: whether the
/// ring runs with the road on its left. If not, its lines come from their end to their start.
fn rim(rims: &mut Vec<Rim>, side: Side, sheet: usize, start: usize, [a, b]: [Spot; 2], along: bool) {
    let near = |p: Spot, q: Spot| dist(p.p, q.p) < 0.01;
    if rims.len() > start { let r = rims.last_mut().unwrap(); if r.side == side {
        if along && near(r.line[r.line.len() - 1], a) { r.line.push(b); return }
        if !along && near(r.line[0], b) { r.line.insert(0, a); return }
    } }
    rims.push(Rim { side, sheet, line: vec![a, b] });
}
/// The first and the last line of a ring are often one.
fn close(rims: &mut Vec<Rim>, start: usize) {
    if rims.len() < start + 2 { return }
    let (first, last) = (&rims[start], &rims[rims.len() - 1]);
    if first.side != last.side { return }
    let meets = |a: &Rim, b: &Rim| dist(a.line[a.line.len() - 1].p, b.line[0].p) < 0.01;
    let whole = if meets(last, first) { [&last.line[..], &first.line[1..]].concat() } else if meets(first, last) { [&first.line[..], &last.line[1..]].concat() } else { return };
    rims[start].line = whole;
    rims.pop();
}

/// Draws everything that is not on the ground. Gives the square metres of road below and above, and both height maps.
pub fn build(t: &mut Tiles, g: &Ground, plan: &mut Plan) -> ([f64; 2], [Lift; 2]) {
    let lifts = std::mem::take(&mut plan.steps).map(Lift::new);
    let mut sum = [0.0; 2];
    for (k, lift) in lifts.iter().enumerate() {
        // Every sheet is one piece: the steps on it, and the round patches where they meet.
        let mut parts: Vec<Vec<&geo::Polygon<f64>>> = vec![vec![]; lift.sheets];
        let mut meet: HashMap<usize, usize> = HashMap::new();
        for (i, s) in plan.shapes[k].iter().enumerate() {
            parts[lift.sheet[i]].extend(s);
            for e in lift.steps[i].ends { let m = meet.entry(e).or_insert(lift.sheet[i]); *m = lift.sheet[i].min(*m) }
        }
        for (node, c) in &plan.discs[k] { if let Some(s) = meet.get(node) { parts[*s].push(c) } }
        for (sheet, parts) in parts.into_iter().enumerate() {
            let whole = unary_union(parts);
            for p in &whole.0 {
                for c in triangles(p) {
                    let m = t.of(c[0], ROADS);
                    sum[k] += osm::area(&c);
                    drape_by(m, g, &c, &|q| lift.on(q, sheet), false);
                    // Bridges have an underside.
                    if k == 1 { let m = t.of(c[0], HOUSES); drape_by(m, g, &c, &|q| (lift.on(q, sheet) - if plan.dress { 0.25 } else { ROOF }).max(-0.3), true); m.paint(CONCRETE) }
                }
                for (h, r) in rings(p).iter().enumerate() {
                    let start = plan.rims.len();
                    let along = (osm::area(r) > 0.0) == (h == 0);
                    for i in 0..r.len() {
                        let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
                        if !along { std::mem::swap(&mut a, &mut b) }
                        let n = (dist(a, b) / 3.0).ceil().max(1.0);
                        for s in 0..n as usize {
                            // One after the other round the ring, also where it runs the other way round.
                            let s = if along { s } else { n as usize - 1 - s };
                            let (u, v) = (mix(a, b, s as f64 / n), mix(a, b, (s + 1) as f64 / n));
                            let (zu, zv) = (lift.on(u, sheet), lift.on(v, sheet));
                            let big = zu.abs().max(zv.abs());
                            if big < 0.05 { continue }
                            let (mid, d, z) = (mix(u, v, 0.5), dist(u, v).max(1e-6), (zu + zv) / 2.0);
                            // `to` metres to the outside of the edge.
                            let side = |to: f64| [mid[0] + (v[1] - u[1]) / d * to, mid[1] - (v[0] - u[0]) / d * to];
                            // The road goes on here on another sheet.
                            if lift.others(side(0.25), sheet).any(|o| (o - z).abs() < SAME + 0.2) { continue }
                            let (gu, gv) = (g.at(u), g.at(v));
                            let spot = |p: P, z: f64| Spot { p, road: g.at(p) + z, ground: g.at(p) };
                            // Next to a deep road: a wall with a parapet. Where it is nearly level: only a kerb.
                            let top: f64 = if big > 0.35 { 0.9 } else { 0.12 };
                            if k == 0 {
                                // A little to the inside, or it is unclear on which side of the edge the spot lies.
                                let mid = side(-0.2);
                                let roofed = plan.roofed.near(mid, mid).iter().any(|s| osm::inside(mid, &rings(s)[0]));
                                let top = if roofed { -0.15 } else { top };
                                // Under another road the wall ends at its underside.
                                let under = lift.others(mid, sheet).filter(|o| *o > z + 2.5).map(|o| o - ROOF).fold(f64::MAX, f64::min);
                                let top = top.min(under);
                                if plan.dress && (roofed && big > 4.0 || !roofed && big > 0.35) && under > 1.4 { rim(&mut plan.rims, if roofed { Side::Tunnel } else { Side::Cut }, sheet, start, [spot(u, zu), spot(v, zv)], along); continue }
                                if plan.dress && std::env::var("SPANS_WHY").is_ok() { println!("PLAIN cut {:.0} {:.0} z {z:.1} roofed {roofed} under {under:.1} top {top:.1} {d:.1}", u[0], u[1]) }
                                wall(t, u, v, 0.3, [gu + zu - 0.2, gv + zv - 0.2], [gu + top, gv + top]);
                            } else {
                                if plan.dress && big > 0.35 { rim(&mut plan.rims, if z < OPEN { Side::Foot } else { Side::Deck }, sheet, start, [spot(u, zu), spot(v, zv)], along); continue }
                                let foot = |g: f64, z: f64| if z < 3.0 { g - 0.5 } else { g + z - ROOF };
                                wall(t, u, v, 0.3, [foot(gu, zu), foot(gv, zv)], [gu + zu + top, gv + zv + top]);
                            }
                        }
                    }
                    close(&mut plan.rims, start);
                }
            }
            if k == 1 { continue }
            // A road below that lies over a deeper one is seen from there.
            let deeper: Vec<_> = (0..lift.steps.len()).filter(|i| lift.sheet[*i] == sheet).flat_map(|i| lift.against[i].iter().filter(move |j| lift.steps[**j].za < lift.steps[i].za - 2.5)).collect::<HashSet<_>>().into_iter().flat_map(|j| &plan.shapes[k][*j]).collect();
            if deeper.is_empty() { continue }
            for p in &unary_union(deeper).intersection(&whole).0 { for c in triangles(p) {
                let m = t.of(c[0], HOUSES);
                drape_by(m, g, &c, &|q| lift.on(q, sheet) - ROOF, true);
                m.paint(CONCRETE);
            } }
        }
    }
    // Tunnel roofs, seen from below, and the beam over each mouth.
    for p in &merged(&plan.roofed) { for c in triangles(p) {
        let m = t.of(c[0], HOUSES);
        drape_by(m, g, &c, &|_| if plan.dress { -0.35 } else { -ROOF }, true);
        m.paint(CONCRETE);
    } }
    for (a, b) in &plan.ends {
        let (za, zb) = (g.at(*a), g.at(*b));
        if plan.dress { break }
        wall(t, *a, *b, 0.4, [za - ROOF, zb - ROOF], [za + 0.9, zb + 0.9]);
    }
    for (p, z) in &plan.pillars {
        if plan.dress { break }
        // Not through a road that runs below on a bridge of its own.
        if lifts[1].around(*p).any(|i| { let s = &lifts[1].steps[i]; let (d, low) = s.at(*p); d < s.half + 1.2 && low < z - 1.0 }) { continue }
        let (lo, hi) = (g.at(*p) - 0.5, g.at(*p) + lifts[1].at(*p, *z) - ROOF + 0.05);
        let (a, b) = ([p[0] - 0.5, p[1] + 0.5], [p[0] + 0.5, p[1] + 0.5]);
        wall(t, a, b, 1.0, [lo, lo], [hi, hi]);
    }
    println!("roads over roads: {} pieces below, {} above", lifts[0].sheets, lifts[1].sheets);
    (sum, lifts)
}

/// Looks for what a driver would call a broken bridge: a road that leans or sags because of another one beside it (more than 0.35 m at its edge), and
/// a road that goes over or under another one without room for a car. Prints the worst and gives how many of each.
pub fn check(net: &Net, lifts: &[Lift; 2]) -> [usize; 2] {
    let mut lean: Vec<(f64, P)> = vec![];
    for l in lifts { for s in &l.steps {
        let (m, d, z) = (mix(s.a, s.b, 0.5), dist(s.a, s.b).max(1e-6), (s.za + s.zb) / 2.0);
        for side in [-0.9, 0.0, 0.9] {
            let p = [m[0] - (s.b[1] - s.a[1]) / d * s.half * side, m[1] + (s.b[0] - s.a[0]) / d * s.half * side];
            let off = (l.at(p, z) - z).abs();
            if off > 0.35 { lean.push((off, m)); break }
        }
    } }
    let mut tight: Vec<(f64, P)> = vec![];
    for (a, b, t) in crossings(net) {
        let high = |s: [usize; 2], t: f64| { let l = &net.roads[s[0]]; net.up[l[s[1] - 1]] * (1.0 - t) + net.up[l[s[1]]] * t };
        let gap = (high(a, t[0]) - high(b, t[1])).abs();
        if gap > SAME && gap < 4.4 { tight.push((gap, mix(net.p[net.roads[a[0]][a[1] - 1]], net.p[net.roads[a[0]][a[1]]], t[0]))) }
    }
    lean.sort_by(|a, b| b.0.total_cmp(&a.0));
    tight.sort_by(|a, b| a.0.total_cmp(&b.0));
    let show = |l: &[(f64, P)]| l.iter().take(12).map(|(v, p)| format!(" {v:.1} m at {:.0} {:.0}", p[0], p[1])).collect::<Vec<_>>().join(",");
    println!("bridges: {} of {} steps lean{}; {} crossings too low{}", lean.len(), lifts[0].steps.len() + lifts[1].steps.len(), show(&lean), tight.len(), show(&tight));
    [lean.len(), tight.len()]
}

/// Cuts what lies in the open part of an underpass out of a shape.
pub fn open_cut(plan: &Plan, lo: P, hi: P) -> geo::MultiPolygon<f64> {
    let down = plan.down.within(lo, hi);
    if down.0.is_empty() { return down }
    down.difference(&plan.roofed.within(lo, hi))
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Roads as (level, width, corners), cut into steps of 5 m. Corners at the same spot are one point.
    fn town(ways: &[(i32, f64, &[P])]) -> (Vec<Road>, Net) {
        let (mut p, mut roads, mut lines): (Vec<P>, Vec<Road>, Vec<Vec<usize>>) = (vec![], vec![], vec![]);
        for (level, width, c) in ways {
            let mut l = vec![];
            for s in c.windows(2) {
                let n = (dist(s[0], s[1]) / 5.0).ceil() as usize;
                for k in 0..=n {
                    let q = mix(s[0], s[1], k as f64 / n as f64);
                    let i = p.iter().position(|o| dist(*o, q) < 0.01).unwrap_or_else(|| { p.push(q); p.len() - 1 });
                    if l.last() != Some(&i) { l.push(i) }
                }
            }
            lines.push(l);
            roads.push(Road { id: 0, nodes: vec![], kind: "primary".into(), name: String::new(), sign: String::new(), width: *width, lanes: 2, dir: 0, level: *level, setts: false, ramp: false });
        }
        let n = p.len();
        (roads, Net { p, z: vec![0.0; n], roads: lines, up: vec![0.0; n] })
    }
    fn lift(roads: &[Road], net: &mut Net) -> Lift {
        net.up = heights(roads, net);
        let steps = net.roads.iter().enumerate().flat_map(|(r, l)| l.windows(2).map(move |s| (r, s[0], s[1]))).filter(|(_, a, b)| net.up[*a] + net.up[*b] > 0.0)
            .map(|(r, a, b)| Step { a: net.p[a], b: net.p[b], za: net.up[a], zb: net.up[b], half: roads[r].width / 2.0, road: r, ends: [a, b] }).collect();
        Lift::new(steps)
    }
    fn up(net: &Net, p: P) -> f64 { let i = (0..net.p.len()).min_by(|a, b| dist(net.p[*a], p).total_cmp(&dist(net.p[*b], p))).unwrap(); net.up[i] }
    /// The heights of all roads at a spot, the lowest first.
    fn roads_at(l: &Lift, p: P) -> Vec<f64> {
        let mut z: Vec<f64> = (0..l.sheets).filter(|s| l.others(p, usize::MAX).count() > 0 && l.around(p).any(|i| l.sheet[i] == *s && l.steps[i].at(p).0 < l.steps[i].half)).map(|s| l.on(p, s)).collect();
        z.sort_by(f64::total_cmp);
        z
    }

    #[test]
    fn a_ramp_stays_on_the_bridge_until_it_is_beside_it() {
        let (roads, mut net) = town(&[(1, 10.0, &[[0.0, 0.0], [60.0, 0.0], [300.0, 0.0]]), (0, 5.0, &[[60.0, 0.0], [120.0, 9.0], [260.0, 12.0]]), (0, 10.0, &[[-150.0, 0.0], [0.0, 0.0]])]);
        let l = lift(&roads, &mut net);
        // At x 90 the ramp still lies on the bridge, at 150 it is beside it and more than 3 m down.
        assert!((up(&net, [90.0, 4.5]) - 6.0).abs() < 0.3, "{}", up(&net, [90.0, 4.5]));
        assert!(up(&net, [150.0, 9.6]) < 3.0);
        let bridge = roads_at(&l, [150.0, 4.6]);
        assert!(bridge.len() == 1 && (bridge[0] - 6.0).abs() < 0.15, "the edge of the bridge hangs down to the ramp: {bridge:?}");
        let (z, ramp) = (up(&net, [150.0, 9.6]), roads_at(&l, [150.0, 7.6]));
        assert!(ramp.len() == 1 && (ramp[0] - z).abs() < 0.3, "the edge of the ramp is pulled up to the bridge: {ramp:?}, {z}");
    }

    #[test]
    fn a_bridge_over_a_bridge_clears_it() {
        let (roads, mut net) = town(&[(1, 10.0, &[[-100.0, 0.0], [100.0, 0.0]]), (2, 8.0, &[[0.0, -60.0], [0.0, 57.0]]), (0, 8.0, &[[0.0, -300.0], [0.0, -60.0]]), (0, 8.0, &[[0.0, 57.0], [0.0, 300.0]]), (0, 6.0, &[[42.5, -100.0], [42.5, 100.0]])]);
        let l = lift(&roads, &mut net);
        for p in [[0.0, 0.0], [3.0, 4.0], [-3.0, -4.0]] {
            let z = roads_at(&l, p);
            assert!(z.len() == 2 && (z[0] - 6.0).abs() < 0.1 && z[1] > 10.8, "{p:?}: {z:?}");
        }
        // A road that only crosses the ground needs one level, and the ground stays where it is.
        assert!((up(&net, [40.0, 0.0]) - 6.0).abs() < 0.1);
        assert_eq!(up(&net, [42.5, 0.0]), 0.0);
    }
}
