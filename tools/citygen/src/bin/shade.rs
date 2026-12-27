//! Evens out the shade that is painted into the corners of big stones: shade model.glb [more.glb]. With DRY=1 it only counts.
//! It leaves a mark in the file and lets a file with the mark be, so it can run over all of them each time.
//! The makers of the models work out how much sky each corner sees and paint that into its colour. On a stone of a metre with one corner under a cornice the dark runs over the
//! whole stone, and a flat wall looks like a row of cushions. So a corner takes over the shade of the other corners of its face, the more the further they are away: small
//! pieces keep what they have, on a stone of half a metre and more about a third of the difference is left.
use std::io::Error;

/// Up to this length of the edges nothing changes, from the second on most of it is evened out, metres.
const NEAR: f32 = 0.2;
const FAR: f32 = 0.5;
const EVEN: f32 = 0.7;

type V = [f32; 3];
fn dot(a: V, b: V) -> f32 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
fn dist(a: V, b: V) -> f32 { let d = [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; dot(d, d).sqrt() }

/// Gives how many corners changed by more than a tenth.
fn even(p: &[V], n: &[V], c: &mut [V], tris: &[[usize; 3]]) -> usize {
    // The colours at the other ends of the long edges of a corner, and how long these are.
    let mut far = vec![([0f32; 3], 0f32, 0f32); p.len()];
    for t in tris { for i in t { for j in t {
        let d = dist(p[*i], p[*j]);
        // Round a corner of the building the light is another one.
        if d > NEAR && dot(n[*i], n[*j]) > 0.85 { let f = &mut far[*i]; for k in 0..3 { f.0[k] += c[*j][k] } f.1 += d; f.2 += 1.0 }
    } } }
    let mut changed = 0;
    for (c, (sum, long, many)) in c.iter_mut().zip(far) {
        if many == 0.0 { continue }
        let much = EVEN * ((long / many - NEAR) / (FAR - NEAR)).clamp(0.0, 1.0);
        let new = [0, 1, 2].map(|k| c[k] + (sum[k] / many - c[k]) * much);
        if (0..3).any(|k| (new[k] - c[k]).abs() > 0.1 * c[k].max(0.02)) { changed += 1 }
        *c = new;
    }
    changed
}

const MARK: &str = "shade_evened";

/// How many corners got another shade, of how many; nothing when this was done before.
fn run(path: &str) -> std::io::Result<Option<(usize, usize)>> {
    let bad = |what: &str| Error::other(format!("{path}: {what}"));
    let mut d = std::fs::read(path)?;
    let u = |d: &[u8], i: usize| u32::from_le_bytes(d[i..i + 4].try_into().unwrap()) as usize;
    if d.len() < 28 || &d[0..4] != b"glTF" { return Err(bad("is no glb")) }
    let head = u(&d, 12);
    let mut j: serde_json::Value = serde_json::from_slice(&d[20..20 + head])?;
    if j["asset"]["extras"][MARK] == true { return Ok(None) }
    let start = 28 + head;
    // Where a list of numbers begins, how far apart its entries lie, how many there are and of what kind.
    let list = |i: &serde_json::Value, size: usize| {
        let a = &j["accessors"][i.as_u64()? as usize];
        let v = &j["bufferViews"][a["bufferView"].as_u64()? as usize];
        let at = |x: &serde_json::Value| x.as_u64().unwrap_or(0) as usize;
        let kind = at(&a["componentType"]);
        let size = if a["type"] == "VEC4" { 4 } else { size.min(3) };
        Some((start + at(&v["byteOffset"]) + at(&a["byteOffset"]), v["byteStride"].as_u64().map_or(size * match kind { 5121 => 1, 5123 => 2, _ => 4 }, |s| s as usize), at(&a["count"]), kind))
    };
    let (mut turned, mut all) = (0, 0);
    for q in j["meshes"].as_array().into_iter().flatten().flat_map(|m| m["primitives"].as_array().into_iter().flatten()) {
        let (Some(p), Some(n), Some(i)) = (list(&q["attributes"]["POSITION"], 3), list(&q["attributes"]["NORMAL"], 3), list(&q["indices"], 1)) else { continue };
        let Some(c) = list(&q["attributes"]["COLOR_0"], 4) else { continue };
        if p.3 != 5126 || n.3 != 5126 { return Err(bad("places or normals are packed, this tool reads plain ones")) }
        // Colours are bytes or small numbers, one to four of them, all linear.
        let (most, wide) = match c.3 { 5121 => (255.0, 1), 5123 => (65535.0, 2), 5126 => (1.0, 4), _ => return Err(bad("colours of a kind nobody uses")) };
        let read = |d: &[u8], o: usize| match wide { 1 => d[o] as f32, 2 => u16::from_le_bytes([d[o], d[o + 1]]) as f32, _ => f32::from_le_bytes(d[o..o + 4].try_into().unwrap()) } / most;
        let three = |l: (usize, usize, usize, usize)| (0..l.2).map(|k| [0, 1, 2].map(|c| { let o = l.0 + k * l.1 + c * 4; f32::from_le_bytes(d[o..o + 4].try_into().unwrap()) })).collect::<Vec<V>>();
        let (at, up) = (three(p), three(n));
        let mut to: Vec<V> = (0..c.2).map(|k| [0, 1, 2].map(|x| read(&d, c.0 + k * c.1 + x * wide))).collect();
        let index: Vec<usize> = (0..i.2).map(|k| { let o = i.0 + k * i.1; if i.3 == 5123 { u16::from_le_bytes(d[o..o + 2].try_into().unwrap()) as usize } else { u(&d, o) } }).collect();
        let tris: Vec<[usize; 3]> = index.chunks_exact(3).map(|c| [c[0], c[1], c[2]]).collect();
        turned += even(&at, &up, &mut to, &tris);
        all += to.len();
        for (k, v) in to.iter().enumerate() { for x in 0..3 {
            let o = c.0 + k * c.1 + x * wide;
            match wide { 1 => d[o] = (v[x] * most).round() as u8, 2 => d[o..o + 2].copy_from_slice(&((v[x] * most).round() as u16).to_le_bytes()), _ => d[o..o + 4].copy_from_slice(&v[x].to_le_bytes()) }
        } }
    }
    if std::env::var_os("DRY").is_none() {
        j["asset"]["extras"][MARK] = true.into();
        let mut text = serde_json::to_vec(&j)?;
        while text.len() % 4 != 0 { text.push(b' ') }
        let mut out = d[..12].to_vec();
        out[8..12].copy_from_slice(&((20 + text.len() + d.len() - 20 - head) as u32).to_le_bytes());
        out.extend((text.len() as u32).to_le_bytes());
        out.extend(b"JSON");
        out.extend(text);
        out.extend(&d[20 + head..]);
        // Never half a file.
        std::fs::write(format!("{path}.new"), out)?;
        std::fs::rename(format!("{path}.new"), path)?;
    }
    Ok(Some((turned, all)))
}

fn main() -> std::io::Result<()> {
    for path in std::env::args().skip(1) {
        if let Some((turned, all)) = run(&path)? { println!("{}: {turned} of {all} corners got another shade", path.rsplit('/').next().unwrap_or(&path)) }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A flat stone, so long and half as high, with one corner in the dark.
    fn stone(long: f32) -> (Vec<V>, Vec<V>, Vec<V>) {
        let p = vec![[0.0, 0.0, 0.0], [long, 0.0, 0.0], [long, long / 2.0, 0.0], [0.0, long / 2.0, 0.0]];
        (p, vec![[0.0, 0.0, 1.0]; 4], vec![[0.57; 3], [0.30; 3], [0.57; 3], [0.57; 3]])
    }
    const TWO: [[usize; 3]; 2] = [[0, 1, 2], [0, 2, 3]];

    #[test]
    fn one_dark_corner_does_not_shade_a_whole_stone() {
        let (p, n, mut c) = stone(1.1);
        assert!(even(&p, &n, &mut c, &TWO) > 0);
        let (lo, hi) = c.iter().fold((1f32, 0f32), |e, c| (e.0.min(c[0]), e.1.max(c[0])));
        assert!(hi / lo < 1.2, "from {lo} to {hi}, before it was 0.30 to 0.57");
    }

    #[test]
    fn small_pieces_and_corners_of_the_house_keep_their_shade() {
        let (p, n, mut c) = stone(0.15);
        let old = c.clone();
        assert_eq!((even(&p, &n, &mut c, &TWO), &c), (0, &old));
        // Two walls that share an edge: the shade of one is not that of the other.
        let (p, mut n, mut c) = stone(1.1);
        n[1] = [1.0, 0.0, 0.0];
        even(&p, &n, &mut c, &TWO);
        assert_eq!(c[1], [0.30; 3]);
    }
}
