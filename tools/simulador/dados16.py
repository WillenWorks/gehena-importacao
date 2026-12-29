from sim16 import *
import json,sys
NS=[10,20,30,40,50,60,70,80,90,99]
parte=sys.argv[1]; D={}
if parte.startswith('ev'):
    quais=list(C)[int(parte[2])::4]
    for x in quais:
        rit={n:caca(n,x,8)[0] for n in range(1,100,4)}; h=0; mc={}
        for n in range(1,99):
            k=max(a for a in rit if a<=n); h+=mortes_nivel(n)/rit[k]/60
            if n+1 in(10,40,70,99): mc[n+1]=round(h,1)
        rows=[]
        for n in NS:
            p=P(n,x,random.Random(1)); f=p.f; r=caca(n,x,12)
            rows.append(dict(n=n,et=f.et,c=f.c,a=f.a,vida=round(f.vida),ehp=round(ehp(f)),poder=round(max(f.poder,f.poder_mag)),cura=round(f.cura),en=round(f.en),gps=round(1/f.iv,2),um=round(md(lambda i:saida(n,x,1,60,i),5)),seis=round(md(lambda i:saida(n,x,6,60,i),3)),kmin=round(r[0],1),ttk=round(r[1],1),perde=round(r[2],3)))
        w=[solo(99,x,3,i) for i in range(12)]; p=saida(99,x,1,60,0,det=True); q=saida(99,x,6,60,0,det=True)
        D[x]=dict(rows=rows,marcos=mc,tres=[round(sum(z[0] for z in w)/12,1),round(sum(z[1] for z in w)/12,2),round(sum(z[2] for z in w)/12,2)],barra=p.bar,fatia1={a:round(b/p.dano*100) for a,b in sorted(p.por.items(),key=lambda z:-z[1])[:5]},fatia6={a:round(b/q.dano*100) for a,b in sorted(q.por.items(),key=lambda z:-z[1])[:5]})
if parte=='cam':
    def mede(x,**t):
        t.setdefault('kit',C[x]['kit']); f=P(99,x,random.Random(1),**t).f
        return dict(um=round(md(lambda i:saida(99,x,1,60,i,**t))),seis=round(md(lambda i:saida(99,x,6,60,i,**t),4)),ehp=round(ehp(f)),gps=round(1/f.iv,2),a=f.a)
    cb=['Ímpeto','Ordem de Ataque','Mestre de Armas','Romper','Estandarte']
    D['Cavaleiro']={'Espada e escudo pesado':mede('Cavaleiro',arma='espada',esc='pesado',kit=cb[:5]+['Contragolpe','Meia-Lua','Montaria']),'Espada de duas mãos':mede('Cavaleiro'),'Lança e escudo':mede('Cavaleiro',arma='lanca1',esc='pesado',meta=dict(FOR=90,VIT=86),kit=cb+['Muralha de Lanças','Fileira','Montaria']),'Lança de duas mãos':mede('Cavaleiro',arma='lanca2',meta=dict(FOR=90,VIT=86),kit=cb+['Justa','Atropelar','Montaria'])}
    tb=['Pavio','Luz da Lâmpada','Vigília','Juramento','Mão que Levanta']
    at=dict(FOR=90,VIT=60,GRA=62)
    D['Templário']={'Espada e escudo':mede('Templário',arma='espada',kit=tb+['Postura de Escudo','Pancada de Escudo','Lançar Escudo']),'Martelo e escudo':mede('Templário'),'Martelo de duas mãos':mede('Templário',arma='martelo2',esc='',meta=at,kit=['Pavio','Luz da Lâmpada','Vigília','Juramento','Arma Consagrada','Mão que Levanta','Martelo da Promessa','Roda de Ferro'])}
    mb=['Contrato','Duas Armas','Sangue-Frio','Lâmina Envenenada','Poeira nos Olhos','Passo de Lado']
    D['Mercenário']={'Duas adagas':mede('Mercenário'),'Duas espadas':mede('Mercenário',arma='espada'),'Uma lâmina e a mão livre':mede('Mercenário',kit=['Contrato','Sangue-Frio','Lâmina Envenenada','Poeira nos Olhos','Passo de Lado','Faca de Arremesso','Ponto Cego','Punhado de Facas'])}
    fb=['Têmpera','Bigorna de Campo','Amassar Armadura','Brasa Viva','Forjar','Obra-Prima']
    D['Ferreiro']={'Machado de duas mãos':mede('Ferreiro'),'Martelo de duas mãos':mede('Ferreiro',arma='martelo2',kit=fb+['Malhar','Tremor']),'Machado e escudo leve':mede('Ferreiro',arma='machado1',esc='leve'),'Martelo e escudo leve':mede('Ferreiro',arma='martelo1',esc='leve',kit=fb+['Malhar','Tremor'])}
    D['Monge']={'Soqueiras':mede('Monge'),'Martelo':mede('Monge',arma='martelo1',meta=dict(FOR=90,GRA=62,VIT=60),kit=['Resolução','Punho Aceso','Corpo de Rocha','Palma Aberta','Mil Passos','Fôlego Curto','Sino','Queda do Martelo'])}
    D['Bruxo']={'Cajado de duas mãos':mede('Bruxo'),'Cajado de uma mão e escudo leve':mede('Bruxo',arma='cajado1',esc='leve')}
    # multiclasse
    esp=dict(arma='espada'); K5=C['Cavaleiro']['kit']
    base=mede('Cavaleiro',arma='espada',kit=cb+['Contragolpe','Meia-Lua','Montaria'])
    D['multi']={'cav espada sem escudo':base,'cav duas armas 3':mede('Cavaleiro',arma='espada',kit=cb+['Contragolpe','Meia-Lua','Montaria'],mais={'Duas Armas':3}),'cav duas armas 5':mede('Cavaleiro',arma='espada',kit=cb+['Contragolpe','Meia-Lua','Montaria'],mais={'Duas Armas':5}),
     'bruxo':mede('Bruxo'),'bruxo pacto 3':mede('Bruxo',mais={'Pacto Sombrio':3}),'bruxo pacto 5':mede('Bruxo',mais={'Pacto Sombrio':5})}
    # essencia
    D['ess']={'com':mede('Caçador'),'sem':mede('Caçador',mais={'Essência':1})}
    t=dict(S['Essência']['ef']); S['Essência']['ef']={}; D['ess']['sem']=mede('Caçador'); S['Essência']['ef']=t
if parte=='grupo':
    for i in('cura','frente','quinto','bando','bando5'): D[i]=json.load(open(f'g_{i}.json',encoding='utf8'))
if parte=='exp':
    N=80; so={x:caca(N,x,10)[0] for x in C}
    for comp in (['Templário','Sacerdote'],['Cavaleiro','Atirador'],['Templário','Bruxo'],['Templário','Sacerdote','Bruxo'],['Cavaleiro','Druida','Armadilheiro'],['Templário','Sacerdote','Mercenário','Bruxo','Atirador'],['Cavaleiro','Oráculo','Feiticeiro','Shaman','Domador']):
        mel=None
        for q in(3,5,8,12,16,20):
            r=bd(N,comp,q,5)
            if r[1]>=.9 and r[2]<.3:
                g=q*60/(r[0]+12)*(1+.25*(len(comp)-1))/len(comp)
                if mel is None or g>mel[2]: mel=(q,r[0],g)
        if mel: D['+'.join(comp)]=[mel[0],mel[1],round(mel[2]/(sum(so[x] for x in comp)/len(comp)),2)]
json.dump(D,open(f'd_{parte}.json','w',encoding='utf8'),ensure_ascii=False); print(parte,'ok')
if parte in('cam','exp'): print(json.dumps(D,ensure_ascii=False,indent=0))
