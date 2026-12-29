# -*- coding: utf-8 -*-
"""Converte monstros (mob_db.yml) e os pontos onde nascem (scripts de NPC) do rAthena para o Gehena.
Uso: python monstros.py MOB_DB PASTA_DE_NPC DESTINO
  MOB_DB        por exemplo db/db_ao/mob_db_ao.yml
  PASTA_DE_NPC  por exemplo npc/custom/armagedon (lê todos os .txt)
  DESTINO       pasta content do Gehena; grava em monstros/ e povoamento/. Converta os mapas antes: só povoa mapa que existe lá.
Precisa de PyYAML. A vida e o ataque não vêm: no Gehena eles saem do nível, pelas fórmulas."""
import random,re,sys
from collections import defaultdict
from pathlib import Path
import yaml
from mapas import ident
FAM={'Demon':'caido','Undead':'sombra','Insect':'praga','Formless':'barro','Dragon':'fera','Angel':'caido','Demihuman':'sombra'}
ELE={'Fire':'fogo','Water':'agua','Earth':'terra','Wind':'raio','Poison':'natureza','Holy':'luz','Dark':'trevas','Undead':'trevas','Ghost':'psiquico'}
CORPO={'Small':.35,'Medium':.5,'Large':.9}
AGRESSIVO={'04','05','08','09','13','19','20','21','26','27','4','5','8','9'}       # Ai do rAthena que ataca quem chega perto
NIVEL=60                                                                         # maior nível que o Gehena aceita hoje
RAIO=20                                                                          # maior raio que o Gehena aceita
def ligado(l):
    """chao que se alcanca andando a partir da entrada"""
    z=next(i for i,a in enumerate(l) if 'S' in a); f=[(l[z].index('S'),z)]; v=set(f)
    while f:
        x,z=f.pop()
        for c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if c not in v and 0<=c[1]<len(l) and 0<=c[0]<len(l[0]) and l[c[1]][c[0]] in '.S': v.add(c); f.append(c)
    return sorted(v)
def main():
    if len(sys.argv)!=4: sys.exit(__doc__)
    d=Path(sys.argv[3]); (d/'monstros').mkdir(parents=True,exist_ok=True); (d/'povoamento').mkdir(exist_ok=True); ids={}; altos=0
    for m in yaml.safe_load(Path(sys.argv[1]).read_text(encoding='utf8'))['Body']:
        i=ident(m['AegisName']); ids[m['Id']]=i; n=int(m.get('Level',1)); altos+=n>NIVEL; e=ELE.get(m.get('Element','Neutral'),'neutro')
        q=dict(id=i,nome=m.get('Name',i),nivel=min(n,NIVEL),familia=FAM.get(m.get('Race'),'fera'),comportamento='agressivo' if str(m.get('Ai','')) in AGRESSIVO else 'passivo',corpo=CORPO.get(m.get('Size'),.35))
        if e!='neutro': q['elemento']=e
        q['fonte']=f"Armagedon, {Path(sys.argv[1]).name}, id {m['Id']}"+(f', nível original {n}' if n>NIVEL else '')
        (d/'monstros'/f'{i}.yaml').write_text(yaml.safe_dump(q,allow_unicode=True,sort_keys=False),encoding='utf8',newline='\n')
    pov=defaultdict(list); sem=set()
    for arq in sorted(Path(sys.argv[2]).rglob('*.txt')):
        for l in arq.read_text(encoding='utf8',errors='replace').splitlines():
            r=re.match(r'^([a-z0-9_@-]+),(\d+),(\d+)(?:,(\d+),(\d+))?\t(?:boss_)?monster\t[^\t]*\t(\d+),(\d+)(?:,(\d+))?',l)
            if not r or int(r[6]) not in ids: continue
            mapa=ident(r[1]); f=d/'mapas'/f'{mapa}.txt'
            if not f.exists(): sem.add(r[1]); continue
            pov[mapa].append((ids[int(r[6])],int(r[2]),int(r[3]),int(r[4] or 0),int(r[5] or 0),int(r[7]),int(r[8] or 5000)))
    tot=0
    for mapa,g in pov.items():
        linhas=(d/'mapas'/f'{mapa}.txt').read_text(encoding='utf8').split('---\n')[1].split()[::-1]; chao=ligado(linhas); rng=random.Random(mapa); o=['# Convertido dos scripts do rAthena por motor/conversores/monstros.py.']
        for nome,x,y,xs,ys,q,volta in g:
            todo=not(x or y); area=chao if todo else [c for c in chao if abs(c[0]-x)<=xs and abs(c[1]-y)<=ys] or [min(chao,key=lambda c:(c[0]-x)**2+(c[1]-y)**2)]
            raio=RAIO if todo else min(RAIO,max(xs,ys,1)); grupos=-(-q//10) if todo or max(xs,ys)>RAIO else -(-q//50)      # area grande vira varios pontos espalhados
            for i in range(grupos):
                cx,cz=rng.choice(area); n=q//grupos+(i<q%grupos); o.append(f'- {{ monstro: {nome}, x: {cx+.5}, z: {cz+.5}, raio: {raio}, quantos: {n}, volta_em: {min(3600,max(5,volta/1000)):g} }}'); tot+=n
        (d/'povoamento'/f'{mapa}.yaml').write_text('\n'.join(o)+'\n',encoding='utf8',newline='\n')
    print(len(ids),'monstros,',altos,'acima do nível',NIVEL,'(rebaixados);',tot,'nascem em',len(pov),'mapas'+(f'; mapas que faltam: {", ".join(sorted(sem))}' if sem else ''))
if __name__=='__main__': main()
