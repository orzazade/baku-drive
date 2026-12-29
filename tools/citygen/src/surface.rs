//! The skin of the city. Every spot on the ground is exactly one thing: road, pavement, grass or bare ground. They are cut out of
//! each other in blocks of 20 m, so nothing lies on top of something else and nothing flickers.
use crate::ground::{Ground, CELL};
use crate::level;
use crate::mesh::Mesh;
use crate::osm::{self, P};
use crate::{drape, drape_by, Tiles, TILE, COBBLES, GRASS, GROUND, KERBS, PAVES_AT, ROADS, WATER};
use geo::{unary_union, Area, BooleanOps, Coord, LineString, MultiPolygon, Polygon};
use std::collections::HashMap;

pub const KERB: f64 = 0.12;
const CELLS: usize = 5;
const BLOCK: f64 = CELLS as f64 * CELL;

pub fn poly(outer: &[P], holes: &[Vec<P>]) -> Polygon<f64> {
    let ring = |r: &[P], left: bool| {
        let mut c: Vec<Coord<f64>> = r.iter().map(|p| Coord { x: p[0], y: p[1] }).collect();
        if (osm::area(r) > 0.0) != left { c.reverse() }
        LineString::new(c)
    };
    Polygon::new(ring(outer, true), holes.iter().map(|h| ring(h, false)).collect())
}
/// Back to our own shape: outer line first, then the holes, without the doubled last point.
pub fn rings(p: &Polygon<f64>) -> Vec<Vec<P>> {
    std::iter::once(p.exterior()).chain(p.interiors()).map(|r| r.0[..r.0.len().saturating_sub(1)].iter().map(|c| [c.x, c.y]).collect()).collect()
}

/// Shapes, findable by the block they touch.
#[derive(Default)]
pub struct Layer { shapes: Vec<Polygon<f64>>, kinds: Vec<u8>, at: HashMap<(i64, i64), Vec<u32>> }
impl Layer {
    pub fn add(&mut self, s: Polygon<f64>) { self.add_kind(s, 0) }
    /// Corners of the shapes of one kind.
    pub fn corners(&self, kind: usize) -> Vec<P> { self.shapes.iter().zip(&self.kinds).filter(|x| *x.1 as usize == kind).flat_map(|x| x.0.exterior().0.iter().map(|c| [c.x, c.y])).collect() }
    /// The same with a kind: which paving it has.
    pub fn add_kind(&mut self, s: Polygon<f64>, kind: usize) {
        let r: Vec<P> = s.exterior().0.iter().map(|c| [c.x, c.y]).collect();
        if r.len() < 4 { return }
        let (lo, hi) = osm::ends(&r);
        let k = |p: P| ((p[0] / BLOCK).floor() as i64, (p[1] / BLOCK).floor() as i64);
        let ((x0, y0), (x1, y1)) = (k(lo), k(hi));
        for x in x0..=x1 { for y in y0..=y1 { self.at.entry((x, y)).or_default().push(self.shapes.len() as u32) } }
        self.shapes.push(s);
        self.kinds.push(kind as u8);
    }
    pub fn len(&self) -> usize { self.shapes.len() }
    /// All its shapes but those in `leave`, by their place in the row.
    pub fn without(&self, leave: std::ops::Range<usize>) -> Layer {
        let mut out = Layer::default();
        for (i, (s, k)) in self.shapes.iter().zip(&self.kinds).enumerate() { if !leave.contains(&i) { out.add_kind(s.clone(), *k as usize) } }
        out
    }
    /// The kinds that lie at a spot.
    pub fn kinds_at(&self, p: P) -> Vec<u8> { self.ids(p, p).into_iter().filter(|i| { let r = rings(&self.shapes[*i as usize]); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) }).map(|i| self.kinds[i as usize]).collect() }
    /// Where a photograph shows the paving of a plaza, it holds for everything that crosses the plaza, whatever we guessed for the way or the street: each shape is cut
    /// at its edge and the part inside gets its kind. `keep`: the plazas themselves. Gives how many shapes were cut.
    pub fn settle(&mut self, plazas: &[(Vec<P>, usize)], keep: std::ops::Range<usize>) -> usize {
        let old = std::mem::take(self);
        let plazas: Vec<_> = plazas.iter().map(|q| (osm::ends(&q.0), MultiPolygon(vec![poly(&q.0, &[])]), q.1)).collect();
        let mut cut = 0;
        for (i, (s, k)) in old.shapes.into_iter().zip(old.kinds).enumerate() {
            let k = k as usize;
            let (lo, hi) = osm::ends(&s.exterior().0.iter().map(|c| [c.x, c.y]).collect::<Vec<P>>());
            let on: Vec<_> = plazas.iter().filter(|q| !keep.contains(&i) && q.2 != k && (0..2).all(|a| q.0.0[a] < hi[a] && lo[a] < q.0.1[a])).collect();
            if on.is_empty() { self.add_kind(s, k); continue }
            let mut left = MultiPolygon(vec![s]);
            cut += 1;
            for q in on {
                for one in left.intersection(&q.1) { self.add_kind(one, q.2) }
                left = left.difference(&q.1);
            }
            for one in left { self.add_kind(one, k) }
        }
        cut
    }
    /// All shapes that may touch the box between two corners.
    pub fn near(&self, lo: P, hi: P) -> Vec<&Polygon<f64>> { self.ids(lo, hi).into_iter().map(|i| &self.shapes[i as usize]).collect() }
    fn ids(&self, lo: P, hi: P) -> Vec<u32> {
        let k = |v: f64| (v / BLOCK).floor() as i64;
        let mut ids: Vec<u32> = (k(lo[0])..=k(hi[0])).flat_map(|x| (k(lo[1])..=k(hi[1])).map(move |y| (x, y))).filter_map(|c| self.at.get(&c)).flatten().copied().collect();
        ids.sort_unstable();
        ids.dedup();
        ids
    }
    /// All shapes of one kind.
    pub fn of(&self, kind: usize) -> Vec<&Polygon<f64>> { self.shapes.iter().zip(&self.kinds).filter(|x| *x.1 as usize == kind).map(|x| x.0).collect() }
    /// Cuts a shape into its kinds. Where kinds lie over each other, the lowest number wins; what belongs to none goes to the last.
    fn split(&self, shape: MultiPolygon<f64>, lo: P, hi: P) -> Vec<(usize, MultiPolygon<f64>)> {
        let ids = self.ids(lo, hi);
        let mut kinds: Vec<u8> = ids.iter().map(|i| self.kinds[*i as usize]).collect();
        kinds.sort_unstable();
        kinds.dedup();
        let Some(last) = kinds.pop() else { return if shape.0.is_empty() { vec![] } else { vec![(0, shape)] } };
        let (mut rest, mut out) = (shape, vec![]);
        for k in kinds {
            let mine = unary_union(ids.iter().filter(|i| self.kinds[**i as usize] == k).map(|i| &self.shapes[*i as usize]).collect::<Vec<_>>());
            out.push((k as usize, rest.intersection(&mine)));
            rest = rest.difference(&mine);
        }
        out.push((last as usize, rest));
        out
    }
    pub fn within(&self, lo: P, hi: P) -> MultiPolygon<f64> { unary_union(self.near(lo, hi)) }
}

/// How far the water of a closed pool lies below its edge, metres.
const POOL: f64 = 0.15;
/// How far below the sea the ground lies in front of a quay, metres. `SeaWall` reaches 2 m below it.
const SUNK: f64 = 1.5;

#[derive(Default)]
/// `corner`: where streets meet.
/// `path` is paved like `pave` but flat, without a kerb.
pub struct Skin {
    /// Of `path` only the ways themselves, without what is paved between the lawns of a park: there lamps, benches and trees may stand.
    pub stroll: Layer, pub road: Layer, pub pave: Layer, pub grass: Layer, pub house: Layer, pub path: Layer, pub water: Layer, pub corner: Layer,
    /// Closed pools whose edge, floor and islands belong to a model: here only their water, `POOL` below the ground round them.
    pub basin: Layer,
    /// The water side of a quay: the ground lies under the sea there, right from the wall.
    pub quay: Layer,
    /// Strips of grass or earth cut out of the pavement.
    pub bed: Layer,
    /// Asphalt that is no street: aprons, runways and car parks.
    pub open: Layer }

pub fn triangles(p: &Polygon<f64>) -> Vec<[P; 3]> {
    let r = rings(p);
    let flat: Vec<f64> = r.iter().flatten().flatten().copied().collect();
    let (mut holes, mut n) = (vec![], 0);
    for x in &r[..r.len() - 1] { n += x.len(); holes.push(n) }
    let at = |i: usize| [flat[2 * i], flat[2 * i + 1]];
    earcutr::earcut(&flat, &holes, 2).unwrap_or_default().chunks(3).map(|c| {
        let mut t = [at(c[0]), at(c[1]), at(c[2])];
        if osm::area(&t) < 0.0 { t.swap(1, 2) }
        t
    }).collect()
}

/// Without cracks and crumbs nobody sees: they come from edges that lie on each other to a millimetre, and hundreds of them in a square cost minutes.
fn whole(shape: &MultiPolygon<f64>) -> Vec<Polygon<f64>> {
    shape.iter().filter(|p| p.unsigned_area() > 0.001).map(|p| Polygon::new(p.exterior().clone(), p.interiors().iter().filter(|r| Polygon::new((*r).clone(), vec![]).unsigned_area() > 0.002).cloned().collect())).collect()
}

/// The step down from the pavement, along its edge.
fn kerb(m: &mut Mesh, g: &Ground, p: &Polygon<f64>, lo: P, hi: P) {
    for (k, r) in rings(p).iter().enumerate() {
        let along = (osm::area(r) > 0.0) == (k == 0);
        for i in 0..r.len() {
            let (mut a, mut b) = (r[i], r[(i + 1) % r.len()]);
            // The edge of the block is not an edge of the pavement.
            if (0..2).any(|c| [lo[c], hi[c]].iter().any(|e| (a[c] - e).abs() < 1e-4 && (b[c] - e).abs() < 1e-4)) { continue }
            if !along { std::mem::swap(&mut a, &mut b) }
            let n = ((b[0] - a[0]).hypot(b[1] - a[1]) / 2.0).ceil().max(1.0);
            for s in 0..n as usize {
                let q = |t: f64| [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
                let (u, v) = (q(s as f64 / n), q((s + 1) as f64 / n));
                let (zu, zv) = (g.at(u), g.at(v));
                m.tri([u[0], u[1], zu - 0.1], [v[0], v[1], zv - 0.1], [v[0], v[1], zv + KERB]);
                m.tri([u[0], u[1], zu - 0.1], [v[0], v[1], zv + KERB], [u[0], u[1], zu + KERB]);
            }
        }
    }
}

/// Lays the whole surface. Gives the square metres of road, pavement with paths, grass, bare ground, water and holes
/// for underpasses.
pub fn lay(t: &mut Tiles, g: &Ground, s: &Skin, plan: &level::Plan) -> [f64; 6] {
    let (mut strips, tall) = (t.strips(), (TILE / BLOCK) as usize);
    let sums: Vec<[f64; 6]> = std::thread::scope(|on| {
        let all: Vec<_> = strips.iter_mut().enumerate().map(|(r, t)| on.spawn(move || lay_rows(t, g, s, plan, r * tall..(r + 1) * tall))).collect();
        all.into_iter().map(|x| x.join().expect("a row of tiles")).collect()
    });
    t.join(strips);
    std::array::from_fn(|k| sums.iter().map(|s| s[k]).sum())
}

fn lay_rows(t: &mut Tiles, g: &Ground, s: &Skin, plan: &level::Plan, rows: std::ops::Range<usize>) -> [f64; 6] {
    let mut sum = [0.0; 6];
    for bj in rows { for bi in 0..(g.nx - 1) / CELLS {
        let lo = [g.x0 + (bi * CELLS) as f64 * CELL, g.y0 + (bj * CELLS) as f64 * CELL];
        let hi = [lo[0] + BLOCK, lo[1] + BLOCK];
        let middle = [lo[0] + BLOCK / 2.0, lo[1] + BLOCK / 2.0];
        // A square of 500 m the map does not have.
        if !g.region.has(middle) { continue }
        let rect = MultiPolygon::new(vec![poly(&[lo, [hi[0], lo[1]], hi, [lo[0], hi[1]]], &[])]);
        let (road, pave, grass, path, water) = (s.road.within(lo, hi), s.pave.within(lo, hi), s.grass.within(lo, hi), s.path.within(lo, hi), s.water.within(lo, hi));
        let hole = level::open_cut(plan, lo, hi).intersection(&rect);
        let basin = s.basin.within(lo, hi).intersection(&rect);
        let quay = s.quay.within(lo, hi).intersection(&rect);
        if [&hole, &road, &pave, &grass, &path, &water, &basin, &quay].iter().all(|l| l.0.is_empty()) {
            sum[3] += BLOCK * BLOCK;
            let m = t.of(middle, GROUND);
            let first = m.v.len() as u32;
            for j in 0..=CELLS { for i in 0..=CELLS {
                let (a, b) = (bi * CELLS + i, bj * CELLS + j);
                let p = [g.x0 + a as f64 * CELL, g.y0 + b as f64 * CELL];
                m.point([p[0], p[1], g.z[b * g.nx + a] as f64], g.normal(p));
            } }
            let w = CELLS as u32 + 1;
            for j in 0..CELLS as u32 { for i in 0..CELLS as u32 {
                let k = first + j * w + i;
                m.i.extend([k, k + 1, k + w + 1, k, k + w + 1, k + w]);
            } }
            continue;
        }
        sum[5] += hole.unsigned_area();
        let rect = if hole.0.is_empty() { rect } else { rect.difference(&hole) };
        let rect = if basin.0.is_empty() { rect } else { rect.difference(&basin) };
        let road = road.intersection(&rect);
        let mut pave = pave.intersection(&rect).difference(&road);
        if !pave.0.is_empty() { pave = pave.difference(&s.house.within(lo, hi)).difference(&s.bed.within(lo, hi)) }
        let hard = road.union(&pave);
        let water = water.intersection(&rect).difference(&hard);
        let path = path.intersection(&rect).difference(&hard).difference(&water);
        let hard = hard.union(&water).union(&path);
        let grass = grass.intersection(&rect).difference(&hard);
        let bare = rect.difference(&hard).difference(&grass);
        let (bare, sunk) = if quay.0.is_empty() { (bare, quay) } else { (bare.difference(&quay), bare.intersection(&quay)) };
        sum[3] += sunk.unsigned_area();
        for c in sunk.0.iter().flat_map(triangles) { drape_by(t.of(middle, GROUND), g, &c, &|p| (g.sea_level - SUNK - g.at(p)).min(0.0), false) }
        let mut parts: Vec<(usize, MultiPolygon<f64>, usize, f64)> = vec![(2, grass, GRASS, 0.0), (3, bare, GROUND, 0.0), (4, water, WATER, 0.0), (4, basin, WATER, -POOL)];
        for (k, x) in s.road.split(road, lo, hi) { parts.push((0, x, [ROADS, COBBLES][k], 0.0)) }
        for (k, x) in s.pave.split(pave, lo, hi) { parts.push((1, x, PAVES_AT + k, KERB)) }
        for (k, x) in s.path.split(path, lo, hi) { parts.push((1, x, PAVES_AT + k, 0.0)) }
        for (k, shape, kind, up) in &parts {
            sum[*k] += shape.unsigned_area();
            for p in &whole(shape) {
                let m = t.of(middle, *kind);
                for c in triangles(p) { drape(m, g, &c, *up) }
                if *up > 0.0 { kerb(t.of(middle, KERBS), g, p, lo, hi) }
            }
        }
    } }
    sum
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cracks_are_closed_and_real_holes_stay() {
        let sq = |x: f64, d: f64| vec![[x, 1.0], [x + d, 1.0], [x + d, 1.0 + d], [x, 1.0 + d]];
        let all = MultiPolygon::new(vec![poly(&sq(0.0, 10.0), &[sq(2.0, 0.01), sq(4.0, 1.0)].map(|r| r.iter().map(|p| [p[0], p[1] + 2.0]).collect())), poly(&sq(20.0, 0.01), &[])]);
        let w = whole(&all);
        assert_eq!((w.len(), w[0].interiors().len()), (1, 1));
    }
    #[test]
    fn a_way_across_a_plaza_is_paved_like_the_plaza() {
        let mut l = Layer::default();
        l.add_kind(poly(&[[-30.0, -1.0], [30.0, -1.0], [30.0, 1.0], [-30.0, 1.0]], &[]), 0);
        l.add_kind(poly(&[[-90.0, -1.0], [-80.0, -1.0], [-80.0, 1.0], [-90.0, 1.0]], &[]), 0);
        let square = vec![[-10.0, -10.0], [10.0, -10.0], [10.0, 10.0], [-10.0, 10.0]];
        assert_eq!(l.settle(&[(square, 2)], 0..0), 1);
        let kinds = |p: P| l.shapes.iter().zip(&l.kinds).filter(|x| osm::inside(p, &rings(x.0)[0])).map(|x| *x.1).collect::<Vec<_>>();
        assert_eq!((kinds([0.0, 0.0]), kinds([-9.0, 0.5]), kinds([-12.0, 0.0]), kinds([20.0, 0.0]), kinds([-85.0, 0.0])), (vec![2], vec![2], vec![0], vec![0], vec![0]));
        // The plaza itself is left as it is.
        let mut l = Layer::default();
        l.add_kind(poly(&[[0.0, 0.0], [5.0, 0.0], [5.0, 5.0], [0.0, 5.0]], &[]), 0);
        assert_eq!((l.settle(&[(vec![[0.0, 0.0], [5.0, 0.0], [5.0, 5.0], [0.0, 5.0]], 2)], 0..1), l.kinds[0]), (0, 0));
    }
}
