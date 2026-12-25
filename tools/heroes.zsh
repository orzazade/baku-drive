#!/bin/zsh -f
# Builds the famous buildings from their code (repo baku-buildings) into art/heroes, and the street trees and parked cars into art/trees and art/cars: the house and the plain hull the car knocks into. Only what changed is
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
  "huner-towers HunerTowers" "raffle-tower RaffleTower"
  "funicular FunicularLower FunicularUpper FunicularLine" "bahram-gur BahramGur"
  "orthodox-cathedral MyrrhbearersCathedral" "catholic-church CatholicChurch" "state-university BakuStateUniversity BakuStateUniversity2 BakuStateUniversity3" "science-library ScienceLibrary"
  "qafqaz-hotel QafqazHotel" "museum-centre MuseumCentre" "buta-palace ButaPalace" "chocolate-tower ChocolateTower" "dernegul-metro DernegulMetro1 DernegulMetro2 DernegulMetro3 DernegulMetro4"
  "harbour-halls HarbourHallWest HarbourHallEast HarbourHouse" "stone-museum StoneMuseum" "carousel Carousel")
one() {
  local names=(${=1}) folder code k now old name try good; folder=$names[1]; shift names
  # The code as it is now, whether committed or not: its own, and of the kit what it takes in and what that takes in.
  code=($from/$folder/*.py)
  repeat 4; do for k in $from/kit/*.py; do (( $code[(Ie)$k] )) || { /usr/bin/grep -hE "^ *(import|from) " $code | /usr/bin/grep -qw ${k:t:r} && code+=$k }; done; done
  now=$(cat $code $from/kit/**/*.(jpg|png)(.N) $from/$folder/textures/*(.N) $from/$folder/*.json(.N) =(python3 -c 'import json, sys; t = json.load(open(sys.argv[1])); print([t.get(n) for n in sys.argv[2:]])' $from/first-outlines.json $names) | md5)
  old=1; for name in $names; do [[ -s $out/$name.glb && -s $out/${name}Hit.glb ]] || old=; done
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
  for name in $names; do mv $try/$name.glb $try/${name}Hit.glb $out/ || return 1; done; print $now > $out/$folder.md5
}
# The street trees and the parked cars: one file with all kinds in it, and a list of their sizes that the map reads.
kinds() {
  local folder=$1 glb=$2 list=$3 to=$root/art/$1 now try=$root/target/heroes/$1
  now=$(cat $from/$folder/**/*.py(.N) $from/$folder/$list | md5)
  [[ -s $to/$glb && "$(cat $to/made.md5 2> /dev/null)" == $now ]] && { print "$folder: nothing new"; return 0 }
  rm -rf $try; mkdir -p $try; cp -R $from/$folder/. $try/
  nice $blender -b -t 5 --factory-startup --python-exit-code 1 -P $try/build.py > $try/build.log 2>&1 || { print "$folder: not built, see $try/build.log"; return 1 }
  nice $blender -b --factory-startup --python-exit-code 1 -P $try/check.py > $try/check.log 2>&1 || { print "$folder: check failed, see $try/check.log"; return 1 }
  cp $try/$list $to/$list && mv $try/$glb $to/$glb && print $now > $to/made.md5 && print "$folder: $(du -m $to/$glb | cut -f1) MB, new"
}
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
wait
[[ -s $root/target/heroes/failed ]] && { print "HEROES FAILED: $(tr '\n' ' ' < $root/target/heroes/failed)"; exit 1 } || print "HEROES OK"
