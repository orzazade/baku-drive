#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target views/photo
py=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3.*(N.))
case "${1:-all}" in
  build|all) "$py[1]" -B build.py ;;
esac
"$py[1]" -B check.py
if [[ "${1:-all}" == all || "$1" == views ]]; then
  /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py >target/render.log 2>&1 || { tail -25 target/render.log; exit 1; }
  tail -5 target/render.log
  /usr/bin/python3 -B sheets.py
fi
