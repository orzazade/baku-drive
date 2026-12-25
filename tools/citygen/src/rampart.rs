//! The wall of the Old City, laid from the 10 m pieces of `baku-buildings/double-gates` along `mapdata/squares/oldwall.json`.
use crate::{dist, ground::Ground, osm::{Frame, P}};
use serde_json::Value;

/// One piece: its shape, the middle of its outer face at the foot, the way its long side runs, and the ground it takes.
pub struct Stone { pub part: &'static str, pub at: [f64; 3], pub along: P, pub under: Vec<P> }

const LONG: f64 = 10.0;
/// The first piece on each side of the gates goes on where their own wall ends, so much above the ground of the gates.
const AT_GATES: [(&str, f64); 2] = [("east", -3.35), ("west", 0.50)];

/// `gates`: how high the Double Gates stand. `street`: whether cars drive on a spot; there the wall is open.
pub fn lay(doc: &Value, f: &Frame, g: &Ground, gates: f64, street: &dyn Fn(P) -> bool) -> Vec<Stone> {
    let mut all = vec![];
    for l in doc["lines"].as_array().expect("lines of the wall") {
        let p: Vec<P> = l["points"].as_array().expect("points").iter().map(|q| f.to_m(q[0].as_f64().unwrap(), q[1].as_f64().unwrap())).collect();
        let towers: Vec<P> = l["towers"].as_array().into_iter().flatten().map(|t| f.to_m(t["at"][0].as_f64().unwrap(), t["at"][1].as_f64().unwrap())).collect();
        let name = l["name"].as_str().unwrap_or("");
        let left = l["outer_is_on_the"] == "left";
        let steps = even(&beside(&p, left, street));
        let middle = |s: &(P, P)| [(s.0[0] + s.1[0]) / 2.0, (s.0[1] + s.1[1]) / 2.0];
        let tower: Vec<usize> = towers.iter().filter_map(|t| (0..steps.len()).min_by(|a, b| dist(middle(&steps[*a]), *t).total_cmp(&dist(middle(&steps[*b]), *t)))).collect();
        let mut high = AT_GATES.iter().find(|x| x.0 == name).map(|x| gates + x.1);
        let first = high.is_some();
        for (i, s) in steps.iter().enumerate() {
            let m = middle(s);
            let u = [(s.1[0] - s.0[0]) / LONG, (s.1[1] - s.0[1]) / LONG];
            // The long side of a piece runs so that its outer face is on the right.
            let along = if left { [-u[0], -u[1]] } else { u };
            let out = [along[1], -along[0]];
            let spot = |a: f64, o: f64| [m[0] + along[0] * a + out[0] * o, m[1] + along[1] * a + out[1] * o];
            // It stands on the ground outside. A wall keeps its height over some pieces and then takes a step, it does not follow every bump.
            let foot = [-4.0, 0.0, 4.0].map(|a| g.at(spot(a, 1.5))).iter().sum::<f64>() / 3.0;
            let z = match high { Some(z) if i == 0 && first => z, Some(z) if (foot - z).abs() < 0.5 => z, Some(z) => z + (foot - z).clamp(-1.2, 1.2), None => foot };
            high = Some(z);
            if (-5..=5).any(|a| street(spot(a as f64, -1.0))) { continue }
            let part = if tower.contains(&i) { "CityWallTower" } else { ["CityWallA", "CityWallB", "CityWallC"][(crate::chance(m, 221) * 3.0) as usize % 3] };
            all.push(Stone { part, at: [m[0], m[1], z], along, under: vec![spot(-5.0, 0.3), spot(5.0, 0.3), spot(5.0, -2.4), spot(-5.0, -2.4)] });
        }
    }
    all
}

/// The line, moved outwards where it would stand on a street that runs along it: the street is measured, the line can be 5 m off.
/// Where a street goes through the wall no step aside helps, there it stays.
fn beside(p: &[P], left: bool, street: &dyn Fn(P) -> bool) -> Vec<P> {
    let n = p.len();
    let out: Vec<P> = (0..n).map(|i| {
        let (a, b) = (p[i.saturating_sub(1)], p[(i + 1).min(n - 1)]);
        let d = dist(a, b).max(1e-6);
        let r = [(b[1] - a[1]) / d, -(b[0] - a[0]) / d];
        if left { [-r[0], -r[1]] } else { r }
    }).collect();
    let need: Vec<f64> = (0..n).map(|i| (0..=12).map(|k| k as f64 * 0.5).find(|s| (0..=5).all(|k| { let o = s + 0.3 - 0.6 * k as f64; !street([p[i][0] + out[i][0] * o, p[i][1] + out[i][1] * o]) })).unwrap_or(0.0)).collect();
    // Two points further on it is back on its line, without a kink.
    let wide: Vec<f64> = (0..n).map(|i| need[i.saturating_sub(1)..(i + 2).min(n)].iter().fold(0.0, |a: f64, b| a.max(*b))).collect();
    (0..n).map(|i| { let w = &wide[i.saturating_sub(1)..(i + 2).min(n)]; let s = need[i].max(w.iter().sum::<f64>() / w.len() as f64); [p[i][0] + out[i][0] * s, p[i][1] + out[i][1] * s] }).collect()
}

/// Steps of exactly one piece along a line. What is left at its end is too short for a whole piece.
fn even(p: &[P]) -> Vec<(P, P)> {
    let (mut all, mut at, mut i) = (vec![], p[0], 0);
    while i + 1 < p.len() {
        let b = p[i + 1];
        if dist(at, b) < LONG - 0.01 { i += 1; continue }
        // Where the circle of one piece round `at` meets this stretch of the line.
        let a = if i > 0 || at == p[0] { p[i] } else { at };
        let (d, f) = ([b[0] - a[0], b[1] - a[1]], [a[0] - at[0], a[1] - at[1]]);
        let (q, h, c) = (d[0] * d[0] + d[1] * d[1], f[0] * d[0] + f[1] * d[1], f[0] * f[0] + f[1] * f[1] - LONG * LONG);
        let t = ((-h + (h * h - q * c).max(0.0).sqrt()) / q).min(1.0);
        let next = [a[0] + d[0] * t, a[1] + d[1] * t];
        all.push((at, next));
        at = next;
    }
    all
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pieces_are_ten_metres_and_follow_the_line() {
        let line: Vec<P> = (0..9).map(|k| { let a = k as f64 * 0.25; [30.0 * a.cos(), 30.0 * a.sin()] }).collect();
        let s = even(&line);
        assert!(s.len() >= 5, "{} pieces", s.len());
        for (k, x) in s.iter().enumerate() { assert!((dist(x.0, x.1) - LONG).abs() < 1e-6); if k > 0 { assert_eq!(s[k - 1].1, x.0) } }
        // Points that are ten metres apart already stay where they are.
        let straight: Vec<P> = (0..5).map(|k| [10.0 * k as f64, 0.0]).collect();
        assert_eq!(even(&straight).len(), 4);
    }
    #[test]
    fn steps_aside_for_a_street_beside_it_but_not_for_one_across() {
        let line: Vec<P> = (0..9).map(|k| [10.0 * k as f64, 0.0]).collect();
        let along = |p: P| p[1] > -1.0 && p[1] < 6.0;
        // Outer side on the right: towards -y.
        assert!(beside(&line, false, &along).iter().all(|p| p[1] < -1.0));
        let across = |p: P| (38.0..42.0).contains(&p[0]);
        assert_eq!(beside(&line, false, &across), line);
    }
}
