//! Which tree stands where. The shapes are art/trees/Trees.glb; this only knows their names, how wide the crown is and where they grow.
use crate::chance;
use crate::osm::P;

/// Name, crown width in metres.
pub const KINDS: [(&str, f64); 17] = [("EldarPineA", 6.8), ("EldarPineB", 5.4), ("EldarPineC", 7.8), ("OliveA", 4.0), ("OliveB", 4.0), ("PlaneA", 9.0), ("PlaneB", 9.0), ("CypressA", 1.6), ("CypressB", 1.2),
    ("MulberryA", 6.0), ("AcaciaA", 7.0), ("PalmA", 3.2), ("PalmB", 3.0), ("BushRound", 1.2), ("BushCloud", 1.6), ("Oleander", 1.8), ("TreePit", 1.2)];
pub const PIT: usize = 16;

/// What grows in one kind of place, with how common it is.
type Mix = &'static [(usize, f64)];
/// Seafront: leaning pines, palms and olives.
pub const SHORE: Mix = &[(0, 26.0), (1, 14.0), (2, 12.0), (11, 10.0), (12, 8.0), (3, 10.0), (5, 6.0), (15, 6.0), (13, 8.0)];
pub const PARK: Mix = &[(6, 16.0), (2, 14.0), (0, 12.0), (7, 10.0), (10, 14.0), (4, 9.0), (9, 9.0), (13, 7.0), (14, 5.0), (15, 4.0)];
pub const HILL: Mix = &[(1, 34.0), (2, 14.0), (4, 16.0), (3, 10.0), (8, 10.0), (0, 10.0), (10, 6.0)];
const STREET: Mix = &[(5, 45.0), (9, 30.0), (10, 25.0)];

/// The trees of a street, from the scout's words about it.
pub fn of_street(words: &str) -> Vec<(usize, f64)> {
    let mut m = vec![];
    for (word, kinds) in [("pine", &[0usize, 1, 2][..]), ("olive", &[3, 4]), ("plane", &[5]), ("cypress", &[7]), ("palm", &[11, 12]), ("mulberr", &[9]), ("acacia", &[10])] {
        if words.contains(word) { for k in kinds { m.push((*k, 1.0 / kinds.len() as f64)) } }
    }
    if m.is_empty() { STREET.to_vec() } else { m }
}

/// Trees of one kind stand together: three of four follow their group of 40 m, the rest are strays.
pub fn pick(p: P, mix: &[(usize, f64)]) -> usize {
    let grove = [(p[0] / 40.0).floor() * 40.0, (p[1] / 40.0).floor() * 40.0];
    let mut left = (if chance(p, 12) < 0.7 { (chance(grove, 13) + 0.12 * chance(p, 17)).fract() } else { chance(p, 14) }) * mix.iter().map(|x| x.1).sum::<f64>();
    for (k, w) in mix { left -= w; if left < 0.0 { return *k } }
    mix[mix.len() - 1].0
}
