#!/bin/bash
S=$HOME/AppData/Local/Temp/claude/s/384253256383/scratchpad; cd "$(dirname "$0")"; rm -rf $S/portes
timeout 60 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background corpo_base.blend --python portes.py -- "$(cygpath -w $S/portes)" 2>&1 | grep -E "Error|line [0-9]"
python - "$(cygpath -w $S/portes)" <<'P'
import sys; from PIL import Image
F=sys.argv[1]; im=Image.new('RGB',(1920,1920+640)); g=lambda n,s: Image.open(f'{F}/{n}.png').convert('RGB').resize((s,s),Image.LANCZOS)
for i in range(4):
    for r,v in enumerate(('frente','lado','pixel','corre')): im.paste(g(f'b{i}_{v}',480),(i*480,r*480))
for i in range(12): im.paste(g(f'f{i}',320),((i%6)*320,1920+(i//6)*320))
im.crop((0,0,1920,1920)).save('portes.png'); im.crop((0,1920,1920,2560)).save('expressoes.png')
P
