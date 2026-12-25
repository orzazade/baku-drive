//! The small map in the corner of the screen: one picture of the whole city from above, and the street names for the plate next to it.
//! Colours and why: DESIGN.md.
use crate::{ground::Ground, osm::{Map, P}};
use serde_json::json;
use std::{io::Write, path::Path};

/// The longest side of the picture: more a graphics card does not take.
const MOST: f64 = 16_384.0;
/// Lines of this many parts per pixel are filled, so edges come out smooth.
const PARTS: usize = 4;

type Colour = [f32; 3];
const LAND: Colour = [226.0, 214.0, 186.0];
const SEA: Colour = [46.0, 110.0, 124.0];
const GREEN: Colour = [140.0, 152.0, 98.0];
const SQUARE: Colour = [240.0, 232.0, 212.0];
const HOUSE: Colour = [196.0, 172.0, 126.0];
const EDGE: Colour = [250.0, 245.0, 232.0];
const TUNNEL: Colour = [170.0, 160.0, 138.0];
const LANE: Colour = [112.0, 108.0, 102.0];
const STREET: Colour = [84.0, 81.0, 78.0];
const AVENUE: Colour = [48.0, 47.0, 47.0];

pub struct Plan { w: usize, h: usize, west: f64, north: f64, metres: f64, px: Vec<Colour> }

impl Plan {
    fn at(&self, p: P) -> [f64; 2] { [(p[0] - self.west) / self.metres, (self.north - p[1]) / self.metres] }

    /// How much of each pixel lies inside the rings (in at one ring, out at the next: holes work by themselves), added to `cover`.
    fn cover(&self, rings: &[Vec<P>], cover: &mut Cover) {
        let rings: Vec<Vec<[f64; 2]>> = rings.iter().map(|r| r.iter().map(|p| self.at(*p)).collect()).collect();
        let (lo, hi) = rings.iter().flatten().fold((f64::MAX, f64::MIN), |(a, b), p| (a.min(p[1]), b.max(p[1])));
        let (first, last) = ((lo.max(0.0) * PARTS as f64) as usize, (hi.max(0.0).min(self.h as f64) * PARTS as f64).ceil() as usize);
        let mut cuts = vec![];
        for part in first..last.min(self.h * PARTS) {
            let y = (part as f64 + 0.5) / PARTS as f64;
            cuts.clear();
            for r in &rings { for i in 0..r.len() {
                let (a, b) = (r[i], r[(i + 1) % r.len()]);
                if (a[1] <= y) != (b[1] <= y) { cuts.push(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])) }
            } }
            cuts.sort_by(f64::total_cmp);
            for c in cuts.chunks_exact(2) {
                let (a, b) = (c[0].clamp(0.0, self.w as f64), c[1].clamp(0.0, self.w as f64));
                for x in a as usize..(b.ceil() as usize).min(self.w) {
                    let share = (b.min(x as f64 + 1.0) - a.max(x as f64)).max(0.0);
                    cover.add(part / PARTS * self.w + x, share as f32 / PARTS as f32);
                }
            }
        }
        cover.done();
    }

    fn paint(&mut self, cover: &Cover, colour: Colour) {
        for (p, c) in self.px.iter_mut().zip(&cover.all) { if *c > 0.0 { for k in 0..3 { p[k] += (colour[k] - p[k]) * c.min(1.0) } } }
    }

    fn fill<'a>(&mut self, shapes: impl Iterator<Item = &'a [Vec<P>]>, colour: Colour) {
        let mut cover = Cover::new(self.px.len());
        for s in shapes { self.cover(s, &mut cover) }
        self.paint(&cover, colour);
    }

    /// Lines with round ends and joints.
    fn lines<'a>(&mut self, lines: impl Iterator<Item = (&'a [P], f64)>, colour: Colour) {
        let mut cover = Cover::new(self.px.len());
        for (l, wide) in lines {
            let r = wide / 2.0;
            for p in l { self.cover(&[(0..14).map(|k| { let a = k as f64 / 14.0 * std::f64::consts::TAU; [p[0] + r * a.cos(), p[1] + r * a.sin()] }).collect()], &mut cover) }
            for s in l.windows(2) {
                let d = (s[1][0] - s[0][0]).hypot(s[1][1] - s[0][1]);
                if d < 1e-6 { continue }
                let n = [-(s[1][1] - s[0][1]) / d * r, (s[1][0] - s[0][0]) / d * r];
                self.cover(&[vec![[s[0][0] + n[0], s[0][1] + n[1]], [s[1][0] + n[0], s[1][1] + n[1]], [s[1][0] - n[0], s[1][1] - n[1]], [s[0][0] - n[0], s[0][1] - n[1]]]], &mut cover);
            }
        }
        self.paint(&cover, colour);
    }
}

/// Shapes of one colour that lie over each other count once, so no joint or shared wall shows.
struct Cover { all: Vec<f32>, now: Vec<(usize, f32)> }
impl Cover {
    fn new(n: usize) -> Self { Cover { all: vec![0.0; n], now: vec![] } }
    fn add(&mut self, i: usize, share: f32) { self.now.push((i, share)) }
    fn done(&mut self) {
        self.now.sort_unstable_by_key(|x| x.0);
        for g in self.now.chunk_by(|a, b| a.0 == b.0) { let sum: f32 = g.iter().map(|x| x.1).sum(); let v = &mut self.all[g[0].0]; *v = v.max(sum) }
        self.now.clear();
    }
}

/// How wide a street is drawn. Wider than it is, or it can't be seen on a map as big as a hand.
fn drawn(kind: &str, width: f64) -> f64 {
    match kind { "motorway" | "trunk" | "primary" => (width * 1.15).max(13.0), "secondary" | "tertiary" => (width * 1.15).max(10.0), "service" => 4.5, _ => width.max(7.5) }
}

pub fn write(out: &Path, m: &Map, lines: &[Vec<P>], g: &Ground) {
    let size = [g.end()[0] - g.x0, g.end()[1] - g.y0];
    // One metre to a dot, or as fine as the card allows, in steps of a tenth.
    let metres = ((size[0].max(size[1]) / MOST * 10.0).ceil() / 10.0).max(1.0);
    let (w, h) = ((size[0] / metres) as usize, (size[1] / metres) as usize);
    let mut plan = Plan { w, h, west: g.x0, north: g.end()[1], metres, px: vec![LAND; w * h] };
    // The sea is known on a net of squares. Blurred and cut again in the middle, its steps become a shore.
    let mut wet: Vec<f32> = (0..w * h).map(|i| g.is_sea([g.x0 + ((i % w) as f64 + 0.5) * metres, g.end()[1] - ((i / w) as f64 + 0.5) * metres]) as u8 as f32).collect();
    for _ in 0..2 { wet = blur(&blur(&wet, w, h, 1, 7), w, h, w, 7) }
    for (p, v) in plan.px.iter_mut().zip(&wet) { let v = ((v - 0.5) * 9.0 + 0.5).clamp(0.0, 1.0); for k in 0..3 { p[k] += (SEA[k] - LAND[k]) * v } }
    let single = |v: &[Vec<P>]| -> Vec<Vec<Vec<P>>> { v.iter().map(|r| vec![r.clone()]).collect() };
    plan.fill(single(&m.greens).iter().map(|v| &v[..]), GREEN);
    plan.fill(single(&m.lawns).iter().map(|v| &v[..]), GREEN);
    // Car parks and aprons as open places, runways and taxiways as lanes.
    let aprons: Vec<Vec<P>> = m.air.iter().filter(|a| a.kind == "apron").map(|a| a.line.clone()).chain(m.parks.iter().cloned()).collect();
    plan.fill(single(&aprons).iter().map(|v| &v[..]), SQUARE);
    plan.lines(m.air.iter().filter(|a| matches!(a.kind.as_str(), "runway" | "taxiway")).map(|a| (&a.line[..], a.width.unwrap_or(if a.kind == "runway" { 45.0 } else { 18.0 }))), LANE);
    plan.fill(single(&m.squares).iter().map(|v| &v[..]), SQUARE);
    plan.fill(single(&m.water).iter().map(|v| &v[..]), SEA);
    let houses: Vec<Vec<Vec<P>>> = m.buildings.iter().map(|b| std::iter::once(b.outer.clone()).chain(b.holes.iter().cloned()).collect()).collect();
    plan.fill(houses.iter().map(|v| &v[..]), HOUSE);
    // Under the ground: only a hint.
    plan.lines(m.roads.iter().zip(lines).filter(|(r, _)| r.level < 0).map(|(r, l)| (&l[..], drawn(&r.kind, r.width))), TUNNEL);
    let class = |k: &str| match k { "service" => 0, "motorway" | "trunk" | "primary" | "secondary" => 2, _ => 1 };
    for (level, colour) in [(0, LANE), (1, STREET), (2, AVENUE)] {
        let of = |extra: f64| m.roads.iter().zip(lines).filter(move |(r, _)| class(&r.kind) == level && r.level >= 0).map(move |(r, l)| (&l[..], drawn(&r.kind, r.width) + extra));
        // A light edge keeps a street apart from the houses beside it.
        if level > 0 { plan.lines(of(3.0), EDGE) }
        plan.lines(of(0.0), colour);
    }
    let bytes: Vec<u8> = plan.px.chunks(w).flat_map(|row| std::iter::once(0).chain(row.iter().flatten().map(|v| v.round().clamp(0.0, 255.0) as u8))).collect();
    std::fs::write(out.join("map.png"), png(w, h, &bytes)).expect("write map.png");
    let round = |v: f64| (v * 10.0).round() / 10.0;
    let info = json!({"note": "Metres, x east, y north. Map data (c) OpenStreetMap contributors, ODbL", "west": g.x0, "north": g.end()[1], "metres": metres, "width": w, "height": h,
        "streets": m.roads.iter().zip(lines).filter(|(r, _)| !r.sign.is_empty()).map(|(r, l)| json!({"name": r.sign, "line": l.iter().map(|p| [round(p[0]), round(p[1])]).collect::<Vec<_>>()})).collect::<Vec<_>>()});
    std::fs::write(out.join("map.json"), info.to_string()).expect("write map.json");
}

/// The mean of `r` pixels to both sides, along rows (`step` 1) or columns (`step` w).
fn blur(v: &[f32], w: usize, h: usize, step: usize, r: usize) -> Vec<f32> {
    let (lines, long, other) = if step == 1 { (h, w, w) } else { (w, h, 1) };
    let mut out = vec![0.0; v.len()];
    for l in 0..lines {
        let at = |i: usize| l * other + i.min(long - 1) * step;
        let mut sum: f32 = (0..=r).map(|i| v[at(i)]).sum::<f32>() + v[at(0)] * r as f32;
        for i in 0..long {
            out[at(i)] = sum / (2 * r + 1) as f32;
            sum += v[at(i + r + 1)] - v[at(i.saturating_sub(r))];
        }
    }
    out
}

/// Eight bits red, green, blue; `rows` with a zero in front of each.
fn png(w: usize, h: usize, rows: &[u8]) -> Vec<u8> {
    let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut chunk = |kind: &[u8; 4], data: &[u8]| {
        out.extend((data.len() as u32).to_be_bytes());
        let mut crc = flate2::Crc::new();
        crc.update(kind); crc.update(data);
        out.extend(kind); out.extend(data); out.extend(crc.sum().to_be_bytes());
    };
    let mut head = vec![];
    head.extend((w as u32).to_be_bytes()); head.extend((h as u32).to_be_bytes()); head.extend([8, 2, 0, 0, 0]);
    chunk(b"IHDR", &head);
    let mut z = flate2::write::ZlibEncoder::new(vec![], flate2::Compression::default());
    z.write_all(rows).expect("pack");
    chunk(b"IDAT", &z.finish().expect("pack"));
    chunk(b"IEND", &[]);
    out
}
