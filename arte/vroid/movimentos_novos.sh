#!/bin/bash
# movimentos_novos.sh: refaz os 167 movimentos no padrao anime por cima de leve_<k>.blend (parado, andar e correr novos vem de anime.py). So giros de osso: aplica_novo.py para tudo se a malha mudar.
# medir=1 mede de novo os movimentos de partida (obrigatorio quando leve_<k> acabou de sair de leve.py; NUNCA por cima de um leve_<k> ja refeito)
cd /c/WillenWorks/Gehena-Arte/vroid; mkdir -p trabalho/novo; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
if [ "$1" = medir ]; then for k in m f; do ./mede.sh leve_$k.blend trabalho/novo/at_$k.npz & done; wait; fi
./faz_novo.sh && for k in m f; do mv trabalho/novo/n_$k.blend leve_$k.blend; done
for k in m f; do "$PY" confere_novo.py $k | grep "tranco\|coxa_g" & done; wait
