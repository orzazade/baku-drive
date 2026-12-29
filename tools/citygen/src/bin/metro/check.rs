//! Looks at the finished tracks only, and knows nothing of how they were found.
use crate::lay::{Free, Track};
use crate::plan::{bend, dist, dot, nearest, sub, unit, P, RADIUS};
use crate::rise::STEEP;
use crate::stations::Station;
use crate::TOP;
use std::collections::HashMap;

/// Earth over a tunnel, and between two.
const COVER: f64 = 5.0;
const EARTH: f64 = 4.0;
/// From the rail down to the underside of the thickest tunnel.
const UNDER: f64 = 1.25;
/// The longest way out of the ground, from full cover to the station in the open.
const CLIMB: usize = 420;
/// How far the line may leave the one on the map. The green line below 28 May has to: see VIA.
const STRAY: f64 = 70.0;

pub struct World<'a> { pub tracks: &'a [Track], pub stations: &'a [Station], pub rooms: &'a [Free], pub ground: &'a dyn Fn(P) -> f64, pub low: &'a [(P, f64)], pub pieces: &'a [(usize, [f64; 3], [f64; 3], f64)], pub ways: &'a [(String, Vec<[f64; 3]>)] }
#[derive(Default)]
pub struct Found { pub told: Vec<String>, pub wrong: Vec<String> }

fn flat(p: [f64; 3]) -> P { [p[0], p[1]] }
/// Puts the worst place of each track and rule in one line.
struct Worst(HashMap<(&'static str, usize), (f64, String)>);
impl Worst { fn add(&mut self, rule: &'static str, t: usize, by: f64, text: impl Fn() -> String) { let e = self.0.entry((rule, t)).or_insert((f64::MIN, String::new())); if by > e.0 { *e = (by, text()) } } }

pub fn check(w: &World) -> Found {
    let mut f = Found::default();
    let mut bad = Worst(HashMap::new());
    let (mut least, mut most, mut cover, mut over, mut apart, mut stray, mut sum) = (f64::MAX, 0.0f64, f64::MAX, f64::MAX, f64::MAX, (0.0f64, 0.0f64), 0.0);
    if w.tracks.is_empty() || w.pieces.is_empty() { f.wrong.push("there is no track".into()); return f }
    for (k, t) in w.tracks.iter().enumerate() {
        let n = t.pts.len();
        let long: f64 = t.pts.windows(2).map(|q| dist(flat(q[0]), flat(q[1]))).sum();
        sum += long;
        for (end, want, got, dir) in [("begins", &t.start, t.pts[0], unit(sub(flat(t.pts[1]), flat(t.pts[0])))), ("ends", &t.end, t.pts[n - 1], unit(sub(flat(t.pts[n - 1]), flat(t.pts[n - 2]))))] {
            if let Some((p, d)) = want {
                let off = dist(flat(got), flat(*p)).hypot(got[2] - p[2]);
                if off > 0.005 { f.wrong.push(format!("{} {end} {off:.3} m beside the track of the station", t.name)) }
                if dot(dir, *d) < 0.2f64.to_radians().cos() { f.wrong.push(format!("{} {end} {:.2} degrees askew", t.name, dot(dir, *d).min(1.0).acos().to_degrees())) }
            }
        }
        if !t.station && n - t.out > CLIMB { f.wrong.push(format!("{} needs {} m to climb out of the ground", t.name, n - t.out)) }
        for i in 0..n {
            let p = t.pts[i];
            if i >= 10 && i + 10 < n {
                let r = 1.0 / bend(flat(t.pts[i - 10]), flat(p), flat(t.pts[i + 10]));
                least = least.min(r);
                if r < RADIUS { bad.add("bend", k, -r, || format!("{} bends with {r:.0} m at {:.0?}", t.name, flat(p))) }
            }
            if i >= 5 && i + 5 < n {
                let s = (t.pts[i + 5][2] - t.pts[i - 5][2]).abs() / dist(flat(t.pts[i - 5]), flat(t.pts[i + 5]));
                most = most.max(s);
                if s > STEEP { bad.add("steep", k, s, || format!("{} climbs {:.1} % at {:.0?}", t.name, s * 100.0, flat(p))) }
            }
            if t.station || i >= t.out { continue }
            let c = (w.ground)(flat(p)) - p[2] - TOP;
            cover = cover.min(c);
            if c < COVER { bad.add("cover", k, -c, || format!("{} lies only {c:.1} m under the ground at {:.0?}", t.name, flat(p))) }
            if !t.drawn.is_empty() {
                let d = nearest(&t.drawn, flat(p)).1;
                stray = (stray.0.max(d), stray.1 + d / 1000.0);
                // A station that itself stands beside the drawn line takes its line along.
                let more = [&t.start, &t.end].into_iter().flatten().filter(|e| dist(flat(e.0), flat(p)) < 600.0).map(|e| nearest(&t.drawn, flat(e.0)).1).fold(0.0, f64::max);
                if d > STRAY + more { bad.add("stray", k, d, || format!("{} lies {d:.0} m beside the line on the map at {:.0?}", t.name, flat(p))) }
            }
        }
    }
    let cell = |p: P| ((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64);
    let mut grid: HashMap<(i64, i64), Vec<(usize, usize)>> = HashMap::new();
    for (k, t) in w.tracks.iter().enumerate() { for i in (0..t.pts.len()).step_by(2) { if i < t.out { grid.entry(cell(flat(t.pts[i]))).or_default().push((k, i)) } } }
    let around = |p: P| { let c = cell(p); (-1..=1).flat_map(move |a| (-1..=1).map(move |b| (c.0 + a, c.1 + b))) };
    // Roads and ways below the ground.
    for (q, z) in w.low { for c in around(*q) { for &(k, i) in grid.get(&c).into_iter().flatten() {
        let t = &w.tracks[k];
        if t.station || dist(flat(t.pts[i]), *q) > t.wide + 0.5 { continue }
        let c = z - t.pts[i][2] - TOP;
        over = over.min(c);
        if c < 0.5 { bad.add("low", k, -c, || format!("{} passes only {c:.1} m under a road or way that lies in the ground at {q:.0?}", t.name)) }
    } } }
    // Tunnel beside tunnel.
    for (k, t) in w.tracks.iter().enumerate() { for i in (0..t.pts.len().min(t.out)).step_by(2) { for c in around(flat(t.pts[i])) { for &(m, j) in grid.get(&c).into_iter().flatten() {
        let u = &w.tracks[m];
        if m <= k || (t.station && u.station && t.line == u.line) { continue }
        let (p, q) = (t.pts[i], u.pts[j]);
        // Two tracks one after the other, or one that is the same as the other in its dead end.
        if t.line == u.line && t.side == u.side && t.part.abs_diff(u.part) == 1 { continue }
        let flat_gap = (dist(flat(p), flat(q)) - t.wide - u.wide).max(0.0);
        let high = ((p[2] - q[2]).abs() - TOP - UNDER).max(0.0);
        let gap = flat_gap.hypot(high);
        if gap >= EARTH { continue }
        let room = w.rooms.iter().filter(|r| r.tracks.contains(&k) && r.tracks.contains(&m)).map(|r| r.pts.iter().map(|x| dist(*x, flat(p)).min(dist(*x, flat(q)))).fold(f64::MAX, f64::min)).fold(f64::MAX, f64::min);
        if room < 1.5 || (room < 150.0 && gap > 0.4) { continue }
        // The two at the front to the open lie nine metres apart, as the front asks.
        if t.out < t.pts.len() && u.out < u.pts.len() && gap > 3.4 { continue }
        apart = apart.min(gap);
        bad.add("near", k, -gap, || format!("{} has only {gap:.1} m of earth to {} at {:.0?}", t.name, u.name, flat(p)));
    } } } }
    // The pieces have to stand end to end on their track.
    let mut wedge = 0.0f64;
    for (t, a, b, k) in w.pieces {
        let off = [a, b].map(|p| nearest(&w.tracks[*t].pts.iter().map(|q| flat(*q)).collect::<Vec<_>>(), flat(*p)).1).into_iter().fold(0.0, f64::max);
        wedge = wedge.max((k - 1.0).abs());
        if off > 0.15 || !(0.5..1.5).contains(k) { bad.add("piece", *t, off.max(k - 1.0), || format!("a piece of {} stands {off:.2} m beside it, length {k:.3}", w.tracks[*t].name)) }
    }
    // A train finds no gap and no corner on its way.
    for (name, way) in w.ways {
        for q in way.windows(2) { let d = dist(flat(q[0]), flat(q[1])); if d > 1.6 || (q[1][2] - q[0][2]).abs() > 0.07 { f.wrong.push(format!("the way of {name} has a gap of {d:.1} m at {:.0?}", flat(q[0]))); break } }
        for q in way.windows(11).step_by(3) { let (a, b) = (unit(sub(flat(q[5]), flat(q[0]))), unit(sub(flat(q[10]), flat(q[5])))); if dot(a, b) < 2.2f64.to_radians().cos() { f.wrong.push(format!("the way of {name} has a corner at {:.0?}", flat(q[5]))); break } }
    }
    let mut lines: Vec<(&(&str, usize), &(f64, String))> = bad.0.iter().collect();
    lines.sort_by(|a, b| a.0.cmp(b.0));
    f.wrong.extend(lines.iter().map(|l| l.1 .1.clone()));
    if apart == f64::MAX { apart = EARTH }
    f.told.push(format!("{:.1} km of track in {} parts, {} pieces, {} rooms, {} stations", sum / 1000.0, w.tracks.len(), w.pieces.len(), w.rooms.len(), w.stations.len()));
    f.told.push(format!("tightest curve {least:.0} m, steepest {:.2} %, earth over a tunnel at least {cover:.1} m, under roads and ways at least {over:.1} m, between tunnels at least {apart:.1} m", most * 100.0));
    f.told.push(format!("beside the drawn line at most {:.0} m, pieces stretched at most {:.1} %", stray.0, wedge * 100.0));
    f
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Two tracks side by side, straight, 20 m under flat ground, from station to station.
    struct Case { tracks: Vec<Track>, low: Vec<(P, f64)>, pieces: Vec<(usize, [f64; 3], [f64; 3], f64)>, ways: Vec<(String, Vec<[f64; 3]>)>, rooms: Vec<Free> }
    fn good() -> Case {
        let track = |side: usize, y: f64| { let pts: Vec<[f64; 3]> = (0..=600).map(|x| [x as f64, y, -20.0]).collect(); Track { name: ["right", "left"][side].into(), line: 0, part: 1, side, station: false, wide: 2.75, drawn: vec![[0.0, 0.0], [600.0, 0.0]], out: pts.len(), start: Some((pts[0], [1.0, 0.0])), end: Some((pts[600], [1.0, 0.0])), pts } };
        let tracks = vec![track(0, -10.0), track(1, 10.0)];
        Case { pieces: vec![(0, tracks[0].pts[0], tracks[0].pts[10], 1.0)], ways: vec![("a".into(), tracks[0].pts.clone())], tracks, low: vec![], rooms: vec![] }
    }
    fn wrong(c: &Case) -> Vec<String> { check(&World { tracks: &c.tracks, stations: &[], rooms: &c.rooms, ground: &|_| 0.0, low: &c.low, pieces: &c.pieces, ways: &c.ways }).wrong }
    /// Breaks the good case in one way; only the one rule may speak, and it has to.
    fn only(says: &str, spoil: impl Fn(&mut Case)) {
        assert_eq!(wrong(&good()), Vec::<String>::new());
        let mut c = good();
        spoil(&mut c);
        let w = wrong(&c);
        assert!(!w.is_empty() && w.iter().all(|t| t.contains(says)), "wanted only \"{says}\", got {w:?}");
    }

    #[test] fn an_end_beside_the_station() { only("beside the track of the station", |c| c.tracks[0].end.as_mut().unwrap().0[1] += 0.02) }
    #[test] fn an_end_that_is_askew() { only("askew", |c| c.tracks[0].end.as_mut().unwrap().1 = [0.99995, 0.01]) }
    #[test] fn a_curve_too_tight() { only("bends with", |c| for p in &mut c.tracks[0].pts { let x: f64 = p[0] - 300.0; if x.abs() < 40.0 { p[1] -= 4.0 * (1.0 + (x / 40.0 * std::f64::consts::PI).cos()) } }) }
    #[test] fn a_climb_too_steep() { only("climbs", |c| for t in &mut c.tracks { for p in &mut t.pts { p[2] -= (0.045 * (p[0] - 200.0)).clamp(0.0, 4.5) } t.end.as_mut().unwrap().0[2] -= 4.5 }) }
    #[test] fn too_little_earth_over_it() { only("under the ground", |c| for t in &mut c.tracks { for p in &mut t.pts { p[2] += 10.7 } t.start.as_mut().unwrap().0[2] += 10.7; t.end.as_mut().unwrap().0[2] += 10.7 }) }
    #[test] fn a_road_in_the_way() { only("under a road", |c| c.low.push(([300.0, 10.0], -15.2))) }
    #[test] fn a_tunnel_too_near() { only("of earth to", |c| { for p in &mut c.tracks[1].pts { p[1] = -1.0 } c.tracks[1].start = None; c.tracks[1].end = None }) }
    #[test] fn a_tunnel_that_crosses() { only("of earth to", |c| { let pts: Vec<[f64; 3]> = (0..=200).map(|y| [300.0, y as f64 - 100.0, -29.0]).collect(); c.tracks.push(Track { name: "other".into(), line: 1, part: 0, side: 0, station: false, wide: 2.75, drawn: vec![], out: pts.len(), start: None, end: None, pts }) }) }
    #[test] fn far_from_the_drawn_line() { only("beside the line on the map", |c| for t in &mut c.tracks { t.drawn = vec![[0.0, 0.0], [150.0, 0.0], [300.0, 120.0], [450.0, 0.0], [600.0, 0.0]] }) }
    #[test] fn a_piece_beside_its_track() { only("a piece of", |c| c.pieces[0].1[1] += 0.3) }
    #[test] fn a_gap_in_the_way_of_the_train() { only("has a gap", |c| { c.ways[0].1.drain(300..303); }) }
    #[test] fn a_corner_in_the_way_of_the_train() { only("has a corner", |c| for p in &mut c.ways[0].1 { p[1] += (p[0] - 300.0).max(0.0) * 0.06 }) }
    #[test] fn no_track_at_all() { only("no track", |c| c.tracks.clear()) }
}
