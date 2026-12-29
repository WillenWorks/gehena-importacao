#!/bin/bash
# Refaz modelo, fotos e folhas. Uso: bash tudo.sh
S=$HOME/AppData/Local/Temp/claude/s/384253256383/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; G=/c/WillenWorks/Gehena-Arte/fontes/kaykit_aventureiros/Knight.glb
cd "$(dirname "$0")"; python textura.py; rm -rf $S/fotos
timeout 60 "$B" --background --factory-startup --python corpo.py -- "$(cygpath -w $G)" "$(cygpath -w $PWD)" 2>&1 | grep -E "TRIANG|Error|line [0-9]|Traceback"
for w in vistas acoes; do timeout 80 "$B" --background corpo_base.blend --python fotos.py -- "$(cygpath -w $S/fotos)" $w 2>&1 | grep -E "Error|line [0-9]" & done; wait
python folha.py "$(cygpath -w $S/fotos)" "C:/WillenWorks/Gehena-Arte/fontes/gemini/corpo_base.jpg" "$(cygpath -w $S/estudo)" >/dev/null
