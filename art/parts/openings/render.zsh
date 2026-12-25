#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target views/photo
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- "$@" >target/render.log 2>&1 || { tail -25 target/render.log; exit 1; }
tail -8 target/render.log
