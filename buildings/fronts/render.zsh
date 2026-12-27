#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target
/Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- "$1" > target/"$1".log 2>&1 || { tail -25 target/"$1".log; exit 1; }
tail -5 target/"$1".log
