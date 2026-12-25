#!/bin/zsh -f
set -eu
cd ${0:A:h}
zsh -f run.zsh build.py "$1"
zsh -f run.zsh far.py "$1"
zsh -f run.zsh check.py "$1"
zsh -f render.zsh "$1"
/usr/bin/python3 -B sheets.py "$1"
