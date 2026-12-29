//! Eight squares of 500 m away from the centre, measured: how much of the ground is house, what lies between the houses, how far they stand from each other and from the street,
//! and what stands about. `known`: what OpenStreetMap and the outlines seen from space say is there, before anything of it was cut or left out.
use crate::{dist, kit::Piece, osm::{self, Building, P}, surface::{rings, Layer}, to_wall};

/// Name and middle, metres.
const SQUARES: [(&str, P); 8] = [("Ahmadli", [9250.0, 1500.0]), ("Khirdalan side", [-4400.0, 6900.0]), ("Yasamal", [-3000.0, 1600.0]), ("Bakikhanov", [9500.0, 5600.0]), ("8th km", [8700.0, 3500.0]), ("Gunesli side", [9600.0, 450.0]), ("Binagadi", [-1200.0, 7000.0]), ("airport road", [14000.0, 7700.0])];
const HALF: f64 = 250.0;

/// `layers`: house, road, pavement and paths, grass, beds and gardens, water, in this order; what is none of them is bare. `open`: planted or laid by a yard, so not bare earth either.
pub fn measure(known: &[(Vec<P>, f64)], built: &[Building], heights: &[f64], layers: &[(&str, Vec<&Layer>)], pieces: &[Piece], fences: &[(P, P)], lanes: &dyn Fn(P) -> Option<f64>) {
    println!("squares of 500 m away from the centre:");
    for (name, c) in SQUARES {
        let here = |p: P| (p[0] - c[0]).abs() < HALF && (p[1] - c[1]).abs() < HALF;
        let on = |l: &Layer, p: P| l.near(p, p).iter().any(|s| { let r = rings(s); osm::inside(p, &r[0]) && !r[1..].iter().any(|h| osm::inside(p, h)) });
        let n = (2.0 * HALF / 2.5) as usize;
        let (mut share, mut bare, mut far) = (vec![0usize; layers.len()], 0usize, 0usize);
        let mine: Vec<(&Vec<P>, (P, P))> = known.iter().map(|k| (&k.0, osm::ends(&k.0))).filter(|k| k.1 .0[0] < c[0] + HALF && k.1 .1[0] > c[0] - HALF && k.1 .0[1] < c[1] + HALF && k.1 .1[1] > c[1] - HALF).collect();
        let mut should = 0usize;
        // Things that give a yard its look, on 5 m squares: bare earth with nothing in 8 m is empty ground.
        let key = |p: P| ((p[0] / 8.0).floor() as i64, (p[1] / 8.0).floor() as i64);
        let stand: std::collections::HashSet<(i64, i64)> = pieces.iter().filter(|p| here([p.at[0], p.at[1]])).map(|p| key([p.at[0], p.at[1]])).collect();
        for i in 0..n { for j in 0..n {
            let p = [c[0] - HALF + (i as f64 + 0.5) * 2.5, c[1] - HALF + (j as f64 + 0.5) * 2.5];
            if mine.iter().any(|(r, (lo, hi))| p[0] > lo[0] && p[0] < hi[0] && p[1] > lo[1] && p[1] < hi[1] && osm::inside(p, r)) { should += 1 }
            match layers.iter().position(|l| l.1.iter().any(|l| on(l, p))) { Some(k) => share[k] += 1, None => { bare += 1; let k = key(p); if !(-1..=1).any(|x| (-1..=1).any(|y| stand.contains(&(k.0 + x, k.1 + y)))) { far += 1 } } }
        } }
        let pc = |v: usize| 100.0 * v as f64 / (n * n) as f64;
        let list: Vec<(&Building, f64)> = built.iter().zip(heights).filter(|(b, _)| here(osm::middle(&b.outer))).map(|(b, h)| (b, *h)).collect();
        let edge = |r: &[P], p: P| (0..r.len()).map(|i| to_wall(p, r[i], r[(i + 1) % r.len()])).fold(f64::MAX, f64::min);
        let mut gap: Vec<f64> = list.iter().map(|(b, _)| { let m = osm::middle(&b.outer); list.iter().filter(|o| o.0.id != b.id && dist(osm::middle(&o.0.outer), m) < 120.0).map(|o| b.outer.iter().map(|p| edge(&o.0.outer, *p)).chain(o.0.outer.iter().map(|p| edge(&b.outer, *p))).fold(f64::MAX, f64::min)).fold(120.0, f64::min) }).collect();
        let mut street: Vec<f64> = list.iter().filter_map(|(b, _)| b.outer.iter().filter_map(|p| lanes(*p)).min_by(f64::total_cmp)).collect();
        gap.sort_by(f64::total_cmp); street.sort_by(f64::total_cmp);
        let mid = |v: &[f64]| if v.is_empty() { f64::NAN } else { v[v.len() / 2] };
        let tall = |lo: f64, hi: f64| list.iter().filter(|x| x.1 >= lo && x.1 < hi).count();
        let count = |names: &[&str]| pieces.iter().filter(|p| here([p.at[0], p.at[1]]) && names.iter().any(|n| p.part.starts_with(n))).count();
        println!("  {name}: houses {} built of {} known, {:.0} % of the ground (known {:.0} %);{} bare {:.0} %, {:.0} % with nothing on it", list.len(), known.iter().filter(|k| here(osm::middle(&k.0))).count(), pc(share[0]), pc(should), layers.iter().zip(&share).skip(1).map(|(l, s)| format!(" {} {:.0} %,", l.0, pc(*s))).collect::<String>(), pc(bare), pc(far));
        println!("    middle distance to the next house {:.1} m, to the street {:.1} m; up to 2 floors {}, 3 to 5 {}, 6 to 9 {}, more {}", mid(&gap), mid(&street), tall(0.0, 8.0), tall(8.0, 18.0), tall(18.0, 30.0), tall(30.0, 999.0));
        println!("    walls between the yards {:.0} m", fences.iter().filter(|w| here(crate::mix(w.0, w.1, 0.5))).map(|w| dist(w.0, w.1)).sum::<f64>());
        println!("    trees {}, bushes and hedges {}, yard walls and fences {}, gates {}, garages and sheds {}, benches and play {}, lamps and poles {}, parked cars {}", count(&["Mulberry", "Acacia", "Olive", "Plane", "Eldar", "Cypress", "Palm"]), count(&["Bush", "Hedge", "Oleander"]), count(&["SideWall", "SideFence", "Fence", "YardFence", "YardCrown"]), count(&["YardGate", "OwnGate", "GasPipeGate"]), count(&["YardGarage", "YardWoodpile", "YardShed"]), count(&["YardBench", "YardSwing", "YardSlide", "YardSand", "YardClimber", "YardGazebo", "Bench"]), count(&["Lamp", "Pole"]),
            count(&["SovietSaloon", "SmallSaloon", "BigSaloon", "Offroader", "ModernSaloon", "Crossover", "Van", "BudgetSaloon", "ExecutiveSaloon", "Hatchback", "CityHatch", "SmallCrossover", "BigOffroader", "SovietEstate", "SovietOffroader", "FamilyVan", "DeliveryVan", "Pickup", "SmallLorry", "WhiteTaxi", "LondonTaxi", "Police"]));
    }
}
