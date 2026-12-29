#!/bin/bash
# mede.sh <blend> <saida.npz>: mede os 169 movimentos em 3 partes ao mesmo tempo e junta
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; cd /c/WillenWorks/Gehena-Arte/vroid
for i in 0 1 2; do "$B" -b --disable-autoexec $1 --python mede_mov.py -- $2.$i.npz $i 3 2>&1 | grep -E "Error|line " & done; wait
"$PY" -c "
import numpy as np,sys,os
a=[np.load(f'$2.{i}.npz') for i in (0,1,2)]; d={k:x[k] for x in a for k in x.files}; [x.close() for x in a]; np.savez('$2',**d); [os.remove(f'$2.{i}.npz') for i in (0,1,2)]"
