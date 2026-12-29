#!/bin/bash
# filma_tudo.sh <pasta> <processos por corpo> [amostra]: quadros de todos os movimentos dos dois corpos
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid; mkdir -p "$1"; O=$(cygpath -m "$(realpath "$1")")
for k in m f; do for ((i=0;i<$2;i++)); do "$B" -b --disable-autoexec leve_$k.blend --python filme_tudo.py -- $k "$O" $i $2 $3 2>&1 | grep -E "Error|line |PLANO|FILME" & done; done; wait
