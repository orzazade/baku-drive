#!/bin/zsh -f
set -eu
/Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P ${0:A:h}/views.py -- "$1" > target/render.log 2>&1 || { tail -30 target/render.log; exit 1; }
tail -6 target/render.log
