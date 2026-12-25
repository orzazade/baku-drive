//! Which lamp stands on a street. mapdata/roads/lamps.json holds one reading per street, made by eye from photos: the black lamp with bells, a plain grey
//! one, or a pole with wires. A street nobody looked at takes what most of the streets around it have.
use crate::{dist, osm::{Map, P}, things::Streets, chance};

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Look { Old, Plain, Pole }
impl Look { fn of(s: &str) -> Self { match s { "old" => Look::Old, "plain" => Look::Plain, "pole" => Look::Pole, _ => panic!("lamps.json: no lamp is called {s}") } } }

struct Seen { at: P, street: String, main: bool, look: Look }
fn main(kind: &str) -> bool { matches!(kind, "motorway" | "trunk" | "primary" | "secondary" | "tertiary") || kind.ends_with("_link") }

/// How far a reading speaks for streets with another name, and for one with the same name.
const AROUND: f64 = 1200.0;
const ALONG: f64 = 1800.0;

pub struct Lamps { of: Vec<Look> }
impl Lamps {
    pub fn read(path: &str, m: &Map, middle: &dyn Fn(usize) -> P, streets: &Streets) -> Self {
        let v: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(path).expect(path)).expect(path);
        let at = |x: &serde_json::Value| [x["at"][0].as_f64().unwrap(), x["at"][1].as_f64().unwrap()];
        let mut seen: Vec<Seen> = v["seen"].as_array().expect("lamps.json: seen").iter()
            .map(|x| Seen { at: at(x), street: x["street"].as_str().unwrap().into(), main: main(x["kind"].as_str().unwrap()), look: Look::of(x["lamp"].as_str().unwrap()) }).collect();
        // A reading on a street without a name holds for the piece of road it stands at.
        let mut own: Vec<Option<Look>> = vec![None; m.roads.len()];
        for s in seen.iter_mut().filter(|s| s.street.is_empty()) {
            if let Some(x) = streets.lane(s.at).filter(|x| x.off < 12.0) { own[x.road] = Some(s.look); s.street = m.roads[x.road].name.clone() }
        }
        let town = &v["old_town"];
        let (heart, far) = (at(town), town["far"].as_f64().unwrap());
        let of = m.roads.iter().enumerate().map(|(k, r)| own[k].unwrap_or_else(|| guess(&seen, &r.name, main(&r.kind), middle(k), heart, far))).collect();
        Lamps { of }
    }

    /// The model for a lamp at `p` beside a road, and its size. `big`: a wide street.
    pub fn part(&self, road: usize, kind: &str, big: bool, p: P) -> (&'static str, f64) {
        let pole = if chance(p, 71) < 0.5 { "PoleConcrete" } else { "PoleWood" };
        // The yard streets out of the centre have a pole with wires. A service lane has the lamp of the street it belongs to.
        if !big && kind == "living_street" && self.of[road] != Look::Old { return (pole, 1.0) }
        match (self.of[road], big) {
            (Look::Old, true) => ("LampTwin", 1.0), (Look::Old, false) => ("LampOne", 1.0),
            // The tall steel lamp of the big roads, 11 metres there, is 9 to 10 on a street and under 8 in a side street.
            (Look::Plain, true) | (Look::Pole, true) => ("LampRoadOne", 0.86), (Look::Plain, false) => ("LampRoadOne", 0.68),
            (Look::Pole, false) => (pole, 1.0),
        }
    }

    pub fn count(&self) -> [usize; 3] { [Look::Old, Look::Plain, Look::Pole].map(|l| self.of.iter().filter(|x| **x == l).count()) }
}

fn guess(seen: &[Seen], name: &str, main: bool, at: P, heart: P, far: f64) -> Look {
    if let Some(s) = seen.iter().filter(|s| !name.is_empty() && s.street == name && dist(s.at, at) < ALONG).min_by(|a, b| dist(a.at, at).total_cmp(&dist(b.at, at))) { return s.look }
    if dist(at, heart) < far { return Look::Old }
    let mut near: Vec<(f64, Look)> = seen.iter().filter(|s| s.main == main).map(|s| (dist(s.at, at), s.look)).filter(|x| x.0 < AROUND).collect();
    near.sort_by(|a, b| a.0.total_cmp(&b.0));
    near.truncate(5);
    let votes = |l: Look| near.iter().filter(|x| x.1 == l).map(|x| 1.0 / (x.0 + 150.0)).sum::<f64>();
    // Out of reach of every reading the plain one is the safe one: no big road out there has the lamp of the old town.
    [Look::Plain, Look::Old, Look::Pole].into_iter().fold((Look::Plain, 0.0), |best, l| if votes(l) > best.1 { (l, votes(l)) } else { best }).0
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn a_street_keeps_its_own_lamp_and_others_follow_their_neighbours() {
        let s = |x: f64, street: &str, main: bool, look| Seen { at: [x, 0.0], street: street.into(), main, look };
        let seen = [s(5000.0, "Long", true, Look::Old), s(5100.0, "A", true, Look::Plain), s(5200.0, "B", true, Look::Plain), s(5100.0, "C", false, Look::Pole)];
        let ask = |name: &str, main, x| guess(&seen, name, main, [x, 0.0], [0.0, 0.0], 1800.0);
        assert_eq!(ask("Long", true, 5190.0), Look::Old, "its own reading comes first");
        assert_eq!(ask("Other", true, 5150.0), Look::Plain, "most of the big streets around");
        assert_eq!(ask("Other", false, 5150.0), Look::Pole, "small streets follow small streets");
        assert_eq!(ask("", true, 100.0), Look::Old, "the old town");
        assert_eq!(ask("", true, 20000.0), Look::Plain, "nobody looked there");
    }
}
