#!/bin/bash
# faz.sh: refaz os dois
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid
for k in ${KEYS:-m f}; do "$B" -b --disable-autoexec ../corpo_medio/molde_medio.blend --python veste.py -- $k 2>&1 | grep -E "Error|line |SEM|ALTURA|PECA|PRONTO|assert" & done; wait
