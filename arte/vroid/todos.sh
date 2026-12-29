#!/bin/bash
# todos.sh: 8 cabelos de cada um, 4 angulos, na versao BASE (leve por padrao) -> trabalho/todos_<k>.png
cd /c/WillenWorks/Gehena-Arte/vroid; N=Fcl_ALL_Neutral; export PX=${PX:-300} PY=${PY:-340} BASE=${BASE:-leve}
a(){ o=""; for h in 0 1 2 3 4 5 6 7; do o="$o;$h@parado:0:$1:$2:head:0.72:$N:-0.02"; done; echo "${o:1}"; }
for g in "1 25 3;2 90 3" "3 200 47;4 25 47"; do IFS=';' read x y <<< "$g"; for q in "$x" "$y"; do set -- $q; for k in m f; do KEYS=$k TAG=t$1 ./ve.sh $PWD/trabalho/zz$1$k.png "$(a $2 $3)" & done; done; wait; done
for k in m f; do ffmpeg -v error -y -i trabalho/l_t1$k.png -i trabalho/l_t2$k.png -i trabalho/l_t3$k.png -i trabalho/l_t4$k.png -filter_complex "vstack=4" trabalho/todos_$k.png; done
