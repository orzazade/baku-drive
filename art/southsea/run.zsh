#!/bin/zsh
# Build, check and look at models: ./run.zsh FlagPole ... ; one Blender at a time
# VIEWS="A B" picks the pictures
cd ${0:a:h}; b=(nice blender -b -t 4 --factory-startup --python-exit-code 1 -P)
{ $b build.py -- $@ && python3 sites.py && $b check.py -- $@; $b views.py -- ${=VIEWS:-$@} } 2>&1 | grep -E 'BUILT|VIEW|CHECK|INSIDE OUT|EMPTY|ROAD|roads of|ENDS|ALL OK|Error|  File'
