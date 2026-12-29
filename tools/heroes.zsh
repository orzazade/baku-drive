#!/bin/zsh -f
# Builds the famous buildings from their code (repo baku-buildings) into art/heroes, the street trees and parked cars into art/trees and art/cars, and the pieces of bridges, tunnels and road walls into art/spans: the house and the plain hull the car knocks into. Only what changed is
# built, each is checked by its own check.py, and only a good one goes in. Then tools/unreal-city.zsh takes them. Ends with HEROES OK.
set -eu
root=${0:A:h:h}; from=${BAKU_BUILDINGS:-$root/buildings}; blender=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
source $root/tools/room.zsh
out=$root/art/heroes; mkdir -p $out
# The folder in baku-buildings, and the names its buildings have in the city. What comes from one folder is built and checked together: walls must fit their neighbours.
all=("government-house GovernmentHouse" "maiden-tower MaidenTower" "flame-towers FlameSouth FlameNorth FlameWest FlamePodium"
  "double-gates DoubleGates CityWallA CityWallB CityWallC CityWallTower" "heydar-center HeydarCenter" "shirvanshah-palace ShirvanshahPalace"
  "ismailiyya Ismailiyya" "nizami-museum NizamiMuseum"
  "crescent-hotel CrescentHotel" "city-hall CityHall" "caravanserai Caravanserai"
  "opera OperaTheatre" "railway-station RailwayStation" "station-hall StationHall" "carpet-museum CarpetMuseum" "philharmonic Philharmonic"
  "tax-tower TaxTower" "property-tower PropertyTower" "central-bank CentralBank" "cba-tower CBATower" "socar-tower SocarTower" "azersu-tower AzersuTower"
  "crescent-tower CrescentTower" "heydar-mosque HeydarMosque" "baku-tower BakuTower" "taza-pir TazaPirMosque" "crescent-mall CrescentMall" "sofaz-tower SofazTower"
  "airport-terminal AirportTerminal" "sabunchu-station SabunchuStation" "olympic-stadium OlympicStadium" "crystal-hall CrystalHall" "tv-tower TvTower"
  "flag-pole FlagPole" "gymnastics-arena GymnasticsArena" "four-seasons FourSeasons" "port-baku PortBakuMall PortBakuTower1 PortBakuTower2"
  "heydar-palace HeydarPalace" "drama-theatre DramaTheatre" "hilton HiltonBaku" "park-bulvar ParkBulvar"
  "puppet-theatre PuppetTheatre" "happiness-palace HappinessPalace" "science-academy ScienceAcademy" "convention-centre ConventionCentre"
  "deniz-mall DenizMall" "mugham-centre MughamCentre" "ganjlik-mall GanjlikMall" "mall-28 MallTwentyEight" "president-office PresidentOffice"
  "green-theatre GreenTheatre" "bahramov-stadium BahramovStadium" "sea-port SeaPort"
  "absheron-hotel AbsheronHotel" "guliyev-house GuliyevHouse" "bay-pier BayPier" "juma-mosque JumaMosque" "muhammad-mosque MuhammadMosque"
  "art-museum ArtMuseum1 ArtMuseum2" "lutheran-church LutheranChurch"
  "hyatt HyattRegency" "baku-circus BakuCircus"
  "bus-terminal BusTerminal" "national-library NationalLibrary" "aquatics-centre AquaticsCentre"
  "parachute-tower ParachuteTower" "mirvari-cafe MirvariCafe" "yacht-club YachtClub" "white-city-hotel WhiteCityHotel" "economic-university EconomicUniversity" "manuscripts Manuscripts"
  "little-venice LittleVenice" "music-academy MusicAcademy" "sports-complex HeydarSportsComplex" "sharg-bazaar ShargBazaar" "hotel-tower HotelTower" "landau-school LandauSchool" "koroglu-metro KorogluMetro"
  "huner-towers HunerTowers" "raffle-tower RaffleTower" "landmark Landmark" "isr-plaza IsrPlaza" "univermaq Univermaq" "city-center CityCenter" "taghiyev-palace TaghiyevPalace" "constitutional-court ConstitutionalCourt" "metro-pyramid IcherPyramid" "metro-halls MayMetro XetaiMetro NizamiMetro MayPorch" "highland-park HighlandPark"
  "funicular FunicularLower FunicularUpper FunicularLine" "bahram-gur BahramGur"
  "orthodox-cathedral MyrrhbearersCathedral" "catholic-church CatholicChurch" "state-university BakuStateUniversity BakuStateUniversity2 BakuStateUniversity3" "science-library ScienceLibrary"
  "qafqaz-hotel QafqazHotel" "museum-centre MuseumCentre" "buta-palace ButaPalace" "chocolate-tower ChocolateTower" "dernegul-metro DernegulMetro1 DernegulMetro2 DernegulMetro3 DernegulMetro4"
  "harbour-halls HarbourHallWest HarbourHallEast HarbourHouse" "stone-museum StoneMuseum" "carousel Carousel"
  "oil-university ADNSU" "athletes-village VillageCorner VillageCourt VillageTower"
  "filling-stations FillingStation1 FillingStation2 FillingStation3 FillingStation4 FillingStation5 FillingStation6 FillingStation7 FillingStation8 FillingStation9 FillingStation10"
  "railways-office RailwaysOffice" "green-bazaar GreenBazaar" "ajdarbey-mosque AjdarbeyMosque" "press-house PressHouse" "grand-hayat GrandHayat1 GrandHayat2 GrandHayat3 GrandHayat4 GrandHayat5 GrandHayat6 GrandHayat7 GrandHayat8 GrandHayat9 GrandHayat10" "relief-wall ReliefWall1 ReliefWall2 ReliefWall3 ReliefWall4 ReliefWall5 ReliefWall6 ReliefWall7 ReliefWall8 ReliefWall9" "finance-ministry FinanceMinistry" "justice-ministry JusticeMinistry" "triumf-palace TriumfPalace" "khatai-mall KhataiMall"
  "sahil-gate SahilHouse" "dome-house DomeHouse" "may-house MayHouse" "glassbase-tower GlassbaseTower" "golden-tower GoldenTower" "police-hq PoliceHQ" "hotel-flats HotelFlats" "bank-tower BankTower"
  "bowed-tower BowedTower" "arcade-tower ArcadeTower" "white-palace WhitePalace" "hollow-corner HollowCorner" "roundend-tower RoundendTower" "teal-tower TealTower"
  "brick-pair BrickPair" "blue-office BlueOffice" "loggia-house LoggiaHouse" "turret-house TurretHouse" "blue-bay BlueBay" "dome-tower DomeTower" "shell-house ShellHouse" "cypress-house CypressHouse"
  "avenue-arcades AvenueArcades" "sister-arcades SisterArcades" "terrace-house TerraceHouse" "loggia-corner LoggiaCorner" "gate-palace GatePalace" "sooty-house SootyHouse" "twin-gates TwinGates" "glass-drum GlassDrum"
  "cream-wings CreamWings" "mirror-shop MirrorShop" "hospital-tower HospitalTower" "shield-institute ShieldInstitute" "wedding-palace WeddingPalace" "granite-palace GranitePalace" "ibrahim-mosque IbrahimMosque" "fan-hall FanHall"
  "sea-palace SeaPalace" "green-curtain GreenCurtain" "blue-drum BlueDrum" "mint-hall MintHall" "ring-corner RingCorner" "square-row SquareRow" "arch-row ArchRow" "round-court RoundCourt"
  "sail-hospital SailHospital" "white-towers WhiteTowers" "green-fins GreenFins" "arcade-block ArcadeBlock" "salmon-row SalmonRow" "white-ribs WhiteRibs" "honey-row HoneyRow" "blue-bays BlueBays" "aliyev-foundation AliyevFoundation" "cabinet-of-ministers CabinetMinisters" "young-spectators YoungSpectators" "maritime-academy MaritimeAcademy" "trade-unions TradeUnions" "sapphire Sapphire" "courtyard Courtyard" "mens-gymnasium MensGymnasium" "foreign-ministry ForeignMinistry" "nizami-mall NizamiMall" "sports-hall SportsHall" "dalga-plaza DalgaPlaza" "winter-park-house WinterParkHouse" "world-business-center WorldBusinessCenter" "city-point CityPoint" "architecture-university ArchitectureUniversity" "customs-hospital CustomsHospital" "demirchi-tower DemirchiTower" "intercontinental InterContinental" "slavic-university SlavicUniversity" "radisson-baku RadissonBaku")
# The Old City has a list of its own (old-city/place.json): its folders that are not named above.
all+=("${(@f)$(python3 - $from/old-city/place.json $all <<'PY'
import json, os, sys
known = {row.split()[0] for row in sys.argv[2:]}; rows = {}
for m in json.load(open(sys.argv[1]))['models'] if os.path.exists(sys.argv[1]) else []:
    if m['folder'] not in known: rows.setdefault(m['folder'], []).append(m['name'])
# And the houses of its lanes, which share the pictures of one kit (old-city/plan.json).
lanes = os.path.join(os.path.dirname(sys.argv[1]), 'plan.json')
if os.path.exists(lanes): p = json.load(open(lanes)); rows.setdefault(p['folder'], []).extend([p['kit'], *p['models']])
print('\n'.join(' '.join([k, *v]) for k, v in rows.items()))
PY
)}"); all=(${all:#})
# The ground round a building, as its maker saw it on the photos: paving, lawns, trees. The map takes it from mapdata/heroes.
ground() {
  local file=$from/$1/ground.json to=$root/mapdata/heroes/$1-things.json
  [[ -s $file ]] || return 0
  mkdir -p ${to:h}; python3 - $file $2 $to.new <<'PY' || { print "$1: ground.json is not right"; return 1 }
import json, sys
g = json.load(open(sys.argv[1])); bad = []; seen = []
for a in g.get('areas', []):
    if a.get('kind') not in ('plaza', 'lawn', 'asphalt'): bad.append(f"no area is called {a.get('kind')}")
    if a.get('paving', 'slab') not in ('waves', 'setts', 'granite', 'hexagon', 'check', 'brick', 'slab', 'tar'): bad.append(f"no paving is called {a['paving']}")
    if len(a.get('outline', [])) < 3: bad.append(f"{a.get('name')}: no outline")
    seen += a.get('outline', [])
for t in g.get('trees', []):
    if t.get('kind', 'tree') not in ('tree', 'pine', 'olive', 'plane', 'mulberry', 'acacia', 'cypress', 'cone', 'palm', 'oleander', 'bush'): bad.append(f"no tree is called {t['kind']}")
    seen.append([t['lat'], t['lon']])
bad += [f'{p} is not in Baku' for p in seen if not (40.2 < p[0] < 40.6 and 49.6 < p[1] < 50.3)][:3]
if seen and sys.argv[2] not in ('Statues', 'Martyrs', 'Fountains', 'FillingStation1') and max(max(p[k] for p in seen) - min(p[k] for p in seen) for k in (0, 1)) > .008: bad.append('it reaches over more than 700 m')
if bad: sys.exit('\n'.join(bad))
g['model'] = sys.argv[2]; open(sys.argv[3], 'w').write('{\n' + ',\n'.join(f'{json.dumps(k)}: ' + ('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in v) + ']' if isinstance(v, list) else json.dumps(v, ensure_ascii=False)) for k, v in g.items()) + '}\n')
PY
  if cmp -s $to.new $to; then rm $to.new; else mv $to.new $to; print "$1: new ground"; fi
}
one() {
  local names=(${=1}) folder code k now old name try good; folder=$names[1]; shift names; ground $folder $names[1] || return 1
  # The code as it is now, whether committed or not: its own, and of the kit what it takes in and what that takes in.
  code=($from/$folder/*.py)
  # The houses of the Old City share its parts and pictures (old-city/), and their stones come from the palace.
  /usr/bin/grep -q "'old-city'" $code && code+=($from/old-city/*.py $from/old-city/textures/*(.N) $from/shirvanshah-palace/*.py)
  repeat 4; do for k in $from/kit/*.py; do (( $code[(Ie)$k] )) || { /usr/bin/grep -hE "^ *(import|from) " $code | /usr/bin/grep -qw ${k:t:r} && code+=$k }; done; done
  now=$(cat $code $from/kit/**/*.(jpg|png)(.N) $from/$folder/textures/*(.N) $from/$folder/*.json(.N) $from/$folder/wave/*(.N) $from/$folder/*.hlsl(.N) =(python3 -c 'import json, sys; t = json.load(open(sys.argv[1])); print([t.get(n) for n in sys.argv[2:]])' $from/first-outlines.json $names) | md5)
  old=1; for name in $names; do [[ -s $out/$name.glb && -s $out/${name}Hit.glb ]] || old=; done
  [[ $folder != flag-pole || ( -s $out/FlagSmall.glb && -s $out/FlagSmallTurkey.glb && -s $out/FlagSmallWhite.glb && -s $out/wave/wave.hlsl && -s $out/wave/places.json ) ]] || old=
  [[ -n $old && "$(cat $out/$folder.md5 2> /dev/null)" == $now ]] && { print "$folder: nothing new"; return 0 }
  try=$root/target/heroes/$folder; mkdir -p $try; rm -f $try/*.glb(N) $try/build.log
  # Most folders make all their buildings in one go, some only the one that out= names.
  for name in $names; do
    [[ -s $try/$name.glb ]] || nice $blender -b -t 5 --factory-startup --python-exit-code 1 -P $from/$folder/build.py -- out=$try/$name.glb >> $try/build.log 2>&1 || { print "$folder: not built, see $try/build.log"; return 1 }
  done
  good=1
  for name in $names; do
    nice $blender -b --factory-startup --python-exit-code 1 -P $from/$folder/check.py -- $try/$name.glb hit=$try/${name}Hit.glb > $try/$name.log 2>&1 || { print "$name: check failed, see $try/$name.log"; good=; continue }
    print "$name: $(grep -h '^ALL GOOD' $try/$name.log)"
  done
  [[ -n $good ]] || return 1
  for name in $names; do mv $try/$name.glb $try/${name}Hit.glb $out/ || return 1; done
  # The small flags for other buildings, and the pictures all flags wave by (WAVE.md there).
  [[ $folder != flag-pole ]] || { mkdir -p $out/wave; mv $try/FlagSmall*.glb $out/ && cp $from/flag-pole/wave/(great|small)_(offset.exr|normal.png) $from/flag-pole/wave.hlsl $from/flag-pole/places.json $out/wave/ || return 1 }
  print $now > $out/$folder.md5
}
# The street trees and the parked cars: one file with all kinds in it, and a list of their sizes that the map reads.
kinds() {
  local folder=$1 glb=$2 list=$3 to=$root/art/$1 now try=$root/target/heroes/$1
  now=$(cat $from/$folder/**/*.py(.N) $from/$folder/$list $from/$folder/(soviet|sports).json(.N) | md5)
  [[ -s $to/$glb && "$(cat $to/made.md5 2> /dev/null)" == $now ]] && { print "$folder: nothing new"; return 0 }
  rm -rf $try; mkdir -p $try; cp -R $from/$folder/. $try/
  [[ $folder != cars ]] || python3 - $try/cars.json $try/soviet.json $try/sports.json <<'PY' || return 1
import json, sys
# The Soviet and the sports cars come into the same file: 12 and 6 of 100 cars.
cars, old, fast = (json.load(open(f)) for f in sys.argv[1:4]); shares = [(old, .12), (fast, .06)]
assert cars["colours"] == old["colours"]
for c in cars["pieces"].values(): c["parkedPercent"] = round(c["parkedPercent"] * (1 - sum(s for _, s in shares)), 6)
for more, share in shares:
    assert not set(cars["pieces"]) & set(more["pieces"])
    for name, c in more["pieces"].items(): cars["pieces"][name] = {**c, "parkedPercent": round(c["parkedPercent"] * share, 6)}
# A sports car wears its own paints, the loud ones four times as often as they park in the list.
loud = [{**p, "weight": p["weight"] * (1 if p in cars["colours"] else 4)} for p in fast["colours"]]
for name in fast["pieces"]: cars["pieces"][name]["colours"] = loud
json.dump(cars, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
PY
  nice $blender -b -t 5 --factory-startup --python-exit-code 1 -P $try/build.py > $try/build.log 2>&1 || { print "$folder: not built, see $try/build.log"; return 1 }
  nice $blender -b --factory-startup --python-exit-code 1 -P $try/check.py -- limit=200 > $try/check.log 2>&1 || { print "$folder: check failed, see $try/check.log"; return 1 }
  [[ $folder != cars ]] || python3 $root/tools/car_shade.py $try/$glb || return 1
  cp $try/$list $to/$list && mv $try/$glb $to/$glb && print $now > $to/made.md5 && print "$folder: $(du -m $to/$glb | cut -f1) MB, new"
}
# Pieces that the map lays in rows: bridges, tunnels, walls beside roads, small things of the street. One file each, its sizes and where the pieces go.
laid() {
  local folder=$1 name=$2 places=$3 to=$root/art/spans now try=$root/target/heroes/$1; [[ $folder != kiosks ]] || try+=-$name   # five files come from the folder of the kiosks
  # A folder that nobody has made yet is no mistake.
  [[ -s $from/$folder/build.py ]] || { print "$folder: not there yet"; return 0 }
  ground $folder $name || return 1
  # Some borrow the simple shapes of the street things.
  local -a lent; /usr/bin/grep -q "'street-life'" $from/$folder/*.py && lent=($from/street-life/shapes.py)
  # And some their pictures and the way they are packed too.
  /usr/bin/grep -qE "^import (shapes, pack|pack, art)" $from/$folder/*.py && lent=($from/street-life/{shapes,pack,textures,draw}.py)
  # The kiosks check that what stands beside them is really there.
  /usr/bin/grep -q "'street-life', 'pieces.json'" $from/$folder/check.py && lent+=$from/street-life/pieces.json
  # The ways under the street belong to the list of the metro stations.
  local -a lists; /usr/bin/grep -q "'metro-list'" $from/$folder/*.py && lists=($from/metro-list/*.json)
  now=$(cat $from/$folder/**/*.(py|json|png|jpg)(.N) $from/kit/*.py $lent $lists | md5)
  [[ -s $to/$name.glb && "$(cat $to/$name.md5 2> /dev/null)" == $now ]] && { print "$folder: nothing new"; return 0 }
  rm -rf $try; mkdir -p $try/code $to; cp -R $from/$folder $from/kit $try/code/
  (( $#lent )) && { mkdir -p $try/code/street-life; cp $lent $try/code/street-life/ }
  (( $#lists )) && { mkdir -p $try/code/metro-list; cp $lists $try/code/metro-list/ }
  nice $blender -b -t 5 --factory-startup --python-exit-code 1 -P $try/code/$folder/build.py -- out=$try/$name.glb > $try/build.log 2>&1 || { print "$folder: not built, see $try/build.log"; return 1 }
  local -a hit; [[ -s $try/${name}Hit.glb ]] && hit=(hit=$try/${name}Hit.glb)
  nice $blender -b --factory-startup --python-exit-code 1 -P $try/code/$folder/check.py -- $try/$name.glb $hit > $try/check.log 2>&1 || { print "$folder: check failed, see $try/check.log"; return 1 }
  if [[ -s $from/$folder/places.json ]]; then cp $from/$folder/places.json $to/$places.json || return 1; fi
  # The running picture of falling water is no part of the shapes.
  if [[ -s $from/$folder/textures/streaks.png ]]; then cp $from/$folder/textures/streaks.png $to/Streaks.png || return 1; fi
  cp $try/code/$folder/pieces.json $to/$name.json && mv $try/$name.glb $to/$name.glb && print $now > $to/$name.md5 && print "$folder: $(du -m $to/$name.glb | cut -f1) MB, new"
}
# A file of the kit comes before the building's own file of the same name, and the building gets the wrong one (twice on 26 Dec 2026). These five are meant to be so.
for k in $from/kit/*.py; do
  [[ ${k:t} == (check|view|glb|hotel|ring).py ]] && continue
  twice=($from/*/${k:t}(N)); twice=(${${${twice:#$from/metro*/*}:#$from/fronts/*}:#$from/cars/*})   # the metro is not in the game yet, and the front kits and the cars are built in their own folder, without this kit
  (( $#twice < 2 )) || { print "HEROES FAILED: kit/${k:t} has the name of a file in ${${twice:h:t}:#kit}, rename the one in the kit"; exit 1 }
done
# Two at a time: together they take half the processor and some 4 GB.
rm -f $root/target/heroes/failed; mkdir -p $root/target/heroes
for line in $all; do
  while (( $#jobstates >= 2 )); do sleep 0.3; done
  { one $line || print ${${=line}[1]} >> $root/target/heroes/failed } &
done
while (( $#jobstates >= 2 )); do sleep 0.3; done
kinds trees Trees.glb trees.json || print trees >> $root/target/heroes/failed &
while (( $#jobstates >= 2 )); do sleep 0.3; done
kinds cars Cars.glb cars.json || print cars >> $root/target/heroes/failed &
for line in "bridges Bridges BridgePlaces" "tunnels Tunnels TunnelPlaces" "road-walls RoadWalls RoadWallPlaces" "street-life StreetLife StreetLifePlaces" \
  "footbridges FootBridges FootBridgePlaces" "statues Statues StatuesPlaces" "martyrs-lane Martyrs MartyrsPlaces" "fountains Fountains FountainsPlaces" "underpass Underpass UnderpassPlaces" "promenade Quay QuayPlaces" \
  "kiosks KioskPress KioskPlaces" "kiosks KioskPainters KioskPlaces" "kiosks KioskHood KioskPlaces" "kiosks KioskSweets KioskPlaces" "kiosks KioskThings KioskPlaces"; do
  while (( $#jobstates >= 2 )); do sleep 0.3; done
  { laid ${=line} || print ${line%% *} >> $root/target/heroes/failed } &
done
wait
# The paving of the Seaside Boulevard comes with its lamps and benches.
stones=$from/promenade/textures/QuayPaving_color.jpg; laid_as=$root/art/surfaces/quay_paving/arm.jpg
if [[ -s $stones && ( ! -s $laid_as || $stones -nt $laid_as ) ]]; then
  $blender -b --factory-startup --python-exit-code 1 -P $root/tools/quay_paving.py -- ${stones:h} > $root/target/heroes/paving.log 2>&1 || print paving >> $root/target/heroes/failed
fi
# One dark corner made a cushion of every big stone. Files that went through this before are left alone.
ready=($out/*.glb(N)); ready=(${ready:#*Hit.glb})
cargo build --release --quiet --manifest-path $root/tools/citygen/Cargo.toml --bin shade && $root/tools/citygen/target/release/shade $ready || print shade >> $root/target/heroes/failed
# The list goes over only when every house on it is there: the map maker stops at a name without a model.
[[ -s $root/target/heroes/failed || ! -s $from/old-city/place.json ]] || python3 $root/tools/oldcity.py $from $root/art/oldcity/places.json $root/mapdata/heroes/old-city-things.json || print old-city >> $root/target/heroes/failed
[[ -s $root/target/heroes/failed ]] && { print "HEROES FAILED: $(tr '\n' ' ' < $root/target/heroes/failed)"; exit 1 } || print "HEROES OK"
