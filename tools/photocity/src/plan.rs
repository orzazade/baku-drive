//! Draws a piece of the map from above: walls white, 3D points in their own colour, photos as blue dots with a line where they look.
use crate::{city::{City, P}, fit::EYE, shots::{Cloud, Shot}, Res};
use image::{Rgb, RgbImage};

pub fn draw(city: &City, shots: &[Shot], from: &[Shot], clouds: &[Cloud], moves: &[crate::fit::Move], mid: P, r: f64, file: &str) -> Res<()> {
    let n = 1400;
    let k = n as f64 / (2.0 * r);
    let mut im = RgbImage::from_pixel(n, n, Rgb([16, 16, 20]));
    let mut dot = |p: P, c: [u8; 3]| {
        let (x, y) = ((p[0] - mid[0] + r) * k, (mid[1] + r - p[1]) * k);
        if x >= 0.0 && y >= 0.0 && x < n as f64 && y < n as f64 { im.put_pixel(x as u32, y as u32, Rgb(c)) }
    };
    // Each point moves with the photo of its group that is nearest to it.
    let mut groups: std::collections::BTreeMap<usize, Vec<usize>> = Default::default();
    for (i, s) in from.iter().enumerate() { if (s.at[0] - mid[0]).abs() < r + 50.0 && (s.at[1] - mid[1]).abs() < r + 50.0 { groups.entry(s.group).or_default().push(i) } }
    for (g, own) in groups { for (p, c) in clouds[g].points.iter().zip(&clouds[g].colours) {
        let p = [p[0] as f64, p[1] as f64, p[2] as f64];
        if (p[0] - mid[0]).abs() > r + 10.0 || (p[1] - mid[1]).abs() > r + 10.0 { continue }
        let i = *own.iter().min_by(|a, b| crate::city::dist(from[**a].at, [p[0], p[1]]).total_cmp(&crate::city::dist(from[**b].at, [p[0], p[1]]))).unwrap();
        let (s, m) = (&from[i], &moves[i]);
        let up = p[2] - s.z + EYE;
        if !(2.8..16.0).contains(&up) { continue }
        dot(m.place([p[0], p[1]]), c.map(|v| 90 + (v as u16 * 165 / 255) as u8));
    } }
    for e in &city.edges { let l = crate::city::dist(e.a, e.b); for i in 0..(l * k * 1.5) as usize { dot(crate::city::mix(e.a, e.b, i as f64 / (l * k * 1.5)), [255, 90, 60]) } }
    for s in shots { for i in 0..12 { dot([s.at[0] + s.turn[2][0] * i as f64 / k, s.at[1] + s.turn[2][1] * i as f64 / k], if i < 3 { [255, 255, 0] } else { [60, 130, 255] }) } }
    im.save(file)?;
    Ok(())
}
