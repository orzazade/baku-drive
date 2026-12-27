//! Which tree stands where. The shapes are art/trees/Trees.glb; this only knows their names, how wide the crown is and where they grow.
use crate::chance;
use crate::osm::P;

/// Name, crown width and height in metres.
pub const KINDS: [(&str, f64, f64); 19] = [("EldarPineA", 8.2, 9.7), ("EldarPineB", 6.0, 7.4), ("EldarPineC", 8.6, 12.6), ("OliveA", 4.0, 4.2), ("OliveB", 4.0, 4.9), ("PlaneA", 9.0, 12.5), ("PlaneB", 9.0, 14.4), ("CypressA", 1.6, 8.6), ("CypressB", 1.2, 5.6),
    ("MulberryA", 6.0, 6.0), ("AcaciaA", 7.0, 7.9), ("PalmA", 3.2, 6.3), ("PalmB", 3.0, 3.4), ("BushRound", 1.2, 1.1), ("BushCloud", 1.6, 1.5), ("Oleander", 1.8, 2.1), ("TreePit", 1.2, 0.2), ("CypressC", 3.3, 8.4), ("EldarPineD", 3.7, 10.4)];
pub const PIT: usize = 16;

/// What grows in one kind of place, with how common it is.
pub type Mix = &'static [(usize, f64)];
const STREET: Mix = &[(5, 45.0), (9, 30.0), (10, 25.0)];

/// The trees of a street, from the scout's words about it.
pub fn of_street(words: &str) -> Vec<(usize, f64)> { spoken(words).unwrap_or_else(|| STREET.to_vec()) }

/// None: the scout said nothing about the trees.
pub fn spoken(words: &str) -> Option<Vec<(usize, f64)>> {
    let mut m = vec![];
    for (word, kinds) in [("pine", &[0usize, 1, 2, 18][..]), ("olive", &[3, 4]), ("plane", &[5]), ("cypress", &[7, 17]), ("palm", &[11, 12]), ("mulberr", &[9]), ("acacia", &[10])] {
        if words.contains(word) { for k in kinds { m.push((*k, 1.0 / kinds.len() as f64)) } }
    }
    (!m.is_empty()).then_some(m)
}

/// The trees a word of a things.json or of a reader stands for. None: not a word for one kind.
pub fn named(word: &str) -> Option<Vec<(usize, f64)>> {
    Some(match word {
        "palm" => vec![(11, 1.0), (12, 1.0)], "pine" => vec![(0, 1.0), (1, 1.0), (2, 1.0), (18, 0.6)], "cypress" => vec![(7, 1.0), (8, 1.0), (17, 1.0)], "cone" => vec![(8, 1.0)], "olive" => vec![(3, 1.0), (4, 2.0)],
        "plane" => vec![(5, 1.0), (6, 1.0)], "mulberry" => vec![(9, 1.0)], "acacia" => vec![(10, 1.0)], "oleander" => vec![(15, 1.0)], "bush" => vec![(13, 1.0), (14, 1.0)],
        _ => return None,
    })
}

/// Trees of one kind stand together: three of four follow their group of 40 m, the rest are strays.
pub fn pick(p: P, mix: &[(usize, f64)]) -> usize {
    let grove = [(p[0] / 40.0).floor() * 40.0, (p[1] / 40.0).floor() * 40.0];
    let mut left = (if chance(p, 12) < 0.7 { (chance(grove, 13) + 0.12 * chance(p, 17)).fract() } else { chance(p, 14) }) * mix.iter().map(|x| x.1).sum::<f64>();
    for (k, w) in mix { left -= w; if left < 0.0 { return *k } }
    mix[mix.len() - 1].0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_named_tree_grows_as_that_tree() {
        for (word, begins) in [("olive", "Olive"), ("plane", "Plane"), ("mulberry", "Mulberry"), ("acacia", "Acacia"), ("palm", "Palm"), ("pine", "EldarPine"), ("oleander", "Oleander"), ("cone", "Cypress")] {
            let kinds = named(word).unwrap_or_else(|| panic!("{word} is not known"));
            assert!(kinds.iter().all(|k| KINDS[k.0].0.starts_with(begins)), "{word}");
        }
        assert!(named("tree").is_none() && named("lamp").is_none());
    }
}
