#!/bin/bash
# ve.sh <saida.png> <jobs separados por ;>  -> linha dele em cima, dela embaixo
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid; n=$(echo "$2" | tr ';' '\n' | wc -l)
for k in ${KEYS:-m f}; do "$B" -b --disable-autoexec ${BASE:-pessoa}_$k.blend --python foto.py -- "$PWD/trabalho/v_$TAG$k" "$2" 2>&1 | grep -E "Error|line " & done; wait
for k in ${KEYS:-m f}; do ffmpeg -v error -y -start_number 0 -i trabalho/v_$TAG$k%d.png -frames:v 1 -vf "tile=${n}x1" trabalho/l_$TAG$k.png; done
if [ "${KEYS:-m f}" = "m f" ]; then ffmpeg -v error -y -i trabalho/l_${TAG}m.png -i trabalho/l_${TAG}f.png -filter_complex "vstack,scale=2000:-1" $1; else set -- $1 $KEYS; ffmpeg -v error -y -i trabalho/l_$TAG$2.png -i trabalho/l_$TAG${3:-$2}.png -filter_complex "vstack,scale=2000:-1" $1; fi
