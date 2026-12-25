#!/bin/zsh -f
set -eu
cd ${0:A:h}
zsh -f ../shops/run.zsh build.py
zsh -f ../shops/run.zsh check.py
zsh -f ../shops/render.zsh Roofs
/usr/bin/python3 -B ../shops/sheets.py Roofs
