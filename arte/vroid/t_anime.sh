#!/bin/bash
# t_anime.sh [parte]: refaz os movimentos de teste e fotografa: parado, andar e correr
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid
for k in m f; do "$B" -b --disable-autoexec anime_$k.blend --python anime.py -- $k trabalho/n1_$k.blend 2>&1 | grep -E "RITMO|MEDE|Error|line |assert" & done; wait
N=Fcl_ALL_Neutral; export BASE=trabalho/n1
P="parado:0:0:3:spine:2:$N:-0.08;parado:0:35:3:spine:2:$N:-0.08;parado:0:90:3:spine:2:$N:-0.08;parado:0:200:3:spine:2:$N:-0.08"
s(){ o=""; for t in 0 .125 .25 .375 .5 .625; do o="$o;$1:$t:$2:3:spine:2.05:$N:-0.08"; done; echo "${o:1}"; }
PX=300 PY=540 TAG=p1 ./ve.sh $PWD/trabalho/n1.png "$P" & PX=230 PY=430 TAG=a1 ./ve.sh $PWD/trabalho/n2.png "$(s andar 90)" & PX=230 PY=430 TAG=c1 ./ve.sh $PWD/trabalho/n3.png "$(s correr 90)" & wait
PX=230 PY=430 TAG=a2 ./ve.sh $PWD/trabalho/n4.png "$(s andar 10)" & PX=230 PY=430 TAG=c2 ./ve.sh $PWD/trabalho/n5.png "$(s correr 10)" & wait
