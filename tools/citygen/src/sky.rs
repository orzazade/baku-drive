//! What is seen from above: the real trees (`bin/trees.rs` finds them) and how green the ground is in summer.
use crate::osm::P;
use crate::tree::{Mix, KINDS};
use std::io::Read;

/// A real tree: its place and its height in metres; how green the spot is in winter and in summer, 0 to 1.
#[derive(Clone, Copy, Debug)]
pub struct Tree { pub at: P, pub high: f64, pub winter: Option<f64>, pub summer: Option<f64> }

fn open(path: &str) -> Vec<u8> {
    let mut b = vec![];
    flate2::read::GzDecoder::new(std::fs::File::open(path).expect(path)).read_to_end(&mut b).expect(path);
    b
}
fn share(b: u8) -> Option<f64> { (b > 0).then(|| (b as f64 - 1.0) / 254.0) }

pub fn trees(path: &str) -> Vec<Tree> {
    let whole = |c: &[u8]| i32::from_le_bytes(c.try_into().unwrap()) as f64 / 10.0;
    open(path).chunks_exact(12).map(|c| Tree { at: [whole(&c[0..4]), whole(&c[4..8])], high: c[8] as f64 / 8.0, winter: share(c[10]), summer: share(c[11]) }).collect()
}

/// Is this a tree that keeps its leaves? Then its spot is green in winter too. Under a bare tree weeds are a little green after the rain, but less than its leaves in summer.
pub fn evergreen(t: &Tree) -> bool { match (t.winter, t.summer) { (Some(w), Some(s)) => w >= 0.22 && w >= s - 0.04, _ => false } }

/// Kinds of trees with their usual heights, evergreens first.
const GREEN: Mix = &[(0, 22.0), (2, 26.0), (1, 12.0), (18, 10.0), (17, 18.0), (7, 6.0), (4, 24.0)];
const BARE: Mix = &[(5, 16.0), (6, 20.0), (10, 34.0), (9, 30.0)];
const LOW: Mix = &[(4, 30.0), (9, 30.0), (14, 22.0), (15, 18.0)];

/// What may stand at the spot, in a park, a yard or a field where nobody has written down the kind.
pub fn mix(t: &Tree) -> Vec<(usize, f64)> {
    let all = if t.high < 3.4 { LOW } else if evergreen(t) { GREEN } else { BARE };
    // Nobody saw a plane of 4 m or an olive of 12: a kind counts less the further it is from its own height.
    all.iter().map(|(k, w)| { let r = (t.high / KINDS[*k].2).ln().abs(); (*k, w * (-(r / 0.45).powi(2)).exp() + 1e-6) }).collect()
}

/// The scout's words are for a whole street, the satellite saw this one spot: of the kinds they name only those that fit it grow here. When none of them does, the satellite knows better.
pub fn fitting(words: Vec<(usize, f64)>, t: &Tree) -> Vec<(usize, f64)> {
    let green = evergreen(t);
    let bare = matches!((t.winter, t.summer), (Some(w), Some(s)) if w < 0.16 && s > w + 0.1);
    if !green && !bare { return words }
    let keeps = |k: usize| matches!(k, 0..=4 | 7 | 8 | 11 | 12 | 17 | 18);
    let fit: Vec<_> = words.into_iter().filter(|x| keeps(x.0) == green).collect();
    if fit.is_empty() { mix(t) } else { fit }
}

/// How green the ground is in summer.
pub struct Green { x0: f64, y0: f64, step: f64, w: usize, v: Vec<u8> }
impl Green {
    pub fn read(path: &str) -> Green {
        let b = open(path);
        let head = |k: usize| f32::from_le_bytes(b[k * 4..k * 4 + 4].try_into().unwrap()) as f64;
        Green { x0: head(0), y0: head(1), step: head(2), w: head(3) as usize, v: b[16..].to_vec() }
    }
    pub fn at(&self, p: P) -> f64 {
        let (x, y) = (((p[0] - self.x0) / self.step - 0.5).max(0.0), ((p[1] - self.y0) / self.step - 0.5).max(0.0));
        let h = self.v.len() / self.w;
        let (i, j) = ((x as usize).min(self.w - 2), (y as usize).min(h - 2));
        let (a, b) = ((x - i as f64).min(1.0), (y - j as f64).min(1.0));
        let v = |i: usize, j: usize| share(self.v[j * self.w + i]).unwrap_or(0.1);
        (v(i, j) * (1.0 - a) + v(i + 1, j) * a) * (1.0 - b) + (v(i, j + 1) * (1.0 - a) + v(i + 1, j + 1) * a) * b
    }
    /// 0: straw and dust in August. 1: a lawn somebody waters. A narrow lawn shares its dots with the street, so the greenest spot 6 m round counts.
    pub fn lush(&self, p: P) -> f32 {
        let most = [[0.0, 0.0], [6.0, 0.0], [-6.0, 0.0], [0.0, 6.0], [0.0, -6.0]].iter().map(|d| self.at([p[0] + d[0], p[1] + d[1]])).fold(0.0, f64::max);
        ((most - 0.17) / 0.21).clamp(0.0, 1.0) as f32
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tree(high: f64, winter: f64, summer: f64) -> Tree { Tree { at: [0.0, 0.0], high, winter: Some(winter), summer: Some(summer) } }

    #[test]
    fn a_street_of_planes_has_pines_where_it_is_green_in_winter() {
        let tree = |winter, summer| Tree { at: [0.0, 0.0], high: 9.0, winter: Some(winter), summer: Some(summer) };
        let planes = || vec![(5, 1.0)];
        let both = || vec![(5, 1.0), (0, 1.0)];
        assert!(fitting(planes(), &tree(0.45, 0.42)).iter().all(|x| x.0 != 5));
        assert_eq!(fitting(both(), &tree(0.45, 0.42)), [(0, 1.0)]);
        assert_eq!(fitting(both(), &tree(0.10, 0.40)), [(5, 1.0)]);
        // Neither green nor bare for sure: the words stay.
        assert_eq!(fitting(both(), &tree(0.20, 0.30)), both());
    }
    #[test]
    fn a_tree_green_in_winter_is_a_pine_and_a_bare_one_a_plane() {
        let first = |t: &Tree| { let m = mix(t); KINDS[m.iter().max_by(|a, b| a.1.total_cmp(&b.1)).unwrap().0].0 };
        assert!(first(&tree(11.0, 0.45, 0.42)).starts_with("EldarPine"));
        assert!(first(&tree(13.0, 0.15, 0.45)).starts_with("Plane"));
        assert!(first(&tree(4.3, 0.4, 0.4)).starts_with("Olive"));
    }

    #[test]
    fn a_watered_lawn_is_lush_and_a_field_is_not() {
        let mut v = vec![30u8; 100];
        v[73] = 140;
        let g = Green { x0: 0.0, y0: 0.0, step: 10.0, w: 10, v };
        // The third square to the east and the seventh to the north, not the other way round.
        assert!(g.lush([35.0, 75.0]) > 0.95 && g.lush([75.0, 35.0]) < 0.01 && g.lush([15.0, 15.0]) < 0.01);
    }
}
