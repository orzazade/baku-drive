//! Says why street walls are not shown by any photo.
use crate::{city::{dist, mix, City}, count::Eyes, shots::Shot};
use rayon::prelude::*;
pub fn run(city: &City, shots: &[Shot]) {
    let eyes = Eyes::new(shots);
    let inside = |p: [f64; 2]| city.near([p[0], p[1]], [p[0], p[1]]).iter().map(|k| city.edges[*k as usize].house).collect::<std::collections::HashSet<_>>().iter()
        .any(|h| city.houses[*h].rings.iter().any(|r| (0..r.len()).filter(|i| { let (a, b) = (r[*i], r[(*i + 1) % r.len()]); (a[1] > p[1]) != (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] }).count() % 2 == 1));
    println!("{} of {} photos stand inside a house", shots.par_iter().filter(|s| inside(s.at)).count(), shots.len());
    let all: Vec<(f64, usize)> = city.houses.par_iter().flat_map_iter(|h| h.walls.iter().map(|(a, b)| {
        let long = dist(*a, *b); let out = [(b[1] - a[1]) / long, -(b[0] - a[0]) / long]; let p = mix(*a, *b, 0.5);
        let mut best = 0;
        for i in eyes.near(p, 60.0) { let s = &shots[i];
            let d = dist(s.at, p); if d > 60.0 { continue }
            best = best.max(1);
            if ((s.at[0] - p[0]) * out[0] + (s.at[1] - p[1]) * out[1]) / d < 0.26 { continue }
            best = best.max(2);
            if city.hidden(s.at, p, 1.5) { continue }
            best = best.max(3);
            if crate::count::dots(s, s.at, city.at(s.at) + 1.6, p, h.base + 2.0, out).is_some() { best = 4; break }
        }
        (long, best)
    })).collect();
    let sum: f64 = all.iter().map(|x| x.0).sum();
    for (k, t) in ["no photo within 60 m", "photos only from beside or behind", "another house in between", "free to see, but the camera looks elsewhere", "shown"].iter().enumerate() {
        println!("  {t}: {:.0}%", 100.0 * all.iter().filter(|x| x.1 == k).map(|x| x.0).sum::<f64>() / sum);
    }
}
