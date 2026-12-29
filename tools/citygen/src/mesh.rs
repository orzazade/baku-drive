//! Triangles, and writing them as a .glb file. Inside: x east, y north, z up. glTF wants y up, so the writer turns them.
use serde_json::json;
use std::io::Write;

#[derive(Default)]
pub struct Mesh {
    pub v: Vec<[f32; 3]>,
    pub n: Vec<[f32; 3]>,
    pub i: Vec<u32>,
    /// Only on houses, roofs and trees: place on the wall (windows across, floors up) and the colour.
    pub uv: Vec<[f32; 2]>,
    pub c: Vec<[f32; 3]>,
}
impl Mesh {
    pub fn point(&mut self, v: [f64; 3], n: [f64; 3]) -> u32 {
        self.v.push(v.map(|x| x as f32));
        self.n.push(n.map(|x| x as f32));
        self.v.len() as u32 - 1
    }
    /// One flat triangle with its own corners. Seen from the side where a, b, c run against the clock.
    pub fn tri(&mut self, a: [f64; 3], b: [f64; 3], c: [f64; 3]) {
        let (u, w) = ([b[0] - a[0], b[1] - a[1], b[2] - a[2]], [c[0] - a[0], c[1] - a[1], c[2] - a[2]]);
        let n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
        let l = (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]).sqrt();
        if l < 1e-9 { return }
        let n = n.map(|x| x / l);
        for p in [a, b, c] { let k = self.point(p, n); self.i.push(k) }
    }
}

impl Mesh {
    /// Gives every corner made since the last call the same colour, and a place on the wall if it has none yet.
    pub fn paint(&mut self, c: [f32; 3]) {
        self.c.resize(self.v.len(), c);
        self.uv.resize(self.v.len(), [0.0, 0.0]);
    }
}

/// A place on a picture for surfaces that carry none. Unreal works out its light from it, and gets it wrong where all
/// corners of a triangle share one place. Height is mixed in, so upright faces get a place too.
fn laid(p: [f32; 3]) -> [f32; 2] { [(p[0] + p[2] * 0.37) * 0.1, (p[1] + p[2] * 0.61) * 0.1] }

impl Mesh {
    /// The triangles one can see: cutting along the ground's squares also leaves ones that are only a line.
    fn seen(&self) -> Vec<u32> {
        self.i.chunks_exact(3).filter(|t| {
            let [a, b, c] = [0, 1, 2].map(|k| self.v[t[k] as usize].map(|x| x as f64));
            let less = |p: [f64; 3], q: [f64; 3]| [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
            let long = |p: [f64; 3]| (p[0] * p[0] + p[1] * p[1] + p[2] * p[2]).sqrt();
            let (u, w) = (less(b, a), less(c, a));
            let twice = long([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]);
            twice > long(u).max(long(w)).max(long(less(c, b))) * 0.0005
        }).flatten().copied().collect()
    }
}

/// What the game was made from, `BAKU_KNOWN=<file>`: name of a tile and the mark of its file. tools/unreal-city.zsh gives it, nobody else.
fn known() -> &'static std::collections::HashMap<String, String> {
    static KNOWN: std::sync::OnceLock<std::collections::HashMap<String, String>> = std::sync::OnceLock::new();
    KNOWN.get_or_init(|| std::env::var("BAKU_KNOWN").ok().and_then(|p| std::fs::read(p).ok()).and_then(|b| serde_json::from_slice(&b).ok()).unwrap_or_default())
}

/// `parts`: name, colour, mesh. Every part is its own object, moved so its zero is at `origin`. `sees` gets the whole file, also when only its head goes to the disk.
pub fn write_glb(path: &std::path::Path, origin: [f64; 2], parts: &[(&str, [f32; 3], &Mesh)], sees: impl FnOnce(&[u8])) -> std::io::Result<()> {
    write_new(path, origin, parts, known(), sees)
}

fn write_new(path: &std::path::Path, origin: [f64; 2], parts: &[(&str, [f32; 3], &Mesh)], known: &std::collections::HashMap<String, String>, sees: impl FnOnce(&[u8])) -> std::io::Result<()> {
    let (mut bin, mut views, mut acc, mut meshes, mut nodes, mut mats) = (vec![], vec![], vec![], vec![], vec![], vec![]);
    for (name, colour, m, seen) in parts.iter().map(|p| (p.0, p.1, p.2, p.2.seen())).filter(|p| !p.3.is_empty()) {
        let k = meshes.len();
        let turned: Vec<[f32; 3]> = m.v.iter().map(|p| [p[0] - origin[0] as f32, p[2], origin[1] as f32 - p[1]]).collect();
        let (mut lo, mut hi) = ([f32::MAX; 3], [f32::MIN; 3]);
        for p in &turned { for a in 0..3 { lo[a] = lo[a].min(p[a]); hi[a] = hi[a].max(p[a]) } }
        let views_before = views.len();
        let painted = !m.c.is_empty();
        assert!(!painted || (m.c.len() == m.v.len() && m.uv.len() == m.v.len()), "{name}: a corner without colour");
        let mut view = |bytes: Vec<u8>, target: u32| {
            views.push(json!({"buffer": 0, "byteOffset": bin.len(), "byteLength": bytes.len(), "target": target}));
            bin.extend(bytes);
        };
        view(turned.iter().flatten().flat_map(|x| x.to_le_bytes()).collect(), 34962);
        view(m.n.iter().flat_map(|p| [p[0], p[2], -p[1]]).flat_map(|x| x.to_le_bytes()).collect(), 34962);
        view(seen.iter().flat_map(|x| x.to_le_bytes()).collect(), 34963);
        if !painted { view(m.v.iter().flat_map(|p| laid(*p)).flat_map(|x| x.to_le_bytes()).collect(), 34962) }
        if painted {
            view(m.uv.iter().flatten().flat_map(|x| x.to_le_bytes()).collect(), 34962);
            view(m.c.iter().flatten().flat_map(|x| x.to_le_bytes()).collect(), 34962);
        }
        let mut attr = json!({});
        let mut put = |what: &str, a: serde_json::Value| { attr[what] = json!(acc.len()); acc.push(a) };
        let n = views_before;
        put("POSITION", json!({"bufferView": n, "componentType": 5126, "count": m.v.len(), "type": "VEC3", "min": lo, "max": hi}));
        put("NORMAL", json!({"bufferView": n + 1, "componentType": 5126, "count": m.n.len(), "type": "VEC3"}));
        if !painted { put("TEXCOORD_0", json!({"bufferView": n + 3, "componentType": 5126, "count": m.v.len(), "type": "VEC2"})) }
        if painted {
            put("TEXCOORD_0", json!({"bufferView": n + 3, "componentType": 5126, "count": m.uv.len(), "type": "VEC2"}));
            put("COLOR_0", json!({"bufferView": n + 4, "componentType": 5126, "count": m.c.len(), "type": "VEC3"}));
        }
        let index = acc.len();
        acc.push(json!({"bufferView": n + 2, "componentType": 5125, "count": seen.len(), "type": "SCALAR"}));
        let label = name.split('_').next().unwrap();
        mats.push(json!({"name": format!("M_{label}"), "pbrMetallicRoughness": {"baseColorFactor": [colour[0], colour[1], colour[2], 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.9}}));
        meshes.push(json!({"name": name, "primitives": [{"attributes": attr, "indices": index, "material": k}]}));
        nodes.push(json!({"name": name, "mesh": k, "translation": [origin[0], 0.0, -origin[1]]}));
    }
    let doc = json!({"asset": {"version": "2.0", "generator": "citygen", "copyright": "Map data (c) OpenStreetMap contributors, ODbL"},
        "scene": 0, "scenes": [{"nodes": (0..nodes.len()).collect::<Vec<_>>()}], "nodes": nodes, "meshes": meshes, "materials": mats,
        "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": bin.len()}]});
    let mut text = serde_json::to_vec(&doc)?;
    while text.len() % 4 != 0 { text.push(b' ') }
    let mut head = b"glTF".to_vec();
    for x in [2u32, (12 + 8 + text.len() + 8 + bin.len()) as u32, text.len() as u32] { head.extend(x.to_le_bytes()) }
    head.extend(b"JSON");
    head.extend(&text);
    let short = head.len();
    head.extend((bin.len() as u32).to_le_bytes());
    head.extend(b"BIN\0");
    sees(&[&head[..], &bin[..]].concat());
    let note = path.with_extension("glb.mark");
    // All tiles together are 13 GB. One that lies in the game already, to the last byte, gets only its list of names and a note, as `shrink` in tools/unreal_known.py leaves it.
    if let Some(old) = known.get(path.file_stem().unwrap_or_default().to_string_lossy().as_ref()) {
        let mut sum = md5::Context::new();
        sum.consume(&head);
        sum.consume(&bin);
        if old.rsplit(':').next() == Some(format!("{:x}", sum.compute()).as_str()) {
            std::fs::write(path, &head[..short])?;
            return std::fs::write(note, json!({"bytes": short, "mark": old}).to_string());
        }
    }
    let _ = std::fs::remove_file(note);
    let mut f = std::io::BufWriter::new(std::fs::File::create(path)?);
    f.write_all(&head)?;
    f.write_all(&bin)?;
    f.flush()?;
    drop(f);
    squeeze(path);
    Ok(())
}

/// The computer's own file squeezing: a tile waits for Unreal in a quarter of the room, and whoever reads it notices nothing. Where it does not work the file stays as it is.
fn squeeze(path: &std::path::Path) {
    if !cfg!(target_os = "macos") { return }
    let small = path.with_extension("small");
    let done = std::process::Command::new("ditto").args(["--noclone", "--hfsCompression"]).args([path, &small]).stderr(std::process::Stdio::null()).status();
    let whole = done.is_ok_and(|s| s.success()) && std::fs::metadata(&small).is_ok_and(|a| std::fs::metadata(path).is_ok_and(|b| a.len() == b.len()));
    if !whole || std::fs::rename(&small, path).is_err() { let _ = std::fs::remove_file(&small); }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_tile_that_lies_in_the_game_is_not_written_again() {
        let path = std::env::temp_dir().join(format!("citygen-{}-tile_1_2.glb", std::process::id()));
        let (note, name) = (path.with_extension("glb.mark"), path.file_stem().unwrap().to_string_lossy().to_string());
        let square = |z: f64| { let mut m = Mesh::default(); m.tri([0.0, 0.0, z], [1.0, 0.0, z], [0.0, 1.0, z]); m };
        let write = |m: &Mesh, known: &std::collections::HashMap<String, String>| { let mut seen = 0; write_new(&path, [0.0; 2], &[("ground_1_2", [1.0; 3], m)], known, |all| { seen = all.len(); assert_eq!(seen, u32::from_le_bytes(all[8..12].try_into().unwrap()) as usize, "the whole file") }).unwrap(); assert!(seen > 0); std::fs::read(&path).unwrap() };
        let whole = write(&square(0.0), &Default::default());
        assert!(!note.exists());
        let known = std::collections::HashMap::from([(name, format!("7:{:x}", md5::compute(&whole)))]);
        let short = write(&square(0.0), &known);
        // Up to the end of the list of names, and the note says how long that is and which file it stands for.
        assert_eq!(short.len(), 20 + u32::from_le_bytes(whole[12..16].try_into().unwrap()) as usize);
        assert_eq!(short[..], whole[..short.len()]);
        let said: serde_json::Value = serde_json::from_slice(&std::fs::read(&note).unwrap()).unwrap();
        assert_eq!((said["bytes"].as_u64(), said["mark"].as_str()), (Some(short.len() as u64), known.values().next().map(|s| s.as_str())));
        // Another shape under the same name: whole, and the old note is gone.
        assert_eq!(write(&square(5.0), &known).len(), whole.len());
        assert!(!note.exists());
        std::fs::remove_file(&path).unwrap();
    }
}
