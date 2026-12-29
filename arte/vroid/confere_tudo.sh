#!/bin/bash
# confere_tudo.sh: pes, trancos, bainha, braco e chao de tudo, em paralelo
cd /c/WillenWorks/Gehena-Arte/vroid; export OPENBLAS_NUM_THREADS=1; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
for k in m f; do "$PY" pes.py $k . 1 > trabalho/novo/pes_$k.txt 2>&1 & "$PY" trancos.py $k . 12 > trabalho/novo/tr_$k.txt & "$PY" confere_bainha.py $k > trabalho/novo/ba_$k.txt & done; ./mede_tudo.sh; wait
python resumo.py 8 | cut -c1-170; for k in m f; do head -14 trabalho/novo/pes_$k.txt; done; grep -hv "_correr\|correr_" trabalho/novo/tr_[mf].txt | cut -c1-150; cat trabalho/novo/ba_[mf].txt | cut -c1-160
