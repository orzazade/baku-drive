//! Which squares of 500 m the map has. It is no plain box any more: the first box, a strip along the airport road to the terminals, and a piece in the west round the
//! metro station Xocəsən. The lists count from the south-west corner of the first box; the tiles from the corner of all of them, since a number is never below nought.
use crate::osm::P;
use crate::TILE;

/// The strip along Heydar Aliyev Avenue, some 600 m to each side, and the airport: row, first column, last column.
pub const AIRPORT: [(usize, i64, i64); 10] = [(22, 39, 42), (23, 30, 44), (24, 25, 47), (25, 34, 38), (25, 43, 47), (26, 44, 47), (27, 43, 48), (28, 43, 48), (29, 43, 48), (30, 43, 47)];
/// Round the metro station Xocəsən, which lies 500 m west of the first box.
pub const XOCASAN: [(usize, i64, i64); 4] = [(18, -2, -1), (19, -2, -1), (20, -2, -1), (21, -2, -1)];
/// Nothing of the map reaches closer to an open edge than this.
pub const RIM: f64 = 60.0;

#[derive(Clone, Default)]
pub struct Region { pub cols: usize, pub rows: usize, pub west: f64, pub south: f64, on: Vec<bool>, /// Columns and rows of the pieces, first and last. The first one is the old box.
    pieces: Vec<[usize; 4]> }

impl Region {
    /// A box of so many tiles, and the strips that hang on it.
    pub fn new(west: f64, south: f64, cols: usize, rows: usize, more: &[(usize, i64, i64)]) -> Region {
        // So many columns lie west of the box.
        let left = more.iter().map(|m| -m.1).max().unwrap_or(0).max(0);
        let west = west - left as f64 * TILE;
        let at = |c: i64| (c + left) as usize;
        let mut pieces = vec![[at(0), at(cols as i64 - 1), 0, rows - 1]];
        pieces.extend(more.iter().map(|&(r, a, b)| [at(a), at(b), r, r]));
        let (cols, rows) = (pieces.iter().map(|p| p[1]).max().unwrap() + 1, pieces.iter().map(|p| p[3]).max().unwrap() + 1);
        let on = (0..cols * rows).map(|k| { let (c, r) = (k % cols, k / cols); pieces.iter().any(|p| c >= p[0] && c <= p[1] && r >= p[2] && r <= p[3]) }).collect();
        Region { cols, rows, west, south, on, pieces }
    }
    pub fn plain(&self) -> bool { self.pieces.len() == 1 }
    /// Columns and rows of the first box, and its western edge.
    pub fn first(&self) -> (usize, usize) { (self.pieces[0][1] + 1 - self.pieces[0][0], self.pieces[0][3] + 1) }
    pub fn first_west(&self) -> f64 { self.west + self.pieces[0][0] as f64 * TILE }
    pub fn on(&self, col: i64, row: i64) -> bool { col >= 0 && row >= 0 && col < self.cols as i64 && row < self.rows as i64 && self.on[row as usize * self.cols + col as usize] }
    pub fn count(&self) -> usize { self.on.iter().filter(|x| **x).count() }
    fn tile(&self, p: P) -> (i64, i64) { (((p[0] - self.west) / TILE).floor() as i64, ((p[1] - self.south) / TILE).floor() as i64) }
    pub fn has(&self, p: P) -> bool { let (c, r) = self.tile(p); self.on(c, r) }
    /// On the map, and at least `gap` from its edge. `gap` is less than a tile.
    pub fn holds(&self, p: P, gap: f64) -> bool {
        if gap == 0.0 { return self.has(p) }
        [-gap, 0.0, gap].iter().all(|x| [-gap, 0.0, gap].iter().all(|y| self.has([p[0] + x, p[1] + y])))
    }
    /// A spot of the strips, `RIM` from every open edge. The first box says itself what it holds; beside a strip that goes on to its last tile.
    pub fn strip(&self, p: P) -> bool {
        self.beside(p, 1.2 * RIM) && self.holds(p, RIM)
    }
    /// On a strip, or less than `by` from one.
    pub fn beside(&self, p: P, by: f64) -> bool { self.pieces[1..].iter().any(|q| { let (lo, hi) = self.corners(q); p[0] > lo[0] - by && p[1] > lo[1] - by && p[0] < hi[0] + by && p[1] < hi[1] + by }) }
    /// The box around all strips.
    pub fn strips(&self) -> Option<(P, P)> { self.pieces[1..].iter().map(|q| self.corners(q)).reduce(|a, b| ([a.0[0].min(b.0[0]), a.0[1].min(b.0[1])], [a.1[0].max(b.1[0]), a.1[1].max(b.1[1])])) }
    fn corners(&self, q: &[usize; 4]) -> (P, P) { ([self.west + q[0] as f64 * TILE, self.south + q[2] as f64 * TILE], [self.west + (q[1] + 1) as f64 * TILE, self.south + (q[3] + 1) as f64 * TILE]) }
    /// The first and last point of the piece nearest to a spot, both counted in steps of a net with `per` steps to a tile: column from, to, row from, to.
    pub fn nearest(&self, x: f64, y: f64, per: usize) -> [usize; 4] {
        let ends = |q: &[usize; 4]| [q[0] * per, (q[1] + 1) * per, q[2] * per, (q[3] + 1) * per];
        let off = |e: &[usize; 4]| { let d = |v: f64, a: usize, b: usize| (a as f64 - v).max(v - b as f64).max(0.0); d(x, e[0], e[1]).hypot(d(y, e[2], e[3])) };
        // Of two that are as near the first one counts, which is the old box.
        self.pieces.iter().map(ends).reduce(|a, b| if off(&b) < off(&a) { b } else { a }).unwrap()
    }
    /// How far a spot lies off the map, and the nearest spot on it.
    pub fn edge(&self, p: P) -> (f64, P) {
        if self.has(p) { return (0.0, p) }
        let e = self.nearest((p[0] - self.west) / TILE, (p[1] - self.south) / TILE, 1);
        let q = [p[0].clamp(self.west + e[0] as f64 * TILE, self.west + e[1] as f64 * TILE), p[1].clamp(self.south + e[2] as f64 * TILE, self.south + e[3] as f64 * TILE)];
        ((p[0] - q[0]).hypot(p[1] - q[1]), q)
    }
    /// The outline of the map in straight pieces, the map to the left of each.
    pub fn outline(&self) -> Vec<(P, P)> {
        let mut all: Vec<(P, P)> = vec![];
        let at = |c: usize, r: usize| [self.west + c as f64 * TILE, self.south + r as f64 * TILE];
        let is = |c: usize, r: usize| self.on(c as i64, r as i64);
        let mut run = |a: P, b: P| match all.last_mut() { Some(l) if l.1 == a && ((l.0[0] == b[0]) || (l.0[1] == b[1])) => l.1 = b, _ => all.push((a, b)) };
        for r in 0..self.rows {
            for c in 0..self.cols { if is(c, r) && (r == 0 || !is(c, r - 1)) { run(at(c, r), at(c + 1, r)) } }
            for c in (0..self.cols).rev() { if is(c, r) && !is(c, r + 1) { run(at(c + 1, r + 1), at(c, r + 1)) } }
        }
        for c in 0..self.cols {
            for r in 0..self.rows { if is(c, r) && !is(c + 1, r) { run(at(c + 1, r), at(c + 1, r + 1)) } }
            for r in (0..self.rows).rev() { if is(c, r) && (c == 0 || !is(c - 1, r)) { run(at(c, r + 1), at(c, r)) } }
        }
        all
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn map() -> Region { Region::new(-5000.0, -4250.0, 30, 24, &AIRPORT) }

    #[test]
    fn the_strip_hangs_on_the_old_box() {
        let (m, old) = (map(), Region::new(-5000.0, -4250.0, 30, 24, &[]));
        assert_eq!((m.west, m.south, m.first()), (old.west, old.south, (30, 24)));
        for r in 0..24 { for c in 0..30 { assert!(m.on(c, r)) } }
        assert_eq!(m.count(), 720 + AIRPORT.iter().map(|(_, a, b)| (b - a + 1) as usize).sum::<usize>());
        // One can go from every tile to every other one without leaving the map.
        let (mut seen, mut todo) = (std::collections::HashSet::from([(0i64, 0i64)]), vec![(0i64, 0i64)]);
        while let Some((c, r)) = todo.pop() { for q in [(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)] { if m.on(q.0, q.1) && seen.insert(q) { todo.push(q) } } }
        assert_eq!(seen.len(), m.count());
        // The terminals, the crossing of the motorways and the end of the old avenue.
        for p in [[17816.0, 10619.0], [17930.0, 8600.0], [8300.0, 7760.0]] { assert!(m.holds(p, RIM), "{p:?}") }
    }
    #[test]
    fn a_piece_in_the_west_moves_the_corner_and_not_the_box() {
        let (m, old) = (Region::new(-5000.0, -4250.0, 30, 24, &[&AIRPORT[..], &XOCASAN[..]].concat()), map());
        assert_eq!((m.west, m.first_west(), m.first(), m.count()), (-6000.0, -5000.0, (30, 24), old.count() + 8));
        // Every old square is where it was, and the station has ground 200 m all round.
        for i in 0..60 { for j in 0..60 { let p = [-4900.0 + 397.0 * i as f64, -4200.0 + 251.0 * j as f64]; assert_eq!(m.has(p), old.has(p), "{p:?}") } }
        assert!(m.holds([-5500.0, 5724.0], 260.0) && m.strip([-5500.0, 5724.0]) && !old.has([-5500.0, 5724.0]));
        // Where the piece touches the box no edge is left; elsewhere in the west it is as before.
        assert!(m.strip([-4960.0, 5700.0]) && !m.strip([-4960.0, 0.0]) && m.holds([-4937.0, 0.0], 59.0));
    }
    #[test]
    fn nothing_new_begins_away_from_the_strip() {
        let m = map();
        // Between the last street of the old box and the end of its tiles, in the west, the south and the north-west.
        for p in [[-4937.0, 0.0], [0.0, -4188.0], [0.0, 7689.9], [9938.0, 0.0]] { assert!(m.holds(p, 59.0) && !m.strip(p), "{p:?}") }
        assert!(m.strip([9938.0, 7600.0]) && m.strip([9000.0, 7720.0]) && !m.strip([9000.0, 8200.0]) && !m.strip([10300.0, 7300.0]));
    }
    #[test]
    fn the_outline_closes_and_has_the_map_on_its_left() {
        let m = map();
        let l = m.outline();
        let mut sum = 0.0;
        for (a, b) in &l {
            assert!(l.iter().any(|x| x.0 == *b), "no piece goes on at {b:?}");
            let d = crate::dist(*a, *b);
            let (mid, left) = (crate::mix(*a, *b, 0.5 + 0.001 / d), [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]);
            assert!(m.has([mid[0] + left[0], mid[1] + left[1]]) && !m.has([mid[0] - left[0], mid[1] - left[1]]), "{a:?} {b:?}");
            sum += (a[0] * b[1] - b[0] * a[1]) / 2.0;
        }
        assert!((sum - m.count() as f64 * TILE * TILE).abs() < 1.0);
    }
}
