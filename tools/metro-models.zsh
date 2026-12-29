#!/bin/zsh -f
# The pieces of the metro as models, from the repo of the buildings as committed there: the shared ones, every station that is built, the train. To target/metro/glb. What was made from the same code stays.
# tools/metro-models.zsh [repo of the buildings]
set -eu
root=${0:A:h:h}
if [[ ${1:-} == one ]]; then
  # One file: its folder, its name, what its code is. Built in the copy, for a builder writes its lists beside its code.
  folder=$2; name=$3; key=$4; out=$root/target/metro/glb
  cd $root/target/metro/src
  # The lists a builder writes belong to the shapes it made in the same go: another computer gives other ones, by some centimetres.
  [[ -f $out/$name.glb && -d $out/$name.lists && $(cat $out/$name.key 2> /dev/null) == $key ]] && { cp $out/$name.lists/*.json $folder/; print "$name: is there"; exit 0 }
  nice blender -b --factory-startup --python-exit-code 1 -P $folder/build.py -- out=$out/$name.new.glb > $out/$name.log 2>&1 || { print "$name FAILED, see $out/$name.log"; exit 1 }
  mkdir -p $out/$name.lists; cp $folder/*.json $out/$name.lists/; mv $out/$name.new.glb $out/$name.glb; print $key > $out/$name.key; print "$name: built"
  exit 0
fi
main=${$(git -C $root rev-parse --path-format=absolute --git-common-dir):h}
buildings=${1:-${main:h:h}/baku-buildings}
out=$root/target/metro/glb; src=$root/target/metro/src
mkdir -p $out $src
folders=($(git -C $buildings ls-tree --name-only HEAD | grep -E '^(metro|metro-.*|kit|street-life|underpass)$'))
git -C $buildings archive HEAD $folders | tar -x -C $src
list=()
for d in $folders; do
  case $d in
    metro) name=Metro;;
    metro-train) name=MetroTrain;;
    *) [[ -f $src/$d/station.json ]] || continue; name=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["files"][-1])' $src/$d/station.json);;
  esac
  list+=($d $name $(git -C $buildings rev-parse HEAD:$d HEAD:metro HEAD:kit HEAD:street-life | md5 -q))
done
print -l $list | xargs -n 3 -P ${JOBS:-7} $0 one && print "METRO MODELS OK: $(( $#list / 3 )) files" || { print "METRO MODELS FAILED"; exit 1 }
