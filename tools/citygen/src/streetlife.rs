//! The small things that make a street look like Baku: stands before the shops, tea tables, rims round the trees, railings at the crossings, arches with
//! signs over the big roads. The pieces come from the repo baku-buildings (street-life). Photos say which kind of street has what and how often; which door
//! has the fruit stand is our guess.
use crate::ground::Ground;
use crate::kit::Piece;
use crate::lights::Stop;
use crate::osm::{Map, P};
use crate::things::Taken;
use crate::{chance, dist, mix, Net};
use std::collections::{BTreeMap, HashMap};

/// The first letters of these pieces in the city, so that no other kit has the same name.
const FIRST: &str = "Life";
pub struct Kit { size: HashMap<String, ([f64; 2], [f64; 2])>, names: HashMap<String, &'static str> }
impl Kit {
    pub fn read(folder: &str) -> Option<Kit> {
        let two = |v: &serde_json::Value| [v[0].as_f64().unwrap_or(0.0), v[1].as_f64().unwrap_or(0.0)];
        let list = |name: &str| -> Option<serde_json::Value> { Some(serde_json::from_slice(&std::fs::read(format!("{folder}/{name}.json")).ok()?).unwrap_or_else(|e| panic!("{name}.json: {e}"))) };
        let mut size: HashMap<String, _> = HashMap::new();
        for v in [Some(list("StreetLife")?), list("KioskPress")].into_iter().flatten() {
            size.extend(v.as_array()?.iter().map(|x| (x["name"].as_str().unwrap().to_string(), (two(&x["size"]["x"]), two(&x["size"]["y"])))));
        }
        let names = size.keys().map(|n| (n.clone(), &*Box::leak(format!("{FIRST}{n}").into_boxed_str()))).collect();
        Some(Kit { size, names })
    }
    pub fn name(&self, n: &str) -> Option<&'static str> { self.names.get(n).copied() }
}

/// A kiosk that somebody saw, or that a map knows: what stands there, the kiosk first; the middle of its front; where it looks.
pub struct Stand { pieces: Vec<String>, at: P, look: P, row: Option<(usize, f64)> }
/// From the list of the repo baku-buildings (kiosks/places.json). `to_m`: from degrees to metres.
pub fn stands(folder: &str, to_m: &dyn Fn(f64, f64) -> P) -> Vec<Stand> {
    let Ok(b) = std::fs::read(format!("{folder}/KioskPlaces.json")) else { return vec![] };
    let v: serde_json::Value = serde_json::from_slice(&b).expect("KioskPlaces.json");
    v["spots"].as_array().expect("KioskPlaces.json: spots").iter().map(|s| {
        let n = |k: &str| s[k].as_f64().unwrap_or_else(|| panic!("KioskPlaces.json: {k} of {s}"));
        let t = n("looks").to_radians();
        Stand {
            pieces: s["pieces"].as_array().unwrap().iter().map(|p| p.as_str().unwrap().to_string()).collect(), at: to_m(n("lat"), n("lon")), look: [t.sin(), t.cos()],
            row: s["row"].is_object().then(|| (s["row"]["count"].as_u64().unwrap() as usize, s["row"]["step"].as_f64().unwrap())),
        }
    }).collect()
}

pub struct Life<'a> {
    pub kit: &'a Kit, pub g: &'a Ground, pub out: &'a mut Vec<Piece>, pub standing: &'a mut Taken,
    /// How high the pavement is over the ground at a spot; 0 where there is none. Is a spot open: no road, no house, no water, by so much?
    pub paved: &'a dyn Fn(P) -> f64, pub open: &'a dyn Fn(P, f64) -> bool,
    pub count: BTreeMap<String, usize>,
    /// Posts of the arches: the shape of an arch is no box.
    pub posts: Vec<P>,
}
impl Life<'_> {
    /// Puts a piece down if the pavement under all of it is free. `look`: where its front faces.
    fn put(&mut self, name: &str, p: P, look: P) -> bool { self.set(name, p, look, true, 0.05) }
    fn set(&mut self, name: &str, p: P, look: P, pavement: bool, apart: f64) -> bool {
        let Some(spots) = self.room(name, p, look, pavement, apart) else { return false };
        for q in &spots { self.standing.add(*q, 0.3) }
        let part = self.kit.name(name).expect("it had room");
        self.lay(name, part, p, look);
        true
    }
    /// The spots a piece would stand on, if all of them are free.
    fn room(&self, name: &str, p: P, look: P, pavement: bool, apart: f64) -> Option<Vec<P>> {
        let (x, y) = self.kit.size.get(name)?;
        // The front looks to -y, so x runs to the right as one looks out of the piece... seen from the street: to the left.
        let right = [-look[1], look[0]];
        let at = |a: f64, b: f64| [p[0] + right[0] * a - look[0] * b, p[1] + right[1] * a - look[1] * b];
        let fill = |s: [f64; 2]| { let n = ((s[1] - s[0]) / 0.7).ceil().max(1.0) as usize; (0..=n).map(move |i| s[0] + (s[1] - s[0]) * i as f64 / n as f64).collect::<Vec<_>>() };
        let spots: Vec<P> = fill(*x).iter().flat_map(|a| fill(*y).into_iter().map(move |b| (*a, b))).map(|(a, b)| at(a, b)).collect();
        spots.iter().all(|q| (!pavement || (self.paved)(*q) > 0.0) && (self.open)(*q, 0.02) && self.standing.free(*q, apart)).then_some(spots)
    }
    fn lay(&mut self, name: &str, part: &'static str, p: P, look: P) {
        self.out.push(crate::things::piece(part, p, self.g.at(p) + (self.paved)(p), look));
        *self.count.entry(name.to_string()).or_default() += 1;
    }

    /// Before the shops: what they sell, tables, a board with the menu.
    pub fn shops(&mut self) {
        let shops: Vec<(&'static str, P, P)> = self.out.iter().filter(|p| p.part.starts_with("Shop")).map(|p| {
            let t = p.turn.to_radians();
            let right = [t.cos(), -t.sin()];
            (p.part, [p.at[0], p.at[1]], [right[1], -right[0]])
        }).collect();
        let mut near: HashMap<&str, Taken> = HashMap::new();
        for (shop, p, look) in shops {
            let luck = chance(p, 811);
            let right = [-look[1], look[0]];
            let at = |a: f64, b: f64| [p[0] + right[0] * a + look[0] * b, p[1] + right[1] * a + look[1] * b];
            // The same thing is not twice within so many metres.
            let mut far = |what: &'static str, m: f64| -> bool { let t = near.entry(what).or_default(); let ok = t.free(p, m.min(9.9)); if ok { t.add(p, (m - 9.9).max(0.0)) } ok };
            match shop {
                "ShopFruit" => { if far("fruit", 12.0) { let _ = self.put("FruitStand", at(0.0, 1.35), look) || self.put("FruitStand", at(0.0, 1.8), look); } }
                "ShopFlowers" => { if far("flowers", 12.0) { let _ = self.put("FlowerStand", at(0.0, 1.2), look) || self.put("FlowerStand", at(0.0, 1.7), look); } }
                "ShopMini" | "ShopBread" | "ShopButcher" if luck < 0.55 => {
                    if far("ice", 14.0) { self.put(if luck < 0.35 { "IceFridge" } else { "DrinksFridge" }, at(1.7, 0.75), look); }
                    if luck < 0.10 && far("fruit", 30.0) { self.put("FruitStand", at(-1.2, 1.5), look); }
                }
                "ShopCarpet" | "ShopTyres" | "ShopTailor" | "ShopBooks" if luck < 0.45 => { if far("goods", 30.0) { self.put("ShopGoods", at(0.0, 1.0), look); } }
                "ShopTea" | "ShopDoner" => {
                    if luck < 0.7 && far("menu", 12.0) { self.put("MenuBoard", at(1.6, 1.4), look); }
                    // Tables outside where the pavement is wide enough to walk past them.
                    if !far("tables", 16.0) { continue }
                    for k in [-1.0, 1.0] {
                        let m = at(k * 1.9, 2.1);
                        if (self.paved)(at(k * 1.9, 4.4)) <= 0.0 || !self.put("TeaTable", m, look) { continue }
                        let Some(chair) = self.kit.name("TeaChair") else { continue };
                        // A chair looks to the table. It counts as part of it.
                        for (i, d) in [right, [-right[0], -right[1]], look, [-look[0], -look[1]]].into_iter().enumerate() {
                            if chance(m, 820 + i as u64) < 0.75 { self.lay("TeaChair", chair, [m[0] + d[0] * 0.75, m[1] + d[1] * 0.75], [-d[0], -d[1]]) }
                        }
                        // Its pole stands beside the table, the cloth over both.
                        if luck < 0.75 { let q = [m[0] + right[0] * 0.62 + look[0] * 0.5, m[1] + right[1] * 0.62 + look[1] * 0.5]; if let (true, Some(part)) = ((self.paved)(q) > 0.0, self.kit.name("CafeUmbrella")) { self.lay("CafeUmbrella", part, q, look) } }
                    }
                }
                _ => (),
            }
        }
    }

    /// An iron railing along the kerb before a crossing keeps people on the zebra; the lights for them stand at its ends.
    pub fn crossings(&mut self, stops: &[Stop]) {
        // The lights themselves: on an arm over a wide road, on a post beside the others, on every third with the seconds to wait.
        let mut stands: HashMap<(i64, i64), usize> = HashMap::new();
        let key = |p: P| ((p[0] * 10.0).round() as i64, (p[1] * 10.0).round() as i64);
        for (i, s) in stops.iter().enumerate() { stands.insert(key(s.post), i); }
        for p in self.out.iter_mut().filter(|p| p.part == "LightPost" || p.part == "LightArm") {
            let Some(s) = stands.get(&key([p.at[0], p.at[1]])).map(|i| &stops[*i]) else { continue };
            // The arm reaches to the left of the way one drives.
            let right = (s.post[0] - s.line[0]) * s.way[1] - (s.post[1] - s.line[1]) * s.way[0] > 0.0;
            let name = if right && s.wide > 5.0 { "LightArm" } else if chance(s.cross, 833) < 0.33 { "LightPostCount" } else { "LightPost" };
            if let Some(part) = self.kit.name(name) { p.part = part; *self.count.entry(name.to_string()).or_default() += 1 }
        }
        for s in stops.iter().filter(|s| s.stands) {
            let (w, r) = (s.way, [s.way[1], -s.way[0]]);
            let at = |ahead: f64, out: f64| [s.line[0] + w[0] * ahead + r[0] * (s.wide + out), s.line[1] + w[1] * ahead + r[1] * (s.wide + out)];
            // On both kerbs, looking across. Its two lamps read the same time as those for the cars.
            for (side, look) in [(1.0, [-r[0], -r[1]]), (-1.0, r)] {
                let p = [at(2.2, 0.6), at(2.2, -2.0 * s.wide - 0.6)][(side < 0.0) as usize];
                if (self.paved)(p) > 0.0 && self.standing.free(p, 0.3) {
                    if let Some(part) = self.kit.name("LightWalk") { self.standing.add(p, 0.3); self.lay("LightWalk", part, p, look); self.out.last_mut().unwrap().colour = [s.shift as f32, s.green as f32, 1.0] }
                }
            }
            if s.wide < 5.0 || chance(s.post, 831) > 0.45 { continue }
            // Ten lengths of 2 m, as far as the pavement goes on without a gap.
            let (Some(rail), Some(post)) = (self.kit.name("KerbRail"), self.kit.name("KerbRailPost")) else { continue };
            let mut n = 0;
            while n < 10 && (0..=4).all(|k| { let p = at(-1.5 - 2.0 * n as f64 - k as f64 * 0.5, 0.3); (self.paved)(p) > 0.0 && self.standing.free(p, 0.12) }) { n += 1 }
            if n < 3 { continue }
            for k in 0..=n { let p = at(-1.5 - 2.0 * k as f64, 0.3); self.lay("KerbRailPost", post, p, r); if k < n { self.lay("KerbRail", rail, at(-2.5 - 2.0 * k as f64, 0.3), r) } }
            for k in 0..=2 * n { self.standing.add(at(-1.5 - k as f64, 0.3), 0.2) }
        }
    }

    /// Kiosks: first where one was seen or where a map has one, as near to that spot as there is room, then along the boulevard. The others come with `along`.
    /// Gives those that found no room.
    pub fn kiosks(&mut self, seen: &[Stand], boulevard: &[(P, P)]) -> Vec<String> {
        let mut left = vec![];
        for s in seen {
            let right = [-s.look[1], s.look[0]];
            if let Some((count, step)) = s.row {
                // The painters of Fountains Square: a row, the walls of pictures in one line, one of them shut, racks before the gaps. The whole row goes where most of it has room.
                let hut = |i: usize| if i == 5 { "KioskPaintersShut" } else { s.pieces[i % 2].as_str() };
                let at = |i: usize, t: &P| { let x = (i as f64 - (count - 1) as f64 / 2.0) * step + t[0]; [s.at[0] + right[0] * x + s.look[0] * t[1], s.at[1] + right[1] * x + s.look[1] * t[1]] };
                let fits = |t: &P| (0..count).filter(|i| self.room(hut(*i), at(*i, t), s.look, false, 0.05).is_some()).count();
                let best = Self::round(25.0).into_iter().map(|t| (fits(&t), t)).reduce(|a, b| if b.0 > a.0 { b } else { a }).expect("some spots").1;
                for i in 0..count {
                    if !self.set(hut(i), at(i, &best), s.look, false, 0.05) { left.push(hut(i).to_string()); continue }
                    if i == 0 || i == 3 { if let Some(rack) = self.kit.name("PictureRack") { let q = at(i, &[best[0] - step / 2.0, best[1] + 0.7]); self.standing.add(q, 0.6); self.lay("PictureRack", rack, q, s.look) } }
                }
            } else if self.near(&s.pieces[0], s.at, s.look, 8.0) { self.beside(&s.pieces) } else { left.push(format!("{} at {:.0} {:.0}", s.pieces[0], s.at[0], s.at[1])) }
        }
        for (i, (p, sea)) in boulevard.iter().enumerate() {
            let name = if chance(*p, 871) < 0.16 { "KioskSweetsShut" } else if i % 3 == 1 { "KioskSweetsIce" } else { "KioskSweets" };
            if !self.near(name, *p, *sea, 8.0) { continue }
            if name == "KioskSweets" { self.beside(&["".into(), "BalloonStand".into()]) }
        }
        left
    }
    /// Steps of half a metre to all sides, the nearest first.
    fn round(far: f64) -> Vec<P> {
        let n = (far * 2.0) as i32;
        let mut l: Vec<P> = (-n..=n).flat_map(|a| (-n..=n).map(move |b| [a as f64 * 0.5, b as f64 * 0.5])).filter(|t| t[0].hypot(t[1]) <= far).collect();
        l.sort_by(|a, b| a[0].hypot(a[1]).total_cmp(&b[0].hypot(b[1])));
        l
    }
    /// At this spot or the nearest one with room, at most `far` metres away.
    fn near(&mut self, name: &str, p: P, look: P, far: f64) -> bool {
        let right = [-look[1], look[0]];
        Self::round(far).into_iter().any(|t| self.set(name, [p[0] + right[0] * t[0] + look[0] * t[1], p[1] + right[1] * t[0] + look[1] * t[1]], look, false, 0.05))
    }
    /// What a kiosk has beside it (the first of the list is the kiosk that was put down last): fridges and stands in a row at its left or right end, their fronts in line with it.
    fn beside(&mut self, pieces: &[String]) {
        let k = self.out.last().expect("a kiosk was just put down");
        let (at, t) = ([k.at[0], k.at[1]], k.turn.to_radians());
        let right = [t.cos(), -t.sin()];
        let look = [right[1], -right[0]];
        let Some((x, _)) = self.kit.size.iter().find(|(n, _)| self.kit.names[*n] == k.part).map(|(_, s)| *s) else { return };
        let side = if chance(at, 872) < 0.5 { 1.0 } else { -1.0 };
        for side in [side, -side] {
            let mut edge = if side > 0.0 { x[1] } else { -x[0] } + 0.34;
            let mut stood = 0;
            for name in &pieces[1..] {
                let Some((own, _)) = self.kit.size.get(name.as_str()) else { continue };
                let (own, wide) = (*own, own[1] - own[0]);
                let mid = side * (edge + wide / 2.0) - (own[0] + own[1]) / 2.0;
                if self.set(name, [at[0] + right[0] * mid, at[1] + right[1] * mid], look, false, 0.0) { stood += 1; edge += wide + 0.34 }
            }
            if stood > 0 { return }
        }
    }

    /// Things that stand along the kerb, each so many metres apart on its kind of road.
    pub fn along(&mut self, m: &Map, net: &Net, wide: &[Vec<f64>], centre: &dyn Fn(P) -> bool) {
        // Name; every so many metres; from the kerb; does it look to the road (or along it); where: avenue, street, small street; only in the centre, only outside of it.
        type Row = (&'static str, f64, f64, bool, [bool; 3], Option<bool>);
        const ROWS: [Row; 11] = [
            ("AdColumn", 900.0, 1.5, true, [true, false, false], Some(true)), ("PosterLantern", 420.0, 1.1, false, [true, false, false], None), ("PosterCase", 1100.0, 1.1, false, [true, true, false], None),
            ("KioskPress", 1000.0, 2.6, true, [true, false, false], Some(true)), ("KioskHood", 1500.0, 2.2, true, [false, true, false], Some(false)), ("PowerCabinet", 900.0, 0.8, true, [true, true, true], None),
            ("ParkMeter", 260.0, 0.6, true, [false, true, true], Some(true)), ("ParkSign", 420.0, 0.5, false, [false, true, true], Some(true)), ("StreetSeller", 3500.0, 1.2, true, [true, true, false], None),
            ("KioskPressBulbs", 1300.0, 2.6, true, [true, false, false], Some(false)), ("KioskHoodBarrel", 3000.0, 2.0, true, [false, true, true], Some(true)),
        ];
        for (n, (name, every, out, faces, roads, only)) in ROWS.into_iter().enumerate() {
            let mut last: Taken = Taken::default();
            for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide) {
                if r.level != 0 { continue }
                let kind = match r.kind.as_str() { "primary" | "trunk" => 0, "secondary" | "tertiary" => 1, "residential" | "unclassified" => 2, _ => continue };
                if !roads[kind] { continue }
                for i in 0..l.len() - 1 {
                    let (a, b) = (net.p[l[i]], net.p[l[i + 1]]);
                    let d = dist(a, b);
                    // Its share of the road; one try for each bit of it.
                    if d < 1.0 || chance(a, 840 + n as u64) > d / every * 1.4 { continue }
                    let p = mix(a, b, chance(b, 850 + n as u64));
                    if only.is_some_and(|c| c != centre(p)) || !last.free(p, 9.9) { continue }
                    let u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
                    let side = if chance(a, 860 + n as u64) < 0.5 { 1.0 } else { -1.0 };
                    let q = [p[0] + u[1] * side * (w[i] + out), p[1] - u[0] * side * (w[i] + out)];
                    let look = if faces { [-u[1] * side, u[0] * side] } else { u };
                    // Some kiosks are shut, the others have fridges and stands beside them.
                    let shut = match name { "KioskPress" | "KioskPressBulbs" if chance(q, 873) < 0.2 => "KioskPressShut", "KioskHood" if chance(q, 873) < 0.25 => "KioskHoodShut", _ => name };
                    if !self.put(shut, q, look) { continue }
                    last.add(p, every * 0.15);
                    let more: &[&str] = match shut { "KioskPress" => &["", "SnackRack", "IceFridge"], "KioskPressBulbs" => &["", "DrinksFridge", "DrinksFridge", "SnackRack", "WaterStack"], "KioskHood" => &["", "DrinksFridge", "SnackRack"], _ => continue };
                    self.beside(&more.iter().map(|m| m.to_string()).collect::<Vec<_>>());
                }
            }
        }
    }

    /// Arches with blue and green boards over the big roads, and cameras.
    pub fn arches(&mut self, m: &Map, net: &Net, wide: &[Vec<f64>], lane: &dyn Fn(P) -> bool, sky: &dyn Fn(P) -> bool) {
        let mut last: HashMap<&str, Vec<P>> = HashMap::new();
        for ((r, l), w) in m.roads.iter().zip(&net.roads).zip(wide) {
            if r.level != 0 || !matches!(r.kind.as_str(), "motorway" | "trunk" | "primary") || r.dir == 0 { continue }
            for i in 1..l.len() - 1 {
                let (a, b, half) = (net.p[l[i]], net.p[l[i + 1]], w[i]);
                let d = dist(a, b);
                if d < 0.5 { continue }
                let s = if r.dir < 0 { -1.0 } else { 1.0 };
                let u = [(b[0] - a[0]) / d * s, (b[1] - a[1]) / d * s];
                // On a ramp it would float, and under a bridge its beam would stand in the lanes above.
                if [l[i - 1], l[i], l[i + 1]].iter().any(|k| net.up[*k].abs() > 0.05) || ![0.0, -7.0, 7.0].iter().all(|k| sky([a[0] + u[0] * k, a[1] + u[1] * k])) { continue }
                let right = [u[1], -u[0]];
                let look = [-u[0], -u[1]];
                let at = |o: f64| [a[0] + right[0] * o, a[1] + right[1] * o];
                for (name, reach, apart) in [("LaneArch", 8.5, 2600.0), ("SignArch", 7.5, 1700.0), ("SpeedCamera", 0.0, 2300.0)] {
                    if last.get(name).is_some_and(|v| v.iter().any(|q| dist(*q, a) < apart)) { continue }
                    if last.iter().any(|(other, v)| *other != name && v.iter().any(|q| dist(*q, a) < 120.0)) { continue }
                    if name == "LaneArch" && r.kind == "primary" { continue }
                    let posts: Vec<P> = if reach > 0.0 {
                        // Both posts beside the road, not far from its edge.
                        if half + 0.3 > reach || half < reach - 2.6 { continue }
                        vec![at(-reach), at(reach)]
                    } else { vec![at(half + 0.7)] };
                    if !posts.iter().all(|p| !lane(*p) && self.g.holds(*p, 2.0) && self.standing.free(*p, 0.5) && (self.open)(*p, 0.1)) { continue }
                    if self.kit.name(name).is_none() { continue }
                    let p = if reach > 0.0 { a } else { posts[0] };
                    for q in &posts { self.standing.add(*q, 0.6) }
                    if reach > 0.0 { self.posts.extend(&posts) }
                    let part = self.kit.name(name).unwrap();
                    self.lay(name, part, p, look);
                    last.entry(name).or_default().push(a);
                }
            }
        }
    }
}
