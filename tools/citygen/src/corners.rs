//! Where streets meet, or one turns sharply, the kerb runs in a curve wide enough for a car to turn on asphalt. The curve is part of the street from the start:
//! lamps, trees, walls and houses that ask where the street is keep off it. Only the streets that meet at a point make its corners, so the strip between the two
//! halves of an avenue stays a strip.
use crate::osm::{Map, P};
use crate::surface::{poly, Skin};
use crate::{dist, sides, Net};
use geo::{unary_union, Area, BooleanOps, Buffer, MultiPolygon, Simplify};
use std::collections::HashMap;

/// Radius of the kerb where only ways of yards meet, where a street does, and where an avenue does.
const YARD: f64 = 5.0;
const STREET: f64 = 7.0;
const AVENUE: f64 = 9.0;
/// The curves are drawn with as few points as this allows, metres off the true line: with all of them the surface took twice as long and a tenth more triangles.
const EVEN: f64 = 0.05;
/// So far a corner lies over the street it belongs to. Edge on edge left a thousand cracks of a hair's width in 20 m of street, and the map maker never came to its end.
const LAP: f64 = 0.06;
/// Pavement that stays round a corner.
const WALK: f64 = 1.8;
/// A bend sharper than this (cosine) is a corner.
const SHARP: f64 = 0.94;

fn radius(kind: &str) -> f64 {
    match kind { "service" => YARD, "motorway" | "trunk" | "primary" | "secondary" => AVENUE, _ => STREET }
}

/// The corners at one point: `arms` are the streets that leave it, as pieces of asphalt. `r`: radius of the kerb, `reach`: how far from the point.
fn round(at: P, arms: &[[P; 4]], r: f64, reach: f64) -> MultiPolygon<f64> {
    let shapes: Vec<_> = arms.iter().flat_map(|q| [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]).filter(|t| crate::osm::area(t).abs() > 1e-3).map(|t| poly(&t, &[])).collect();
    let road = unary_union(&shapes);
    let zone = MultiPolygon::new(vec![poly(&crate::circle(at, reach), &[])]);
    // Where two pieces meet in nearly one line there is a point too many, and the curve broke off at it.
    let clean = road.simplify(0.02);
    let full = clean.buffer(r).buffer(-r);
    MultiPolygon::new(full.difference(&road).intersection(&zone).0.into_iter().map(|p| p.simplify(EVEN)).filter(|p| p.unsigned_area() > 0.05).flat_map(|p| p.buffer(LAP).0).map(|p| p.simplify(EVEN * 0.6)).collect())
}

/// Adds the corners of all streets on the ground to the asphalt. `stony`: is the street at this point laid with stones? `walk`: how the pavement of a street is laid there, if it has one. Gives how
/// many corners there are, and their square metres.
pub fn lay(m: &Map, net: &Net, wide: &[Vec<f64>], skin: &mut Skin, stony: &(dyn Fn(P) -> bool + Sync), walk: &(dyn Fn(usize, P) -> Option<usize> + Sync)) -> (usize, f64) {
    let side: Vec<Vec<P>> = net.roads.iter().map(|l| if l.len() > 1 { sides(&l.iter().map(|i| net.p[*i]).collect::<Vec<_>>()) } else { vec![] }).collect();
    let mut through: HashMap<usize, Vec<(usize, usize)>> = HashMap::new();
    for (r, l) in net.roads.iter().enumerate().filter(|x| x.1.len() > 1) { for (k, i) in l.iter().enumerate() { through.entry(*i).or_default().push((r, k)) } }
    let mut nodes: Vec<(usize, Vec<(usize, usize)>)> = through.into_iter().filter(|(i, on)| {
        if net.up[*i] < -0.5 || net.up[*i] >= 1.0 { return false }
        let mut ways: Vec<P> = vec![];
        for (r, k) in on { let l = &net.roads[*r]; for n in [k.checked_sub(1), (k + 1 < l.len()).then_some(k + 1)].into_iter().flatten() {
            let (a, b) = (net.p[*i], net.p[l[n]]);
            let d = dist(a, b).max(1e-6);
            ways.push([(b[0] - a[0]) / d, (b[1] - a[1]) / d]);
        } }
        ways.len() > 2 || ways.len() == 2 && ways[0][0] * ways[1][0] + ways[0][1] * ways[1][1] > -SHARP
    }).collect();
    nodes.sort_by_key(|n| n.0);
    let work = |(i, on): &(usize, Vec<(usize, usize)>)| {
        let at = net.p[*i];
        let r = on.iter().map(|(r, _)| radius(&m.roads[*r].kind)).fold(0.0, f64::max);
        let reach = on.iter().map(|(r, k)| wide[*r][*k]).fold(0.0, f64::max) + r + 2.0;
        let mut arms = vec![];
        for (road, k) in on {
            let l = &net.roads[*road];
            let quad = |a: usize, b: usize| {
                let q = |j: usize, s: f64| { let (p, d) = (net.p[l[j]], side[*road][j]); [p[0] + d[0] * wide[*road][j] * s, p[1] + d[1] * wide[*road][j] * s] };
                [q(a, -1.0), q(b, -1.0), q(b, 1.0), q(a, 1.0)]
            };
            for j in (0..*k).rev() { arms.push(quad(j, j + 1)); if dist(net.p[l[j]], at) > reach + r { break } }
            for j in *k..l.len() - 1 { arms.push(quad(j, j + 1)); if dist(net.p[l[j + 1]], at) > reach + r { break } }
        }
        (stony(at) as usize, on.iter().filter_map(|x| walk(x.0, at).map(|k| (wide[x.0][x.1], k))).max_by(|a, b| a.0.total_cmp(&b.0)).map(|x| x.1), round(at, &arms, r, reach))
    };
    let n = std::thread::available_parallelism().map_or(4, |n| n.get());
    let made: Vec<_> = std::thread::scope(|on| nodes.chunks(nodes.len().div_ceil(n).max(1)).map(|c| on.spawn(move || c.iter().map(work).collect::<Vec<_>>())).collect::<Vec<_>>().into_iter().flat_map(|t| t.join().expect("the corners")).collect());
    let (mut count, mut sum) = (0, 0.0);
    for (kind, walk, shape) in made { for p in shape {
        count += 1;
        sum += p.unsigned_area();
        if let Some(k) = walk { for q in p.buffer(WALK) { skin.pave.add_kind(q.simplify(4.0 * EVEN), k) } }
        skin.road.add_kind(p, kind);
    } }
    (count, sum)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::osm::inside;
    fn road(a: P, b: P, half: f64) -> [P; 4] {
        let d = dist(a, b);
        let n = [-(b[1] - a[1]) / d * half, (b[0] - a[0]) / d * half];
        [[a[0] - n[0], a[1] - n[1]], [b[0] - n[0], b[1] - n[1]], [b[0] + n[0], b[1] + n[1]], [a[0] + n[0], a[1] + n[1]]]
    }
    /// The way into a yard at 5105 2271, with the very pieces of the map: the curves lost a part of 2 to 6 m, and there lay pavement across the way in. So it was at some 5000 corners.
    #[test]
    fn a_corner_is_whole() {
        const ARMS: [[P; 4]; 18] = [
            [[5098.665294738516, 2280.030721467204], [5099.48080199002, 2275.3138945643345], [5104.56097664374, 2276.1915904818875], [5103.7453633479445, 2280.9090307362185]],
            [[5099.48080199002, 2275.3138945643345], [5100.281996745082, 2270.6731749708424], [5105.362277294981, 2271.550257511346], [5104.56097664374, 2276.1915904818875]],
            [[5100.281996745082, 2270.6731749708424], [5101.083244448235, 2266.0321486888256], [5106.163524998134, 2266.909231229329], [5105.362277294981, 2271.550257511346]],
            [[5101.083244448235, 2266.0321486888256], [5101.884492151387, 2261.3911224068092], [5106.964772701286, 2262.268204947313], [5106.163524998134, 2266.909231229329]],
            [[5101.884492151387, 2261.3911224068092], [5102.685739854539, 2256.7500961247924], [5107.766020404438, 2257.627178665296], [5106.964772701286, 2262.268204947313]],
            [[5102.685739854539, 2256.7500961247924], [5103.4869875576915, 2252.1090698427756], [5108.56726810759, 2252.986152383279], [5107.766020404438, 2257.627178665296]],
            [[5097.572739085036, 2274.094200943676], [5102.416569352136, 2275.20747171955], [5099.994088734325, 2285.7322804838723], [5095.192729625308, 2284.628770970574]],
            [[5092.700013504055, 2273.0123520787024], [5097.572739085036, 2274.094200943676], [5095.192729625308, 2284.628770970574], [5090.417370119839, 2283.568539448201]],
            [[5087.814404679644, 2271.9840904266953], [5092.700013504055, 2273.0123520787024], [5090.417370119839, 2283.568539448201], [5085.643728518449, 2282.563843252589]],
            [[5082.933303450749, 2271.008412437852], [5087.814404679644, 2271.9840904266953], [5085.643728518449, 2282.563843252589], [5080.854231234407, 2281.606475876144]],
            [[5078.063518089644, 2270.071145523889], [5082.933303450749, 2271.008412437852], [5080.854231234407, 2281.606475876144], [5076.045778166039, 2280.6810133281806]],
            [[5073.2028940692035, 2269.15789388122], [5078.063518089644, 2270.071145523889], [5076.045778166039, 2280.6810133281806], [5071.223883100174, 2279.7750383811035]],
            [[5102.416569352136, 2275.20747171955], [5107.229784140585, 2276.316939548186], [5104.836812154037, 2286.8485501857863], [5099.994088734325, 2285.7322804838723]],
            [[5107.229784140585, 2276.316939548186], [5112.026937349375, 2277.3911958984386], [5109.719326589236, 2287.941922006308], [5104.836812154037, 2286.8485501857863]],
            [[5112.026937349375, 2277.3911958984386], [5116.832032043399, 2278.417116206083], [5114.62371171197, 2288.9890414939173], [5109.719326589236, 2287.941922006308]],
            [[5116.832032043399, 2278.417116206083], [5121.662301538699, 2279.4038072122094], [5119.52895376678, 2289.991047328802], [5114.62371171197, 2288.9890414939173]],
            [[5121.662301538699, 2279.4038072122094], [5126.519764195652, 2280.3691506008204], [5124.424284310994, 2290.963916357276], [5119.52895376678, 2289.991047328802]],
            [[5126.519764195652, 2280.3691506008204], [5131.397450428195, 2281.329250719183], [5129.3079210016795, 2291.925187734981], [5124.424284310994, 2290.963916357276]],
        ];
        let new = round([5101.20532904323, 2280.469876101711], &ARMS, AVENUE, 16.4);
        for p in [[5099.7, 2270.5], [5100.4, 2269.0], [5106.0, 2272.5], [5107.0, 2274.5]] { assert!(new.iter().any(|q| inside(p, &crate::surface::rings(q)[0])), "a hole at {p:.2?}: {:.1?}", new.iter().map(|q| crate::surface::rings(q)[0].clone()).collect::<Vec<_>>()) }
    }
    /// The inner wheel of a car that turns right from one street of 5.5 m into another.
    #[test]
    fn the_inner_wheel_stays_on_asphalt() {
        let arms = [road([0.0, 0.0], [30.0, 0.0], 2.75), road([0.0, 0.0], [0.0, -30.0], 2.75), road([0.0, 0.0], [-30.0, 0.0], 2.75)];
        let new = round([0.0, 0.0], &arms, STREET, 12.0);
        let (from, to, by) = ([1.4, -8.0], [8.0, -1.4], [1.4, -1.4]);
        for k in 0..=20 {
            let t = k as f64 / 20.0;
            let p = [0, 1].map(|a| (1.0 - t) * (1.0 - t) * from[a] + 2.0 * t * (1.0 - t) * by[a] + t * t * to[a]);
            let way = [0, 1].map(|a| 2.0 * (1.0 - t) * (by[a] - from[a]) + 2.0 * t * (to[a] - by[a]));
            let d = way[0].hypot(way[1]);
            let wheel = [p[0] + way[1] / d * 0.9, p[1] - way[0] / d * 0.9];
            let on = arms.iter().any(|q| inside(wheel, q)) || new.iter().any(|q| inside(wheel, &crate::surface::rings(q)[0]));
            assert!(on, "no asphalt at {wheel:.1?}");
        }
        let whole = unary_union(arms.iter().map(|q| poly(q, &[])).chain(new.0.iter().cloned()).collect::<Vec<_>>().iter());
        assert_eq!(whole.iter().map(|p| p.interiors().len()).collect::<Vec<_>>(), [0], "cracks between street and corner");
        assert_eq!(new.0.len(), 2, "a corner on the side where no street is");
        assert!(new.unsigned_area() < 28.0);
        assert!(new.iter().all(|p| p.exterior().0.len() < 20), "{} points for a corner", new.0[0].exterior().0.len());
    }
}
