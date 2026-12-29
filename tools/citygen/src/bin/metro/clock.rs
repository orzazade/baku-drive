//! When every train is where: a loop for each service, there, turn back, back, turn back. All trains of a service run through the same loop, one after the other, so where a train is depends on the clock alone.
use crate::plan::bend;
use crate::stations::NOSE;
use serde_json::{json, Value};
use std::collections::HashMap;

type V = [f64; 3];
/// The 81-765: metres per second each second when it starts and when it brakes, and its top speed.
const UP: f64 = 1.3;
const DOWN: f64 = 1.1;
const TOP: f64 = 80.0 / 3.6;
/// From this speed on the motors give the same power, so it gains less and less.
const FULL: f64 = 12.0;
/// Sideways, in a bend.
const ASIDE: f64 = 1.0;
/// In a dead end.
const SLOW: f64 = 40.0 / 3.6;
/// The jerk is spread over this long.
const SOFT: f64 = 1.2;
/// Seconds between two entries of the table.
pub const TICK: f64 = 0.5;
/// Seconds: from standing to the doors going open, open, from the doors being shut to leaving. Doors take this long to move.
const REST: f64 = 0.8;
const OPEN: f64 = 25.0;
const GO: f64 = 1.2;
const MOVE: f64 = 2.4;
/// The driver walks to the other end.
const TURN: f64 = 35.0;
/// From the middle of a train to the middle of each of its cars.
pub const CARS: [f64; 5] = [40.08, 20.04, 0.0, -20.04, -40.08];

/// One way of a service: its points, metres to each, and stops: station, metres to the nose, side of the doors.
pub struct Way { pub at: Vec<V>, pub far: Vec<f64>, pub stops: Vec<(usize, f64, String)>, /// Where it stands to turn back, and where the other way starts.
    pub end: f64, pub start: f64 }

pub struct Stop { pub station: usize, pub way: usize, pub arrive: f64, pub leave: f64, pub doors: String }
pub struct Service { pub name: String, pub every: f64, pub first: f64, pub trains: usize, pub ways: [Way; 2], /// Metres to the nose and speed at every tick of the loop.
    pub table: Vec<(f64, f64)>, /// When the way back begins.
    pub turn: f64, pub stops: Vec<Stop> }

impl Way {
    pub fn spot(&self, s: f64) -> V {
        let k = self.far.partition_point(|x| *x <= s).clamp(1, self.far.len() - 1);
        let t = (s - self.far[k - 1]) / (self.far[k] - self.far[k - 1]).max(1e-9);
        [0, 1, 2].map(|c| self.at[k - 1][c] + (self.at[k][c] - self.at[k - 1][c]) * t)
    }
}

/// How fast the train may be at every quarter metre from `a` to `b`, standing at both.
fn run(w: &Way, a: f64, b: f64) -> Vec<(f64, f64)> {
    const D: f64 = 0.25;
    let n = ((b - a) / D).ceil() as usize;
    let d = (b - a) / n as f64;
    let flat = |s: f64| { let p = w.spot(s); [p[0], p[1]] };
    let whole = w.far[w.far.len() - 1];
    let mut v: Vec<f64> = (0..=n).map(|i| {
        // The whole train has to be through a bend, not only its nose.
        let s = a + d * i as f64;
        if i % 20 != 0 && i != n { return f64::MAX }
        let mut most = TOP;
        for k in 0..6 { let m = (s - k as f64 * 20.0).clamp(12.0, whole - 12.0); most = most.min((ASIDE / bend(flat(m - 10.0), flat(m), flat(m + 10.0)).max(1e-6)).sqrt()) }
        most
    }).collect();
    let mut last = v[0];
    for x in v.iter_mut() { if *x == f64::MAX { *x = last } else { last = *x } }
    if w.stops.iter().all(|s| s.1 < a + 1.0) || w.stops.iter().all(|s| s.1 > b - 1.0) { for x in &mut v { *x = x.min(SLOW) } }
    v[0] = 0.0;
    v[n] = 0.0;
    for i in 1..=n { let u = v[i - 1]; let g = if u < FULL { UP } else { UP * FULL / u }; v[i] = v[i].min((u * u + 2.0 * g * d).sqrt()) }
    for i in (0..n).rev() { let u = v[i + 1]; v[i] = v[i].min((u * u + 2.0 * DOWN * d).sqrt()) }
    // From speed over the way to way over time.
    const T: f64 = 0.05;
    let mut t = vec![0.0];
    for i in 0..n { t.push(t[i] + 2.0 * d / (v[i] + v[i + 1])) }
    let all = t[n];
    let place = |x: f64| -> f64 { if x <= 0.0 { return a } if x >= all { return b } let k = t.partition_point(|y| *y <= x).clamp(1, n); let u = x - t[k - 1]; let h = t[k] - t[k - 1]; a + d * (k - 1) as f64 + v[k - 1] * u + (v[k] - v[k - 1]) / h * u * u / 2.0 };
    // Spread over SOFT seconds: no jerk at the start and none at the stop, and it still stands exactly on the mark.
    let half = (SOFT / T / 2.0).round() as i64;
    let steps = ((all + SOFT) / T).ceil() as i64;
    let raw: Vec<f64> = (-2 * half - 2..=steps + 2 * half + 2).map(|i| place(i as f64 * T - SOFT / 2.0)).collect();
    let o = 2 * half + 2;
    (0..=(steps as f64 * T / TICK).ceil() as i64).map(|k| {
        let i = ((k as f64 * TICK / T).round() as i64).min(steps);
        let mean = |i: i64| (-half..=half).map(|j| raw[(i + j + o) as usize] * if j.abs() == half { 0.5 } else { 1.0 }).sum::<f64>() / (2 * half) as f64;
        (mean(i), (mean(i + 1) - mean(i - 1)) / (2.0 * T))
    }).collect()
}

/// The loop of one service. `more`: what every stop waits longer; `last`: what the stop or dead end where it turns back does; both in ticks of the table, so nothing is ever between two.
fn turn_round(ways: &[Way; 2], more: usize, last: [usize; 2]) -> (Vec<(f64, f64)>, f64, Vec<Stop>) {
    let wait = |s: f64| (s / TICK).round() as usize;
    let stay = wait(REST + MOVE + OPEN + MOVE + GO) + more;
    let mut table: Vec<(f64, f64)> = vec![];
    let mut stops = vec![];
    let mut turn = 0.0;
    for k in 0..2 {
        let w = &ways[k];
        if k == 1 { turn = table.len() as f64 * TICK }
        let mut marks: Vec<(f64, Option<&(usize, f64, String)>)> = vec![(w.start, None)];
        marks.extend(w.stops.iter().map(|s| (s.1, Some(s))));
        marks.push((w.end, None));
        for (i, (at, stop)) in marks.iter().enumerate() {
            // Where the last stop is the place it turns back, there is no dead end behind it.
            if i > 0 && (at - marks[i - 1].0).abs() > 1.0 { let mut r = run(w, marks[i - 1].0, *at); r.remove(0); let n = r.len(); r[n - 1] = (*at, 0.0); table.extend(r) }
            match stop {
                Some(s) => { let arrive = table.len() as f64 * TICK; let turns = i + 2 == marks.len() && (w.end - at).abs() < 1.0; let n = stay + if turns { last[k] } else { 0 };
                    // A train that turned back at this platform has been standing there with open doors already.
                    if i == 1 && (at - w.start).abs() < 1.0 { let b: &mut Stop = stops.last_mut().unwrap(); b.leave = arrive } else { table.extend(vec![(*at, 0.0); n]); stops.push(Stop { station: s.0, way: k, arrive, leave: table.len() as f64 * TICK, doors: s.2.clone() }) } }
                None if i == 0 && (w.stops[0].1 - w.start).abs() < 1.0 => {}
                None if i > 0 && (at - marks[i - 1].0).abs() < 1.0 => {}
                None => table.extend(vec![(*at, 0.0); if i == 0 { 1 } else { wait(TURN) + last[k] }]),
            }
        }
    }
    (table, turn, stops)
}

pub fn services(ways: Vec<(String, [Way; 2])>) -> Vec<Service> {
    let ticks = |s: f64| (s / TICK).round() as usize;
    let mut out: Vec<Service> = vec![];
    let mut more_red = 0;
    for (name, w) in ways {
        // Two services share the red line up to Nəriman Nərimanov: four minutes each, two for who waits there.
        let every = match name.as_str() { "green" => 180.0, _ => 240.0 };
        let count = w[0].stops.len() + w[1].stops.len();
        let whole = |m: usize, l: [usize; 2]| turn_round(&w, m, l).0.len();
        let miss = |m: usize| (ticks(every) - whole(m, [0, 0]) % ticks(every)) % ticks(every);
        // What is missing to a whole number of trains: a few seconds at every stop, the rest where they turn back. The two on the red line keep the same stops, and nobody stays longer in the dead end they share.
        let more = if name == "bakmil" { more_red } else { (miss(0) / count).min(ticks(5.0)) };
        let rest = miss(more);
        let last = if name == "red" || name == "bakmil" { [rest, 0] } else { [rest - rest / 2, rest / 2] };
        let (table, turn, stops) = turn_round(&w, more, last);
        if name == "red" { more_red = more }
        assert_eq!(table.len() % ticks(every), 0, "{name}: the loop is no whole number of trains");
        out.push(Service { first: if name == "bakmil" { every / 2.0 } else { 0.0 }, trains: table.len() / ticks(every), name, every, ways: w, table, turn, stops });
    }
    out
}

impl Service {
    pub fn length(&self) -> f64 { self.table.len() as f64 * TICK }
    /// Way, metres to the nose and speed of train k.
    pub fn when(&self, k: usize, clock: f64) -> (usize, f64, f64) {
        let t = (clock - self.first - k as f64 * self.every).rem_euclid(self.length());
        let i = (t / TICK) as usize % self.table.len();
        let (a, b) = (self.table[i], self.table[(i + 1) % self.table.len()]);
        let way = usize::from(t >= self.turn);
        let u = t / TICK - i as f64;
        // At the turn the next entry belongs to the other way; the train stands.
        if (a.0 - b.0).abs() > 20.0 { return (way, a.0, 0.0) }
        let (u2, u3) = (u * u, u * u * u);
        (way, a.0 * (2.0 * u3 - 3.0 * u2 + 1.0) + a.1 * TICK * (u3 - 2.0 * u2 + u) + b.0 * (3.0 * u2 - 2.0 * u3) + b.1 * TICK * (u3 - u2), a.1 + (b.1 - a.1) * u)
    }
    /// Middle of each car on the track, always in the order they have on the way there.
    pub fn cars(&self, k: usize, clock: f64) -> [V; 5] {
        let (w, s, _) = self.when(k, clock);
        CARS.map(|c| self.ways[w].spot(s - NOSE + if w == 0 { c } else { -c }))
    }
    pub fn told(&self) -> Value {
        json!({"name": self.name, "every": self.every, "first": self.first, "trains": self.trains, "loop": self.length(), "turn": self.turn, "tick": TICK,
            "places": self.table.iter().map(|p| (p.0 * 1000.0).round() / 1000.0).collect::<Vec<_>>(), "speeds": self.table.iter().map(|p| (p.1 * 1000.0).round() / 1000.0).collect::<Vec<_>>(),
            "stops": self.stops.iter().map(|s| json!({"station": s.station, "way": s.way, "arrive": s.arrive, "open": s.arrive + REST, "shut": s.leave - GO - MOVE, "leave": s.leave, "move": MOVE, "doors": s.doors})).collect::<Vec<_>>()})
    }
}

/// Runs the whole timetable once. All repeats after `every` seconds, so that much is all there is.
pub fn check(all: &[Service], names: &[String]) -> (Vec<String>, Vec<String>) {
    let (mut told, mut wrong) = (vec![], vec![]);
    for s in all {
        let l = s.length();
        let mut quick = (0.0f64, 0.0f64, 0.0f64);
        for i in 0..s.table.len() {
            let (a, b) = (s.table[i], s.table[(i + 1) % s.table.len()]);
            quick.0 = quick.0.max(a.1);
            if (a.0 - b.0).abs() < 20.0 { let g = (b.1 - a.1) / TICK; quick.1 = quick.1.max(g); quick.2 = quick.2.min(g); if b.0 < a.0 - 0.001 { wrong.push(format!("{}: a train runs backwards at {:.0} m", s.name, a.0)); break } }
        }
        if quick.0 > TOP + 0.05 || quick.1 > UP + 0.05 || quick.2 < -1.25 { wrong.push(format!("{}: {:.1} m/s, up {:.2}, down {:.2} m/s2 is more than the train can do", s.name, quick.0, quick.1, quick.2)) }
        // Every stop of the list, and the nose on the mark while the doors are not shut.
        for w in 0..2 { for m in &s.ways[w].stops {
            let Some(x) = s.stops.iter().find(|x| x.station == m.0 && (x.way == w || (m.1 - s.ways[w].start).abs() < 1.0)) else { wrong.push(format!("{}: never stops at {}", s.name, names[m.0])); continue };
            if x.way != w { continue }
            for t in [x.arrive + REST, (x.arrive + x.leave) / 2.0, x.leave - GO] { let (way, at, v) = s.when(0, t + s.first); let off = (at - m.1).abs(); if way == w && (off > 0.2 || v.abs() > 0.001) { wrong.push(format!("{}: stands {off:.2} m beside the mark at {} with open doors, {v:.2} m/s", s.name, names[m.0])); break } }
            if x.leave - x.arrive < 29.0 { wrong.push(format!("{}: only {:.0} s at {}", s.name, x.leave - x.arrive, names[m.0])) }
        } }
        // At the turn no car may jump.
        for t in [s.turn, l] { let (a, b) = (s.cars(0, t - 0.01 + s.first), s.cars(0, t + 0.01 + s.first)); let far = (0..5).map(|k| (0..3).map(|c| (a[k][c] - b[k][c]).powi(2)).sum::<f64>().sqrt()).fold(0.0, f64::max); if far > 0.05 { wrong.push(format!("{}: a car jumps {far:.2} m where the train turns back", s.name)) } }
        told.push(format!("{}: {} trains, one every {:.0} s, round in {:.0} min, up to {:.0} km/h, {:.0} s at a stop", s.name, s.trains, s.every, l / 60.0, quick.0 * 3.6, s.stops[0].leave - s.stops[0].arrive));
    }
    // No two trains at one place: points every two metres of every train.
    let most = all.iter().map(|s| s.every).fold(0.0, f64::max) * 3.0;
    let mut near = (f64::MAX, String::new());
    let mut hit = 0;
    let mut t = 0.0;
    while t < most {
        let mut grid: HashMap<(i64, i64), Vec<(usize, V)>> = HashMap::new();
        let mut id = 0;
        for s in all { for k in 0..s.trains {
            let (w, at, _) = s.when(k, t);
            for i in 0..=51 { let p = s.ways[w].spot(at - i as f64 * 2.0 * NOSE / 51.0); grid.entry(((p[0] / 20.0).floor() as i64, (p[1] / 20.0).floor() as i64)).or_default().push((id, p)) }
            id += 1;
        } }
        for (c, list) in &grid { for a in -1..=1 { for b in -1..=1 { if let Some(more) = grid.get(&(c.0 + a, c.1 + b)) { for p in list { for q in more { if p.0 < q.0 {
            let d = (0..3).map(|k| (p.1[k] - q.1[k]).powi(2)).sum::<f64>().sqrt();
            if d < near.0 { near = (d, format!("at {:.0?}, {t:.0} s", p.1)) }
            if d < 3.6 { hit += 1 }
        } } } } } } }
        t += 1.0;
    }
    told.push(format!("{} trains in all; two never come nearer than {:.1} m ({})", all.iter().map(|s| s.trains).sum::<usize>(), near.0, near.1));
    if hit > 0 { wrong.push(format!("two trains touch: {:.1} m from middle to middle {}", near.0, near.1)) }
    (told, wrong)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A straight line of two kilometres with two stops, the way back 11 m beside it, both one track in the last 300 m at each end.
    fn line() -> [Way; 2] {
        let way = |k: f64| {
            let mut at: Vec<V> = (0..=2600).map(|x| { let x = x as f64; let t = ((x.min(2600.0 - x) - 200.0) / 100.0).clamp(0.0, 1.0); [x, -5.5 * k * t * t * (3.0 - 2.0 * t), 0.0] }).collect();
            if k < 0.0 { at.reverse() }
            let far = at.iter().scan((0.0, at[0]), |s, p| { s.0 += (0..3).map(|c| (p[c] - s.1[c]).powi(2)).sum::<f64>().sqrt(); s.1 = *p; Some(s.0) }).collect::<Vec<_>>();
            let end = far[far.len() - 1] - 15.0;
            Way { at, far, stops: if k > 0.0 { vec![(0, 450.0, "left".into()), (1, 2250.0, "left".into())] } else { vec![(1, 450.0, "left".into()), (0, 2250.0, "left".into())] }, start: 15.0 + 2.0 * NOSE, end }
        };
        [way(1.0), way(-1.0)]
    }
    fn good() -> Vec<Service> { services(vec![("green".into(), line())]) }
    fn names() -> Vec<String> { vec!["A".into(), "B".into()] }
    fn only(says: &str, spoil: impl Fn(&mut Service)) {
        assert_eq!(check(&good(), &names()).1, Vec::<String>::new());
        let mut s = good();
        spoil(&mut s[0]);
        let w = check(&s, &names()).1;
        assert!(!w.is_empty() && w.iter().all(|t| t.contains(says)), "wanted only \"{says}\", got {w:?}");
    }
    #[test] fn a_train_that_misses_its_mark() { only("beside the mark", |s| for w in &mut s.ways { w.stops[1].1 += 0.3 }) }
    #[test] fn a_stop_that_is_left_out() { only("never stops at", |s| { s.stops.retain(|x| x.station != 1 || x.way != 0) }) }
    #[test] fn a_train_too_fast() { only("more than the train can do", |s| for p in &mut s.table { p.1 *= 1.2 }) }
    #[test] fn trains_that_touch() { only("two trains touch", |s| { s.trains *= 2; s.every = 2.0 }) }
    #[test] fn a_stop_too_short() { only("only", |s| { let l = s.stops[0].arrive + 20.0; s.stops[0].leave = l }) }
    #[test] fn a_car_that_jumps_at_the_turn() { only("a car jumps", |s| { let t = (s.turn / TICK) as usize; for p in &mut s.table[t..] { if p.1 == 0.0 && (p.0 - s.ways[1].start).abs() < 0.1 { p.0 -= 0.15 } } }) }
    /// The nose stands on the mark to the centimetre, whatever the way between two stops is like.
    #[test] fn it_stands_exactly() { let s = &good()[0]; for x in &s.stops { let (w, at, v) = s.when(0, x.arrive + 0.01); let mark = s.ways[w].stops.iter().find(|m| m.0 == x.station).unwrap().1; assert!((at - mark).abs() < 0.01 && v.abs() < 0.01, "{at} {mark} {v}") } }
}
