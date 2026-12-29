#!/bin/bash
# prepara.sh <chave=arquivo.vrm> ...: abre cada VRM, extrai texturas e repinta (4 por vez)
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid
one(){ k=${1%%=*}; cp "${1#*=}" trabalho/$k.glb; "$B" -b --factory-startup --python abre.py -- $k 2>&1 | grep -E "MALHA|OSSO|Error" > trabalho/$k.txt; (cd trabalho; "$B" -b --disable-autoexec $k.blend --python tex.py -- $k 2>&1 | grep -E "TEX|Error" > tex_$k.txt); echo "$k $(grep -c MALHA trabalho/$k.txt) $(grep -E 'Hair_00' trabalho/tex_$k.txt | cut -d'|' -f2 | cut -d'(' -f1) $(grep -E 'HairBack' trabalho/tex_$k.txt | cut -d'|' -f2| cut -d'(' -f1)"; }
n=0; for a in "$@"; do one $a & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
