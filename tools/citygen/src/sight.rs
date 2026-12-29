//! Whether a driver sees the red M of a metro station from the street, and which trees have to go for it. The same measure as the test in the game (BakuMetroSigns.cpp): leaves fill an egg inside of the
//! tree's box, the trunk hides nothing, and three of five spots of the sign have to be free.
use crate::dist;
use std::collections::HashSet;

/// How high over the pavement the middle of the sign is, how far its spots lie from it, and the eye of a driver over the street.
const HIGH: f64 = 5.6;
const ASIDE: f64 = 0.42;
const EYE: f64 = 1.25;
/// From where he looks: farther away it is a dot, nearer he has seen it.
pub const FROM: [f64; 2] = [30.0, 105.0];

/// A building may hide it from so many of them, as in the test in the game.
pub const WALLED: f64 = 0.1;

/// Whether the line from `a` to `b` goes through the triangle.
pub fn crosses(a: [f64; 3], b: [f64; 3], t: &[[f64; 3]; 3]) -> bool {
    let less = |p: [f64; 3], q: [f64; 3]| [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
    let cross = |p: [f64; 3], q: [f64; 3]| [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
    let dot = |p: [f64; 3], q: [f64; 3]| p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
    let (d, u, v) = (less(b, a), less(t[1], t[0]), less(t[2], t[0]));
    let p = cross(d, v);
    let det = dot(u, p);
    if det.abs() < 1e-12 { return false }
    let s = less(a, t[0]);
    let q = cross(s, u);
    let (x, y, along) = (dot(s, p) / det, dot(d, q) / det, dot(v, q) / det);
    x >= 0.0 && y >= 0.0 && x + y <= 1.0 && (0.0..=1.0).contains(&along)
}

/// The eye of a driver on the street at `eye`, and the five spots of the sign over `foot` as he sees them.
fn spots(foot: [f64; 3], eye: [f64; 3]) -> ([f64; 3], [[f64; 3]; 5]) {
    let (l, eye) = (dist([foot[0], foot[1]], [eye[0], eye[1]]).max(1e-6), [eye[0], eye[1], eye[2] + EYE]);
    let u = [(foot[1] - eye[1]) / l * ASIDE, -(foot[0] - eye[0]) / l * ASIDE];
    (eye, [(0.0, 0.0), (1.0, 1.0), (-1.0, 1.0), (1.0, -1.0), (-1.0, -1.0)].map(|(x, z)| [foot[0] + u[0] * x, foot[1] + u[1] * x, foot[2] + HIGH + ASIDE * z]))
}

/// Whether the walls hide three or more of the five spots from him.
pub fn walled(foot: [f64; 3], eye: [f64; 3], walls: &[[[f64; 3]; 3]]) -> bool {
    let (eye, all) = spots(foot, eye);
    all.iter().filter(|p| walls.iter().any(|t| crosses(eye, **p, t))).count() > 2
}

/// The leaves of one tree: the middle and half the size of the egg.
#[derive(Clone, Copy)]
pub struct Crown { pub at: [f64; 3], pub half: [f64; 2] }
impl Crown {
    pub fn new(at: [f64; 3], size: f64, wide: f64, high: f64) -> Crown {
        Crown { at: [at[0], at[1], at[2] + 0.65 * high * size], half: [wide * size / 2.0 * 0.85, 0.7 * high * size / 2.0 * 0.85] }
    }
    fn hides(&self, a: [f64; 3], b: [f64; 3]) -> bool {
        let s = [self.half[0], self.half[0], self.half[1]];
        let (a, b) = ([0, 1, 2].map(|k| (a[k] - self.at[k]) / s[k]), [0, 1, 2].map(|k| (b[k] - self.at[k]) / s[k]));
        let d = [0, 1, 2].map(|k| b[k] - a[k]);
        let t = (-(0..3).map(|k| a[k] * d[k]).sum::<f64>() / d.iter().map(|x| x * x).sum::<f64>().max(1e-9)).clamp(0.0, 1.0);
        (0..3).map(|k| (a[k] + d[k] * t).powi(2)).sum::<f64>() < 1.0
    }
}

/// Which crowns hide each of the five spots of the sign over `foot` from somebody at `eye` (the street under him).
fn before(foot: [f64; 3], eye: [f64; 3], crowns: &[(usize, Crown)]) -> [Vec<usize>; 5] {
    let (eye, all) = spots(foot, eye);
    all.map(|spot| crowns.iter().filter(|(_, c)| c.hides(eye, spot)).map(|x| x.0).collect())
}

/// The trees that go, so that the sign is seen from `share` of the places: always the one next that hides it from most of those where only few are in the way. And the part that sees it before and after.
pub fn open(foot: [f64; 3], eyes: &[[f64; 3]], crowns: &[(usize, Crown)], share: f64) -> (HashSet<usize>, [f64; 2]) {
    let all: Vec<[Vec<usize>; 5]> = eyes.iter().map(|e| before(foot, *e, crowns)).collect();
    let mut gone: HashSet<usize> = HashSet::new();
    let part = |n: usize| if eyes.is_empty() { 1.0 } else { n as f64 / eyes.len() as f64 };
    let mut first = None;
    loop {
        let left = |v: &Vec<usize>| v.iter().filter(|i| !gone.contains(i)).count();
        let shut: Vec<&[Vec<usize>; 5]> = all.iter().filter(|s| s.iter().filter(|v| left(v) == 0).count() < 3).collect();
        let now = part(all.len() - shut.len());
        let was = *first.get_or_insert(now);
        if now >= share || shut.is_empty() { return (gone, [was, now]) }
        let mut worth: std::collections::BTreeMap<usize, f64> = Default::default();
        for s in shut {
            let need: std::collections::BTreeSet<usize> = s.iter().flatten().copied().filter(|i| !gone.contains(i)).collect();
            for i in &need { *worth.entry(*i).or_default() += 1.0 / (need.len() * need.len()) as f64 }
        }
        let Some(best) = worth.into_iter().max_by(|a, b| a.1.total_cmp(&b.1).then(b.0.cmp(&a.0))) else { return (gone, [was, now]) };
        gone.insert(best.0);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn row() -> Vec<(usize, Crown)> { (0..9).map(|i| (i, Crown::new([20.0 + 8.0 * i as f64, 4.0, 0.0], 1.0, 7.0, 7.9))).collect() }

    /// What is higher than 4.5 m of the halls 1 and 3 over the stairs of Dərnəgül (their unseen walls): the hall and three corners a line, in metres from the hall's own place.
    fn hall(which: &str) -> Vec<[[f64; 3]; 3]> {
        include_str!("sight_hall.txt").lines().filter_map(|l| l.strip_prefix(which)).map(|l| { let v: Vec<f64> = l.split_whitespace().map(|x| x.parse().unwrap()).collect(); [0, 1, 2].map(|k| [v[3 * k], v[3 * k + 1], v[3 * k + 2]]) }).collect()
    }
    /// From how many of 24 sides, 90 m away, the hall hides the sign that stands there.
    fn sides(which: &str, at: [f64; 2]) -> Vec<usize> {
        (0..24).filter(|k| { let a = std::f64::consts::TAU * *k as f64 / 24.0; walled([at[0], at[1], 0.0], [at[0] + 90.0 * a.cos(), at[1] + 90.0 * a.sin(), 0.0], &hall(which)) }).collect()
    }

    #[test]
    fn the_hall_hides_the_post_beside_it_at_dernegul_1_and_not_one_before_it() {
        assert_eq!(sides("1 ", [-3.8, 7.3]), [1, 2, 3, 4], "where the post was: 0.4 m beside the glass");
        assert!(!sides("1 ", [-3.8, 13.0]).iter().any(|k| (0..=12).contains(k)), "before the gable the street on that side sees it");
    }

    #[test]
    fn the_hall_hides_the_post_beside_it_at_dernegul_3_from_its_gable_end() {
        assert_eq!(sides("3 ", [-3.5, 0.0]), [4, 5, 6]);
    }

    #[test]
    fn a_tree_hides_what_is_behind_its_leaves_and_not_what_is_beside_them_or_under_them() {
        let c = Crown::new([50.0, 0.0, 0.0], 1.0, 7.0, 7.9);
        assert!(c.hides([100.0, 0.0, 1.25], [0.0, 0.0, 8.0]));
        assert!(!c.hides([100.0, 9.0, 1.25], [0.0, 9.0, 8.0]), "beside it");
        assert!(!c.hides([100.0, 0.0, 1.25], [0.0, 0.0, 1.6]), "past the trunk");
    }

    #[test]
    fn only_the_trees_in_the_way_go_and_no_more_than_needed() {
        // The sign on the pavement, a row of trees along the kerb, cars on the street beside it.
        let eyes: Vec<[f64; 3]> = (0..15).map(|i| [30.0 + 5.0 * i as f64, 9.0, 0.0]).collect();
        let (gone, [was, now]) = open([0.0, 0.0, 0.0], &eyes, &row(), 0.75);
        assert!(was < 0.75 && now >= 0.75, "{was} {now}");
        assert!(!gone.is_empty() && gone.len() < 5, "{gone:?}");
        let (none, [a, b]) = open([0.0, 0.0, 0.0], &eyes, &[(7, Crown::new([50.0, -20.0, 0.0], 1.0, 7.0, 7.9))], 0.75);
        assert!(none.is_empty() && a == 1.0 && b == 1.0);
    }
}
