#!/bin/zsh -f
# Cuts the sounds of the metro out of the recordings in target/metro-sounds (all CC0, SOURCES.md there) into unreal/Content/Sounds. Needs ffmpeg. Loops fade into their own beginning, so one hears no seam.
set -eu
root=${0:A:h:h}; main=${$(git -C $root rev-parse --path-format=absolute --git-common-dir):h}
from=$root/target/metro-sounds; [[ -d $from ]] || from=$main/target/metro-sounds; to=$root/unreal/Content/Sounds
form=(-ar 48000 -ac 2 -c:a pcm_s16le -map_metadata -1 -fflags +bitexact)
loop() { # name, file, start, length, level
  local x=2.5 all=$(( $4 + 2.5 ))
  ffmpeg -v error -y -ss $3 -t $all -i $from/$2.ogg -filter_complex "[0:a]aresample=48000,loudnorm=I=$5:TP=-2:LRA=7,aresample=48000,asplit[a][b];[a]atrim=${x}:${all},asetpts=N/SR/TB[body];[b]atrim=0:${x},asetpts=N/SR/TB[head];[body][head]acrossfade=d=${x}:c1=qsin:c2=qsin[o]" -map "[o]" $form $to/$1_0.wav
}
once() { # name, file, start, length, gain
  ffmpeg -v error -y -ss $3 -t $4 -i $from/$2.ogg -af "volume=$5dB,alimiter=limit=0.8,afade=t=in:d=0.04,afade=t=out:st=$(( $4 - 0.25 )):d=0.25" $form $to/$1_0.wav
}
loop metrohall tbilisi_station 1 24 -26         # the air of a platform between two trains
loop metrorun inside_car 21.5 14 -18            # in the car at speed
once metrocomes train_arrives 18 34 4           # a train comes in and brakes
once metrodoor doors 6.8 3.2 14                 # leaves that move
once metrochime chime 0 0.96 2
for f in $to/metro*_0.wav; do print "${f:t} $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) s"; done
print "METRO SOUNDS OK"
