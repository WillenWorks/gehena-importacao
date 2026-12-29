#!/bin/bash
# Gera o corpo e as fotos de conferencia. Uso: faz.sh <pasta das fotos>
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
python textura.py || exit 1
"$B" --background --factory-startup --python corpo.py -- "$(cygpath -w $PWD/../fontes/kaykit_aventureiros/Knight.glb)" "$(cygpath -w $PWD)" 2>&1 | grep -E "ARGILA|DESVIR|DENTES|ABAS|ANEIS|DOBRADOS|TRIANG|Error|line [0-9]|assert"
[ molde_medio.blend -nt corpo_medio.png ] || { echo "NAO GEROU"; exit 1; }
"$B" --background molde_medio.blend --python confere.py -- "$(cygpath -w $1)" 2>&1 | grep -E "Error|line [0-9]"
exit 0
