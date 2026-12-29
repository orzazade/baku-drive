//! One line from dead end to dead end: stations, the curves between them, and both tracks left and right of their middle.
use crate::plan::{add, bend, dist, left, sub, unit, Spline, P};
use crate::rise::Node;
use crate::stations::{Station, RAIL};

/// A piece of a line without a bend in its rules: a station or the way between two.
pub struct Part {
    /// The station it is, or none for a tunnel.
    pub station: Option<usize>,
    /// The middle, about every ten metres.
    pub mid: Vec<P>,
    pub from: P,
    pub to: P,
    /// Way along the part and half of the gap between both tracks there.
    pub half: Vec<(f64, f64)>,
    pub kinds: [String; 2],
    /// A dead end behind the last station.
    pub tail: bool,
    pub drawn: Vec<P>,
    pub z: Vec<f64>,
    /// Rise per metre at both ends.
    pub slope: [f64; 2],
}

pub fn ease(t: f64) -> f64 { let t = t.clamp(0.0, 1.0); t * t * (3.0 - 2.0 * t) }

impl Part {
    pub fn step(&self) -> f64 { self.mid.windows(2).map(|w| dist(w[0], w[1])).sum::<f64>() / (self.mid.len() - 1) as f64 }
    pub fn length(&self) -> f64 { self.step() * (self.mid.len() - 1) as f64 }
    pub fn gap(&self, d: f64) -> f64 {
        let k = self.half.iter().rposition(|h| h.0 <= d).unwrap_or(0);
        match self.half.get(k + 1) { Some(b) => { let a = self.half[k]; a.1 + (b.1 - a.1) * ease((d - a.0) / (b.0 - a.0)) } None => self.half[k].1 }
    }
    /// The middle, its direction and the height of the rail at every metre, both ends included.
    pub fn dense(&self) -> Vec<(P, P, f64, f64)> {
        let (h, n) = (self.step(), self.mid.len() - 1);
        let s: Vec<Spline> = (0..2).map(|c| Spline::new(self.mid.iter().map(|p| p[c]).collect(), self.from[c] * h, self.to[c] * h)).collect();
        let z = Spline::new(self.z.clone(), self.slope[0] * h, self.slope[1] * h);
        let m = self.length().round() as usize;
        (0..=m).map(|i| {
            let u = (i as f64 / m as f64 * n as f64).min(n as f64);
            let (a, b) = ((u - 1e-3).max(0.0), (u + 1e-3).min(n as f64));
            ([s[0].at(u), s[1].at(u)], unit([s[0].at(b) - s[0].at(a), s[1].at(b) - s[1].at(a)]), z.at(u), self.gap(u * h))
        }).collect()
    }
    /// Both tracks, `[right, left]` of the way of the line, at every metre of its middle.
    pub fn tracks(&self) -> [Vec<[f64; 3]>; 2] {
        let d = self.dense();
        [-1.0, 1.0].map(|k| d.iter().map(|(p, t, z, g)| { let q = add(*p, left(*t), g * k); [q[0], q[1], *z] }).collect())
    }
    pub fn nodes(&self, ground: &dyn Fn(P) -> f64) -> Vec<Node> {
        let h = self.step();
        (0..self.mid.len()).map(|i| {
            let side = left(unit(sub(self.mid[(i + 1).min(self.mid.len() - 1)], self.mid[i.max(1) - 1])));
            let half = self.gap(i as f64 * h);
            let low = [-1.0, 1.0].iter().flat_map(|k| [-3.0, 0.0, 3.0].map(|m| ground(add(self.mid[i], side, half * k + m)))).fold(f64::MAX, f64::min);
            Node { at: self.mid[i], half, top: low, want: None, level: false, inner: if i > 0 && i + 1 < self.mid.len() { 1.0 - half * bend(self.mid[i - 1], self.mid[i], self.mid[i + 1]) } else { 1.0 }, z: 0.0 }
        }).collect()
    }
}

/// A station as a part of its line. `way`: +1 if +x runs along the line.
pub fn station(k: usize, s: &Station, way: f64) -> Part {
    let (a, b) = if way > 0.0 { (s.ends[0], s.ends[1]) } else { (s.ends[1], s.ends[0]) };
    let n = ((b - a).abs() / 10.0).round() as usize;
    let d = [s.x[0] * way, s.x[1] * way];
    Part { station: Some(k), mid: (0..=n).map(|i| s.spot(a + (b - a) * i as f64 / n as f64, 0.0)).collect(), from: d, to: d, half: vec![(0.0, s.half)], kinds: [s.tunnel.clone(), s.tunnel.clone()], tail: false, drawn: vec![],
        z: vec![s.z - RAIL; n + 1], slope: [0.0; 2] }
}
