//! Traffic lights that change. Two roads cross: while one has green the other has red. Every light of a crossing tells the same time: the material of its three
//! lamps and the cars (tools/traffic, BakuTraffic.cpp) count from the clock of the game with the same two numbers, `shift` and `green`.
use crate::{chance, dist, osm::{Map, P}, things::Thing, Net};
use std::collections::HashMap;

/// One round in seconds. The lamps and the cars read it from the city.
pub const ROUND: f64 = 44.0;
pub const AMBER: f64 = 3.0;
const EMPTY: f64 = 1.0; // red for all, so that the last ones get out

/// Where a driver waits. `post`: where the light stands, if it `stands`: some find no room; `line`: the middle of the street beside it; `way`: how the driver looks; `cross`: the crossing it is for.
#[derive(Clone, Debug)]
pub struct Stop { pub post: P, pub line: P, pub way: P, pub cross: P, pub wide: f64, pub shift: f64, pub green: f64, pub stands: bool }

/// Photos saw traffic lights where the map has none. Each group of them belongs to the nearest crossing of two real streets.
pub fn from_photos(seen: &[Thing], m: &Map, net: &Net) -> Vec<P> {
    let mut arms: HashMap<usize, (usize, f64)> = HashMap::new();
    for (r, l) in m.roads.iter().zip(&net.roads) {
        if r.kind == "service" || r.kind == "living_street" { continue }
        for (n, i) in l.iter().enumerate() { let a = arms.entry(*i).or_default(); a.0 += if n == 0 || n + 1 == l.len() { 1 } else { 2 }; a.1 = a.1.max(r.width) }
    }
    let mut cross: Vec<(usize, P)> = arms.iter().filter(|(_, a)| a.0 > 2 && a.1 >= 7.0).map(|(i, _)| (*i, net.p[*i])).collect();
    cross.sort_by_key(|c| c.0);
    let mut groups: Vec<Vec<P>> = vec![];
    for t in seen.iter().filter(|t| t.kind.contains("traffic-light")) {
        if m.signals.iter().any(|s| dist(*s, t.at) < 40.0) { continue }
        match groups.iter_mut().find(|g| dist(g[0], t.at) < 40.0) { Some(g) => g.push(t.at), None => groups.push(vec![t.at]) }
    }
    let mut out: Vec<P> = vec![];
    // One sighting alone may be a mistake or stand far from its place.
    for g in groups.iter().filter(|g| g.len() > 1) {
        let mid = [0, 1].map(|k| g.iter().map(|p| p[k]).sum::<f64>() / g.len() as f64);
        let Some(c) = cross.iter().map(|c| c.1).min_by(|a, b| dist(*a, mid).total_cmp(&dist(*b, mid))) else { continue };
        if dist(c, mid) < 35.0 && !out.iter().any(|o| dist(*o, c) < 1.0) { out.push(c) }
    }
    out
}

/// Gives every stop its time, and says how many crossings there are, and at how many two ways that cross have green together: where three roads meet like a star.
/// Crossings nearer than 40 m to each other are one: the two halves of a wide road change together.
pub fn times(stops: &mut [Stop]) -> (usize, usize) {
    let mut of: Vec<usize> = (0..stops.len()).collect();
    fn top(of: &mut [usize], mut i: usize) -> usize { while of[i] != i { of[i] = of[of[i]]; i = of[i] } i }
    for i in 0..stops.len() { for j in 0..i { if dist(stops[i].cross, stops[j].cross) < 40.0 { let (a, b) = (top(&mut of, i), top(&mut of, j)); let (lo, hi) = (a.min(b), a.max(b)); of[hi] = lo } } }
    let mut groups: std::collections::BTreeMap<usize, Vec<usize>> = Default::default();
    for i in 0..stops.len() { groups.entry(top(&mut of, i)).or_default().push(i) }
    for g in groups.values() {
        // Two roads take turns. Which stops belong together? Those that look along the same line, forth or back: the two ways that all stops lie nearest to.
        let angle = |a: usize, b: usize| { let (a, b) = (stops[a].way, stops[b].way); (a[0] * b[0] + a[1] * b[1]).abs().min(1.0).acos().to_degrees() };
        let mut pairs: Vec<(usize, usize)> = vec![];
        for i in g { for j in g { if i < j && angle(*i, *j) > 40.0 { pairs.push((*i, *j)) } } }
        let off = |p: &(usize, usize)| g.iter().map(|k| angle(*k, p.0).min(angle(*k, p.1)).powi(2)).sum::<f64>();
        let split = pairs.iter().min_by(|a, b| off(a).total_cmp(&off(b)));
        let first: Vec<bool> = g.iter().map(|k| split.is_none_or(|p| angle(*k, p.0) <= angle(*k, p.1))).collect();
        // The one with more asphalt has green for longer.
        let asphalt = |which: bool| g.iter().zip(&first).filter(|x| *x.1 == which).map(|x| stops[*x.0].wide.powi(2)).sum::<f64>();
        let main: Vec<bool> = { let bigger = split.is_none() || asphalt(true) >= asphalt(false); first.iter().map(|f| *f == bigger).collect() };
        let shift = chance(stops[g[0]].cross, 71);
        let long = if split.is_none() { 30.0 } else { 22.0 };
        let next = long + AMBER + EMPTY;
        for (i, main) in g.iter().zip(main) {
            let x = &mut stops[*i];
            (x.shift, x.green) = if main { (shift, long / ROUND) } else { ((shift - next / ROUND).rem_euclid(1.0), (ROUND - next - AMBER - EMPTY) / ROUND) };
        }
    }
    let star = groups.values().filter(|g| g.iter().any(|i| g.iter().any(|j| { let (a, b) = (&stops[*i], &stops[*j]); a.shift == b.shift && (a.way[0] * b.way[0] + a.way[1] * b.way[1]).abs() < 0.64 }))).count();
    (groups.len(), star)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn stop(cross: P, way: P, wide: f64) -> Stop { Stop { post: cross, line: cross, way, cross, wide, shift: 0.0, green: 0.0, stands: true } }
    #[test]
    fn a_bent_street_keeps_its_two_ends_together() {
        // The through road bends by 38 degrees at the crossing, the side road comes in between.
        let way = |d: f64| [d.to_radians().cos(), d.to_radians().sin()];
        let mut all = vec![stop([0.0, 0.0], way(0.0), 5.0), stop([0.0, 0.0], way(218.0), 5.0), stop([0.0, 0.0], way(112.0), 8.0)];
        times(&mut all);
        assert_eq!(all[0].shift, all[1].shift);
        assert!(all[2].shift != all[0].shift && all[2].green > all[0].green);
    }
    /// 2: green, 1: amber, 0: red.
    fn shows(s: &Stop, t: f64) -> usize { let p = (t / ROUND + s.shift).fract(); if p < s.green { 2 } else if p < s.green + AMBER / ROUND { 1 } else { 0 } }

    #[test]
    fn never_green_for_both_roads() {
        let r = 0.5f64.sqrt();
        let mut all = vec![stop([0.0, 0.0], [r, r], 7.0), stop([12.0, 0.0], [-r, -r], 7.0), stop([0.0, 0.0], [r, -r], 4.0), stop([12.0, 0.0], [-r, r], 4.0), stop([500.0, 0.0], [1.0, 0.0], 5.0)];
        assert_eq!(times(&mut all), (2, 0));
        assert_eq!((all[0].shift, all[0].green), (all[1].shift, all[1].green));
        assert_eq!((all[2].shift, all[2].green), (all[3].shift, all[3].green));
        let mut sum = [0, 0];
        for t in 0..4400 {
            let t = 1000.0 + t as f64 / 100.0;
            let (a, b) = (shows(&all[0], t), shows(&all[2], t));
            assert!(a == 0 || b == 0, "at {t} both roads may go");
            sum[0] += (a == 2) as i32; sum[1] += (b == 2) as i32;
        }
        assert!((sum[0] - 2200).abs() < 5 && (sum[1] - 1400).abs() < 5, "{sum:?}");
        assert!((all[4].green - 30.0 / ROUND).abs() < 1e-9);
    }
    #[test]
    fn two_roads_as_wide_as_each_other_take_turns() {
        for turn in [55.0f64, 75.0, 90.0, 110.0] { for more in [0.0, 0.4, -0.4] { for first in [0.0f64, 20.0, 44.0, 90.0] {
            let way = |d: f64| [d.to_radians().cos(), d.to_radians().sin()];
            let mut all: Vec<Stop> = [first, first + 180.0, first + turn, first + turn + 180.0].iter().enumerate().map(|(k, d)| stop([k as f64, 0.0], way(*d), if k < 2 { 7.0 } else { 7.0 + more })).collect();
            times(&mut all);
            assert_eq!((all[0].shift, all[2].shift), (all[1].shift, all[3].shift));
            for t in 0..440 { let t = t as f64 / 10.0; assert!(shows(&all[0], t) == 0 || shows(&all[2], t) == 0, "{turn} {more} {first}: both may go at {t}") }
        } } }
    }
}
