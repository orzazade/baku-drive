#!/bin/zsh -f
# Gets a fresh copy of this project ready to open in Unreal: the finished city, the models and Unreal's own example car.
#   zsh setup.zsh
set -eu; setopt pipefail
root=${0:A:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; from=${BAKU_FROM:-https://github.com/orzazade/baku-drive/releases/latest/download}
stop() { print -u2 -- $1; exit 1 }
[[ $(uname -sm) == "Darwin arm64" ]] || stop "The tools do not run on this computer yet."
[[ -x $ue/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor ]] || stop "Unreal Engine 5.8 is missing. Install it with the Epic Games Launcher (it is free), or set UE=/path/to/UE_5.8"
xcode-select -p > /dev/null 2>&1 || stop "Xcode is missing. Unreal needs it to build the game code."
[[ -d /Applications/Blender.app ]] || print "Blender is not here. You need it only to change models (blender.org, free)."
command -v cargo > /dev/null || print "Rust is not here. You need it only to change the map (rustup.rs, free)."
free=$(( $(df -k $root | tail -1 | awk '{print $4}') / 1048576 )); (( free >= 30 )) || stop "30 GB of free disk are needed, $free GB are free."

mkdir -p $root/target/packs
# One pack: its files are listed with their checksums in <pack>.sums. Each file is checked, unpacked and thrown away before the next one comes, so little room is needed.
pack() {
  local name=$1 into=$2 list=$root/target/packs/$1.sums
  curl -fsSL $from/$name.sums -o $list || stop "No $name.sums at $from"
  [[ -f $into/.$name && $(<$into/.$name) == $(shasum -a 256 < $list) ]] && { print "$name is here already"; return }
  mkdir -p $into
  { local sum file try there n=0 all=$(wc -l < $list | tr -d ' ')
    while read -r sum file; do
      there=$root/target/packs/$file; n=$((n + 1))
      for try in {1..4}; do
        print -u2 "$name, file $n of $all"
        curl -fL --progress-bar -C - $from/$file -o $there && [[ $(shasum -a 256 $there | cut -d' ' -f1) == $sum ]] && break
        (( try < 4 )) || { print -u2 "$file did not arrive whole. Run this again."; exit 1 }
        rm -f $there; sleep 3
      done
      cat $there; rm -f $there
    done < $list
  } | tar -xf - -C $into || stop "$name could not be unpacked. Run this again."
  shasum -a 256 < $list > $into/.$name
}
pack models $root
pack city $root/unreal/Content

# Parts of Unreal's own vehicle example: every Unreal 5.8 has them, so they are not in this project.
to=$root/unreal/Content
cp -R $ue/Templates/TP_VehicleAdv/Content/VehicleTemplate $to/
rm -rf $to/VehicleTemplate/Blueprints/OffroadCar
cp -R $ue/Templates/TemplateResources/Standard/Vehicles/Content/. $to/Vehicles
cp -R $ue/Templates/TemplateResources/High/Input/Content/. $to/Input
# The body of the player on foot.
mkdir -p $to/Characters; cp -R $ue/Templates/TemplateResources/High/Characters/Content/Mannequins $to/Characters/
chmod -R u+w $to/VehicleTemplate $to/Vehicles $to/Input $to/Characters

print "Building the game code (a few minutes the first time)"
$ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDriveEditor Mac Development $root/unreal/BakuDrive.uproject -waitmutex > $root/target/setup.log 2>&1 || stop "The code did not build, see $root/target/setup.log"
print "The people on the pavements, the way the player walks and the engine sound of your car are not in here: README.md, \"What is not in here\", says how to get them."
print "Ready. Open $root/unreal/BakuDrive.uproject in Unreal and press Play, or double-click Drive.command."
