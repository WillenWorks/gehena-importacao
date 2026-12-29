from sim16 import *
import json,sys
N=99
R={}
which=sys.argv[1]
if which=='cura':
    for forca in(1,1.3):
        for x in ['Sacerdote','Druida','Monge','Oráculo','Shaman','Cavaleiro']:
            R[f'{x}|{forca}']=bm(N,['Templário',x,'Mercenário','Bruxo','Atirador'],12,forca=forca)
if which=='frente':
    for x in ['Templário','Cavaleiro','Ferreiro','Monge','Mercenário']:
        for forca in (1,1.3): R[f'{x}|{forca}']=bm(N,[x,'Sacerdote','Feiticeiro','Bruxo','Atirador'],12,forca=forca)
if which=='quinto':   # quinta vaga: o que cada classe acrescenta ao mesmo grupo
    for x in C: R[x]=bm(N,['Templário','Sacerdote','Cavaleiro','Atirador',x],10)
if which=='bando':
    for x in ['Templário','Cavaleiro','Ferreiro','Mercenário','Monge']:
        com=0
        for q in (4,6,8,10,12,14,16,18,20):
            r=bd(N,[x,'Sacerdote'],q,5)
            if r[1]>=.8 and r[2]<.3: com=q
        R[x+'+Sacerdote']=com
if which=='bando5':
    for comp in (['Templário','Sacerdote','Bruxo','Armadilheiro','Shaman'],['Templário','Sacerdote','Feiticeiro','Atirador','Mercenário'],['Cavaleiro','Druida','Bruxo','Domador','Oráculo'],['Ferreiro','Monge','Necromante','Caçador','Shaman']):
        R['+'.join(comp)]={q:bd(N,comp,q,5) for q in(8,12,16,20)}
for k,x in R.items(): print(k,x)
json.dump(R,open(f'g_{which}.json','w',encoding='utf8'),ensure_ascii=False)
