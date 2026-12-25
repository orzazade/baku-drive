#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target views/photo
py=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3.*(N.))
"${py[1]}" -B surfaces.py
"${py[1]}" -B build.py
"${py[1]}" -B check.py
zsh -f render.zsh singles detail wall
/usr/bin/python3 -B sheets.py plates trial surfaces details
