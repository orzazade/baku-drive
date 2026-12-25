#!/bin/zsh -f
# Double-click to drive through Baku. W/S gas and brake, A/D steer, Space handbrake, R back to the road, Cmd+Q to stop.
root=${0:A:h}; ue=${UE:-/Users/Shared/Epic Games/UE_5.8}; level=$root/unreal/Content/City/Baku.umap
# The finished app (tools/app.zsh) needs far less memory than the editor, so it always goes first. While a newer city is being made it still shows the last finished one.
app=$root/target/app/BakuDrive.app
if [[ -x $app/Contents/MacOS/BakuDrive ]]; then
  print "Starting Baku Drive."
  [[ $app -nt $level ]] || print "A newer city is being made. This is the last finished one."
  exec open -W -n $app --args -windowed -ResX=1600 -ResY=900
fi
[[ -f $level ]] || { print "The city is not made yet. Run: zsh -f $root/tools/unreal-city.zsh"; exit 1 }
print "Starting Baku Drive. The first start is slow: Unreal prepares its pictures once."
exec $ue/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor $root/unreal/BakuDrive.uproject /Game/City/Baku -game -windowed -ResX=1600 -ResY=900 -nosplash > $root/target/play.log 2>&1
