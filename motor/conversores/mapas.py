# -*- coding: utf-8 -*-
"""Converte mapas do rAthena (map_cache.dat ou um .dat por mapa) para o formato de mapa do Gehena.
Uso: python mapas.py ORIGEM DESTINO [nome ...]
  ORIGEM   um arquivo .dat ou uma pasta com vários (StreamingAssets/MapCache do client, ou db/import do servidor)
  DESTINO  pasta onde gravar os .txt (content/mapas do Gehena)
  nome     só estes mapas; sem nomes, todos
Célula do rAthena: 0, 2, 4, 6 chão; 3 água rasa (anda); 1 parede; 5 vão (não anda, mas a flecha passa)."""
import re,struct,sys,zlib
from collections import deque
from pathlib import Path
LADO=1024                                         # maior lado que o Gehena aceita
def le(arq):
    b=arq.read_bytes(); n=struct.unpack_from('<H',b,4)[0]; p=8
    for _ in range(n):
        nome,x,y,t=struct.unpack_from('<12shhi',b,p); p+=20
        yield nome.split(b'\0')[0].decode('ascii').split('.')[0].lower(),x,y,zlib.decompress(b[p:p+t]); p+=t
def ident(s):
    s=re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_'); return s if len(s)>2 and s[0].isalpha() else 'mapa_'+s
def entrada(g,x,y):
    """celula de chao mais perto do centro da maior regiao ligada, com chao em volta"""
    visto=bytearray(x*y); maior=[]
    for i in range(x*y):
        if g[i] or visto[i]: continue
        reg=[]; f=deque([i]); visto[i]=1
        while f:
            c=f.popleft(); reg.append(c); cx=c%x
            for v,ok in ((c-1,cx>0),(c+1,cx<x-1),(c-x,c>=x),(c+x,c<x*(y-1))):
                if ok and not g[v] and not visto[v]: visto[v]=1; f.append(v)
        if len(reg)>len(maior): maior=reg
    if not maior: return None,0
    mx=sum(c%x for c in maior)/len(maior); my=sum(c//x for c in maior)/len(maior); livre=lambda c: all(0<=c%x+a<x and 0<=c//x+b<y and not g[c+a+b*x] for a in(-1,0,1) for b in(-1,0,1))
    return min(maior,key=lambda c:(not livre(c),(c%x-mx)**2+(c//x-my)**2)),len(maior)
def converte(nome,x,y,cel):
    g=[c in(1,5) for c in cel]; e,area=entrada(g,x,y)
    if e is None: return None,0
    t=[('#' if c==1 else '~' if c==5 else '.') for c in cel]; t[e]='S'
    linhas=[''.join(t[l*x:(l+1)*x]) for l in range(y-1,-1,-1)]                    # a primeira linha do desenho e o norte
    return f'# Convertido do map_cache do rAthena por motor/conversores/mapas.py.\nid: {ident(nome)}\nnome: {nome}\ncelula: 1\n---\n'+'\n'.join(linhas)+'\n',area
def main():
    if len(sys.argv)<3: sys.exit(__doc__)
    o,d=Path(sys.argv[1]),Path(sys.argv[2]); so={s.lower() for s in sys.argv[3:]}; d.mkdir(parents=True,exist_ok=True); feitos=set(); fora=[]
    for arq in ([o] if o.is_file() else sorted(o.glob('*.dat'))):
        for nome,x,y,cel in le(arq):
            if (so and nome not in so) or nome in feitos: continue
            if len(cel)!=x*y or max(x,y)>LADO: fora.append(f'{nome} ({x}x{y})'); continue
            txt,area=converte(nome,x,y,cel)
            if not txt: fora.append(f'{nome} (sem chão)'); continue
            (d/f'{ident(nome)}.txt').write_text(txt,encoding='utf8',newline='\n'); feitos.add(nome); print(f'{nome:12s} {x:4d} x {y:<4d} {area*100//(x*y):3d}% de chão ligado')
    print(len(feitos),'mapas convertidos'+(f'; de fora: {", ".join(fora)}' if fora else ''))
if __name__=='__main__': main()
