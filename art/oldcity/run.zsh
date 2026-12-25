#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target views/photo
export PYTHONDONTWRITEBYTECODE=1
py=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3.*(N.))
if [[ $1 == views.py ]]; then
    blender -b -t 4 --factory-startup --python-exit-code 1 -P "$1" -- "${@:2}" >target/render.log 2>&1 || { tail -20 target/render.log; exit 1; }
    tail -5 target/render.log
    /usr/bin/python3 -B sheets.py "${@:2}"
else
    "${py[1]}" -B "$@"
fi
