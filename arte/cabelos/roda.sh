#!/bin/bash
# Fotos de todos os cabelos em paralelo. Uso: roda.sh <pasta> [far]
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; W=$(cygpath -w $1)
for g in M1,M2,M3,M4 M5,M6,M7,M8 F1,F2,F3,F4,F5 F6,F7,F8,F9,F10; do "$B" --background ../corpo_medio/molde_medio.blend --python prova.py -- "$W/f" Cabelo_${g//,/,Cabelo_} $2 2>&1 | grep -E "CABELO|Error|line [0-9]" & done; wait
f() { o=$1; shift; python folha.py "$W/f" "$W/$o.png" ${@/#/Cabelo_}; }; f m1 M1 M2 M3 M4; f m2 M5 M6 M7 M8; f f1 F1 F2 F3 F4 F5; f f2 F6 F7 F8 F9 F10
