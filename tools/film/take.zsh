#!/bin/zsh -f
# Films shots: tools/film/take.zsh <folder for the films> <shot.json> [<shot.json> ...]. Each gives <name>.mov, and <name>.wav with the car's own sound. Ends with TAKES OK.
#   SIZE=3840x2160 is the size of the picture; the window it needs stays off the screen.
set -u; setopt pipefail
# PROFILE is a kind of ProRes, or `hevc`: a third of the room (25 MB for a second of 4K), 10 bits, no difference to be seen in the finished film.
root=${0:A:h:h:h}; to=${1:A}; shift; size=${SIZE:-3840x2160}; app=$root/target/film/BakuDrive.app; mkdir -p $to; bad=0
kind=(-c:v prores_videotoolbox -profile:v ${PROFILE:-hq} -pix_fmt p210le); [[ ${PROFILE:-} != hevc ]] || kind=(-c:v hevc_videotoolbox -profile:v main10 -b:v 200M -tag:v hvc1 -pix_fmt p010le)
for shot in $@; do
  name=${shot:t:r}; more=("${(@f)$(python3 -c "import json, sys; print(chr(10).join(json.load(open(sys.argv[1])).get(\"args\", [\"-BakuFilmed\"])))" $shot)}"); rate=$(python3 -c "import json, sys; print(json.load(open(sys.argv[1])).get('rate', 30))" $shot); log=$to/$name.log; start=$SECONDS
  for try in 1 2; do
    rm -f $to/$name.pipe $to/$name.mov $to/$name.raw; mkfifo $to/$name.pipe
    ffmpeg -v error -y -f rawvideo -pix_fmt rgb48le -s $size -r $rate -i $to/$name.pipe $kind -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv,setsar=1" $to/$name.mov 2> $to/$name.ffmpeg & taker=$!
    $app/Contents/MacOS/BakuDrive -BakuFilm=${shot:A} -BakuFrames=$to/$name.pipe -BakuVoice=$to/$name.raw $more ${=EXTRA:-} -RenderOffScreen -ForceRes -ResX=${size%x*} -ResY=${size#*x} -windowed -unattended -nosplash -nosound -stdout -FullStdOutLogOutput > $log 2>&1
    kill -0 $taker 2> /dev/null && { sleep 3; kill $taker 2> /dev/null }; wait $taker 2> /dev/null
    grep -aq "BakuFilm OK" $log && break
  done
  rm -f $to/$name.pipe
  if grep -aq "BakuFilm OK" $log && [[ -s $to/$name.mov ]]; then
    ffmpeg -v error -y -f s16le -ar 48000 -ac 1 -i $to/$name.raw $to/$name.wav; rm -f $to/$name.raw $to/$name.ffmpeg
    print "$name: $(ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv=p=0 $to/$name.mov), $((SECONDS - start)) s"
  else print "$name FAILED: $(grep -a 'BakuFilm' $log | tail -1 | cut -c1-200) $(head -c 200 $to/$name.ffmpeg 2> /dev/null)"; bad=1; fi
done
(( bad )) && { print "TAKES FAILED"; exit 1 } || print "TAKES OK"
