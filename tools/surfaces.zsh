#!/bin/zsh -f
# Fetches the photo-scanned grounds from Poly Haven (CC0, free for any use) into art/surfaces: colour, bumps, and shade/roughness/metal.
# Only what is missing is fetched. Ends with SURFACES OK.
set -eu
out=${0:A:h:h}/art/surfaces; mkdir -p $out
all=(asphalt_01 asphalt_02 hexagonal_concrete_paving patterned_cobblestone square_cobblestone concrete_pavers_02 concrete_pavement concrete_pavement_02 checkered_pavement_tiles floor_pavement
  leafy_grass withered_grass dirt_floor gravel_floor sandstone_blocks_04 asphalt_04 aerial_asphalt_01 cracked_concrete white_plaster_02)
list=$(mktemp)
for n in $all; do
  [[ -d $out/$n ]] || mkdir $out/$n
  for f in diff:2k nor_dx:2k arm:1k; do
    [[ -s $out/$n/${f%:*}.jpg ]] || print "url = \"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/${f#*:}/$n/${n}_${f%:*}_${f#*:}.jpg\"\noutput = \"$out/$n/${f%:*}.jpg\"" >> $list
  done
done
[[ -s $list ]] && curl -sS --fail --parallel -m 300 -K $list
rm -f $list
bad=0; for n in $all; do for f in diff nor_dx arm; do sips -g pixelWidth $out/$n/$f.jpg > /dev/null 2>&1 || { print "MISSING $n $f"; bad=1 }; done; done
(( bad )) && { print "SURFACES FAILED"; exit 1 } || print "SURFACES OK $#all kinds"
