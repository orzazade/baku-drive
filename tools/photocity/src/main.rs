//! Finds out what each house in Baku really looks like, from open street photos (Mapillary, CC BY-SA) and their 3D points.
mod city;
mod commons;
mod count;
mod far;
mod fetch;
mod fit;
mod flat;
mod list; mod near;
mod over;
mod plan;
mod readings;
mod sheet;
mod shots;
mod why;

pub type Res<T> = Result<T, Box<dyn std::error::Error + Send + Sync>>;

/// The lists of all walls that have a name.
const LISTS: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../../mapdata/fronts");

fn main() -> Res<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let arg = |k: usize| args.get(k).map(String::as_str).ok_or("something is missing after the command");
    match args.first().map(String::as_str) {
        Some("fetch") => fetch::run(arg(1)?, arg(2)?.as_ref()),
        Some("pictures") => fetch::pictures(arg(1)?, arg(2)?.as_ref()),
        Some("list") => list::run([arg(1)?.parse()?, arg(2)?.parse()?, arg(3)?.parse()?, arg(4)?.parse()?], arg(5)?, arg(6)?),
        Some("things") => list::things([arg(1)?.parse()?, arg(2)?.parse()?, arg(3)?.parse()?, arg(4)?.parse()?], arg(5)?, arg(6)?),
        Some("count") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            println!("{} photos, {} 3D points", shots.len(), clouds.iter().map(|c| c.points.len()).sum::<usize>());
            count::run(&city, &shots);
            let (moves, _) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            let good: Vec<&fit::Move> = moves.iter().filter(|m| m.bits >= 12).collect();
            let mid = |f: &dyn Fn(&fit::Move) -> f64, t: f64| { let mut v: Vec<f64> = good.iter().map(|m| f(m)).collect(); v.sort_by(f64::total_cmp); v[(t * (v.len() - 1) as f64) as usize] };
            println!("{} photos have walls to fit; walls fit {:.2} before, {:.2} after; half move less than {:.1} m, nine of ten less than {:.1} m; turn {:.1} degrees",
                good.len(), mid(&|m| m.before, 0.5), mid(&|m| m.fit, 0.5), mid(&|m| m.x.hypot(m.y), 0.5), mid(&|m| m.x.hypot(m.y), 0.9), mid(&|m| m.turn.abs().to_degrees(), 0.5));
            println!("{:.0}% of them fit well (over 0.45)", 100.0 * good.iter().filter(|m| m.fit > 0.45).count() as f64 / good.len() as f64);
            fit::apply(&mut shots, &moves);
            count::run(&city, &shots);
            why::run(&city, &shots);
            Ok(())
        }
        // High houses seen from far: <city> <photo folder> <out folder> <file with the numbers of houses that need none> <part that must be shown, 0 to 1> <every so many>
        Some("far") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            let skip = std::fs::read_to_string(arg(4)?)?.split_whitespace().filter_map(|w| w.parse().ok()).collect();
            let (moves, _) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            fit::apply(&mut shots, &moves);
            // The full photos have their own folder: the tool empties it.
            for s in far::run(&city, &shots, &moves, &skip, &std::path::Path::new(arg(2)?).join("photos-far"), arg(3)?.as_ref(), arg(5)?.parse()?, arg(6)?.parse()?)? { println!("{s}") }
            Ok(())
        }
        Some("plan") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            let (mid, r) = ([arg(3)?.parse()?, arg(4)?.parse()?], arg(5)?.parse()?);
            let none = vec![fit::Move { size: 1.0, ..Default::default() }; shots.len()];
            plan::draw(&city, &shots, &shots, &clouds, &none, mid, r, &format!("{}_before.png", arg(6)?))?;
            let (old, (moves, _)) = (shots.clone(), fit::run(&fit::Field::new(&city), &shots, &clouds));
            fit::apply(&mut shots, &moves);
            plan::draw(&city, &shots, &old, &clouds, &moves, mid, r, &format!("{}_after.png", arg(6)?))
        }
        Some("best") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            let (moves, _) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            fit::apply(&mut shots, &moves);
            let walls = flat::best(&city, &shots, &moves, arg(4)?.parse()?);
            flat::run(&city, &shots, &moves, &walls, &std::path::Path::new(arg(2)?).join("photos"), arg(3)?.as_ref(), 40.0, true)
        }
        Some("sheets") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            let (moves, bits) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            fit::apply(&mut shots, &moves);
            let all = sheet::walls(&city, &shots, &moves);
            let houses: std::collections::HashSet<usize> = all.iter().map(|w| w.0.house).collect();
            println!("{} pieces of wall of {} houses can be read", all.len(), houses.len());
            // Only every so-many-th for a trial.
            let step: usize = arg(4)?.parse()?;
            let mut walls: Vec<flat::Wall> = all.into_iter().skip(step / 2).step_by(step).map(|w| w.0).collect();
            // Or only the sheets named in a file, one name a line.
            if let Some(file) = args.get(5) {
                let text = std::fs::read_to_string(file)?;
                let wanted: std::collections::HashSet<&str> = text.split_whitespace().collect();
                walls.retain(|w| wanted.contains(sheet::name(&city, w).as_str()));
                println!("{} of {} wanted pieces found", walls.len(), wanted.len());
                if walls.is_empty() { return Err("none of the wanted sheets is in this area".into()) }
            }
            for s in sheet::run(&city, &shots, &moves, &bits, &walls, &std::path::Path::new(arg(2)?).join("photos"), arg(3)?.as_ref(), 4)? { println!("{}", s.text) }
            Ok(())
        }
        // Houses on Wikimedia: <city> <folder with list.json> <out> <sheets.jsonl of the houses that need none>
        Some("commons") => {
            let mut city = city::City::read(arg(1)?.as_ref())?;
            city.keep_names(LISTS.as_ref())?;
            let not = std::fs::read_to_string(arg(4)?)?.lines().filter_map(|l| serde_json::from_str::<serde_json::Value>(l).ok()?["house"].as_i64()).collect();
            commons::run(&city, &over::streets(arg(1)?.as_ref())?, arg(2)?.as_ref(), &not, arg(3)?.as_ref())
        }
        // Houses seen by photos that do not lie flat on their walls: <city, with landmarks.json: the list of that name in city.json> <photo folder> <out> <file with the numbers of the houses>
        Some("near") => {
            let (mut city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            city.keep_names(LISTS.as_ref())?;
            let wanted = std::fs::read_to_string(arg(4)?)?.split_whitespace().map(str::parse).collect::<Result<_, _>>()?;
            let (moves, _) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            fit::apply(&mut shots, &moves);
            near::run(&city, &over::streets(arg(1)?.as_ref())?, &shots, &moves, &wanted, &near::known(arg(1)?.as_ref())?, &std::path::Path::new(arg(2)?).join("photos"), arg(3)?.as_ref())
        }
        Some("floor") => {
            let (shots, clouds) = shots::read(arg(1)?.as_ref())?;
            let floors = over::floors(&shots, &clouds);
            let raw = over::raw(&shots, &clouds);
            let i = shots.iter().position(|s| s.id == args[2]).ok_or("no such photo")?;
            for (k, s) in shots.iter().enumerate().filter(|(_, s)| s.seq == shots[i].seq).take(400).step_by(6) {
                let n = clouds[s.group].points.iter().filter(|p| (p[0] as f64 - s.at[0]).hypot(p[1] as f64 - s.at[1]) < 22.0 && (p[2] as f64) < s.z - 0.7).count();
                println!("z {:.2} down {:?} raw {:?} points under {n}", s.z, floors[k].map(|f| (f.down * 100.0).round() / 100.0), raw[k].map(|f| ((f.down * 100.0).round() / 100.0, (f.lean[0] * 100.0).round(), (f.lean[1] * 100.0).round())));
            }
            Ok(())
        }
        // Streets from above: <city> <photos> <out> <every so-many-th> [how well they must be shown]
        Some("streets") => {
            let (city, (mut shots, clouds)) = (city::City::read(arg(1)?.as_ref())?, shots::read(arg(2)?.as_ref())?);
            let floors = over::floors(&shots, &clouds);
            let mut down: Vec<f64> = floors.iter().flatten().map(|f| f.down).collect();
            down.sort_by(f64::total_cmp);
            println!("{} of {} cameras know the road under them; it is {:.2} m below, nine of ten between {:.2} and {:.2} m", down.len(), shots.len(), down[down.len() / 2], down[down.len() / 20], down[down.len() * 19 / 20]);
            let (moves, _) = fit::run(&fit::Field::new(&city), &shots, &clouds);
            fit::apply(&mut shots, &moves);
            over::run(&city, arg(1)?.as_ref(), &shots, &moves, &over::moved(&floors, &moves), &std::path::Path::new(arg(2)?).join("photos"), arg(3)?.as_ref(), arg(4)?, arg(5).map_or(Ok(9.0), str::parse)?)
        }
        Some("check") => readings::check(arg(1)?, &args[2..]),
        Some("checkshapes") => readings::shapes(arg(1)?, &args[2..]),
        Some("checkroads") => readings::roads(arg(1)?, &args[2..]),
        _ => Err("usage: photocity fetch <photo list.json.gz> <photo folder>, count <city folder> <photo folder>, sheets <city folder> <photo folder> <out folder> <every so many> [file with the names of the wanted sheets], or check <sheets.jsonl> <readings.jsonl>...".into()),
    }
}
