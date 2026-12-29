# olhar.sh <saida> <colunas> <M1,F2,...> <vistas>: fotografa e junta
export B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd "$(dirname "$0")"
echo $3 | tr ',' '\n' | xargs -P 6 -I{} bash -c '"$B" --background ../corpo_medio/molde_medio.blend --python prova.py -- "$W/v/{}" Cabelo_{} fem 2>&1 | grep -E "Error|line [0-9]|CAB"'
python olha.py "$W" $1 $2 $3 $4
