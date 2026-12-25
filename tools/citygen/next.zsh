#!/bin/zsh -f
# Makes the city in target/next instead of target/city, so a load into Unreal that is still reading target/city is not disturbed.
OUT=next exec zsh -f ${0:A:h}/check.zsh
