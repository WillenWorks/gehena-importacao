#!/bin/bash
# perto.sh <k> <blend> <saida.png> <regex> <quadros> <yaw1,yaw2..> <inclinacao>: fotos grandes
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid; D=trabalho/novo/perto_$$; i=0
for y in ${6//,/ }; do mkdir -p $D/$y; RES=2.6 "$B" -b --disable-autoexec $2 --python prova.py -- $1 "$(cygpath -m $PWD/$D/$y)" 0 1 "$4" $y $5 ${7:-15} 2>&1 | grep -E "Error|line " & done; wait
python - $D $3 $5 $6 <<'P'
import sys,json
from PIL import Image
D,O,N,Y=sys.argv[1:]; N=int(N); Y=Y.split(","); L=json.load(open(f"{D}/{Y[0]}/lista.json")); w,h=280,336
im=Image.new("RGB",(w*N,h*len(L)*len(Y)))
for r,(a,y) in enumerate((a,y) for a in L for y in Y):
    for q in range(N): im.paste(Image.open(f"{D}/{y}/{a}_a{q}.jpg").resize((w,h)),(q*w,r*h))
im.save(O)
P
