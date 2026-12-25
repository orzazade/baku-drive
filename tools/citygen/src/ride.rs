//! How smooth is it to drive? The International Roughness Index (IRI), as road engineers measure it: one wheel of a standard car rolls over the road
//! at 80 km/h, and the index is how far its spring moves, in metres for each km. New asphalt: 1 to 2. An old city street: 3 to 5. A dirt track: 8 and more.
use crate::osm::P;

const STEP: f64 = 0.25;

/// `z`: heights along a wheel track, one every 0.25 m.
pub fn iri(z: &[f64]) -> f64 {
    let (spring, tyre, damper, wheel, v) = (63.3, 653.0, 6.0, 0.15, 80.0 / 3.6);
    if z.len() < 60 { return 0.0 }
    let first = (z[44] - z[0]) / 11.0 * v;
    let (mut body, mut body_v, mut hub, mut hub_v, mut sum) = (z[0], first, z[0], first, 0.0);
    let n = 12;
    let dt = STEP / v / n as f64;
    for w in z.windows(2) { for k in 0..n {
        let road = w[0] + (w[1] - w[0]) * (k as f64 + 0.5) / n as f64;
        let push = spring * (body - hub) + damper * (body_v - hub_v);
        body_v -= push * dt;
        hub_v += (push + tyre * (road - hub)) / wheel * dt;
        body += body_v * dt;
        hub += hub_v * dt;
        sum += (body_v - hub_v).abs() * dt;
    } }
    sum / ((z.len() - 1) as f64 * STEP) * 1000.0
}

/// Heights every 0.25 m along a line, `side` metres to its right, round the bends as a wheel goes.
pub fn track(line: &[P], side: f64, at: &dyn Fn(P, usize, f64) -> f64) -> Vec<f64> {
    let way = |a: P, b: P| { let (dx, dy) = (b[0] - a[0], b[1] - a[1]); let l = dx.hypot(dy).max(1e-9); [dx / l, dy / l] };
    let n = line.len();
    let shifted: Vec<P> = (0..n).map(|i| {
        let (a, b) = (way(line[i.max(1) - 1], line[i.max(1)]), way(line[i.min(n - 2)], line[i.min(n - 2) + 1]));
        let d = way([0.0; 2], [a[0] + b[0], a[1] + b[1]]);
        [line[i][0] + d[1] * side, line[i][1] - d[0] * side]
    }).collect();
    let (mut out, mut left) = (vec![], 0.0);
    for (i, s) in shifted.windows(2).enumerate() {
        let long = (s[1][0] - s[0][0]).hypot(s[1][1] - s[0][1]);
        while left < long {
            let t = left / long;
            out.push(at([s[0][0] + (s[1][0] - s[0][0]) * t, s[0][1] + (s[1][1] - s[0][1]) * t], i, t));
            left += STEP;
        }
        left -= long;
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    fn road(f: impl Fn(f64) -> f64) -> f64 { iri(&(0..1200).map(|i| f(i as f64 * STEP)).collect::<Vec<_>>()) }
    #[test]
    fn a_flat_hill_is_smooth_and_waves_are_not() {
        assert!(road(|x| 0.08 * x) < 0.05);
        // The index answers about 1.5 times the slope of a wave of 15 m: 2 cm high waves are an old street.
        let waves = road(|x| 0.02 * (x * std::f64::consts::TAU / 15.0).sin());
        assert!((5.0..12.0).contains(&waves), "{waves}");
    }
}
