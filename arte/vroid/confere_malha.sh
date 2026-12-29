#!/bin/bash
# confere_malha.sh <k> <blend> <saida>: arma atravessando o corpo e dedos no cabo, quadro a quadro, com cada arma nos movimentos dela
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid; : > $3
r(){ "$B" -b --disable-autoexec $BL --python nome_material.py --python ../armas/confere_arma.py -- "$1" $3 $4 $2 2>&1 | grep -E "^CONFERE|Error" | cut -c1-330 >> $OUT; }
BL=$2; OUT=$3; P(){ local l=""; for s in $2; do l="$l,$1_$s"; done; echo "${l:1}"; }
( r "$(P montante 'guarda talho varre estocada aparar aparar_alto andar correr')" montante 0 1 ) & ( r "$(P cajado 'guarda varrida estocada pancada aparar aparar_alto conjurar cravar andar correr'),parado_cajado" cajado 0 1 ) &
( r "$(P machado 'guarda ceifa gancho fenda')" machado 0 1; r "$(P varinha 'guarda estalo risco fundo aparar aparar_alto conjurar disparar andar correr')" varinha 0 1 ) & ( r "$(P adaga 'guarda descida diagonal peito aparar aparar_alto conjurar disparar andar correr')" adaga 0 1; r "$(P cetro 'guarda desce abre erque erguer aparar conjurar disparar andar correr' | sed 's/cetro_erque,cetro_erguer/cetro_ergue/')" cetro 0 1 ) &
wait
( r "$(P martelo 'guarda marreta roda sobe aparar aparar_alto conjurar disparar andar correr')" martelo 0 1 ) & ( r "$(P aprendiz 'guarda talho estocada pancada'),$(P lamina 'guarda talho reves fundo'),parado_armado,golpe,golpe_volta,estocada,golpe_forte" gladio 0 1 ) &
( r "$(P faca 'guarda estocada corte abre'),andar_armado,correr_armado,ajeitar,vitoria,defender" faca 0 1 ) & ( r "$(P mateira 'guarda talho lasca bote aparar aparar_alto andar correr')" mateira 0 1 ) & wait
