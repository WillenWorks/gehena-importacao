#!/bin/bash
# ciclo.sh: recalcula os movimentos, remonta e confere (usa as medidas mv_fk_* ja feitas)
cd /c/WillenWorks/Gehena-Arte/vroid; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
"$PY" mov.py m f | grep -E "perna|desceu mm (2[5-9]|[3-9][0-9])|cabo mm [1-9][0-9]"; ./faz.sh | grep -E "Error|line |PRONTO"; for k in m f; do ./mede.sh pessoa_$k.blend trabalho/mv_$k.npz & done; wait; "$PY" trabalho/an2.py
