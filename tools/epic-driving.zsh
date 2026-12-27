#!/bin/zsh -f
# Puts Epic's own driving into the game: what engine, gears, tyres and steering of seven cars of Epic's City Sample are set to. Get the pack "City Sample Vehicles" free on fab.com.
#   tools/epic-driving.zsh <folder with CitySampleVehicles in it>
# Writes unreal/Content/Driving/epic<number>.txt and lays the tyre files into unreal/Content/CitySampleVehicles. Both stay out of the repository; without them the car drives the old way.
set -eu; setopt extendedglob
root=${0:A:h:h}; from=${1:-$root/target/citysample}/CitySampleVehicles; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; shop=$root/target/epic-driving; to=$root/unreal/Content; log=$root/target/epic-driving.log
[[ -d $from ]] || { print "EPIC DRIVING FAILED: $from is not there"; exit 1 }
mkdir -p $shop/Content; [[ -d $shop/Content/CitySampleVehicles ]] || cp -c -R $from $shop/Content/
print '{"FileVersion":3,"EngineAssociation":"5.8","Plugins":[{"Name":"ChaosVehiclesPlugin","Enabled":true},{"Name":"PythonScriptPlugin","Enabled":true}]}' > $shop/Epic.uproject
TO=$to/Driving "$ue/Engine/Binaries/Mac/UnrealEditor-Cmd" $shop/Epic.uproject -run=pythonscript -script=$root/tools/epic_driving.py -unattended -nosplash -nullrhi -nosound -stdout > $log 2>&1 || true
grep -o "EPIC DRIVING OK.*" $log | head -1 || { print "EPIC DRIVING FAILED, see $log"; exit 1 }
for car in 01_Van 02_Car 03_Car 05_Car 06_Car 07_Car 09_Van; do
  mkdir -p $to/CitySampleVehicles/vehicle$car/Physics
  for f in $from/vehicle$car/Physics/(CVW_|FC_|SlipGraph)*.uasset(N); do cp $f $to/CitySampleVehicles/vehicle$car/Physics/; done
done
print "$(ls $to/Driving | wc -l | tr -d ' ') cars, $(find $to/CitySampleVehicles -name '*.uasset' | wc -l | tr -d ' ') small files"
