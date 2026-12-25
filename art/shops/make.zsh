#!/bin/zsh -f
set -eu
cd ${0:A:h}
zsh -f run.zsh build.py
zsh -f run.zsh check.py
zsh -f render.zsh Shops
/usr/bin/python3 -B sheets.py Shops
