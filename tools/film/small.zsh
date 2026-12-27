#!/bin/zsh -f
# The copy for GitHub's own player on the project's page, which takes 10 MB: tools/film/small.zsh <film without grain, 1080 high> <out.mp4>. Ends with SMALL OK.
# The film comes from GRAIN=0 python3 tools/film/cut.py <takes> <song> <folder> 1080. The upload has to go through the website: the editor of a new issue gives a link back, the issue itself is not posted.
zmodload zsh/mathfunc; set -eu
from=${1:A}; to=${2:A}; tmp=$(mktemp -d)
long=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $from); rate=$(( int(9500000 * 8 / long / 1000) - 96 ))
one=(-vf "scale=1280:-2:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryslow -profile:v high -b:v ${rate}k -g 150 -x264-params aq-mode=3:aq-strength=0.8:deblock=1,1 -passlogfile $tmp/p)
ffmpeg -v error -y -i $from -an $one -pass 1 -f null /dev/null
ffmpeg -v error -y -i $from $one -pass 2 -c:a aac_at -b:a 96k -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart $to
rm -r $tmp; size=$(stat -f %z $to); (( size < 10000000 )) && print "SMALL OK: $size bytes, $rate kbit/s" || { print "SMALL FAILED: $size bytes is too much"; exit 1 }
