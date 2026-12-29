#!/bin/bash
# faz_novo.sh [regex]: calcula e aplica os movimentos novos nos dois corpos -> trabalho/novo/n_<k>.blend
cd /c/WillenWorks/Gehena-Arte/vroid; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
for k in ${CORPOS:-m f}; do ( "$PY" novo.py $k ${MODO:-${1:-.}} 2>&1 | tail -4 && "$B" -b --disable-autoexec ${BASE:-leve}_$k.blend --python aplica_novo.py -- $k trabalho/novo/n_$k.blend 2>&1 | grep -E "APLICADO|Error|line " ) & done; wait
