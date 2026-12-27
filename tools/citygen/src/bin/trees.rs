//! Finds the real trees of the city: where each one stands, how high it is, how wide, and how green its spot is in winter and in summer.
//! `trees <folder> <target/city> <trees.bin.gz> <green.bin.gz>`
//! The folder holds `canopy/*.tif`, the height of the plants on every metre (Meta and World Resources Institute, High Resolution Canopy
//! Height Maps v2, CC BY 4.0), and `s2/`, red and near infrared of a winter and a summer day (Copernicus Sentinel-2, `mapdata/README.md`).
//!
//! The canopy map lies up to 10 m beside the truth, in each part of the city by another way (it is made of many pictures). Trees do not grow in
//! houses or in the middle of roads: every piece of 1.2 km is slid to where the fewest do. Against 10,000 trees known from photographs and the
//! open map, which have no part in it, this puts it right to a metre or two.
use flate2::{write::GzEncoder, Compression};
use std::io::Write;

type P = [f64; 2];
/// The piece of the world that is read, in metres of the game: its corner and its size.
const X0: f64 = -5200.0;
const Y0: f64 = -4500.0;
const W: usize = 25000;
const H: usize = 16000;
/// Metres between two spots where the slide is worked out, how far round each one looks, and how far it may go.
const NODE: usize = 500;
const ROUND: i32 = 600;
const FAR: i32 = 14;
/// Lower plants are bushes and hedges.
const LOW: f32 = 2.5;

struct Tree { at: P, high: f32, wide: f32 }
/// Half the crown of a tree of this height.
fn crown(high: f32) -> f32 { 0.7 + 0.28 * high }

/// Degrees to metres of the game, and back.
fn to_deg(p: P) -> P { [49.8425 + p[0] / 84931.25, 40.37 + p[1] / 111041.76] }
/// Degrees to metres on the map of the web.
fn web(d: P) -> P { [d[0] * 20037508.342789244 / 180.0, (std::f64::consts::FRAC_PI_4 + d[1].to_radians() / 2.0).tan().ln() * 6378137.0] }
/// Degrees to metres of UTM zone 39.
fn utm(d: P) -> P {
    let (a, f, k) = (6378137.0f64, 1.0 / 298.257223563, 0.9996);
    let (e, p) = (f * (2.0 - f), d[1].to_radians());
    let (q, t) = (e / (1.0 - e), p.tan().powi(2));
    let (n, c, l) = (a / (1.0 - e * p.sin().powi(2)).sqrt(), q * p.cos().powi(2), p.cos() * (d[0] - 51.0).to_radians());
    let m = a * ((1.0 - e / 4.0 - 3.0 * e * e / 64.0) * p - (3.0 * e / 8.0 + 3.0 * e * e / 32.0) * (2.0 * p).sin() + 15.0 * e * e / 256.0 * (4.0 * p).sin());
    [500000.0 + k * n * (l + (1.0 - t + c) * l.powi(3) / 6.0), k * (m + n * p.tan() * (l * l / 2.0 + (5.0 - t + 9.0 * c + 4.0 * c * c) * l.powi(4) / 24.0))]
}

/// The heights of the plants, one a metre, rows from south to north.
fn canopy(folder: &str) -> Vec<u8> {
    let mut out = vec![0u8; W * H];
    let mx: Vec<f64> = (0..W).map(|i| web(to_deg([X0 + i as f64 + 0.5, 0.0]))[0]).collect();
    let my: Vec<f64> = (0..H).map(|j| web(to_deg([0.0, Y0 + j as f64 + 0.5]))[1]).collect();
    let mut n = 0;
    for f in std::fs::read_dir(format!("{folder}/canopy")).expect("the folder canopy").map(|f| f.unwrap().path()).filter(|f| f.extension().is_some_and(|e| e == "tif")) {
        let mut d = tiff::decoder::Decoder::new(std::fs::File::open(&f).unwrap()).unwrap().with_limits(tiff::decoder::Limits::unlimited());
        let tie = d.get_tag_f64_vec(tiff::tags::Tag::ModelTiepointTag).unwrap();
        let step = d.get_tag_f64_vec(tiff::tags::Tag::ModelPixelScaleTag).unwrap()[0];
        let ((w, h), (tw, th)) = (d.dimensions().unwrap(), d.chunk_dimensions());
        let place = |v: f64, most: u32| (v >= 0.0 && v < most as f64).then_some(v as u32);
        let cols: Vec<Option<u32>> = mx.iter().map(|x| place((x - tie[3]) / step, w)).collect();
        let rows: Vec<Option<u32>> = my.iter().map(|y| place((tie[4] - y) / step, h)).collect();
        let across = w.div_ceil(tw);
        for ty in 0..h.div_ceil(th) {
            let mine: Vec<(usize, u32)> = rows.iter().enumerate().filter_map(|(j, r)| r.filter(|r| r / th == ty).map(|r| (j, r % th))).collect();
            if mine.is_empty() { continue }
            for tx in 0..across {
                let here: Vec<(usize, u32)> = cols.iter().enumerate().filter_map(|(i, c)| c.filter(|c| c / tw == tx).map(|c| (i, c % tw))).collect();
                if here.is_empty() { continue }
                let tiff::decoder::DecodingResult::U8(a) = d.read_chunk(ty * across + tx).unwrap() else { panic!("{f:?}: heights are whole metres in one byte") };
                for (j, r) in &mine { for (i, c) in &here { out[j * W + i] = match a[(r * tw + c) as usize] { 255 => 0, v => v } } }
            }
        }
        n += 1;
    }
    assert!(n > 0, "no .tif in {folder}/canopy");
    out
}

/// Houses and roads, where no tree grows: 1 in every such metre.
fn built(city: &str) -> Vec<u8> {
    let read = |n: &str| -> serde_json::Value { serde_json::from_slice(&std::fs::read(format!("{city}/{n}")).unwrap_or_else(|_| panic!("{city}/{n}: make the city once"))).unwrap() };
    let line = |v: &serde_json::Value| -> Vec<P> { v.as_array().unwrap().iter().map(|p| [p[0].as_f64().unwrap() - X0, p[1].as_f64().unwrap() - Y0]).collect() };
    let mut out = vec![0u8; W * H];
    for h in read("houses.json").as_array().unwrap() { if h["rings"][0].is_array() { fill(&mut out, &line(&h["rings"][0])) } }
    for r in read("roads.json").as_array().unwrap() {
        // Under the ground or on a bridge it may well be under a tree.
        if r["level"].as_i64() != Some(0) { continue }
        let (l, half) = (line(&r["line"]), (r["width"].as_f64().unwrap() / 2.0 - 0.7).max(1.0));
        for k in l.windows(2) {
            let (dx, dy) = (k[1][0] - k[0][0], k[1][1] - k[0][1]);
            let d = dx.hypot(dy).max(1e-6);
            let s = [-dy / d * half, dx / d * half];
            fill(&mut out, &[[k[0][0] + s[0], k[0][1] + s[1]], [k[1][0] + s[0], k[1][1] + s[1]], [k[1][0] - s[0], k[1][1] - s[1]], [k[0][0] - s[0], k[0][1] - s[1]]]);
        }
    }
    out
}

/// Marks the middle of every metre inside the ring.
fn fill(out: &mut [u8], r: &[P]) {
    let (lo, hi) = r.iter().fold((f64::MAX, f64::MIN), |a, p| (a.0.min(p[1]), a.1.max(p[1])));
    for j in (lo - 0.5).ceil().max(0.0) as usize..=((hi - 0.5).floor().clamp(0.0, H as f64 - 1.0) as usize) {
        let y = j as f64 + 0.5;
        let mut x: Vec<f64> = (0..r.len()).filter_map(|i| { let (a, b) = (r[i], r[(i + 1) % r.len()]); ((a[1] > y) != (b[1] > y)).then(|| a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0])) }).collect();
        x.sort_by(f64::total_cmp);
        for k in x.chunks_exact(2) { for i in (k[0] - 0.5).ceil().max(0.0) as usize..((k[1] + 0.5).floor().clamp(0.0, W as f64) as usize) { out[j * W + i] = 1 } }
    }
}

/// By how many metres the plants round one spot have to go east and north so that the fewest stand in houses and on roads.
/// None where there is too little of either to tell.
fn slide(c: &[u8], b: &[u8], (w, h): (usize, usize), at: (i32, i32)) -> Option<[f64; 2]> {
    let mut v = vec![];
    for y in (at.1 - ROUND..at.1 + ROUND).step_by(2) { for x in (at.0 - ROUND..at.0 + ROUND).step_by(2) {
        if x < FAR || y < FAR || x >= w as i32 - FAR || y >= h as i32 - FAR { continue }
        if c[y as usize * w + x as usize] >= 3 { v.push(y as usize * w + x as usize) }
    } }
    if v.len() < 1500 { return None }
    let thin = v.len().div_ceil(12000);
    let wrong = |dx: i32, dy: i32| v.iter().step_by(thin).filter(|i| b[(**i as i64 + dy as i64 * w as i64 + dx as i64) as usize] > 0).count() as f64;
    let all: Vec<(i32, i32, f64)> = (-FAR..=FAR).flat_map(|dy| (-FAR..=FAR).map(move |dx| (dx, dy))).map(|(dx, dy)| (dx, dy, wrong(dx, dy))).collect();
    let (least, mean) = (all.iter().map(|a| a.2).fold(f64::MAX, f64::min), all.iter().map(|a| a.2).sum::<f64>() / all.len() as f64);
    // A clear dip: a flat one says nothing.
    if mean - least < 5.0 * mean.sqrt() || mean < 60.0 { return None }
    let near: Vec<_> = all.iter().filter(|a| a.2 <= least + 0.08 * (mean - least)).collect();
    let n = near.len() as f64;
    Some([near.iter().map(|a| a.0 as f64).sum::<f64>() / n, near.iter().map(|a| a.1 as f64).sum::<f64>() / n])
}

/// The slide everywhere: at each node the middle of what the nodes round it say, so that one odd piece does not count.
fn slides(c: &[u8], b: &[u8]) -> (Vec<[f64; 2]>, usize, usize) {
    let (nx, ny) = (W / NODE + 1, H / NODE + 1);
    let raw: Vec<Option<[f64; 2]>> = std::thread::scope(|s| {
        let rows: Vec<_> = (0..ny).map(|j| s.spawn(move || (0..nx).map(|i| slide(c, b, (W, H), ((i * NODE) as i32, (j * NODE) as i32))).collect::<Vec<_>>())).collect();
        rows.into_iter().flat_map(|r| r.join().unwrap()).collect()
    });
    let mid = |mut v: Vec<f64>| { v.sort_by(f64::total_cmp); v[v.len() / 2] };
    let out = (0..nx * ny).map(|k| {
        let (i, j) = ((k % nx) as i32, (k / nx) as i32);
        for r in 1..nx.max(ny) as i32 {
            let v: Vec<[f64; 2]> = (j - r..=j + r).flat_map(|y| (i - r..=i + r).map(move |x| (x, y))).filter(|(x, y)| *x >= 0 && *y >= 0 && *x < nx as i32 && *y < ny as i32).filter_map(|(x, y)| raw[y as usize * nx + x as usize]).collect();
            if v.len() >= 4 { return [mid(v.iter().map(|a| a[0]).collect()), mid(v.iter().map(|a| a[1]).collect())] }
        }
        [0.0; 2]
    }).collect();
    (out, nx, raw.iter().flatten().count())
}

/// One tree for each top of the plants: from the highest down, none closer to a higher one than their crowns allow.
fn tops(c: &[u8], (w, h): (usize, usize)) -> Vec<Tree> {
    // Whole metres make flat tops: the mean of nine neighbours has one highest spot.
    let soft = |i: usize| (-1i64..=1).flat_map(|y| (-1i64..=1).map(move |x| (x, y))).map(|(x, y)| c[(i as i64 + y * w as i64 + x) as usize] as f32 * if x == 0 && y == 0 { 4.0 } else if x == 0 || y == 0 { 2.0 } else { 1.0 }).sum::<f32>() / 16.0;
    let mut v: Vec<(f32, usize)> = vec![];
    for y in 2..h - 2 { for x in 2..w - 2 {
        let i = y * w + x;
        if c[i] < 2 { continue }
        let s = soft(i);
        if s >= LOW && [i - 1, i + 1, i - w, i + w, i - w - 1, i - w + 1, i + w - 1, i + w + 1].iter().all(|k| { let o = soft(*k); o < s || o == s && *k > i }) { v.push((s, i)) }
    } }
    v.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
    let mut whose = vec![u32::MAX; w * h];
    let mut out: Vec<Tree> = vec![];
    for (s, i) in v {
        let (x, y) = (i % w, i / w);
        let r = 1.3 + 0.17 * s;
        let n = r.ceil() as i64;
        let near = (-n..=n).flat_map(|b| (-n..=n).map(move |a| (a, b))).filter(|(a, b)| ((a * a + b * b) as f32) < r * r).any(|(a, b)| {
            let (p, q) = (x as i64 + a, y as i64 + b);
            p >= 0 && q >= 0 && p < w as i64 && q < h as i64 && whose[(q * w as i64 + p) as usize] != u32::MAX
        });
        if near { continue }
        whose[i] = out.len() as u32;
        out.push(Tree { at: [x as f64 + 0.5, y as f64 + 0.5], high: s, wide: 0.0 });
    }
    // Seen from above a thick wood has few tops. Where the crowns of those would leave its ground open, more trees stand between them.
    let mut rest: Vec<(u32, usize)> = (0..w * h).filter(|i| c[*i] >= 4 && i % w > 9 && i % w < w - 9 && i / w > 9 && i / w < h - 9).map(|i| ((i as u32).wrapping_mul(2654435761) >> 7, i)).collect();
    rest.sort_unstable();
    for (_, i) in rest {
        let (x, y) = ((i % w) as i64, (i / w) as i64);
        let (own, s) = (crown(c[i] as f32), soft(i));
        if s < LOW { continue }
        // The foot of a crown is blurred on the map, a slope down from the top. More trees stand only where it is as high as the wood round it.
        let mut open = true;
        for b in -9i64..=9 { for a in -9i64..=9 {
            let k = whose[((y + b) * w as i64 + x + a) as usize];
            if k == u32::MAX { continue }
            let (d, top) = (((a * a + b * b) as f32).sqrt(), out[k as usize].high);
            if d < crown(top) + 0.9 * own || d < 8.0 && s < 0.72 * top { open = false }
        } }
        if !open { continue }
        whose[i] = out.len() as u32;
        out.push(Tree { at: [x as f64 + 0.5, y as f64 + 0.5], high: s, wide: 0.0 });
    }
    // Every metre of plants belongs to the nearest tree, up to 7 m away: so wide is its crown.
    let mut area = vec![0u32; out.len()];
    for y in 7..h - 7 { for x in 7..w - 7 {
        if c[y * w + x] < 2 { continue }
        let mut best = (50i64, u32::MAX);
        for b in -7i64..=7 { for a in -7i64..=7 {
            let k = whose[((y as i64 + b) * w as i64 + x as i64 + a) as usize];
            if k != u32::MAX && a * a + b * b < best.0 { best = (a * a + b * b, k) }
        } }
        if best.1 != u32::MAX { area[best.1 as usize] += 1 }
    } }
    for (t, a) in out.iter_mut().zip(area) { t.wide = 2.0 * (a as f32 / std::f32::consts::PI).sqrt() }
    out
}

/// One satellite picture: how green a spot is, from -1 to 1, water and stone at 0 and a thick wood at 0.8.
struct Sky { east: f64, north: f64, cols: usize, rows: usize, red: Vec<u16>, near: Vec<u16> }
impl Sky {
    fn all(folder: &str, summer: bool) -> Vec<Sky> {
        let mut names: Vec<String> = std::fs::read_dir(format!("{folder}/s2")).expect("the folder s2").map(|f| f.unwrap().file_name().into_string().unwrap()).filter_map(|n| n.strip_suffix("_B04.json").map(str::to_string)).collect();
        names.retain(|n| { let month: u32 = n[10..12].parse().unwrap(); (4..=10).contains(&month) == summer });
        // The picture that begins farther east has the airport; both have the centre.
        names.sort_by(|a, b| b.cmp(a));
        names.iter().map(|n| {
            let j: serde_json::Value = serde_json::from_slice(&std::fs::read(format!("{folder}/s2/{n}_B04.json")).unwrap()).unwrap();
            let band = |b: &str| std::fs::read(format!("{folder}/s2/{n}_{b}.bin")).unwrap().chunks_exact(2).map(|c| u16::from_le_bytes([c[0], c[1]])).collect::<Vec<u16>>();
            Sky { east: j["east"].as_f64().unwrap(), north: j["north"].as_f64().unwrap(), cols: j["cols"].as_u64().unwrap() as usize, rows: j["rows"].as_u64().unwrap() as usize, red: band("B04"), near: band("B08") }
        }).collect()
    }
    fn green(&self, u: P) -> Option<f32> {
        let (x, y) = ((u[0] - self.east) / 10.0, (self.north - u[1]) / 10.0);
        if x < 0.0 || y < 0.0 || x as usize >= self.cols || y as usize >= self.rows { return None }
        let (r, n) = (self.red[y as usize * self.cols + x as usize] as f32, self.near[y as usize * self.cols + x as usize] as f32);
        (r > 0.0 && n > 0.0).then(|| (n - r) / (n + r))
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [folder, city, trees, green] = &a[..] else { panic!("trees <folder> <target/city> <trees.bin.gz> <green.bin.gz>") };
    let (c, b) = (canopy(folder), built(city));
    let wrong = |s: &dyn Fn(P) -> [f64; 2]| {
        let (mut n, mut bad) = (0usize, 0usize);
        for j in (20..H - 20).step_by(3) { for i in (20..W - 20).step_by(3) { if c[j * W + i] >= 3 {
            let d = s([i as f64, j as f64]);
            n += 1; bad += b[(j as f64 + d[1]).round() as usize * W + (i as f64 + d[0]).round() as usize] as usize;
        } } }
        100.0 * bad as f64 / n as f64
    };
    let (grid, nx, sure) = slides(&c, &b);
    let to = |p: P| {
        let (x, y) = (p[0] / NODE as f64, p[1] / NODE as f64);
        let (i, j) = ((x as usize).min(nx - 2), (y as usize).min(grid.len() / nx - 2));
        let (u, v) = (x - i as f64, y - j as f64);
        [0, 1].map(|k| (grid[j * nx + i][k] * (1.0 - u) + grid[j * nx + i + 1][k] * u) * (1.0 - v) + (grid[(j + 1) * nx + i][k] * (1.0 - u) + grid[(j + 1) * nx + i + 1][k] * u) * v)
    };
    println!("plants in houses and on roads: {:.1} % as it comes, {:.1} % after the slide ({sure} of {} nodes are sure of theirs)", wrong(&|_| [0.0; 2]), wrong(&to), grid.len());
    // For a look: how far each spot was slid.
    std::fs::write(format!("{folder}/slide.txt"), grid.iter().enumerate().map(|(k, d)| format!("{} {} {:.1} {:.1}\n", X0 + (k % nx * NODE) as f64, Y0 + (k / nx * NODE) as f64, d[0], d[1])).collect::<String>()).unwrap();
    let (winter, summer) = (Sky::all(folder, false), Sky::all(folder, true));
    let look = |s: &[Sky], p: P| { let u = utm(to_deg(p)); s.iter().find_map(|k| k.green(u)) };
    let byte = |g: Option<f32>| g.map_or(0u8, |g| (1.0 + g.clamp(0.0, 1.0) * 254.0).round() as u8);
    let mut out = vec![];
    let all = tops(&c, (W, H));
    for t in &all {
        let d = to(t.at);
        let p = [t.at[0] + d[0] + X0, t.at[1] + d[1] + Y0];
        for v in p { out.extend(((v * 10.0).round() as i32).to_le_bytes()) }
        out.extend([(t.high * 8.0).round().min(255.0) as u8, (t.wide * 10.0).round().min(255.0) as u8, byte(look(&winter, p)), byte(look(&summer, p))]);
    }
    let save = |f: &str, b: &[u8]| { let mut z = GzEncoder::new(std::fs::File::create(f).unwrap(), Compression::best()); z.write_all(b).unwrap(); z.finish().unwrap(); };
    save(trees, &out);
    // How green the ground is in summer, a byte for each 10 m: a lawn somebody waters, or straw. First the corner, the step and the size.
    let (gw, gh) = (W / 10, H / 10);
    let mut g: Vec<u8> = [X0 as f32, Y0 as f32, 10.0, gw as f32].iter().flat_map(|v| v.to_le_bytes()).collect();
    for j in 0..gh { for i in 0..gw { g.push(byte(look(&summer, [X0 + i as f64 * 10.0 + 5.0, Y0 + j as f64 * 10.0 + 5.0]))) } }
    save(green, &g);
    println!("TREES OK {} trees, half of them over {:.1} m", all.len(), { let mut h: Vec<f32> = all.iter().map(|t| t.high).collect(); h.sort_by(f32::total_cmp); h[h.len() / 2] });
}

#[cfg(test)]
mod tests {
    use super::*;

    fn field(w: usize, h: usize, crowns: &[(f32, f32, f32, f32)]) -> Vec<u8> {
        (0..w * h).map(|i| crowns.iter().map(|(x, y, r, top)| { let d = ((i % w) as f32 - x).hypot((i / w) as f32 - y) / r; if d < 1.0 { top * (1.0 - 0.6 * d * d) } else { 0.0 } }).fold(0.0, f32::max).round() as u8).collect()
    }

    #[test]
    fn each_crown_is_one_tree() {
        let c = field(80, 60, &[(20.0, 20.0, 5.0, 12.0), (29.0, 20.0, 4.0, 7.0), (55.0, 40.0, 3.0, 5.0)]);
        let t = tops(&c, (80, 60));
        assert_eq!(t.len(), 3, "{:?}", t.iter().map(|t| (t.at, t.high)).collect::<Vec<_>>());
        assert!((t[0].at[0] - 20.5).abs() < 1.1 && (t[0].at[1] - 20.5).abs() < 1.1);
        assert!((8.0..11.5).contains(&t[0].wide) && (4.5..7.0).contains(&t[2].wide), "{} {}", t[0].wide, t[2].wide);
    }

    #[test]
    fn trees_beside_a_road_find_their_way_back() {
        // A road from west to east and one from south to north, trees along both, and a picture that lies 6 m too far west.
        let (w, h) = (1400, 1400);
        let mut b = vec![0u8; w * h];
        for i in 0..w { for k in 690..705 { b[k * w + i] = 1; b[i * w + k] = 1 } }
        let rows: Vec<(f32, f32, f32, f32)> = (10..135).flat_map(|k| { let p = k as f32 * 10.0; [(p, 686.0, 3.4, 8.0), (p, 709.0, 3.4, 8.0), (686.0, p, 3.4, 8.0), (709.0, p, 3.4, 8.0)] }).collect();
        let c = field(w, h, &rows.iter().map(|t| (t.0 - 6.0, t.1 + 2.0, t.2, t.3)).collect::<Vec<_>>());
        let s = slide(&c, &b, (w, h), (700, 700)).unwrap();
        assert!((s[0] - 6.0).abs() < 1.6 && (s[1] + 2.0).abs() < 1.6, "{s:?}");
    }

    #[test]
    fn the_centre_of_the_zone() {
        let u = utm([51.0, 40.0]);
        assert!((u[0] - 500000.0).abs() < 0.01 && (u[1] - 4427757.2).abs() < 1.0, "{u:?}");
    }
}
