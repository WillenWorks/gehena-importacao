#!/bin/bash
# aventureiros.sh [pasta]: refaz os dois corpos do jogo a partir de aventureiro_m.vrm e aventureira_f.vrm, com os cabelos model_hair1..7 e modelf_hair1..7.
# Para trocar um cabelo: exporte o VRM por cima do hair correspondente (de preferencia aberto a partir de aventureiro_m.vroid / aventureira_f.vroid) e rode de novo.
# Grava pessoa_<k>.fbx, .png e _medidas.txt em [pasta] (padrao: a pasta do jogo). Depois, na Unity: menu Gehena > Recriar cena provisoria.
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; cd /c/WillenWorks/Gehena-Arte/vroid
OUT=${1:-/c/WillenWorks/Gehena/client/Assets/_Game/Art/Pessoa}; F="Trace|Error:|PRONTO|CABELO|MOVIM|RITMO|EXPORTADO"
A="m=aventureiro_m.vrm f=aventureira_f.vrm"; for i in 1 2 3 4 5 6 7; do A="$A m_hair$i=model_hair$i.vrm f_hair$i=modelf_hair$i.vrm"; done
./prepara.sh $A; python pinta.py m f
for k in m f; do FK=1 "$B" -b --disable-autoexec ../corpo_medio/molde_medio.blend --python veste.py -- $k 2>&1 | grep -E "$F" & done; wait
for k in m f; do ./mede.sh trabalho/fk_$k.blend trabalho/mv_fk_$k.npz; done
"$PY" mov.py m f > trabalho/mov.txt
for k in m f; do ( "$B" -b --disable-autoexec ../corpo_medio/molde_medio.blend --python veste.py -- $k; "$B" -b --disable-autoexec pessoa_$k.blend --python anime.py -- $k trabalho/parado_$k.blend; "$B" -b --disable-autoexec trabalho/parado_$k.blend --python tira_antigo.py -- $k; "$B" -b --disable-autoexec pessoa_$k.blend --python leve.py -- $k ) 2>&1 | grep -E "$F" & done; wait
./movimentos_novos.sh medir      # guardas, golpes, sacar, sentar... no padrao anime (novo.py, chao.py)
python atlas.py
for k in m f; do "$B" -b --disable-autoexec leve_$k.blend --python exporta.py -- $k "$OUT" 2>&1 | grep -E "$F" & done; wait
for k in m f; do cp trabalho/atlas_$k.png "$OUT/pessoa_$k.png"; done
echo "Pronto. Se RITMO mudou, copie os valores de andar e correr para PACE, em exporta.py."
