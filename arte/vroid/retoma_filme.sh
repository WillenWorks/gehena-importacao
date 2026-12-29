#!/bin/bash
# retoma_filme.sh: filma o que falta com 3 Blenders por corpo e monta um video de cada vez (12 Blenders estouraram a memoria)
cd /c/WillenWorks/Gehena-Arte/vroid; date +%T; ./filma_tudo.sh ${P:-trabalho/filme_22} 3; date +%T
python monta_tudo.py ${P:-trabalho/filme_22} m mostra/22_ajustes_ele.mp4 22.5; python monta_tudo.py ${P:-trabalho/filme_22} f mostra/23_ajustes_ela.mp4 22.5; date +%T; ls -la mostra/2[23]*
