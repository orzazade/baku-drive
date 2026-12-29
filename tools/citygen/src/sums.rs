//! SUMS=1: instead of the tiles, 13 GB on the disk, only a list of what is in them: `sums.txt`. Two such lists say which tiles a change touched.
//! A line for each file: name, checksum, bytes, triangles. A line for the copies of each tile: name, checksum, how many.
use crate::{kit::Piece, near::{pack, read, Mask}, TILE};
use std::{collections::BTreeMap, hash::{DefaultHasher, Hash, Hasher}, io::Write, path::Path, sync::Mutex};

#[derive(Default)]
pub struct Sums(Mutex<Vec<String>>);
impl Sums {
    pub fn wanted() -> Option<Sums> { std::env::var("SUMS").is_ok().then(Sums::default) }
    /// Notes a file and takes it away.
    pub fn take(&self, path: &Path, triangles: usize) {
        let bytes = std::fs::read(path).expect("read a tile again");
        let mut h = DefaultHasher::new();
        bytes.hash(&mut h);
        std::fs::remove_file(path).expect("take a tile away");
        self.0.lock().expect("the list").push(format!("{} {:016x} {} {triangles}", path.file_stem().unwrap().to_string_lossy(), h.finish(), bytes.len()));
    }
    /// Notes the copies of each tile, in whatever order they come.
    pub fn copies(&self, pieces: &[Piece], west: f64, south: f64) {
        let mut all: BTreeMap<(i64, i64), (u64, usize)> = BTreeMap::new();
        for p in pieces {
            let mut h = DefaultHasher::new();
            p.part.hash(&mut h);
            for v in p.at.iter().chain([&p.turn, &p.pitch, &p.roll]).chain(&p.size) { v.to_bits().hash(&mut h) }
            for v in &p.colour { v.to_bits().hash(&mut h) }
            let e = all.entry((((p.at[0] - west) / TILE).floor() as i64, ((p.at[1] - south) / TILE).floor() as i64)).or_default();
            *e = (e.0.wrapping_add(h.finish()), e.1 + 1);
        }
        self.0.lock().expect("the list").extend(all.iter().map(|((x, y), (h, n))| format!("copies_{x}_{y} {h:016x} {n}")));
    }
    pub fn write(self, out: &Path) {
        let mut l = self.0.into_inner().expect("the list");
        l.sort();
        std::fs::write(out.join("sums.txt"), l.join("\n") + "\n").expect("write sums.txt");
    }
}

/// `roadside.bin`: what lies on the lanes, for `bin/roads.rs`. Written while the tiles are made, many at a time.
pub struct Keep { mask: Mask, file: Mutex<std::io::BufWriter<std::fs::File>> }
impl Keep {
    pub fn new(path: &Path, mask: Mask) -> Keep { Keep { mask, file: Mutex::new(std::io::BufWriter::new(std::fs::File::create(path).expect("roadside.bin"))) } }
    pub fn take(&self, glb: &[u8]) {
        let mut all = vec![];
        read(glb, &self.mask, &mut all);
        self.file.lock().expect("roadside.bin").write_all(&pack(&all)).expect("write roadside.bin");
    }
}
