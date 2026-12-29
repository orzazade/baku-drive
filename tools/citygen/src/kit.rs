//! Puts the front kits (art/astra/Bays.glb and art/fronts/*.glb) on the walls that look at a street, and lamps and benches along the walks.
//! Nothing is copied into the tiles: this only writes where each piece stands. Unreal draws the copies.
use crate::ground::Ground;
use crate::osm::{self, P};
use crate::surface::{rings, Layer, KERB};
use crate::{chance, dist, level, mix, to_wall, Tiles};

/// One placed copy of a shape. Turns in degrees as Unreal counts them, `colour` is multiplied with the shape's own.
#[derive(Clone)]
pub struct Piece { pub part: &'static str, pub at: [f64; 3], pub turn: f64, pub pitch: f64, pub roll: f64, pub size: [f64; 3], pub colour: [f32; 3] }
impl Piece {
    pub fn new(part: &'static str, at: [f64; 3], turn: f64) -> Self { Piece { part, at, turn, pitch: 0.0, roll: 0.0, size: [1.0; 3], colour: [1.0; 3] } }
}

/// Bridges, tunnels, the ways under the street and what spans a road: their solid boxes and holes are in the ground already, so nothing that clears a square may take a piece of them.
pub fn built_in(part: &str) -> bool { ["Span", "Tube", "Side", "Under", "LifeSignArch", "LifeLaneArch"].iter().any(|n| part.starts_with(n)) }

type Bag = Vec<(&'static str, f64)>;
/// A family of wall pieces. Heights in metres: ground floor, every other floor, and the edge on top. `out`: how far the pieces stand before the wall.
pub struct Kit { pub name: &'static str, bay: f64, ground: f64, floor: f64, top: f64, out: f64, stone: [f32; 3], shop: Bag, door: Bag, low: Bag, window: Bag, balcony: Bag, corner: Bag, crown: Bag, band: Bag, hang: Bag }
pub const KITS: [&str; 8] = ["Bays", "Yard", "Soviet5", "Stalin", "Soviet9", "Tower", "Glass", "OldCity"];
pub const OLD_CITY: usize = 7;
const BAYS: usize = 0;

impl Kit {
    /// The kits in the order of KITS. `folder`: art/fronts.
    pub fn read(folder: &str) -> Vec<Kit> {
        KITS.iter().enumerate().map(|(k, name)| {
            // The first kit is older than the tables. Its pieces have rules of their own, further down.
            if k == BAYS {
                let bag = |x: &[&'static str]| x.iter().map(|x| (*x, 1.0)).collect::<Bag>();
                return Kit { name, bay: 2.8, ground: 4.4, floor: 3.85, top: 0.77, out: 0.315, stone: [0.50, 0.40, 0.26], shop: bag(&["Display"]), door: bag(&["Tea"]), low: bag(&["Lace"]), window: bag(&["Window"]), balcony: bag(&["French"]),
                    corner: bag(&["Quoin"]), crown: bag(&["Crown"]), band: vec![], hang: bag(&["Cooler"]) };
            }
            let d: serde_json::Value = serde_json::from_slice(&std::fs::read(if k == OLD_CITY { format!("{folder}/../oldcity/{name}.json") } else { format!("{folder}/{name}.json") }).expect("read a front kit")).expect("front kit as JSON");
            let n = |k: &str| d[k].as_f64().unwrap_or_else(|| panic!("{name}.json without {k}"));
            let bag = |role: &str| d["pieces"].as_array().expect("pieces").iter().filter(|p| p["role"] == role)
                .map(|p| (&*Box::leak(p["part"].as_str().expect("part").to_string().into_boxed_str()), p["weight"].as_f64().unwrap_or(1.0))).collect::<Bag>();
            let rgb = [0, 1, 2].map(|i| ((d["wall_rgb"][i].as_f64().unwrap_or(190.0) / 255.0).powf(2.2)) as f32);
            Kit { name, bay: n("bay"), ground: n("ground"), floor: n("floor"), top: n("top"), out: n("out"), stone: rgb, shop: bag("shop"), door: bag("door"), low: bag("low"), window: bag("window"), balcony: bag("balcony"),
                corner: bag("corner"), crown: bag("top"), band: bag("band"), hang: bag("hang") }
        }).collect()
    }
    /// Upper floors that come closest to this height, and the height that gives.
    pub fn floors(&self, height: f64) -> (usize, f64) {
        let n = ((height - self.ground - self.top) / self.floor).round().max(0.0) as usize;
        (n, self.ground + self.floor * n as f64 + self.top)
    }
    /// What of the height lies above the ground floor.
    pub fn rest(&self, upper: usize) -> f64 { self.floor * upper as f64 + self.top }
    /// The paint that gives the far picture of this kit this colour.
    pub fn back(&self, colour: [f32; 3]) -> [f32; 3] { [0, 1, 2].map(|k| (colour[k] / self.stone[k].max(0.02)).clamp(0.3, 2.2)) }
    pub fn bay(&self) -> f64 { self.bay }
    pub fn floor(&self) -> f64 { self.floor }
}

/// No two houses have quite the same stone: a little lighter or darker, warmer or colder.
pub fn shade(house: P) -> [f32; 3] {
    let (light, warm) = (0.84 + 0.26 * chance(house, 50), 0.94 + 0.10 * chance(house, 51));
    [light * warm, light, light / warm].map(|c| c as f32)
}

/// The paint of a whole house. The low houses are plastered by their owners, each in a colour of its own: white, sand, rose, pale green, pale blue, cement.
pub fn tone(kit: &str, house: P) -> [f32; 3] {
    const PAINTS: [([f32; 3], f64); 7] = [([1.0, 1.0, 1.0], 0.30), ([1.0, 0.84, 0.60], 0.20), ([1.0, 0.92, 0.78], 0.16), ([1.0, 0.76, 0.66], 0.08), ([0.78, 0.92, 0.74], 0.07), ([0.72, 0.87, 1.0], 0.06), ([0.62, 0.61, 0.59], 0.13)];
    let s = shade(house);
    if kit != "Yard" { return s }
    let mut left = chance(house, 52);
    let paint = PAINTS.iter().find(|x| { left -= x.1; left <= 0.0 }).unwrap_or(&PAINTS[0]).0;
    [0, 1, 2].map(|k| s[k] * paint[k])
}

/// The shops of art/shops, with how often each is met.
fn trades() -> Bag {
    vec![("ShopBread", 5.0), ("ShopTea", 4.0), ("ShopChemist", 7.0), ("ShopMoney", 4.0), ("ShopPhone", 5.0), ("ShopBarber", 4.0), ("ShopGold", 3.0), ("ShopFruit", 4.0), ("ShopButcher", 3.0), ("ShopDoner", 4.0),
        ("ShopMini", 9.0), ("ShopFlowers", 3.0), ("ShopTailor", 3.0), ("ShopBooks", 2.0), ("ShopCarpet", 1.0), ("ShopTyres", 1.0), ("ShopNotary", 3.0), ("ShopBank", 4.0), ("ShopWedding", 2.0), ("ShopClosed", 7.0)]
}

/// Which kit a house wears: from its height, and from what the scout saw in its street.
pub fn choose(height: f64, street: &str, p: P) -> usize {
    let luck = chance(p, 21);
    let is = |w: &str| street.contains(w);
    match height {
        h if h < 7.6 => 1,
        h if h < 23.0 && (is("tsarist") || (is("stalin") && h < 13.0)) => BAYS,
        h if h < 34.0 && is("stalin") => 3,
        h if h > 16.0 && is("glass") => 6,
        h if h > 38.0 && luck < 0.22 => 6,
        h if h > 34.0 || (h > 22.0 && is("tower")) => 5,
        h if h > 19.5 => if luck < 0.72 { 4 } else { 5 },
        h if h < 10.0 && (is("yard") || luck < 0.5) => 1,
        _ => 2,
    }
}

/// The walls of a house that look at a street: at least two windows wide, with a road in front before any other house.
pub fn street_walls(ring: &[P], clear: &Layer, houses: &Layer, reach: i32) -> Vec<(P, P)> {
    let mut r = ring.to_vec();
    if osm::area(&r) < 0.0 { r.reverse() }
    (0..r.len()).map(|i| (r[i], r[(i + 1) % r.len()])).filter(|(a, b)| {
        let d = dist(*a, *b);
        if d < 4.2 { return false }
        let n = [(b[1] - a[1]) / d, -(b[0] - a[0]) / d];
        // Most of the wall has to see the street, not only its middle.
        [0.2, 0.5, 0.8].iter().filter(|t| {
            let m = mix(*a, *b, **t);
            for k in 1..=reach {
                let p = [m[0] + n[0] * k as f64 * 2.0, m[1] + n[1] * k as f64 * 2.0];
                let hit = |l: &Layer| l.near(p, p).iter().any(|s| osm::inside(p, &rings(s)[0]));
                if hit(clear) { return true }
                if hit(houses) { return false }
            }
            false
        }).count() >= 2
    }).collect()
}

/// Drops corners that are not really corners, so a long wall counts as one.
pub fn straight(ring: &[P]) -> Vec<P> {
    let mut r = ring.to_vec();
    let mut i = 0;
    while r.len() > 4 && i < r.len() {
        let n = r.len();
        if to_wall(r[i], r[(i + n - 1) % n], r[(i + 1) % n]) < 0.12 { r.remove(i); i = i.saturating_sub(1) } else { i += 1 }
    }
    r
}

/// One of a bag, by its weight. `not`: the neighbour, so the same shop never stands next to itself.
fn draw(bag: &Bag, luck: f64, not: &str) -> &'static str {
    let mut left = luck * bag.iter().filter(|x| x.0 != not).map(|x| x.1).sum::<f64>();
    for (name, w) in bag { if *name == not { continue } left -= w; if left <= 0.0 { return name } }
    bag[0].0
}

/// One street side of a house, from the pavement at `base` up to the cornice.
pub fn front(kit: &Kit, out: &mut Vec<Piece>, t: &mut Tiles, g: &Ground, a: P, b: P, base: f64, upper: usize, shops: bool, house: P) {
    let long = dist(a, b);
    let d = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
    let n = (long / kit.bay).round().max(1.0) as usize;
    let (bay, wide) = (long / n as f64, long / n as f64 / kit.bay);
    // Right along the wall, and out of it.
    let spot = |x: f64, o: f64, z: f64| [a[0] + d[0] * x + d[1] * o, a[1] + d[1] * x - d[0] * o, base + z];
    let turn = (-d[1]).atan2(d[0]).to_degrees();
    let colour = tone(kit.name, house);
    let mut put = |part: &'static str, x: f64, o: f64, z: f64, wide: f64, high: f64| out.push(Piece { part, at: spot(x, o, z), turn, pitch: 0.0, roll: 0.0, size: [wide, 1.0, high], colour });
    let roll = |k: usize, f: usize, salt: u64| chance([a[0] + k as f64 * 3.1, a[1] + f as f64 * 7.7], salt);
    let old = std::ptr::eq(kit.name, KITS[BAYS]);

    // The ground floor: shops in groups of three or four bays, each with one door. Quiet streets have barred windows and one door.
    let trade = chance(house, 40) < 0.5;
    let (mut feet, mut last) = (vec![], "");
    for k in 0..n {
        let x = (k as f64 + 0.5) * bay;
        let shop = if shops { old || k % 5 != 3 } else { k / 4 == 0 && chance(house, 41) < 0.35 };
        // On a hill every bay reaches down to its own bit of pavement: a taller shop front, and one more floor where the drop is big.
        let low = [-0.5, 0.0, 0.5].iter().map(|s| { let q = spot(x + s * bay, kit.out + 0.3, 0.0); g.at([q[0], q[1]]) }).fold(f64::MIN, f64::max) + KERB;
        let drop = (base - low).max(-0.6);
        let more = if drop > kit.floor * 0.75 { ((drop - kit.floor * 0.75) / kit.floor).ceil() } else { 0.0 };
        let tall = (kit.ground + drop - more * kit.floor).min(kit.ground * 1.4);
        let z = kit.ground - more * kit.floor - tall;
        for e in 0..more as usize { put(if old { "Lace" } else { draw(&kit.window, roll(k, 90 + e, 45), "") }, x, kit.out, kit.ground - (e + 1) as f64 * kit.floor, wide, 1.0) }
        let part = if old {
            let (tea, door) = (((k / 4) % 2 == 0) == trade, k % 4 == 1 || n < 2);
            if !shop { "Lace" } else { match (tea, door) { (true, true) => "Tea", (true, false) => "Cafe", (false, true) => "Books", _ => "Display" } }
        } else if k % 6 == (chance(house, 52) * 3.0) as usize + 1 || n < 2 { draw(&kit.door, roll(k, 0, 53), "") }
            else if shop { if kit.name == "OldCity" { draw(&kit.shop, roll(k, 0, 54), last) } else { draw(&trades(), roll(k, 0, 54), last) } } else { draw(&kit.low, roll(k, 0, 55), "") };
        last = part;
        // The twenty trades are 3.0 m wide and 3.6 m high, whatever house they are in.
        if part.starts_with("Shop") { put(part, x, kit.out, z, bay / 3.0, tall / 3.6) } else { put(part, x, kit.out, z, wide, if part == "Lace" { tall / kit.floor } else { tall / kit.ground }) }
        for w in &kit.band { put(w.0, x, kit.out, kit.ground, wide, 1.0) }
        feet.push((x, z));
    }
    let top = kit.ground + kit.floor * upper as f64;
    if old {
        // A house has one kind of window frame. Balconies hang on every third pair of windows.
        let frame = if chance(house, 42) < 0.5 { "Window" } else { "Ivory" };
        let (shift, carved) = ((chance(house, 43) * 3.0) as usize, chance(house, 44) < 0.4);
        for f in 0..upper { for k in 0..n {
            let (x, z, pair) = ((k as f64 + 0.5) * bay, kit.ground + kit.floor * f as f64, k / 2);
            let balcony = pair * 2 + 1 < n && (pair + f + shift) % 3 == 0;
            put(if balcony && k % 2 == 0 { "French" } else if roll(k, f, 45) < 0.14 { "Blind" } else if f == 0 && roll(k, f, 46) < 0.10 { "Lace" } else { frame }, x, kit.out, z, wide, 1.0);
            if balcony && k % 2 == 0 {
                put(if f + 1 == upper && upper > 1 { "Lattice" } else { "Balcony" }, x + bay / 2.0, kit.out, z, wide, 1.0);
                if roll(k, f, 47) < 0.4 { put("Boxwood", x + bay / 2.0, kit.out, z, wide, 1.0) }
            } else if !balcony && k > 0 && roll(k, f, 48) < 0.10 { put("Cooler", k as f64 * bay, kit.out, z + 0.4, 1.0, 1.0) }
            if carved && f == 0 { put("Frieze", x, kit.out, z, wide, 1.0) }
        } }
        if upper >= 2 { put("Drain", if roll(0, 0, 49) < 0.5 { 0.0 } else { long }, kit.out + 0.10, kit.ground, 1.0, top / (kit.ground + 3.0 * kit.floor)) }
    } else {
        // Balconies stand over each other, floor by floor. In Soviet blocks every family closed its own in another way; elsewhere the builder made them all alike.
        let (apart, shift) = (if kit.name == "Tower" { 2 } else { 3 }, (chance(house, 43) * 3.0) as usize);
        let own = matches!(kit.name, "Soviet5" | "Soviet9" | "Yard");
        let one = draw(&kit.balcony, chance(house, 56), "");
        for f in 0..upper { for k in 0..n {
            let (x, z) = ((k as f64 + 0.5) * bay, kit.ground + kit.floor * f as f64);
            // Not in the last bay: a balcony there would stick into the next house.
            let balcony = (k + shift) % apart == 0 && k > 0 && k + 1 < n && !kit.balcony.is_empty();
            put(if balcony { if own { draw(&kit.balcony, roll(k, f, 57), "") } else { one } } else { draw(&kit.window, roll(k, if own { f } else { 0 }, 45), "") }, x, kit.out, z, wide, 1.0);
            if !balcony && roll(k, f, 48) < if own { 0.26 } else { 0.10 } { put(draw(&kit.hang, roll(k, f, 58), ""), x, kit.out, z, 1.0, 1.0) }
        } }
    }
    for x in [0.0, long] {
        for w in &kit.corner { for f in 0..=upper { if old && f == 0 { continue } put(w.0, x, kit.out + if old { 0.09 } else { 0.0 }, if f == 0 { 0.0 } else { kit.ground + kit.floor * (f - 1) as f64 }, 1.0, if f == 0 { kit.ground / kit.floor } else { 1.0 }) } }
    }
    for k in 0..n { for w in &kit.crown { put(w.0, (k as f64 + 0.5) * bay, kit.out, top, wide, 1.0) } }

    // Behind the pieces: a foot under them and a pillar at both ends, to close the gap to the wall and to stop cars.
    let foot = [a, b, mix(a, b, 0.5)].iter().map(|p| g.at(*p)).fold(f64::MAX, f64::min) - 0.6;
    let p = |x: f64| { let q = spot(x, 0.0, 0.0); [q[0], q[1]] };
    let stone = [0, 1, 2].map(|i| kit.stone[i] * colour[i]);
    for (x, z) in feet { level::wall_in(t, p(x - bay / 2.0), p(x + bay / 2.0), kit.out - 0.02, [foot; 2], [base + z + 0.35; 2], stone) }
    for (u, v) in [(-kit.out - 0.08, 0.14), (long - 0.14, long + kit.out + 0.08)] { level::wall_in(t, p(u), p(v), kit.out + 0.08, [foot; 2], [base + top + 0.02; 2], stone) }
}

/// Lamps, benches and bins along the walks in parks and on squares.
pub fn furniture(out: &mut Vec<Piece>, g: &Ground, paths: &[(Vec<P>, f64)], greens: &[Vec<P>], free: &dyn Fn(P, f64) -> bool) {
    let mut taken: std::collections::HashMap<(i64, i64), Vec<P>> = Default::default();
    for (l, width) in paths {
        if *width < 2.4 { continue }
        let mut far = 6.0;
        let mut k = (chance(l[0], 60) * 3.0) as usize;
        for w in l.windows(2) {
            let d = dist(w[0], w[1]);
            if d < 0.01 { continue }
            let u = [(w[1][0] - w[0][0]) / d, (w[1][1] - w[0][1]) / d];
            while far < d {
                let m = mix(w[0], w[1], far / d);
                far += 9.0;
                k += 1;
                if !(*width > 5.0 || greens.iter().any(|r| osm::inside(m, r))) { continue }
                let side = if k % 2 == 0 { 1.0 } else { -1.0 };
                let (part, off) = match k % 4 { 0 | 2 => ("Lyre", width / 2.0 + 0.35), 1 => ("Bench", width / 2.0 + 0.55), _ => ("Bin", width / 2.0 + 0.4) };
                let p = [m[0] - u[1] * off * side, m[1] + u[0] * off * side];
                let c = ((p[0] / 6.0).floor() as i64, (p[1] / 6.0).floor() as i64);
                if (-1..=1).any(|x| (-1..=1).any(|y| taken.get(&(c.0 + x, c.1 + y)).is_some_and(|v| v.iter().any(|q| dist(*q, p) < 5.5)))) || !free(p, 0.5) { continue }
                taken.entry(c).or_default().push(p);
                // The front of a bench looks at the path.
                let look = [u[1] * side, -u[0] * side];
                let right = [-look[1], look[0]];
                out.push(Piece::new(part, [p[0], p[1], g.at(p)], (-right[1]).atan2(right[0]).to_degrees()));
            }
            far -= d;
        }
    }
}
