#!/bin/zsh -f
set -eu
cd ${0:A:h}
mkdir -p target views/photo
py=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3.*(N.))
"${py[1]}" -B "$@"
