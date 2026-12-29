//! The ground: a square net of heights, smooth under the roads, with the sea cut out.
use std::collections::HashMap;
use crate::osm::{Frame, P};
pub use crate::region::Region;
use crate::{dist, mix};
use std::collections::VecDeque;

pub const CELL: f64 = 4.0;

pub struct Ground {
    pub nx: usize,
    pub ny: usize,
    pub x0: f64,
    pub y0: f64,
    pub z: Vec<f32>,
    pub sea: Vec<bool>,
    pub sea_level: f64,
    pub region: Region,
}

/// Points of the net to a side of a tile.
const PER: usize = (crate::TILE / CELL) as usize;

/// Heights from north to south, `wide` in a row, the first at `west` degrees.
#[derive(Clone)]
pub struct Dem { data: Vec<f64>, wide: usize, west: f64 }
impl Dem {
    /// One file for each degree, side by side from west to east. Neighbours share a column of points: that is how the order is proven.
    pub fn read(paths: &[&str]) -> Self {
        let mut all = paths.iter().map(|p| Dem::one(p));
        let first = all.next().expect("a height file");
        all.fold(first, Dem::beside)
    }
    fn beside(self, east: Dem) -> Self {
        let (a, b) = (self.wide, east.wide);
        assert!(self.data.chunks(a).zip(east.data.chunks(b)).all(|(x, y)| x[a - 1] == y[0]), "the height files do not lie side by side");
        Dem { data: self.data.chunks(a).zip(east.data.chunks(b)).flat_map(|(x, y)| x.iter().chain(&y[1..]).copied()).collect(), wide: a + b - 1, west: self.west }
    }
    fn one(path: &str) -> Self {
        let mut d = tiff::decoder::Decoder::new(std::fs::File::open(path).expect("open height file")).expect("height file");
        let (w, h) = d.dimensions().unwrap();
        assert_eq!((w, h), (3601, 3601), "expected a one degree SRTM tile");
        let tiff::decoder::DecodingResult::I16(v) = d.read_image().expect("read heights") else { panic!("expected whole metres") };
        // `srtm-30m-n40e049.tif`: the name says where it lies.
        let west = path.rsplit('e').next().and_then(|t| t.trim_end_matches(".tif").parse().ok()).expect("a height file with its degree in its name");
        Dem { data: v.into_iter().map(|x| x as f64).collect(), wide: w as usize, west }
    }
    /// Radar sees roofs. Taking the lowest and then the highest of each 3 x 3 patch removes bumps narrower than about 90 m.
    fn without_roofs(&mut self, r0: usize, r1: usize, c0: usize, c1: usize) {
        for lowest in [true, false] {
            let old = self.data.clone();
            for r in r0..r1 { for c in c0..c1 {
                let mut best = old[r * self.wide + c];
                for i in r - 1..=r + 1 { for j in c - 1..=c + 1 {
                    let v = old[i * self.wide + j];
                    best = if lowest { best.min(v) } else { best.max(v) };
                } }
                self.data[r * self.wide + c] = best;
            } }
        }
    }
    fn rc(&self, lat: f64, lon: f64) -> (f64, f64) { ((lat.floor() + 1.0 - lat) * 3600.0, (lon - self.west) * 3600.0) }
    fn at(&self, lat: f64, lon: f64) -> f64 {
        let (r, c) = self.rc(lat, lon);
        let (i, j) = (r as usize, c as usize);
        let (u, v) = (r - i as f64, c - j as f64);
        let g = |a: usize, b: usize| self.data[a * self.wide + b];
        g(i, j) * (1.0 - u) * (1.0 - v) + g(i + 1, j) * u * (1.0 - v) + g(i, j + 1) * (1.0 - u) * v + g(i + 1, j + 1) * u * v
    }
}

pub fn blur(z: &mut Vec<f32>, nx: usize, ny: usize, r: usize) {
    // Three box passes come close to a soft round blur.
    for _ in 0..3 {
        for (count, len, step, jump) in [(ny, nx, 1, nx), (nx, ny, nx, 1)] {
            let old = z.clone();
            for k in 0..count {
                let at = |i: isize| old[k * jump + i.clamp(0, len as isize - 1) as usize * step] as f64;
                let mut sum: f64 = (-(r as isize)..=r as isize).map(at).sum();
                for i in 0..len {
                    z[k * jump + i * step] = (sum / (2 * r + 1) as f64) as f32;
                    sum += at((i + r + 1) as isize) - at(i as isize - r as isize);
                }
            }
        }
    }
}

/// The land around the city, only to be seen from far: a net of 50 m that begins right at the edge of the map and goes some 11 km each way, and 3 km around the
/// strips, then a coarser one to 30 km. The edge of the map lies on this net. There each square gets a corner at every point of the fine ground, with its
/// height: so nothing gapes between the two, and under the map there is nothing that could show through.
pub fn far(f: &Frame, dem: &Dem, g: &Ground) -> crate::mesh::Mesh {
    const SMOOTH: f64 = 60.0;
    const STEP: f64 = 50.0;
    let end = dem.west + (dem.wide - 1) as f64 / 3600.0 - 0.0005;
    let height = |p: P| {
        let (away, edge) = g.region.edge(p);
        if away == 0.0 || dist(p, edge) < 1e-6 { return g.at(p) }
        let (lat, lon) = f.to_deg(p);
        // The mean of nine spots around it: the height file also holds single houses and sheds, and far away they looked like a net of bumps.
        let land = [-SMOOTH, 0.0, SMOOTH].iter().flat_map(|a| [-SMOOTH, 0.0, SMOOTH].map(|b| (*a, b))).map(|(a, b)| dem.at(lat + a / 111_041.76, (lon + b / 84_931.25).min(end))).sum::<f64>() / 9.0;
        let land = if land < g.sea_level + 0.9 { g.sea_level - 5.0 } else { land };
        let k = (away / 400.0).min(1.0);
        g.at(edge) * (1.0 - k) + land * k
    };
    // Where the finer net lies. The coarser one begins 200 m inside it.
    let strip = g.region.strips().map(|(a, b)| (a.map(|v| ((v - 3000.0) / 400.0).floor() * 400.0), b.map(|v| ((v + 3000.0) / 400.0).ceil() * 400.0)));
    let fine = |p: P, less: f64| p[0].abs().max(p[1].abs()) <= 11_000.0 - less || strip.is_some_and(|(lo, hi)| p[0] >= lo[0] + less && p[1] >= lo[1] + less && p[0] <= hi[0] - less && p[1] <= hi[1] - less);
    let mut m = crate::mesh::Mesh::default();
    for (step, n, low) in [(STEP, 640, 0.0), (400.0, 75, 3.0)] {
        for j in -n..n { for i in -n..n {
            let q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)].map(|(i, j)| [i as f64 * step, j as f64 * step]);
            // Not where the city or the finer net lies already.
            if step == STEP { if !q.iter().all(|p| fine(*p, 0.0)) || g.region.has(mix(q[0], q[2], 0.5)) { continue } } else if q.iter().all(|p| fine(*p, 200.0)) { continue }
            let mut ring: Vec<P> = vec![];
            for k in 0..4 {
                let (a, b) = (q[k], q[(k + 1) % 4]);
                ring.push(a);
                // A side that lies on the edge of the map: the map begins right behind it.
                let (mid, d) = (mix(a, b, 0.5), dist(a, b));
                if step == STEP && g.region.has([mid[0] + (b[1] - a[1]) / d, mid[1] - (b[0] - a[0]) / d]) {
                    let axis = if a[0] == b[0] { 1 } else { 0 };
                    let from = [g.x0, g.y0][axis];
                    let (lo, hi) = (a[axis].min(b[axis]), a[axis].max(b[axis]));
                    let mut on: Vec<f64> = (((lo - from) / CELL).floor() as i64..=((hi - from) / CELL).ceil() as i64).map(|c| from + c as f64 * CELL).filter(|v| *v > lo + 1e-6 && *v < hi - 1e-6).collect();
                    if a[axis] > b[axis] { on.reverse() }
                    ring.extend(on.into_iter().map(|v| if axis == 0 { [v, a[1]] } else { [a[0], v] }));
                }
            }
            let first = m.v.len() as u32;
            // A fan around the middle where the square has more than its four corners.
            if ring.len() > 4 { ring.insert(0, mix(q[0], q[2], 0.5)) }
            for p in &ring {
                let (sx, sy) = ((height([p[0] + step, p[1]]) - height([p[0] - step, p[1]])) / (2.0 * step), (height([p[0], p[1] + step]) - height([p[0], p[1] - step])) / (2.0 * step));
                let l = (sx * sx + sy * sy + 1.0).sqrt();
                m.point([p[0], p[1], height(*p) - low], [-sx / l, -sy / l, 1.0 / l]);
            }
            let n = ring.len() as u32;
            if n == 4 { m.i.extend([0, 1, 2, 0, 2, 3].map(|k| first + k)) } else { for k in 1..n { m.i.extend([first, first + k, first + k % (n - 1) + 1]) } }
        } }
    }
    m
}

impl Ground {
    /// The far corner.
    pub fn end(&self) -> P { [self.x0 + (self.nx - 1) as f64 * CELL, self.y0 + (self.ny - 1) as f64 * CELL] }
    /// On the map, and at least `gap` from its edge.
    pub fn holds(&self, p: P, gap: f64) -> bool { self.region.holds(p, gap) }
    /// Whole tiles, with at least 60 m of ground past the last road. They lie on the net of the first map, whose corner was at -2000, -1750.
    pub fn tiles(f: &Frame, more: &[(usize, i64, i64)]) -> Region {
        let first = |v: f64, corner: f64| ((v - 60.0 - corner) / crate::TILE).floor() * crate::TILE + corner;
        let (x0, y0) = (first(f.lo[0], -2000.0), first(f.lo[1], -1750.0));
        let tiles = |from: f64, to: f64| ((to + 60.0 - from) / crate::TILE).ceil() as usize;
        Region::new(x0, y0, tiles(x0, f.hi[0]), tiles(y0, f.hi[1]), more)
    }
    /// The first box is made alone, as if there were nothing else: so a strip that is added to the map changes nothing in it.
    pub fn build(f: &Frame, dem: &Dem, region: &Region, coast: &[Vec<P>], sea_seed: P, wide: &[(i64, &[P])], fields: &[Vec<P>]) -> Self {
        let (cols, rows) = region.first();
        let mut g = Ground::land_of(f, dem, Region::new(region.first_west(), region.south, cols, rows, &[]), wide);
        g.fill_sea(coast, sea_seed);
        let mut deep: Vec<f32> = (0..g.z.len()).filter(|i| g.sea[*i]).map(|i| g.z[i]).collect();
        deep.sort_by(f32::total_cmp);
        g.sea_level = deep[deep.len() / 2] as f64;
        blur(&mut g.z, g.nx, g.ny, 7);
        for i in 0..g.z.len() {
            g.z[i] = if g.sea[i] { g.sea_level as f32 - 4.0 } else { g.z[i].max(g.sea_level as f32 + 1.5) };
        }
        if region.plain() { return g }
        g.widen(f, dem, region, wide, fields)
    }
    fn land_of(f: &Frame, dem: &Dem, region: Region, wide: &[(i64, &[P])]) -> Self {
        let (x0, y0, nx, ny) = (region.west, region.south, region.cols * PER + 1, region.rows * PER + 1);
        let mut dem = dem.clone();
        let (a, b) = (f.to_deg([x0, y0]), f.to_deg([x0 + (nx - 1) as f64 * CELL, y0 + (ny - 1) as f64 * CELL]));
        let ((r1, c0), (r0, c1)) = (dem.rc(a.0, a.1), dem.rc(b.0, b.1));
        dem.without_roofs(r0 as usize - 4, r1 as usize + 5, c0 as usize - 4, c1 as usize + 5);
        let mut z = vec![0f32; nx * ny];
        for j in 0..ny { for i in 0..nx {
            let (lat, lon) = f.to_deg([x0 + i as f64 * CELL, y0 + j as f64 * CELL]);
            z[j * nx + i] = dem.at(lat, lon) as f32;
        } }
        let mut g = Ground { nx, ny, x0, y0, z, sea: vec![false; nx * ny], sea_level: 0.0, region };
        g.under_wide_roofs(wide);
        g
    }
    /// Puts the strips beside the first box. Its ground stays as it is, theirs goes over into it within 300 m, so there is no step.
    fn widen(self, f: &Frame, dem: &Dem, region: &Region, wide: &[(i64, &[P])], fields: &[Vec<P>]) -> Self {
        const OVER: f64 = 300.0;
        let end = self.end();
        let beyond: Vec<(i64, &[P])> = wide.iter().filter(|(_, r)| r.iter().any(|p| p[0] < self.x0 || p[0] > end[0] || p[1] > end[1])).copied().collect();
        let mut g = Ground::land_of(f, dem, region.clone(), &beyond);
        g.sea_level = self.sea_level;
        blur(&mut g.z, g.nx, g.ny, 7);
        g.calm(fields);
        for v in &mut g.z { *v = v.max(g.sea_level as f32 + 1.5) }
        let raw = g.z.clone();
        let left = ((self.x0 - g.x0) / CELL).round() as usize;
        for j in 0..g.ny { for i in 0..g.nx {
            // The nearest point of the old box, counted from its own corner and from that of the whole map.
            let (a, b) = (i.saturating_sub(left).min(self.nx - 1), j.min(self.ny - 1));
            let (old, near) = (self.z[b * self.nx + a], a + left);
            let k = j * g.nx + i;
            if (near, b) == (i, j) { g.z[k] = old; g.sea[k] = self.sea[b * self.nx + a]; continue }
            let t = (1.0 - (i as f64 - near as f64).hypot((j - b) as f64) * CELL / OVER).max(0.0);
            // Beside the sea of the old box the new ground does not go down with it.
            if !self.sea[b * self.nx + a] { g.z[k] += ((old - raw[b * g.nx + near]) as f64 * t * t * (3.0 - 2.0 * t)) as f32 }
        } }
        g
    }
    /// Runways, taxiways and aprons are levelled ground: under them, and 60 m around, only the long waves of the land stay.
    fn calm(&mut self, fields: &[Vec<P>]) {
        const FADE: f64 = 60.0;
        const FAR: usize = 22;
        let Some((lo, hi)) = fields.iter().map(|r| crate::osm::ends(r)).reduce(|a, b| ([a.0[0].min(b.0[0]), a.0[1].min(b.0[1])], [a.1[0].max(b.1[0]), a.1[1].max(b.1[1])])) else { return };
        let far = FAR as f64 * CELL * 3.0 + FADE;
        let (i0, i1) = (self.span(lo[0] - far, self.x0, self.nx), self.span(hi[0] + far, self.x0, self.nx));
        let (j0, j1) = (self.span(lo[1] - far, self.y0, self.ny), self.span(hi[1] + far, self.y0, self.ny));
        let (w, h) = (i1 - i0 + 1, j1 - j0 + 1);
        let mut soft: Vec<f32> = (0..w * h).map(|k| self.z[(j0 + k / w) * self.nx + i0 + k % w]).collect();
        blur(&mut soft, w, h, FAR);
        let mut share = vec![0f64; w * h];
        for r in fields {
            let (lo, hi) = crate::osm::ends(r);
            for j in self.span(lo[1] - FADE, self.y0, self.ny)..=self.span(hi[1] + FADE, self.y0, self.ny) { for i in self.span(lo[0] - FADE, self.x0, self.nx)..=self.span(hi[0] + FADE, self.x0, self.nx) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                let s = &mut share[(j - j0) * w + i - i0];
                if *s >= 1.0 { continue }
                let off = if crate::osm::inside(p, r) { 0.0 } else { (0..r.len()).map(|k| crate::to_wall(p, r[k], r[(k + 1) % r.len()])).fold(f64::MAX, f64::min) };
                *s = s.max((1.0 - off / FADE).clamp(0.0, 1.0));
            } }
        }
        for k in 0..w * h { let (t, z) = (share[k], &mut self.z[(j0 + k / w) * self.nx + i0 + k % w]); *z += ((soft[k] - *z) as f64 * t * t * (3.0 - 2.0 * t)) as f32 }
    }
    /// A point of the net with ground on all sides.
    fn within(&self, i: usize, j: usize) -> bool {
        let t = |v: usize| [((v + PER - 1) / PER) as i64 - 1, (v / PER) as i64];
        t(i).iter().all(|c| t(j).iter().all(|r| self.region.on(*c, *r)))
    }
    /// The roof of a wide house is wider than the bumps `without_roofs` takes away, so the radar's ground stands metres too high under it and around it:
    /// Government House stood 7 m above its avenue. Under such houses the ground is stretched from what lies around them. The radar smears about 30 m.
    fn under_wide_roofs(&mut self, wide: &[(i64, &[P])]) {
        let (mut loose, reach) = (vec![false; self.z.len()], 30.0);
        for (_, shape) in wide {
            let (lo, hi) = crate::osm::ends(shape);
            for j in self.span(lo[1] - reach, self.y0, self.ny)..=self.span(hi[1] + reach, self.y0, self.ny) { for i in self.span(lo[0] - reach, self.x0, self.nx)..=self.span(hi[0] + reach, self.x0, self.nx) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                if crate::osm::inside(p, shape) || (0..shape.len()).any(|k| crate::to_wall(p, shape[k], shape[(k + 1) % shape.len()]) < reach) { loose[j * self.nx + i] = true }
            } }
        }
        let before = self.z.clone();
        let loose: Vec<usize> = (0..loose.len()).filter(|k| loose[*k]).collect();
        self.stretch(&loose);
        // Only ever down: where the ground under a house is the lowest around, it is the neighbours' roofs that the radar saw.
        for &i in &loose { self.z[i] = self.z[i].min(before[i]) }
        let mut moved: Vec<(f64, i64, P)> = wide.iter().map(|(id, shape)| {
            let n = shape.len() as f64;
            let mid = shape.iter().fold([0.0, 0.0], |a, p| [a[0] + p[0] / n, a[1] + p[1] / n]);
            (self.cell(mid).map_or(0.0, |k| (before[k] - self.z[k]) as f64), *id, mid)
        }).collect();
        moved.sort_by(|a, b| b.0.abs().total_cmp(&a.0.abs()));
        println!("under {} wide roofs the ground is stretched from around them: half of them moved more than {:.1} m, the most:", moved.len(), moved.get(moved.len() / 2).map_or(0.0, |m| m.0.abs()));
        for (d, id, p) in moved.iter().take(8) { println!("  {d:.1} m down to {:.1} at house {id}, {:.0} {:.0}", self.cell(*p).map_or(0.0, |k| self.z[k]), p[0], p[1]) }
    }
    fn span(&self, v: f64, from: f64, n: usize) -> usize { (((v - from) / CELL).max(1.0) as usize).min(n - 2) }
    /// Every loose spot takes the middle of its four neighbours, again and again: that is the shape of a cloth held at its edges. A little more than the
    /// middle each time gets there sooner.
    fn stretch(&mut self, loose: &[usize]) {
        for _ in 0..500 { for &i in loose {
            let mid = (self.z[i - 1] + self.z[i + 1] + self.z[i - self.nx] + self.z[i + self.nx]) / 4.0;
            self.z[i] += (mid - self.z[i]) * 1.85;
        } }
    }
    /// Spreads out from a point in the water and stops at the coast line.
    fn fill_sea(&mut self, coast: &[Vec<P>], seed: P) {
        let mut wall = vec![false; self.nx * self.ny];
        for line in coast { for s in line.windows(2) {
            let n = ((s[1][0] - s[0][0]).hypot(s[1][1] - s[0][1]) / (CELL * 0.4)).ceil().max(1.0) as usize;
            for k in 0..=n {
                let t = k as f64 / n as f64;
                if let Some(i) = self.cell([s[0][0] + (s[1][0] - s[0][0]) * t, s[0][1] + (s[1][1] - s[0][1]) * t]) { wall[i] = true }
            }
        } }
        let start = self.cell(seed).expect("sea point lies outside the map");
        let mut todo = VecDeque::from([start]);
        self.sea[start] = true;
        while let Some(i) = todo.pop_front() {
            let (x, y) = (i % self.nx, i / self.nx);
            let mut go = |k: usize| if !wall[k] && !self.sea[k] { self.sea[k] = true; todo.push_back(k) };
            if x > 0 { go(i - 1) }
            if x + 1 < self.nx { go(i + 1) }
            if y > 0 { go(i - self.nx) }
            if y + 1 < self.ny { go(i + self.nx) }
        }
    }
    fn cell(&self, p: P) -> Option<usize> {
        let (i, j) = (((p[0] - self.x0) / CELL).round(), ((p[1] - self.y0) / CELL).round());
        (i >= 0.0 && j >= 0.0 && i < self.nx as f64 && j < self.ny as f64).then(|| j as usize * self.nx + i as usize)
    }
    /// Digs the ground inside a shape down to a height, so it does not come through the floor of what stands there. The rim stays as it is, and so does
    /// the ground by the given points: a street that goes in.
    pub fn dig(&mut self, shape: &[P], to: f64, streets: &[P]) -> f64 {
        let (lo, hi) = crate::osm::ends(shape);
        let streets: Vec<P> = streets.iter().copied().filter(|p| p[0] > lo[0] - 12.0 && p[0] < hi[0] + 12.0 && p[1] > lo[1] - 12.0 && p[1] < hi[1] + 12.0).collect();
        let mut most = 0f64;
        for j in ((lo[1] - self.y0) / CELL).max(0.0) as usize..=(((hi[1] - self.y0) / CELL) as usize).min(self.ny - 1) {
            for i in ((lo[0] - self.x0) / CELL).max(0.0) as usize..=(((hi[0] - self.x0) / CELL) as usize).min(self.nx - 1) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                let z = &mut self.z[j * self.nx + i];
                if (*z as f64) <= to || !crate::osm::inside(p, shape) || (0..shape.len()).any(|k| crate::to_wall(p, shape[k], shape[(k + 1) % shape.len()]) < CELL * 1.5) || streets.iter().any(|q| crate::dist(p, *q) < 12.0) { continue }
                most = most.max(*z as f64 - to);
                *z = to as f32;
            }
        }
        most
    }
    /// Lays the ground flat at one height inside `floor` and lets it run softly from there to everything that stays as it is. `free`: ground that may move.
    /// Gives the most it moved.
    pub fn settle(&mut self, floor: &[P], to: f64, lo: P, hi: P, free: &dyn Fn(P) -> bool) -> f64 {
        let (mut loose, mut most) = (vec![], 0f64);
        let before = self.z.clone();
        for j in ((lo[1] - self.y0) / CELL).max(1.0) as usize..=(((hi[1] - self.y0) / CELL) as usize).min(self.ny - 2) {
            for i in ((lo[0] - self.x0) / CELL).max(1.0) as usize..=(((hi[0] - self.x0) / CELL) as usize).min(self.nx - 2) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                if crate::osm::inside(p, floor) { self.z[j * self.nx + i] = to as f32 } else if free(p) { loose.push(j * self.nx + i) }
            }
        }
        self.stretch(&loose);
        for (a, b) in before.iter().zip(&self.z) { most = most.max((a - b).abs() as f64) }
        most
    }
    /// Lays the slope a building with courts of its own stands on. `spots`: heights measured around it. From `edge` out to `around` metres the ground goes over into
    /// the one that is there. Within it goes down to `floor`, under every court; right behind the walls it stays as high as the land outside, or the squares that cross
    /// the wall pull a ditch into it. `low`: courts at the walls that lie lower than the land, there it goes down to the height given with them.
    /// Gives how far the ground was off at the spots nearby, on average, and the most it moved.
    pub fn land(&mut self, edge: &[P], spots: &[[f64; 3]], low: &[(Vec<P>, f64)], floor: f64, around: f64, free: &dyn Fn(P) -> bool) -> (f64, f64) {
        let high = |p: P| { let (mut w, mut s) = (0.0, 0.0); for q in spots { let k = ((p[0] - q[0]).powi(2) + (p[1] - q[1]).powi(2) + 1.0).powf(-1.6); w += k; s += k * q[2] } s / w };
        let to_ring = |p: P, r: &[P]| (0..r.len()).map(|i| crate::to_wall(p, r[i], r[(i + 1) % r.len()])).fold(f64::MAX, f64::min);
        let off = |p: P| to_ring(p, edge);
        let under = |p: P| low.iter().filter(|(r, _)| crate::osm::inside(p, r) || to_ring(p, r) < CELL * 1.42).map(|x| x.1).fold(high(p) - 0.1, f64::min);
        let near: Vec<f64> = spots.iter().filter(|q| off([q[0], q[1]]) < around).map(|q| (self.at([q[0], q[1]]) - q[2]).abs()).collect();
        let (lo, hi) = crate::osm::ends(edge);
        let mut most = 0f64;
        for j in ((lo[1] - around - self.y0) / CELL).max(1.0) as usize..=(((hi[1] + around - self.y0) / CELL) as usize).min(self.ny - 2) {
            for i in ((lo[0] - around - self.x0) / CELL).max(1.0) as usize..=(((hi[0] + around - self.x0) / CELL) as usize).min(self.nx - 2) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                let (d, z) = (off(p), &mut self.z[j * self.nx + i]);
                let to = if crate::osm::inside(p, edge) { if d < CELL * 1.5 { under(p) } else { floor } }
                    else if d < around && free(p) { let old = *z as f64; let new = old + (high(p) - old) * (1.0 - (d - CELL) / (around - CELL)).min(1.0); most = most.max((new - old).abs()); new }
                    else { continue };
                *z = to as f32;
            }
        }
        (near.iter().sum::<f64>() / near.len().max(1) as f64, most)
    }
    /// Lays the ground level at `z` inside the outlines and one square around them, and lets it run evenly from there into the land `around` metres off. The streets, their points
    /// with half the width, keep their ground. Gives the most it moved.
    pub fn flatten(&mut self, shapes: &[&Vec<P>], z: f64, around: f64, streets: &[Vec<(P, f64)>]) -> f64 {
        let (lo, hi) = shapes.iter().map(|r| crate::osm::ends(r)).reduce(|a, b| ([a.0[0].min(b.0[0]), a.0[1].min(b.0[1])], [a.1[0].max(b.1[0]), a.1[1].max(b.1[1])])).expect("a shape");
        let (lo, hi) = ([lo[0] - around, lo[1] - around], [hi[0] + around, hi[1] + around]);
        let near: Vec<(P, P, f64)> = streets.iter().flat_map(|l| l.windows(2)).map(|w| (w[0].0, w[1].0, w[0].1.max(w[1].1))).filter(|s| { let r = s.2 + 8.0; s.0[0].max(s.1[0]) > lo[0] - r && s.0[0].min(s.1[0]) < hi[0] + r && s.0[1].max(s.1[1]) > lo[1] - r && s.0[1].min(s.1[1]) < hi[1] + r }).collect();
        let far = |p: P| shapes.iter().map(|r| if crate::osm::inside(p, r) { 0.0 } else { (0..r.len()).map(|i| crate::to_wall(p, r[i], r[(i + 1) % r.len()])).fold(f64::MAX, f64::min) }).fold(f64::MAX, f64::min);
        let (before, mut loose) = (self.z.clone(), vec![]);
        for j in ((lo[1] - self.y0) / CELL).max(1.0) as usize..=(((hi[1] - self.y0) / CELL).max(1.0) as usize).min(self.ny - 2) { for i in ((lo[0] - self.x0) / CELL).max(1.0) as usize..=(((hi[0] - self.x0) / CELL).max(1.0) as usize).min(self.nx - 2) {
            let (k, p) = (j * self.nx + i, [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL]);
            let d = far(p);
            if d < CELL * 1.42 { self.z[k] = z as f32 } else if d < around && !near.iter().any(|s| crate::to_wall(p, s.0, s.1) < s.2 + CELL * 1.42) { loose.push(k) }
        } }
        self.stretch(&loose);
        before.iter().zip(&self.z).fold(0.0, |m, (a, b)| m.max((a - b).abs() as f64))
    }
    /// Gives the streets their even ground back after floors were laid beside and across them. `calm`: the ground when it still followed the streets. `roads`:
    /// numbers of their `points`, and half their width. A street that a floor moved as a whole, because it runs over it, stays moved; one that a floor only
    /// caught at the edge goes back to where it was. `fixed`: points whose street has to come to a height, the one of the floor beside them (the height file takes
    /// high houses for hills, so some streets lay 5 m over the square they run along; not a number: it stays where it is); the street goes over into its old height within some 100 m, and the land
    /// beside it goes with it, but not where it is `still`. Gives how many cells moved, and how far at most.
    pub fn mend(&mut self, calm: Vec<f32>, points: &[P], roads: &[(&[usize], f64)], fixed: &HashMap<usize, f64>, still: &dyn Fn(P) -> bool) -> (usize, f64) {
        const FULL: f64 = 3.0;
        const FADE: f64 = 6.0;
        const WIDE: f64 = 45.0;
        /// Metres between the edges of two streets from which on each may go up or down alone.
        const BESIDE: f64 = 7.0;
        let after = std::mem::take(&mut self.z);
        self.z = after.iter().zip(&calm).map(|(a, c)| a - c).collect();
        let mut diff = calm.clone();
        // How far the street went up or down at each of its points: the middle one of left, middle and right.
        let (mut near, mut moved) = (vec![vec![]; points.len()], vec![vec![]; points.len()]);
        for (l, half) in roads { for s in l.windows(2) {
            near[s[0]].push(s[1]); near[s[1]].push(s[0]);
            let (a, b) = (points[s[0]], points[s[1]]);
            let d = crate::dist(a, b).max(1e-6);
            let side = [-(b[1] - a[1]) / d * half * 0.8, (b[0] - a[0]) / d * half * 0.8];
            for (k, q) in [(s[0], a), (s[1], b)] {
                let mut off = [-1.0, 0.0, 1.0].map(|e| self.at([q[0] + side[0] * e, q[1] + side[1] * e]));
                off.sort_by(f64::total_cmp);
                moved[k].push(off[1]);
            }
        } }
        let mut moved: Vec<f64> = moved.iter().map(|m| m.iter().sum::<f64>() / m.len().max(1) as f64).collect();
        std::mem::swap(&mut self.z, &mut diff);
        // `diff` holds the old ground for a moment: how far each fixed point has to go from there.
        let fixed: HashMap<usize, f64> = fixed.iter().map(|(i, z)| (*i, if z.is_nan() { 0.0 } else { z - self.at(points[*i]) })).collect();
        for (i, by) in &fixed { moved[*i] = *by }
        // Streets side by side go up and down together, or both lean: Samad Vurgun Street went up on one side of its middle strip and hung 39 % across the lanes.
        let mut wide_at = vec![0f64; points.len()];
        let mut of: Vec<(usize, P)> = vec![(usize::MAX, [0.0; 2]); points.len()];
        for (r, (l, half)) in roads.iter().enumerate() { for (k, i) in l.iter().enumerate() {
            wide_at[*i] = wide_at[*i].max(*half);
            let (a, b) = (points[l[k.saturating_sub(1)]], points[l[(k + 1).min(l.len() - 1)]]);
            let d = crate::dist(a, b).max(1e-6);
            of[*i] = (r, [(b[0] - a[0]) / d, (b[1] - a[1]) / d]);
        } }
        // Two streets, along each other, and these points next to each other.
        let level_with = |i: usize, j: usize| { let ((r, u), (s, v), to) = (of[i], of[j], [points[j][0] - points[i][0], points[j][1] - points[i][1]]); r != s && (u[0] * v[0] + u[1] * v[1]).abs() > 0.9 && (to[0] * u[0] + to[1] * u[1]).abs() < 4.0 };
        let cell = |p: P| ((p[0] / 24.0).floor() as i64, (p[1] / 24.0).floor() as i64);
        let mut at: HashMap<(i64, i64), Vec<usize>> = HashMap::new();
        for (i, p) in points.iter().enumerate() { if !near[i].is_empty() { at.entry(cell(*p)).or_default().push(i) } }
        let mut pairs: Vec<(usize, usize)> = vec![];
        for (i, p) in points.iter().enumerate() { if near[i].is_empty() { continue } let c = cell(*p);
            for x in -1..=1 { for y in -1..=1 { for &j in at.get(&(c.0 + x, c.1 + y)).into_iter().flatten() { if j > i && !near[i].contains(&j) && level_with(i, j) && crate::dist(*p, points[j]) < (wide_at[i] + wide_at[j] + BESIDE).min(24.0) { pairs.push((i, j)) } } } } }
        for round in 0..400 {
            // The first rounds round off what the floors did, the others carry the fixed heights on along the streets.
            if round >= 12 && fixed.is_empty() { break }
            let old = moved.clone();
            for i in 0..moved.len() { if !near[i].is_empty() && (round < 12 || old[i] != 0.0 || near[i].iter().any(|k| old[*k] != 0.0)) { moved[i] = 0.5 * old[i] + 0.5 * near[i].iter().map(|k| old[*k]).sum::<f64>() / near[i].len() as f64 } }
            for &(i, j) in &pairs { let over = moved[i] - moved[j]; if over.abs() > 0.05 { let by = (over.abs() - 0.05) / 2.0 * over.signum(); moved[i] -= by; moved[j] += by } }
            // The last rounds let go: between two squares of different heights the street makes a slope, not a step.
            if round < 380 { for (i, by) in &fixed { moved[*i] = *by } }
        }
        let n = self.nx * self.ny;
        let (mut sum, mut den, mut top, mut wide) = (vec![0f64; n], vec![0f64; n], vec![0f64; n], vec![0f64; n]);
        for (l, half) in roads { for s in l.windows(2) {
            let far = moved[s[0]].abs().max(moved[s[1]].abs()) > 0.05;
            let (a, b, r) = (points[s[0]], points[s[1]], half + FULL + if far { WIDE } else { FADE });
            let lo = |v: f64, o: f64| ((v - r - o) / CELL).floor().max(0.0) as usize;
            let hi = |v: f64, o: f64, m: usize| (((v + r - o) / CELL).ceil().max(0.0) as usize).min(m - 1);
            for j in lo(a[1].min(b[1]), self.y0)..=hi(a[1].max(b[1]), self.y0, self.ny) { for i in lo(a[0].min(b[0]), self.x0)..=hi(a[0].max(b[0]), self.x0, self.nx) {
                let p = [self.x0 + i as f64 * CELL, self.y0 + j as f64 * CELL];
                let d = crate::to_wall(p, a, b);
                let (k, soft) = ((1.0 - (d - half - FULL) / FADE).clamp(0.0, 1.0), if far { (1.0 - (d - half - FULL) / WIDE).clamp(0.0, 1.0) } else { 0.0 });
                if k.max(soft) == 0.0 { continue }
                let (w, c, t) = (k.max(soft) / (1.0 + (d / half.max(1.0)).powi(4)), j * self.nx + i, (crate::dist(p, a) / (crate::dist(p, a) + crate::dist(p, b)).max(1e-6)));
                sum[c] += w * (moved[s[0]] * (1.0 - t) + moved[s[1]] * t); den[c] += w; top[c] = top[c].max(k); wide[c] = wide[c].max(soft * soft * (3.0 - 2.0 * soft));
            } }
        } }
        self.z = after;
        let (mut count, mut most) = (0, 0f64);
        for c in 0..n {
            if den[c] == 0.0 || self.sea[c] { continue }
            let (go, p) = (sum[c] / den[c], [self.x0 + (c % self.nx) as f64 * CELL, self.y0 + (c / self.nx) as f64 * CELL]);
            // Beside the street the land keeps its own shape and only goes up or down with it.
            let land = if wide[c] == 0.0 || still(p) { 0.0 } else { go * wide[c] };
            let by = (calm[c] as f64 + go - self.z[c] as f64) * top[c] + land * (1.0 - top[c]);
            if by.abs() > 0.02 { self.z[c] += by as f32; count += 1; most = most.max(by.abs()) }
        }
        (count, most)
    }
    /// For tests: a hill of so many squares each way that climbs to the north.
    #[cfg(test)]
    pub fn slope(n: usize, climb: f64) -> Ground { Ground { nx: n, ny: n, x0: 0.0, y0: 0.0, z: (0..n * n).map(|c| ((c / n) as f64 * CELL * climb) as f32).collect(), sea: vec![false; n * n], sea_level: -29.0, region: Region::new(0.0, 0.0, 1, 1, &[]) } }
    /// Height of the ground as it is drawn: each square is two flat triangles, cut from lower left to upper right.
    pub fn at(&self, p: P) -> f64 {
        let (mut x, mut y) = ((p[0] - self.x0) / CELL, (p[1] - self.y0) / CELL);
        // Off the map, and on its last few millimetres, it is as high as at the nearest spot of it.
        if !self.region.has(p) || !self.region.has([p[0] + 0.001 * CELL, p[1] + 0.001 * CELL]) {
            let e = self.region.nearest(x, y, PER);
            (x, y) = (x.clamp(e[0] as f64, (e[1] + 1) as f64 - 1.001), y.clamp(e[2] as f64, (e[3] + 1) as f64 - 1.001));
        }
        let (i, j) = (x as usize, y as usize);
        let (u, v) = (x - i as f64, y - j as f64);
        let g = |a: usize, b: usize| self.z[(j + b) * self.nx + i + a] as f64;
        if u >= v { g(0, 0) + u * (g(1, 0) - g(0, 0)) + v * (g(1, 1) - g(1, 0)) } else { g(0, 0) + v * (g(0, 1) - g(0, 0)) + u * (g(1, 1) - g(0, 1)) }
    }
    /// Which way is up here, smooth over a few metres, so the light shows no squares.
    pub fn normal(&self, p: P) -> [f64; 3] {
        let s = [0, 1].map(|k| { let (mut a, mut b) = (p, p); a[k] -= CELL; b[k] += CELL; (self.at(b) - self.at(a)) / (2.0 * CELL) });
        let l = (s[0] * s[0] + s[1] * s[1] + 1.0).sqrt();
        [-s[0] / l, -s[1] / l, 1.0 / l]
    }
    pub fn is_sea(&self, p: P) -> bool { self.cell(p).is_some_and(|i| self.sea[i]) }

    /// Takes the short waves out of the ground where somebody drives: `near` says for each road point how wide the road is there. A car feels waves up to about 30 m.
    /// Every round is a small blur; the edge of the smoothed strip fades over the pavement, so no step is left behind.
    pub fn iron(&mut self, near: &[(P, f64)], rounds: usize) { self.smooth(near, rounds, 8.0, false) }
    /// The same for streets that lie flat already: only what belongs to a street counts, so the hill beside it does not come back into its lanes.
    pub fn polish(&mut self, near: &[(P, f64)], rounds: usize) { self.smooth(&near.iter().map(|n| (n.0, n.1 + CELL * 0.3)).collect::<Vec<_>>(), rounds, 3.0, true) }
    fn smooth(&mut self, near: &[(P, f64)], rounds: usize, fade: f64, own: bool) {
        let mut k = vec![0f32; self.z.len()];
        for &(p, half) in near {
            let r = half + fade;
            let lo = |v: f64, o: f64| ((v - r - o) / CELL).ceil().max(0.0) as usize;
            let hi = |v: f64, o: f64, m: usize| (((v + r - o) / CELL).floor().max(0.0) as usize).min(m - 1);
            for j in lo(p[1], self.y0)..=hi(p[1], self.y0, self.ny) { for i in lo(p[0], self.x0)..=hi(p[0], self.x0, self.nx) {
                let d = (self.x0 + i as f64 * CELL - p[0]).hypot(self.y0 + j as f64 * CELL - p[1]);
                let c = j * self.nx + i;
                k[c] = k[c].max((1.0 - (d - half) / fade).clamp(0.0, 1.0) as f32);
            } }
        }
        for _ in 0..rounds {
            let old = self.z.clone();
            for j in 1..self.ny - 1 { for i in 1..self.nx - 1 {
                let c = j * self.nx + i;
                if k[c] == 0.0 || self.sea[c] || !self.within(i, j) { continue }
                let (mut sum, mut den) = (0f32, 0f32);
                for (dj, a) in [(0usize, 1f32), (1, 2.0), (2, 1.0)] { for (di, b) in [(0usize, 1f32), (1, 2.0), (2, 1.0)] {
                    let q = (j + dj - 1) * self.nx + i + di - 1;
                    if !self.sea[q] { let w = a * b * if own { k[q] } else { 1.0 }; sum += w * old[q]; den += w }
                } }
                self.z[c] += (sum / den - old[c]) * k[c];
            } }
        }
    }

    /// Ironing pulls the hill beside a lane into the lane, most of all at a dead end: some ended 3 m too high, as a ramp of 27%.
    /// Where the ground lies more than this off its street (point, height, half width), it goes back, softly.
    pub fn hold(&mut self, near: &[(P, f64, f64)]) {
        const OFF: f64 = 0.3;
        const FADE: f64 = 8.0;
        for _ in 0..4 {
            let n = self.z.len();
            let (mut sum, mut den, mut top) = (vec![0f64; n], vec![0f64; n], vec![0f64; n]);
            for &(p, z, half) in near {
                let e = z - self.at(p);
                let e = e - e.clamp(-OFF, OFF);
                let r = half + FADE;
                let lo = |v: f64, o: f64| ((v - r - o) / CELL).ceil().max(0.0) as usize;
                let hi = |v: f64, o: f64, m: usize| (((v + r - o) / CELL).floor().max(0.0) as usize).min(m - 1);
                for j in lo(p[1], self.y0)..=hi(p[1], self.y0, self.ny) { for i in lo(p[0], self.x0)..=hi(p[0], self.x0, self.nx) {
                    let out = ((self.x0 + i as f64 * CELL - p[0]).hypot(self.y0 + j as f64 * CELL - p[1]) - half).max(0.0);
                    let k = (1.0 - out / FADE).clamp(0.0, 1.0);
                    let (k, c) = (k * k * (3.0 - 2.0 * k), j * self.nx + i);
                    let w = k / (1.0 + (out / 2.0).powi(4));
                    sum[c] += w * e; den[c] += w; top[c] = top[c].max(k);
                } }
            }
            for c in 0..n { if den[c] > 0.0 && !self.sea[c] { self.z[c] += (sum[c] / den[c] * top[c]) as f32 } }
        }
    }

    /// Presses the roads into the ground: flat across a road, then back to the hill over a few metres.
    pub fn press(&mut self, segs: &[(P, P, f64, f64, f64)]) { self.lay_flat(segs, 3.0, 14.0, &|d, half| 1.0 / (1.0 + (d / half.max(1.0)).powi(4))) }
    /// The last word about the streets on the ground. Ironing lets a hill lean into the street beside it: motorways along a slope leaned by 25 %. Across a street the
    /// ground is flat up to the last square its edge touches, and the slope begins behind it. The street nearest to a spot decides.
    /// `streets`: their points with height and half width. Of one street only the piece nearest to a spot counts: mixed with the next piece it ran in ripples at every joint.
    pub fn level(&mut self, streets: &[Vec<(P, f64, f64)>]) {
        let (flat, ease) = (CELL * 1.2, 7.0);
        let n = self.z.len();
        let (mut sum, mut den, mut top) = (vec![0f64; n], vec![0f64; n], vec![0f64; n]);
        let mut best: HashMap<usize, (f64, f64, f64, f64)> = HashMap::new();
        for l in streets {
            best.clear();
            let long: f64 = l.windows(2).map(|w| (w[1].0[0] - w[0].0[0]).hypot(w[1].0[1] - w[0].0[1])).sum();
            let mut gone = 0.0;
            for (s, w) in l.windows(2).enumerate() {
                let ((a, za, ha), (b, zb, hb)) = (w[0], w[1]);
                let r = ha.max(hb) + flat + ease;
                let lo = |v: f64, o: f64| ((v - r - o) / CELL).floor().max(0.0) as usize;
                let hi = |v: f64, o: f64, m: usize| (((v + r - o) / CELL).ceil().max(0.0) as usize).min(m - 1);
                let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
                let l2 = (dx * dx + dy * dy).max(1e-9);
                for j in lo(a[1].min(b[1]), self.y0)..=hi(a[1].max(b[1]), self.y0, self.ny) { for i in lo(a[0].min(b[0]), self.x0)..=hi(a[0].max(b[0]), self.x0, self.nx) {
                    let (px, py) = (self.x0 + i as f64 * CELL - a[0], self.y0 + j as f64 * CELL - a[1]);
                    let free = (px * dx + py * dy) / l2;
                    let t = free.clamp(0.0, 1.0);
                    let mut d = (px - t * dx).hypot(py - t * dy);
                    // Behind its end the street that goes on there knows better.
                    if s == 0 && free < 0.0 || s + 2 == l.len() && free > 1.0 { d += 2.0 * (free - t).abs() * l2.sqrt() }
                    let e = best.entry(j * self.nx + i).or_insert((f64::MAX, 0.0, 0.0, 0.0));
                    if d < e.0 { *e = (d, za + (zb - za) * t, ha + (hb - ha) * t, { let s = gone + t * l2.sqrt(); s.min(long - s) }) }
                } }
                gone += l2.sqrt();
            }
            for (c, (d, z, half, end)) in &best {
                let k = (1.0 - (d - half - flat) / ease).clamp(0.0, 1.0);
                if k == 0.0 { continue }
                let k = k * k * (3.0 - 2.0 * k);
                // By the metres to its edge, not to its middle: the ground beside a narrow lane belongs to the lane, not to the avenue 5 m further on.
                let w = k / (0.001 + 0.009 * (d / half.max(1.0)).min(1.0).powi(4) + ((d - half).max(0.0) / 2.0).powi(4)) * if *d < half + 1.0 { half.powf(2.0) } else { 1.0 };
                // Where it ends in another street, that one runs through as if nothing joined it.
                let e = (end / 8.0).min(1.0);
                let w = w * (0.01 + e * e);
                sum[*c] += w * z; den[*c] += w; top[*c] = top[*c].max(k);
            }
        }
        for c in 0..n { if den[c] > 0.0 && !(self.sea[c] && top[c] < 0.999) { self.z[c] = (self.z[c] as f64 * (1.0 - top[c]) + sum[c] / den[c] * top[c]) as f32 } }
    }
    /// `flat`, `ease`: metres beside the street that are as high as it, and metres from there back to the land. `own`: how much a street counts so many metres from its middle, with its half width.
    fn lay_flat(&mut self, segs: &[(P, P, f64, f64, f64)], flat: f64, ease: f64, own: &dyn Fn(f64, f64) -> f64) {
        let n = self.nx * self.ny;
        let (mut sum, mut den, mut top) = (vec![0f64; n], vec![0f64; n], vec![0f64; n]);
        for &(a, b, za, zb, half) in segs {
            let r = half + flat + ease;
            let lo = |v: f64, o: f64| ((v - r - o) / CELL).floor().max(0.0) as usize;
            let hi = |v: f64, o: f64, m: usize| (((v + r - o) / CELL).ceil().max(0.0) as usize).min(m - 1);
            let (dx, dy) = (b[0] - a[0], b[1] - a[1]);
            let l2 = (dx * dx + dy * dy).max(1e-9);
            for j in lo(a[1].min(b[1]), self.y0)..=hi(a[1].max(b[1]), self.y0, self.ny) {
                for i in lo(a[0].min(b[0]), self.x0)..=hi(a[0].max(b[0]), self.x0, self.nx) {
                    let (px, py) = (self.x0 + i as f64 * CELL - a[0], self.y0 + j as f64 * CELL - a[1]);
                    let t = ((px * dx + py * dy) / l2).clamp(0.0, 1.0);
                    let d = (px - t * dx).hypot(py - t * dy);
                    let k = (1.0 - (d - half - flat) / ease).clamp(0.0, 1.0);
                    if k == 0.0 { continue }
                    let k = k * k * (3.0 - 2.0 * k);
                    // Close roads count far more, so a side street doesn't tilt the avenue next to it.
                    let w = k * own(d, half);
                    let c = j * self.nx + i;
                    sum[c] += w * (za + (zb - za) * t);
                    den[c] += w;
                    top[c] = top[c].max(k);
                }
            }
        }
        for c in 0..n {
            if den[c] > 0.0 && !(self.sea[c] && top[c] < 0.999) {
                self.z[c] = (self.z[c] as f64 * (1.0 - top[c]) + sum[c] / den[c] * top[c]) as f32;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn a_floor_beside_a_street_leaves_no_step_in_it() {
        let n = 80;
        let mut g = Ground { nx: n, ny: n, x0: 0.0, y0: 0.0, z: vec![3.0; n * n], sea: vec![false; n * n], sea_level: -29.0, region: Region::new(0.0, 0.0, 1, 1, &[]) };
        let calm = g.z.clone();
        // One street along x at y 100 whose edge a high floor touches, another along y at x 200 that runs over it.
        let points: Vec<P> = (0..50).map(|i| [5.0 + i as f64 * 5.0, 100.0]).chain((0..50).map(|i| [200.0, 5.0 + i as f64 * 5.0])).collect();
        let (along, over): (Vec<usize>, Vec<usize>) = ((0..50).collect(), (50..100).collect());
        g.settle(&[[60.0, 103.0], [240.0, 103.0], [240.0, 180.0], [60.0, 180.0]], 4.7, [30.0, 80.0], [270.0, 210.0], &|_| false);
        assert!(g.at([100.0, 104.0]) > 4.0);
        g.mend(calm, &points, &[(&along, 5.0), (&over, 4.0)], &HashMap::new(), &|_| false);
        for x in 20..160 { for y in [95.5, 100.0, 104.5] { assert!((g.at([x as f64, y]) - 3.0).abs() < 0.05, "a step of {:.2} m at {x} {y}", g.at([x as f64, y]) - 3.0) } }
        assert!((g.at([200.0, 150.0]) - 4.7).abs() < 0.05, "the street over the floor sinks into it");
        assert!((g.at([100.0, 150.0]) - 4.7).abs() < 0.01);
    }

    /// The motorway round Baku runs along a slope of 25 %: after ironing it leaned as the hill does.
    #[test]
    fn a_street_along_a_hill_does_not_lean() {
        let mut g = Ground::slope(80, 0.25);
        let p: Vec<P> = (0..60).map(|i| [5.0 + i as f64 * 5.0, 100.0 + i as f64]).collect();
        let line = |z: &dyn Fn(P) -> f64| p.windows(2).map(|s| (s[0], s[1], z(s[0]), z(s[1]), 6.0)).collect::<Vec<_>>();
        g.press(&line(&|q| q[1] * 0.25));
        g.iron(&p.iter().map(|q| (*q, 6.0)).collect::<Vec<_>>(), 10);
        let lean = |g: &Ground| (g.at([150.0, 135.0]) - g.at([150.0, 123.5])).abs() / 11.5;
        assert!(lean(&g) > 0.05, "ironing alone leaves it level: {}", lean(&g));
        let now = p.iter().map(|q| (*q, g.at(*q), 6.0)).collect();
        g.level(&[now]);
        // And along it runs without a ripple.
        for x in 40..240 { let (a, b) = ([x as f64, 107.0 + x as f64 * 0.2], [x as f64 + 1.0, 107.2 + x as f64 * 0.2]); assert!((g.at(b) - g.at(a) - 0.05).abs() < 0.02, "{:.3} m in a metre at {x}", g.at(b) - g.at(a)) }
        assert!(lean(&g) < 0.02, "the street leans by {:.0} %", lean(&g) * 100.0);
    }

    #[test]
    fn a_street_that_lay_too_high_comes_down_to_the_square_beside_it() {
        let n = 200;
        let mut g = Ground { nx: n, ny: n, x0: 0.0, y0: 0.0, z: vec![8.0; n * n], sea: vec![false; n * n], sea_level: -29.0, region: Region::new(0.0, 0.0, 2, 2, &[]) };
        let points: Vec<P> = (0..150).map(|i| [5.0 + i as f64 * 5.0, 100.0]).collect();
        let calm = g.z.clone();
        let floor = [[300.0, 112.0], [400.0, 112.0], [400.0, 200.0], [300.0, 200.0]];
        g.settle(&floor, 4.0, [270.0, 90.0], [430.0, 230.0], &|_| false);
        let fixed = (0..150).filter(|i| points[*i][0] >= 300.0 && points[*i][0] <= 400.0).map(|i| (i, 4.2)).collect();
        g.mend(calm, &points, &[(&(0..150).collect::<Vec<_>>(), 5.0)], &fixed, &|p| crate::osm::inside(p, &floor));
        for y in [96.0, 100.0, 104.0] { assert!((g.at([350.0, y]) - 4.2).abs() < 0.1, "{:.2} at {y}", g.at([350.0, y])) }
        assert!((g.at([350.0, 150.0]) - 4.0).abs() < 0.01);
        // No step and no steep ramp on the way back up, and far away nothing moved.
        for x in 60..700 { let (a, b) = (g.at([x as f64, 100.0]), g.at([x as f64 + 5.0, 100.0])); assert!((a - b).abs() < 0.45, "{:.2} m in 5 m at {x}", a - b) }
        assert!((g.at([40.0, 100.0]) - 8.0).abs() < 0.05 && (g.at([350.0, 40.0]) - 8.0).abs() < 0.05);
        // The land on the other side comes down with the street.
        assert!(g.at([350.0, 85.0]) < 5.5);
    }

    #[test]
    fn no_ditch_outside_a_palace_and_no_earth_in_its_low_court() {
        let n = 40;
        let mut g = Ground { nx: n, ny: n, x0: 0.0, y0: 0.0, z: vec![3.0; n * n], sea: vec![false; n * n], sea_level: -29.0, region: Region::new(0.0, 0.0, 1, 1, &[]) };
        // The land falls from west to east, the walls lie across the squares, one court in the east is 4 m lower than the land.
        let edge = [[52.0, 47.0], [109.0, 55.0], [103.0, 113.0], [46.0, 105.0]];
        let land = |p: P| 8.0 - p[0] * 0.05;
        let spots: Vec<[f64; 3]> = (0..=16).flat_map(|i| (0..=16).map(move |j| [i as f64 * 10.0, j as f64 * 10.0])).map(|p| [p[0], p[1], land(p)]).collect();
        let court = vec![[92.0, 70.0], [103.0, 71.5], [101.5, 90.0], [91.0, 88.5]];
        g.land(&edge, &spots, &[(court.clone(), -1.0)], -17.0, 20.0, &|_| true);
        for (i, a) in edge.iter().enumerate() {
            let b = edge[(i + 1) % 4];
            let d = crate::dist(*a, b);
            for k in 0..d as usize {
                let t = k as f64 / d;
                let p = [a[0] + (b[0] - a[0]) * t + (b[1] - a[1]) / d, a[1] + (b[1] - a[1]) * t - (b[0] - a[0]) / d];
                let by_court = crate::osm::inside(p, &court) || (0..4).any(|i| crate::to_wall(p, court[i], court[(i + 1) % 4]) < 10.0);
                assert!(by_court || (g.at(p) - land(p)).abs() < 0.4, "{:.1} m off outside the wall at {p:.0?}", g.at(p) - land(p));
            }
        }
        for (x, y) in (92..102).flat_map(|x| (72..88).map(move |y| (x as f64, y as f64))) { assert!(g.at([x, y]) < -0.9, "earth in the court at {x} {y}: {:.1}", g.at([x, y])) }
        assert!(g.at([76.0, 80.0]) < -16.0);
    }

    fn dem(west: f64, h: impl Fn(f64, f64) -> f64) -> Dem {
        Dem { data: (0..3601).flat_map(|r| (0..3601).map(move |c| (r, c))).map(|(r, c)| h(41.0 - r as f64 / 3600.0, west + c as f64 / 3600.0)).collect(), wide: 3601, west }
    }
    #[test]
    fn the_second_height_file_begins_where_the_first_one_ends() {
        let folder = concat!(env!("CARGO_MANIFEST_DIR"), "/../../mapdata/source/srtm-30m-n40e0");
        let (a, b) = (format!("{folder}49.tif"), format!("{folder}50.tif"));
        let both = Dem::read(&[&a, &b]);
        assert_eq!((both.wide, both.west), (7201, 49.0));
        let (one, two) = (Dem::read(&[&a]), Dem::read(&[&b]));
        for (lat, lon) in [(40.3725, 49.84), (40.44, 49.9998), (40.44, 50.0001), (40.4647, 50.0524)] { assert!((both.at(lat, lon) - if lon < 50.0 { one.at(lat, lon) } else { two.at(lat, lon) }).abs() < 1e-6) }
        // Around the terminal it is a plain a little above the sea, not a hole in the file.
        assert!((-10.0..25.0).contains(&both.at(40.4647, 50.0524)), "{}", both.at(40.4647, 50.0524));
        assert!(std::panic::catch_unwind(|| Dem::read(&[&b, &a])).is_err(), "files in the wrong order");
    }
    #[test]
    fn a_strip_changes_nothing_in_the_first_box_and_goes_on_without_a_step() {
        // Hills all over, no sea: the first box says how low the water lies.
        let land = dem(49.0, |lat, lon| 40.0 + 25.0 * (lat * 900.0).sin() + 20.0 * (lon * 700.0).cos()).beside(dem(50.0, |lat, lon| 40.0 + 25.0 * (lat * 900.0).sin() + 20.0 * (lon * 700.0).cos()));
        let f = Frame::new([40.36, 49.99, 40.375, 49.999]);
        let (plain, one) = (Ground::tiles(&f, &[]), 1);
        // One in the east, and one in the west: with that one the corner of the map moves.
        let more = [(one, plain.cols as i64, plain.cols as i64 + 3), (one, -2, -1)];
        let whole = Ground::tiles(&f, &more);
        let sea = f.to_m(40.361, 49.991);
        // The water is a pond behind its own coast.
        let coast = vec![(0..=24).map(|k| { let a = k as f64 / 24.0 * std::f64::consts::TAU; [sea[0] + 60.0 * a.cos(), sea[1] + 60.0 * a.sin()] }).collect()];
        let (old, new) = (Ground::build(&f, &land, &plain, &coast, sea, &[], &[]), Ground::build(&f, &land, &whole, &coast, sea, &[], &[]));
        let left = ((old.x0 - new.x0) / CELL).round() as usize;
        assert_eq!(left, 2 * PER);
        for j in 0..old.ny { for i in 0..old.nx { assert!(old.z[j * old.nx + i] == new.z[j * new.nx + i + left], "{i} {j}") } }
        let (x, y) = (old.end()[0], old.y0 + 1.5 * crate::TILE);
        for k in -30..200 { let p = [x + k as f64, y + k as f64 * 0.3]; assert!((new.at([p[0] + 1.0, p[1]]) - new.at(p)).abs() < 0.8, "a step at {p:?}") }
        for k in -30..200 { let p = [old.x0 - k as f64, y + k as f64 * 0.3]; assert!((new.at([p[0] - 1.0, p[1]]) - new.at(p)).abs() < 0.8, "a step at {p:?}") }
        // Beside the strip both know the same height off the map: that of the nearest spot on it.
        for p in [[x + 3.0, old.y0 + 200.0], [x + 900.0, old.y0 + 200.0], [old.x0 - 50.0, old.y0 - 2.0]] { if whole.edge(p).1[0] <= x && whole.edge(p).1[1] < old.y0 + crate::TILE - 1.0 { assert_eq!(old.at(p), new.at(p)) } }
        assert_eq!(old.at([x + 3.0, old.y0 + 200.0]), new.at([x + 3.0, old.y0 + 200.0]));

        // The far land: no gap along the edge of the map and nothing under it.
        let m = far(&f, &land, &new);
        let spots: std::collections::HashSet<(i64, i64)> = m.v.iter().map(|v| ((v[0] as f64 * 4.0).round() as i64, (v[1] as f64 * 4.0).round() as i64)).collect();
        for (a, b) in new.region.outline() {
            let n = (dist(a, b) / CELL).round() as usize;
            for k in 0..=n { let p = mix(a, b, k as f64 / n as f64); assert!(spots.contains(&((p[0] * 4.0).round() as i64, (p[1] * 4.0).round() as i64)), "the far land has no corner at {p:?}") }
        }
        for t in m.i.chunks(3) {
            let c = [0, 1, 2].map(|k| m.v[t[k] as usize].map(|v| v as f64));
            let mid = [0, 1].map(|k| (c[0][k] + c[1][k] + c[2][k]) / 3.0);
            assert!(!new.region.has(mid), "far land under the map at {mid:?}");
            assert!(crate::osm::area(&c.map(|p| [p[0], p[1]])) > 0.0, "a triangle that looks down at {mid:?}");
            for p in c { if new.region.edge([p[0], p[1]]).0 < 1e-3 { assert!((p[2] - new.at([p[0], p[1]])).abs() < 0.02, "a step of {:.2} at {p:?}", p[2] - new.at([p[0], p[1]])) } }
        }
    }
    /// Samad Vurgun Street, -140 801: one of its two halves was lifted to a square, the other stayed, and the ground hung 39 % across the lanes between them.
    #[test]
    fn two_streets_side_by_side_come_to_a_square_together() {
        let mut g = Ground::slope(100, 0.0);
        let points: Vec<P> = [150.0, 158.0].iter().flat_map(|x| (0..60).map(move |k| [*x, 40.0 + k as f64 * 5.0])).collect();
        let roads: Vec<Vec<usize>> = (0..2).map(|r| (r * 60..r * 60 + 60).collect()).collect();
        let fixed: HashMap<usize, f64> = (25..35).map(|i| (i, 1.5)).collect();
        let calm = g.z.clone();
        g.mend(calm, &points, &roads.iter().map(|l| (&l[..], 3.2)).collect::<Vec<_>>(), &fixed, &|_| false);
        assert!(g.at([150.0, 187.0]) > 1.0);
        for y in [140.0, 187.0, 230.0] { for x in [150.0, 158.0] { let lean = (g.at([x - 2.0, y]) - g.at([x + 2.0, y])).abs() / 4.0; assert!(lean < 0.08, "leans {:.0} % at {x} {y}", lean * 100.0) } }
    }
    /// The forecourt of Bakmil: level to the edge, no step around it, and the street 12 m off stays as it was.
    #[test]
    fn a_forecourt_lies_level_and_joins_the_land_without_a_step() {
        let mut g = Ground::slope(60, 0.01);
        let court = vec![[100.0, 100.0], [112.0, 100.0], [112.0, 190.0], [100.0, 190.0]];
        let street: Vec<(P, f64)> = (0..40).map(|k| ([128.0, 20.0 + k as f64 * 5.0], 4.0)).collect();
        let was: Vec<f64> = (0..180).map(|y| g.at([128.0, 25.0 + y as f64])).collect();
        g.flatten(&[&court], 1.85, 24.0, &[street]);
        for x in 100..=112 { for y in 100..=190 { assert!((g.at([x as f64, y as f64]) - 1.85).abs() < 0.001) } }
        for (y, z) in was.iter().enumerate() { assert!((g.at([128.0, 25.0 + y as f64]) - z).abs() < 0.001) }
        for y in (60..230).step_by(3) { for x in 60..150 { let (a, b) = ([x as f64, y as f64], [x as f64 + 1.0, y as f64]); assert!((g.at(a) - g.at(b)).abs() < 0.25, "{:.2} m in a metre at {a:?}", g.at(b) - g.at(a)) } }
    }
}
