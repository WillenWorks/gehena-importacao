#!/bin/bash
# prova.sh <k> <blend> <pasta> <regex> [yaw] [quadros] [inclinacao] [colunas]: tiras montadas em <pasta>/tira_NN.png
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd /c/WillenWorks/Gehena-Arte/vroid; mkdir -p "$3"; O=$(cygpath -m "$(realpath "$3")"); rm -f "${3:?}"/*.jpg "${3:?}"/tira_*.png
for i in 0 1 2 3; do "$B" -b --disable-autoexec $2 --python prova.py -- $1 "$O" $i 4 "$4" ${5:-cena} ${6:-9} ${7:-12} 2>&1 | grep -E "Error|line " | head -4 & done; wait
python - "$O" ${6:-9} ${8:-2} <<'P'
import sys,json
from PIL import Image,ImageDraw,ImageFont
O,N,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=json.load(open(O+"/lista.json")); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",12); w,h=110,132; R=8
for s in range(0,len(L),C*R):
    im=Image.new("RGB",(C*(N*w+8),R*(h+15)),(20,20,20)); d=ImageDraw.Draw(im)
    for j,a in enumerate(L[s:s+C*R]):
        c,r=divmod(j,R); X=c*(N*w+8); Y=r*(h+15); d.text((X+3,Y),a,font=f,fill=(255,230,170))
        for q in range(N): im.paste(Image.open(f"{O}/{a}_a{q}.jpg").resize((w,h),Image.LANCZOS),(X+q*w,Y+15))
    im.save(f"{O}/tira_{s//(C*R):02d}.png")
print(len(L),"movimentos")
P
