#!/bin/bash
# mede_tudo.sh [regex]: mede as acoes prontas (nv_<k>.npz aplicado em memoria) nos dois corpos -> trabalho/novo/medida_<k>.txt
cd /c/WillenWorks/Gehena-Arte/vroid; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
for k in m f; do for p in 0 1 2 3; do "$PY" corpo.py $k "${1:-.}" $p 4 > trabalho/novo/c_${k}_$p.txt 2>&1 & done; done; wait
for k in m f; do cat trabalho/novo/c_${k}_[0-3].txt > trabalho/novo/medida_$k.txt; grep -h "Error" trabalho/novo/medida_$k.txt; echo "== $k: $(grep -c CORPO trabalho/novo/medida_$k.txt) medidos"; done
