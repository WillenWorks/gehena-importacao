#!/bin/bash
# olha.sh <regex> <quadros> <yaw,yaw> <inclinacao> <saida>: refaz so estes movimentos nos dois corpos (sem mexer em leve_<k>) e fotografa -> <saida>_m.png, <saida>_f.png
cd /c/WillenWorks/Gehena-Arte/vroid; ./faz_novo.sh "$1"; for k in ${CORPOS:-m f}; do ./perto.sh $k trabalho/novo/n_$k.blend $5_$k.png "${6:-$1}" $2 $3 $4 & done; wait
