#!/bin/bash
# Gera um molde e as fotos de conferencia. Uso: faz.sh 6|4 <pasta das fotos>
export MOLDE=$1; cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
python textura.py || exit 1
"$B" --background --factory-startup --python corpo.py -- "$(cygpath -w $PWD/../fontes/kaykit_aventureiros/Knight.glb)" "$(cygpath -w $PWD)" 2>&1 | grep -E "TRIANG|Error|line [0-9]|assert"
"$B" --background molde_$1.blend --python confere.py -- "$(cygpath -w $2)" 2>&1 | grep -E "Error|line [0-9]"
