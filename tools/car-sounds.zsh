#!/bin/zsh -f
# The sounds of our cars, out of real recordings: Sonniss GDC 2024 Game Audio Bundle, part 4 (a Citroen C5 that drives at steady speeds, its exhaust) and part 5 (a Peugeot 205 that
# stands). Free for games, no name has to be given, not to be passed on as sound files and not for training AI: so nothing of it is in this repository, only in the finished game.
# Get the two parts by hand in a browser, https://sonniss.com/gameaudiogdc/ (their site lets no program in).
#   tools/car-sounds.zsh [FOLDER OF THE TWO ZIPS]        writes motor_0 to motor_8.wav into unreal/Content/Sounds. The turns a minute stand in BakuCarSound.cpp, in the same order.
set -eu
root=${0:A:h:h}; from=${1:-$HOME/Downloads}; try=$root/target/look/loops; to=${TO:-$root/unreal/Content/Sounds}
python=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3*(N)); python=$python[1]
four=$from/Sonniss.com-GDC2024-GameAudioBundle4of9.zip; five=$from/Sonniss.com-GDC2024-GameAudioBundle5of9.zip
for z in $four $five; do [[ -s $z ]] || { print "CAR SOUNDS FAILED: $z is not there"; exit 1 }; done
rm -f $try/*.wav(N)
$python $root/tools/engine_loops.py $five "Peugeot 205 - t2 - ONBRD - RAMPS" 4 $try motor -16 12.3:954:5
$python $root/tools/engine_loops.py $four "Citroen C5 - t6 - ONBRD - STEADY" 4 $try motor -14 14:1580:9 39:2018:6 118.5:2505:8 158:2990:12 177:3445:14 201:3895:11 253:4890:13 278:6010:12
want=(948 1570 1988 2506 2990 3433 3897 4887 6010); have=($try/motor_*.wav(Nn)); have=(${${have:t:r}#motor_})
[[ "$want" == "$have" ]] || { print "CAR SOUNDS FAILED: the loops turn $have, the program thinks $want"; exit 1 }
for n in {1..9}; do cp $try/motor_$want[n].wav $to/motor_$((n - 1)).wav; done
print "CAR SOUNDS OK, 9 loops in $to"
