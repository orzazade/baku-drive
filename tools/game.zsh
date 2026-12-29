# Read by the tests after room.zsh (source it, $root is set): `game` is what they start.
#   as it is     the finished app of tools/app.zsh. It must be newer than the city and the code
#   APP=<folder>/BakuDrive.app   another finished app, as the one for players in target/release
#   EDITOR_GAME=1   the game out of Unreal's editor: new code runs at once, but the whole city takes twice the memory there (35 GB for 437 tiles)
if [[ -n ${EDITOR_GAME:-} ]]; then
  ue=${UE:-/Users/Shared/Epic Games/UE_5.8}
  $ue/Engine/Build/BatchFiles/Mac/Build.sh BakuDriveEditor Mac Development -project=$root/unreal/BakuDrive.uproject -waitmutex > $root/target/ue-build.log 2>&1 || { grep -E 'error' $root/target/ue-build.log | head -20; exit 1 }
  game=($ue/Engine/Binaries/Mac/UnrealEditor-Cmd $root/unreal/BakuDrive.uproject /Game/City/Baku -game)
else
  game=(${APP:-$root/target/app/BakuDrive.app}/Contents/MacOS/BakuDrive)
  [[ -x $game[1] ]] || { print "FAILED: there is no app yet, run tools/app.zsh first (or EDITOR_GAME=1 for the game out of the editor)"; exit 1 }
  newer=($root/unreal/Content/**/*.(umap|uasset)(.N) $root/unreal/(Source|Config)/**/*(.N))
  for f in $newer; do if [[ $f -nt $game[1] ]]; then print "FAILED: the app is older than ${f#$root/}, run tools/app.zsh first (or EDITOR_GAME=1 for the game out of the editor)"; exit 1; fi; done
  # Unreal's own memory counter (FLLMTracker::PopTag, not in the game for players) falls in some 1 of 20 starts, while the system opens the program and before one line of ours has run. So one that is dead
  # within 4 seconds starts once more, and says so in its log. A fault of our own falls the second time too.
  again() { local since=$EPOCHREALTIME r=0; "$@" || r=$?; if (( r > 128 && EPOCHREALTIME - since < 4 )); then printf 'FELL AT THE START after %.1f s (signal %d), once more\n' $(( EPOCHREALTIME - since )) $(( r - 128 )); r=0; "$@" || r=$?; fi; return $r }
  zmodload zsh/datetime; game=(again $game)
fi
