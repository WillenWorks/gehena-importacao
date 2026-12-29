# -*- coding: utf-8 -*-
"""Gera os dados do motor a partir do simulador: JSON, C# (Unity), C++ (rAthena) e os casos de teste.
Uso: python motor/gerar.py      Fonte: tools/simulador/classes16.py e regras.py"""
import json,re,sys,unicodedata
from pathlib import Path
AQUI=Path(__file__).resolve().parent; sys.path.insert(0,str(AQUI.parent/'tools'/'simulador'))
from classes16 import S,DESC,BASES,C,BASEP
import regras as R
def slug(s):
    s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower(); return re.sub(r'[^a-z0-9]+','_',s).strip('_')
TIPO=dict(dano='golpe',zona='area_no_chao',cura='cura',curag='cura_em_grupo',zonacura='cura_no_chao',escudo='escudo',buff='reforco_proprio',buffg='reforco_do_grupo',passiva='passiva',provoca='provocar',recuo='recuo',autocura='cura_propria',invoca='espirito',cria='criatura',guarda='criatura_guarda',acalma='acalmar',vira='virar',revive='levantar',salva='salvar',fora='a_definir')
EF=dict(dano='reforca_dano',sofre='dano_sofrido',vel='velocidade',en_s='energia_por_segundo',esq='esquiva',crit='critico',cura='reforca_cura',vida_morte='vida_por_morte',impeto='dano_por_impeto',carga='dano_por_carga',presa='dano_por_acerto_seguido',pressa='velocidade_por_acerto_seguido',males='dano_por_mal',essencia='dano_com_essencia',press='marca_dano',segunda='segunda_arma',uncao='cura_que_passa')
def valores(h):
    """cada valor e um par: nivel 1 e nivel 5"""
    o={}; par=lambda x: (float(x[0]),float(x[1])) if isinstance(x,tuple) else (float(x),float(x))
    if h['t']!='fora': o['energia'],o['recarga'],o['conjuracao']=par(h['en']),par(h['rec']),par(h['conj'])
    if 'm' in h: o['poder' if h['t'] not in('cura','curag','zonacura') else 'cura']=par(h['m'])
    if 'v' in h: o[{'escudo':'absorve','autocura':'parte_da_vida','revive':'parte_da_vida'}[h['t']]]=par(h['v'])
    for a,b in (('n','alvos'),('d','duracao'),('dot','corrosao'),('dd','corrosao_dura'),('expo','exposto'),('de','exposto_dura'),('fraco','enfraquece'),('df','enfraquece_dura'),('lento','lentidao'),('dl','lentidao_dura'),('preso','prende'),('atord','atordoa'),('suga','devolve_vida'),('fim','ganho_alvo_ferido'),('iv','intervalo')):
        if a in h: o[b]=par(h[a])
    for e,x in h.get('ef',{}).items(): o[EF[e]]=par(x)
    return {k:v for k,v in o.items() if v!=(0,0) or k=='energia'}
ARMA={'faca':('faca','Faca'),'adaga':('adaga','Adaga'),'espada':('espada_1m','Espada de uma mão'),'montante':('espada_2m','Espada de duas mãos'),'machado1':('machado_1m','Machado de uma mão'),'machado2':('machado_2m','Machado de duas mãos'),'martelo1':('martelo_1m','Martelo de uma mão'),'martelo2':('martelo_2m','Martelo de duas mãos'),'lanca1':('lanca_1m','Lança de uma mão'),'lanca2':('lanca_2m','Lança de duas mãos'),'soqueira':('soqueiras','Soqueiras'),'cajado1':('cajado_1m','Cajado de uma mão'),'cajado2':('cajado_2m','Cajado de duas mãos'),'varinha':('varinha','Varinha'),'cetro':('cetro','Cetro'),'arco':('arco','Arco')}
ATR=dict(FOR='forca',AGI='agilidade',DES='destreza',VIT='vitalidade',INT='intelecto',GRA='graca')
USA={'Espadachim':['espada','montante','machado1','martelo1','faca','lanca1','lanca2'],'Mago':['faca','adaga','cajado2','varinha'],'Clérigo':['faca','martelo1','cetro'],'Arqueiro':['faca','adaga','arco']}
MAIS={'Mercenário':['adaga'],'Ferreiro':['machado2','martelo2'],'Templário':['martelo2'],'Bruxo':['cajado1'],'Shaman':['cajado1'],'Feiticeiro':['cajado1'],'Necromante':['cajado1'],'Monge':['soqueira']}
ELE={'fogo':'Chama|Chão em Brasas|Labareda|Brasa Viva|Fogo-Fátuo','agua':'Jato de Água|Dilúvio|Afogar','terra':'Estaca de Pedra|Muro de Terra|Espinho de Pedra','vento':'Sopro|Lâmina de Ar','raio':'Tempestade','gelo':'Nevasca|Anel de Gelo',
 'sagrado':'Luz Ferina|Voz dos Antigos|Exorcismo|Martelo de Luz|Luz Revelada|Martelo da Promessa|Arma Consagrada','fantasma':'Toque Fantasma|Corte da Alma|Sussurro','trevas':'Praga|Definhar|Maldição|Mão da Cova|Chamar Espírito|Colheita|Sentença'}
ELEM={x:e for e,l in ELE.items() for x in l.split('|')}; assert set(ELEM)<=set(S),set(ELEM)-set(S)
hab=[dict(id=slug(k),nome=k,texto=DESC[k],tipo=TIPO[h['t']],elemento=ELEM.get(k,''),magica=bool(h.get('mag')),valores=valores(h)) for k,h in S.items()]
assert len({h['id'] for h in hab})==len(hab)
D=dict(versao='0.1.0',aviso='Ideias das classes: Will (WillenWorks). Nomes de habilidades, números e fórmulas: sugestões testadas em simulador, não definitivas.',
 regras=dict(atributo_inicial=5,pontos_por_nivel=5,nivel_maximo=99,nivel_primeira_classe=10,nivel_segunda_classe=40,classe_maximo=[30,40]),
 atributos=list(ATR.values()),
 armas=[dict(id=ARMA[k][0],nome=ARMA[k][1],fator=a[0],intervalo=a[1],principal=ATR[a[2]],apoio=ATR[a[3]],alcance=a[4],magica=a[5]=='mag') for k,a in R.ARMAS.items()],
 armaduras=[dict(id=k,defesa=a,resistencia=b) for k,(a,b) in R.ARMAD.items()],
 escudos=[dict(id=k,fixo=a,por_grau=b,peso_no_intervalo=c) for k,(a,b,c) in R.ESCUDO.items() if k],
 classes=[dict(id='aprendiz',nome='Aprendiz',etapa=0,base='',conceito='Como todos começam.',vida=R.VIDA['Aprendiz'],armas=['faca'],bonus=[],assinatura='',habilidades=[],caminhos=[],kit=[])]
 +[dict(id=slug(b),nome=b,etapa=1,base='aprendiz',conceito=k['conceito'],vida=R.VIDA[b],armas=[ARMA[x][0] for x in USA[b]],bonus=[ATR[x] for x in R.BONUS[b]],assinatura='',habilidades=[slug(x) for x in k['hab']],caminhos=[],kit=[]) for b,k in BASES.items()]
 +[dict(id=slug(n),nome=n,etapa=2,base=slug(k['base']),conceito=k['conceito'],vida=R.VIDA[k['base']],armas=[ARMA[x][0] for x in USA[k['base']]+MAIS.get(n,[])],bonus=[ATR[x] for x in k['bonus']],assinatura=slug(k['sig']),habilidades=[slug(x) for x in k['classe']],caminhos=[dict(arma=a,estilo=f,habilidades=[slug(x) for x in h]) for a,f,h in k['cam']],kit=[slug(x) for x in k['kit']]) for n,k in C.items()],
 habilidades=hab)
json.dump(D,open(AQUI/'dados'/'gehena_rpg.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1)
# ---- C# e C++
q=lambda s:'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'; nu=lambda x: repr(round(float(x),6))
AI={v:i for i,v in enumerate(ATR.values())}
def cs():
    o=['// Gerado por motor/gerar.py. Não edite: mude tools/simulador e gere de novo.','namespace Gehena.Motor','{','    public static partial class Catalog','    {']
    o+=['        private static WeaponInfo[] BuildWeapons() => new[]','        {']+[f"            new WeaponInfo({q(a['id'])}, {q(a['nome'])}, {nu(a['fator'])}, {nu(a['intervalo'])}, {AI[a['principal']]}, {AI[a['apoio']]}, {nu(a['alcance'])}, {str(a['magica']).lower()})," for a in D['armas']]+['        };','']
    o+=['        private static SkillInfo[] BuildSkills() => new[]','        {']+[f"            new SkillInfo({q(h['id'])}, {q(h['nome'])}, {q(h['texto'])}, {q(h['tipo'])}, {q(h['elemento'])}, {str(h['magica']).lower()}"+''.join(', '+x for x in [f"V({q(k)}, {nu(v[0])}, {nu(v[1])})" for k,v in h['valores'].items()])+'),' for h in D['habilidades']]+['        };','']
    li=lambda l:'new string[] { '+', '.join(map(q,l))+' }' if l else 'new string[0]'
    o+=['        private static ClassInfo[] BuildClasses() => new[]','        {']
    for c in D['classes']: o.append(f"            new ClassInfo({q(c['id'])}, {q(c['nome'])}, {c['etapa']}, {q(c['base'])}, {q(c['conceito'])}, {nu(c['vida'])}, {q(c['assinatura'])}, {li(c['armas'])}, new int[] {{ {', '.join(str(AI[x]) for x in c['bonus'])} }}, {li(c['habilidades'])}, {li(c['kit'])}"+''.join(f", new PathInfo({q(p['arma'])}, {q(p['estilo'])}, {li(p['habilidades'])})" for p in c['caminhos'])+'),')
    o+=['        };','    }','}','']; return '\n'.join(o)
(AQUI/'unity/com.willenworks.gehena.motor/Runtime/Catalog.Data.cs').write_text(cs(),encoding='utf8',newline='\n')
def cpp():
    o=['// Gerado por motor/gerar.py. Nao edite: mude tools/simulador e gere de novo.','#pragma once','#include <initializer_list>','namespace gehena {','struct Weapon { const char* id; double factor, interval; int main, support; double range; bool magic; };','struct Value { const char* key; double first, last; };','struct Skill { const char* id; const char* name; const char* kind; const char* element; bool magic; const Value* values; int count; };','struct Class { const char* id; int stage; const char* base; double health; const int* bonus; int bonus_count; };','',f"inline constexpr Weapon WEAPONS[] = {{"]
    o+=[f"\t{{ {q(a['id'])}, {nu(a['fator'])}, {nu(a['intervalo'])}, {AI[a['principal']]}, {AI[a['apoio']]}, {nu(a['alcance'])}, {str(a['magica']).lower()} }}," for a in D['armas']]+['};','']
    for h in D['habilidades']:
        if h['valores']: o.append(f"inline constexpr Value V_{h['id']}[] = {{ "+', '.join(f"{{ {q(k)}, {nu(v[0])}, {nu(v[1])} }}" for k,v in h['valores'].items())+' };')
    o+=['','inline constexpr Skill SKILLS[] = {']+[f"\t{{ {q(h['id'])}, {q(h['nome'])}, {q(h['tipo'])}, {q(h['elemento'])}, {str(h['magica']).lower()}, {'V_'+h['id'] if h['valores'] else 'nullptr'}, {len(h['valores'])} }}," for h in D['habilidades']]+['};','']
    for c in D['classes']:
        if c['bonus']: o.append(f"inline constexpr int B_{c['id']}[] = {{ {', '.join(str(AI[x]) for x in c['bonus'])} }};")
    o+=['','inline constexpr Class CLASSES[] = {']+[f"\t{{ {q(c['id'])}, {c['etapa']}, {q(c['base'])}, {nu(c['vida'])}, {'B_'+c['id'] if c['bonus'] else 'nullptr'}, {len(c['bonus'])} }}," for c in D['classes']]+['};','} // namespace gehena','']; return '\n'.join(o)
(AQUI/'cpp/gehena_dados.hpp').write_text(cpp(),encoding='utf8',newline='\n')
# ---- casos de teste: o C# e o C++ precisam dar o mesmo que o Python
L=[]; f=lambda x: format(float(x),'.12g')
for n,k in C.items():
    for nv in (1,9,10,25,39,40,41,60,75,99):
        x=R.ficha(nv,k['base'],n,k['meta'],k['arma'],k['armad'],k['esc']); et,c=x.et,x.c; quem='aprendiz' if et==0 else slug(k['base'] if et==1 else n)
        L.append('ficha '+' '.join([quem,str(nv),str(c),ARMA[x.arma][0],k['armad'] if et else 'leve',(k['esc'] or '-') if et else '-',str(R.refino(nv)),*[str(x.base[a]) for a in R.ATR],*map(f,(x.vida,x.en,x.en_s,x.poder,x.poder_mag,x.cura,x.df,x.res,x.iv,x.conj,x.crit))]))
        L.append('sugere '+' '.join([str(nv),*[str(k['meta'].get(a,0)) for a in R.ATR],*[str(R.distribui(k['meta'],nv)[0][a]) for a in R.ATR]]))
for nv in range(1,100,7): L.append(f'nivel {nv} {R.pontos(nv)} {R.xp_monstro(nv)} {R.xp_nivel(nv)} {f(R.mortes_nivel(nv))} {f(R.mortes_classe(1,min(30,nv)))} {f(R.mortes_classe(2,min(40,nv)))} {R.gasto(nv) if nv>5 else 0}')
for d in (-40,-30,-21,-20,-11,-10,-6,-5,0,1,3,5,8,10,11,20): L.append(f'diferenca {d} {f(R.dif(d))}')
for at,na,ag,nd in ((99,99,40,99),(5,10,99,12),(50,40,20,60),(1,1,99,99),(99,99,5,50)): L.append(f'acerto {at} {na} {ag} {nd} {f(R.p_acerto(at,na,ag,nd))}')
for df,na in ((0,1),(548,60),(1200,99),(106,60)): L.append(f'reducao {df} {na} {f(R.reduz(df,na))}')
for h in D['habilidades']:
    for a,b in h['valores'].items():
        for lv in (1,3,5): L.append(f"valor {h['id']} {a} {lv} {f(b[0]+(b[1]-b[0])*(lv-1)/4)}")
(AQUI/'testes/casos.txt').write_text('\n'.join(L)+'\n',encoding='utf8',newline='\n')
print(len(D['classes']),'classes',len(D['habilidades']),'habilidades',len(D['armas']),'armas',len(L),'casos')
