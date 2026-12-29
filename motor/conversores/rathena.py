# -*- coding: utf-8 -*-
"""Transforma uma classe do motor em rascunho de dados para o rAthena.
Uso: python rathena.py CLASSE JOB PRIMEIRO_ID DESTINO [PREFIXO]
  CLASSE       id em dados/gehena_rpg.json, por exemplo cavaleiro
  JOB          nome do Job no servidor, já registrado (por exemplo Comandante)
  PRIMEIRO_ID  primeiro número de habilidade livre (no Armagedon, acima de 7214 e abaixo de MAX_SKILL, 8192)
  DESTINO      pasta onde gravar skill_db.yml, skill_tree.yml e o .hpp
  PREFIXO      começo do nome das habilidades; GEH_ se não disser
Os YAML entram por Footer/Imports. O .hpp precisa dos três arquivos de motor/cpp ao lado e de uma linha em create_skill().
O que sai: ids, custo, recarga, conjuração, alcance, área, elemento, arma, árvore e porcentagem de dano dos golpes.
O que NÃO sai: reforços, curas, invocações e estados. Cada um pede um status ou um SkillImpl próprio."""
import json,sys
from pathlib import Path
ELE=dict(fogo='Fire',agua='Water',terra='Earth',vento='Wind',raio='Wind',gelo='Water',sagrado='Holy',fantasma='Ghost',trevas='Dark')
ARMA={'espada_1m':'1hSword','espada_2m':'2hSword','machado_1m':'1hAxe','machado_2m':'2hAxe','martelo_1m':'Mace','martelo_2m':'2hMace','lanca_1m':'1hSpear','lanca_2m':'2hSpear','soqueiras':'Knuckle','cajado_1m':'Staff','cajado_2m':'2hStaff','varinha':'Staff','cetro':'Mace','arco':'Bow','faca':'Dagger','adaga':'Dagger'}
CHAO={'area_no_chao','cura_no_chao'}; ALIADO={'cura','escudo','levantar','salvar'}
def niveis(chave,campo,v,esc=1,rec='    '):
    x=[round((v[0]+(v[1]-v[0])*i/4)*esc) for i in range(5)]
    if x[0]==x[4]: return [f'{rec}{chave}: {x[0]}'] if x[0] else []
    return [f'{rec}{chave}:']+[l for i,a in enumerate(x) for l in (f'{rec}  - Level: {i+1}',f'{rec}    {campo}: {a}')]
def armas_do(c,s):
    for p in c['caminhos']:
        if s in p['habilidades']:
            t=p['arma'].lower(); q=[ARMA[k] for k,w in (('espada_1m','espada e'),('espada_2m','espada de duas'),('lanca_1m','lança e'),('lanca_2m','lança de duas'),('martelo_1m','martelo e'),('martelo_2m','martelo de duas'),('soqueiras','soqueira'),('arco','arco')) if w in t]
            if t=='machados': q=['1hAxe','2hAxe']
            if t in('martelos','martelo'): q=['Mace','2hMace']
            return q
    return []
def main():
    if len(sys.argv) not in(5,6): sys.exit(__doc__)
    cid,job,ini,dest=sys.argv[1],sys.argv[2],int(sys.argv[3]),Path(sys.argv[4]); pre=sys.argv[5] if len(sys.argv)==6 else 'GEH_'; D=json.loads((Path(__file__).resolve().parent.parent/'dados'/'gehena_rpg.json').read_text(encoding='utf8'))
    c=next((x for x in D['classes'] if x['id']==cid),None); H={h['id']:h for h in D['habilidades']}; W={w['id']:w for w in D['armas']}
    if not c or c['etapa']==0: sys.exit(f'classe {cid} não existe; use uma destas: '+', '.join(x['id'] for x in D['classes'][1:]))
    todas=([c['assinatura']] if c['assinatura'] else [])+c['habilidades']+[s for p in c['caminhos'] for s in p['habilidades']]; nome=lambda s:pre+s.upper(); mago=c['id']=='mago' or c['base']=='mago'; longe=mago or 'arco' in c['armas']
    db=['Header:','  Type: SKILL_DB','  Version: 4','','Body:']; arv=['Header:','  Type: SKILL_TREE_DB','  Version: 1','','Body:',f'  - Job: {job}','    Tree:']; golpes=[]
    for i,s in enumerate(todas):
        h=H[s]; v=h['valores']; t=h['tipo']; mag=mago or h['magica']; n=int(v.get('alvos',[1,1])[1]); golpe=t=='golpe'
        alvo='Passive' if t in('passiva','criatura') else 'Ground' if t in CHAO else 'Support' if t in ALIADO else 'Attack' if golpe else 'Self'
        o=[f'  - Id: {ini+i}',f'    Name: {nome(s)}',f"    Description: {h['nome']}",'    MaxLevel: 5',f"    Type: {('Magic' if mag else 'Weapon') if golpe or t=='area_no_chao' else 'None'}"]
        if alvo!='Passive':
            o+=[f'    TargetType: {alvo}',f"    Range: {0 if alvo=='Self' else 9 if longe or mag or alvo=='Support' else 1}",'    Hit: Single','    HitCount: 1']
            if golpe or t=='area_no_chao': o.append(f"    Element: {ELE.get(h['elemento'],'Weapon' if not mag else 'Neutral')}")
            if n>1 or t in CHAO: o.append('    SplashArea: 2')
            if golpe and n>1: o+=['    DamageFlags:','      Splash: true']
            elif not golpe and t!='area_no_chao': o+=['    DamageFlags:','      NoDamage: true']
            for a,b in (('conjuracao','CastTime'),('duracao','Duration1'),('recarga','Cooldown')): o+=niveis(b,'Time',v[a],1000) if a in v else []
            r=niveis('SpCost','Amount',v.get('energia',[0,0]),1,'      '); w=armas_do(c,s)
            if w: r+=['      Weapon:']+[f'        {x}: true' for x in w]
            if r: o+=['    Requires:']+r
        db+=o; arv+=[f'      - Name: {nome(s)}','        MaxLevel: 5']
        if golpe: golpes.append((s,ini+i,n>1))
    dest.mkdir(parents=True,exist_ok=True); g=lambda f,l:(dest/f).write_text('\n'.join(l)+'\n',encoding='utf8',newline='\n')
    g('skill_db.yml',['# Rascunho gerado por motor/conversores/rathena.py. Confira antes de usar.']+db); g('skill_tree.yml',['# Rascunho gerado por motor/conversores/rathena.py. Confira antes de usar.']+arv)
    g(f'gehena_{cid}_skills.hpp',['// Rascunho gerado por motor/conversores/rathena.py.','#pragma once','#include "gehena_rathena.hpp"','','namespace gehena::ro {']
     +[f'constexpr uint16 {nome(s)} = {ini+i};' for i,s in enumerate(todas)]
     +['',f'// Em create_skill(): if( auto s = gehena::ro::create_{cid}( skill_id ) ) return s;',f'inline std::unique_ptr<const SkillImpl> create_{cid}( uint16 id ){{','\tswitch( id ){']
     +[f'\t\tcase {nome(s)}: return std::make_unique<Strike<{"SkillImplRecursiveDamageSplash" if a else "WeaponSkillImpl" if not (mago or H[s]["magica"]) else "SkillImplRecursiveDamageSplash"}>>( id, "{s}" );' for s,k,a in golpes]+['\t\tdefault: return nullptr;','\t}','}','} // namespace gehena::ro'])
    print(f"{c['nome']}: {len(todas)} habilidades, ids {ini} a {ini+len(todas)-1}; {len(golpes)} golpes com dano pronto; {sum(H[s]['tipo']=='a_definir' for s in todas)} ainda por definir")
if __name__=='__main__': main()
