# -*- coding: utf-8 -*-
"""Combate das 16 classes em passos de 0,1 s. Junta alvo parado, bando e chefe."""
import random,sys
from regras import *
from classes16 import S,C,BASEP,BASES
sys.stdout.reconfigure(encoding='utf8')
DT=.1
S.update({'Golpe Firme':dict(t='dano',m=(1.5,1.5),en=(6,6),rec=(5,5),conj=(0,0))})
ARMA_IMP={s for c in C['Cavaleiro']['cam'] for s in c[2] if S[s]['t']=='dano'}
def v(p,l): return p[0]+(p[1]-p[0])*(l-1)/4
def valor(k,q=1):
    """ordem de uso: reforcos, males, golpes do mais forte para o mais fraco"""
    h=S[k]; t=h['t']
    if t in('cura','curag','zonacura','escudo','autocura'): return (0,-h.get('m',h.get('v'))[1]*(3 if h.get('urg') else 1))
    if t in('provoca','guarda','acalma','vira','recuo'): return (1,0)
    if t in('buff','buffg','invoca','zona'): return (2,0)
    if t=='dano':
        if (h.get('expo') or h.get('fraco')) and h['m'][1]<2.2: return (3,0)
        return (4,-(h['m'][1]+(h['dot'][1]*h['dd'] if 'dot' in h else 0))*min(q,h.get('n',1))/max(.9,.3+h['conj'][1]))
    return (9,0)
def pontos_de(nome,k,et,c):
    """como os pontos de classe viram habilidade: 30 na base, 40 na segunda"""
    if et==0: return {'Golpe Firme':1}
    b=k.get('basep',BASEP[k['base']]); L={}; falta=c if et==1 else 30; ordem=sorted(b,key=lambda x:(S[x]['t'] not in('dano','cura'),list(b).index(x)))
    for volta in(1,3,5):
        for x in ordem:
            while L.get(x,0)<min(volta,b[x]) and falta>0: L[x]=L.get(x,0)+1; falta-=1
    if et==2:
        kit=[k['kit'][0]]+sorted(k['kit'][1:],key=lambda x:(S[x]['t']=='fora',valor(x,2)[0]!=4,valor(x,2)))
        falta=c
        for alvo in(1,5):
            for x in (kit[:4] if alvo==1 else kit):
                while L.get(x,0)<alvo and falta>0: L[x]=L.get(x,0)+1; falta-=1
    return L
class P:
    def __init__(s,n,nome,rng,papel=None,grupo=False,**troca):
        k={**C[nome],**troca}; s.nome=nome; s.k=k; s.f=ficha(n,k['base'],nome,k['meta'],k['arma'],k['armad'],k['esc'])
        s.L=pontos_de(nome,k,s.f.et,s.f.c); s.L.update(k.get('mais',{})); s.rng=rng; s.papel=papel or k.get('papel','dano'); s.grupo=grupo
        s.hp=s.f.vida; s.en=s.f.en; s.cd={}; s.t_acao=0; s.t_bas=0; s.buff={}; s.esc=0; s.esc_t=0; s.imp=0; s.presa=0; s.pressa=0; s.carga=0; s.vivo=True; s.dano=0; s.curado=0; s.cast=None; s.recebido=0; s.por={}; s.dots=[]; s.inv=[]; s.zd=None; s.zona=None; s.golpes=0; s.gasto_en=0; s.usos={}
        s.pas={}
        for x,q in s.L.items():
            if S[x]['t']=='passiva':
                for e,p in S[x]['ef'].items(): s.pas[e]=s.pas.get(e,0)+v(p,q)
        a=[x for x in s.L if S[x]['t'] not in('passiva','fora','revive','salva','cria') and not S[x].get('longo')]
        # barra de 8: os reforcos longos ficam fora; sobra o que mais rende
        if s.papel!='tanque': a=[x for x in a if S[x]['t']!='provoca']
        elif 'Luz da Lâmpada' in a: a.remove('Provocar')
        prot={x for x in a if S[x]['t'] not in('dano',)}|{x for x in k['kit']}|set(k.get('mais',{}))|({'Chama'} if 'carga' in s.pas else set())
        extra=sorted((x for x in a if x not in prot),key=lambda x:valor(x,3)); s.bar=[x for x in a if x in prot]+extra
        s.bar=sorted(sorted(s.bar,key=lambda x:(not(x in k['kit'] or x in k.get('mais',{}) or (x=='Chama' and 'carga' in s.pas)),valor(x)))[:k.get('barra',8)],key=valor); s.bars=[sorted(s.bar,key=lambda x:valor(x,q)) for q in range(1,9)]; s.vinc=v(S['Vínculo']['m'],5) if 'Vínculo' in s.L else 0; s.t_cria=1; s.cria_prov=0
    def soma(s,e,t): return s.pas.get(e,0)+sum(b[1].get(e,0) for b in s.buff.values() if b[0]>t)
    def tem(s,k): return s.L.get(k,0)>0
class M:
    def __init__(s,n,x,chefe=False):
        m=monstro(n); s.n=n; s.m=m; s.hp=s.max=m.vida; s.atq=m.atq; s.x=x; s.t=1.0; s.st=0; s.lento=(0,0); s.preso=0; s.expo=(0,0); s.fraco=(0,0); s.marca=(0,0); s.dotf={}; s.chefe=chefe; s.alvo=None; s.vira=0; s.calmo=0
def males(m,t): return min(5,sum((m.expo[0]>t,m.fraco[0]>t,m.lento[0]>t,m.preso>t))+sum(x>t for x in m.dotf.values()))
def dano(p,m,mult,t,h=None,k=None):
    f=p.f; mag=f.tipo=='mag' or bool(h and h.get('mag')); pw=f.poder_mag if mag else f.poder
    if not mag and p.rng.random()>p_acerto(f.acerto,f.n,m.m.agi,m.n): return 0
    b=1+p.soma('dano',t)+p.presa*p.pas.get('presa',0)+p.pas.get('essencia',0)+males(m,t)*p.pas.get('males',0)
    if p.carga and h and h['conj'][0]>=1.5 and k!='Chama': b+=p.carga*p.pas['carga']
    if k in ARMA_IMP: b+=p.imp*p.pas.get('impeto',0)
    d=pw*mult*b*(1+(m.expo[1] if m.expo[0]>t else 0)+(m.marca[1] if m.marca[0]>t else 0))
    if p.rng.random()<f.crit+p.soma('crit',t): d*=1.5
    return d*(1-reduz(m.m.df*(.8 if mag else 1),f.n))*p.rng.uniform(.95,1.05)
def bate(p,m,d,nome):
    if d<=0: return
    r=min(d,m.hp); m.hp-=d; p.dano+=r; p.por[nome]=p.por.get(nome,0)+r
def cura(p,a,x): g=min(a.f.vida-a.hp,x); a.hp+=g; p.curado+=g
def reforca(a,k,fim,ef):
    a.buff[k]=(fim,ef)
def solta(p,k,alvo,mobs,t,grupo):
    h=S[k]; q=p.L[k]; f=p.f; ty=h['t']; p.usos[k]=p.usos.get(k,0)+1
    if ty=='dano':
        mult=v(h['m'],q); al=[alvo]
        if h.get('n',1)>1: al=[m for m in mobs if m.hp>0 and m.x<=max(f.alc,1)+3 and m.vira<=t][:h['n']] or [alvo]
        if alvo.hp<=.3*alvo.max and h.get('fim'): mult*=1+h['fim']
        tot=0
        for m in al:
            d=dano(p,m,mult,t,h,k); tot+=d; bate(p,m,d,k); red=.25 if m.chefe else 1
            if d<=0: continue
            if 'atord' in h: m.st=max(m.st,t+v(h['atord'],q)*red)
            if 'preso' in h: m.preso=max(m.preso,t+v(h['preso'],q)*red)
            if 'lento' in h: m.lento=(t+h['dl'],max(v(h['lento'],q)*(.4 if m.chefe else 1),m.lento[1] if m.lento[0]>t else 0))
            if 'fraco' in h: m.fraco=(t+h['df'],max(v(h['fraco'],q)*(.5 if m.chefe else 1),m.fraco[1] if m.fraco[0]>t else 0))
            if 'expo' in h: m.expo=(t+h['de'],max(v(h['expo'],q),m.expo[1] if m.expo[0]>t else 0))
            if 'dot' in h: m.dotf[k]=t+h['dd']; p.dots=[x for x in p.dots if not(x[0] is m and x[1]==k)]+[[m,k,t+h['dd'],t+1,v(h['dot'],q)]]
            if p.pas.get('press'): m.marca=(t+6,p.pas['press'])
        if h.get('suga'): cura(p,p,tot*v(h['suga'],q)*.25)
        if k in ARMA_IMP: p.imp=0
        elif p.tem('Ímpeto'): p.imp=min(10,p.imp+1)
        if p.pas.get('presa'): p.presa=min(10,p.presa+1)
        if p.pas.get('pressa'): p.pressa=min(10,p.pressa+1)
        if p.pas.get('carga'):
            if k=='Chama': p.carga=min(5,p.carga+1)
            elif h['conj'][0]>=1.5: p.carga=0
        if p.vinc and k=='Atacar!': pass
    elif ty in('buff','buffg'):
        ef={e:v(x,q) for e,x in h['ef'].items()}
        for a in (grupo if ty=='buffg' else [p]): reforca(a,k,t+v(h['d'],q),ef)
    elif ty=='autocura': cura(p,p,p.f.vida*v(h['v'],q))
    elif ty=='escudo':
        a=p if h.get('proprio') else min(grupo,key=lambda a:a.hp/a.f.vida if a.vivo else 9)
        if a.esc_t<=t: a.esc=0
        a.esc=max(a.esc,(f.cura if not h.get('proprio') else f.cura)*v(h['v'],q)); a.esc_t=t+v(h['d'],q)
    elif ty=='recuo': alvo.x=max(alvo.x,1)+4
    elif ty=='provoca':
        for m in [m for m in mobs if m.hp>0][:h['n']]: m.alvo=p
    elif ty=='guarda':
        for m in [m for m in mobs if m.hp>0][:h['n']]: m.calmo=max(m.calmo,t+v(h['d'],q)*(.25 if m.chefe else 1))   # batem na criatura
    elif ty=='acalma':
        for m in [m for m in mobs if m.hp>0 and m.calmo<=t][:h['n']]: m.calmo=t+v(h['d'],q)*(.25 if m.chefe else 1)
    elif ty=='vira':
        o=[m for m in mobs if m.hp>0 and not m.chefe]
        if len(o)>1: max(o,key=lambda m:m.hp).vira=t+v(h['d'],q)
    elif ty=='invoca': p.inv.append([t+v(h['d'],q),v(h['m'],q),h['iv'],t+1,k])
    elif ty in('cura','curag','zonacura'):
        al=[a for a in grupo if a.vivo]; mlt=v(h['m'],q)*(1+p.pas.get('cura',0))
        if ty=='cura':
            a=min(al,key=lambda a:a.hp/a.f.vida); cura(p,a,f.cura*mlt)
            if p.pas.get('uncao'):
                o=[b for b in al if b is not a]
                if o: cura(p,min(o,key=lambda b:b.hp/b.f.vida),f.cura*mlt*p.pas['uncao'])
        elif ty=='curag': [cura(p,a,f.cura*mlt) for a in al]
        else: p.zona=[t+v(h['d'],q),f.cura*mlt,t+1]
    elif ty=='zona': p.zd=[t+v(h['d'],q),v(h['m'],q),t+1,h['n']]
def quer(p,k,alvo,mobs,t,grupo):
    h=S[k]; ty=h['t']; viv=[m for m in mobs if m.hp>0]; perto=[m for m in viv if m.x<=p.f.alc+3]; solo=not p.grupo
    menor=min(a.hp/a.f.vida for a in grupo if a.vivo)
    if ty=='dano':
        if h.get('quando')=='colado': return solo and any(m.x<=2 for m in viv)
        if 'preso' in h and h['m'][1]<1.5: return len(perto)>=3 or (solo and p.f.alc>5 and 2<alvo.x<8 and alvo.hp>.4*alvo.max)
        if h.get('abre') and k in('Investida','Mil Passos'): return alvo.x>2 or alvo.hp>.5*alvo.max
        if 'expo' in h and h['m'][1]<2 and alvo.expo[0]>t+1: return False
        if 'fraco' in h and alvo.fraco[0]>t+1: return False
        if 'dot' in h and alvo.dotf.get(k,0)>t+1: return False
        if h.get('n',1)>1 and len(perto)<2: return alvo.chefe and h['m'][1]/max(.9,.3+h['conj'][1])>1.05
        if solo and len(perto)<2 and alvo.hp<p.f.poder*.9: return False
        if h.get('fim') and not alvo.chefe and alvo.hp<p.f.poder*.8: return False
        return alvo.x<=p.f.alc or p.f.alc>5
    if ty=='buff':
        if h.get('quando')=='perigo': return p.hp<.6*p.f.vida or len(viv)>=3 or p.papel=='tanque'
        return p.buff.get(k,(0,))[0]<=t and alvo.hp>.4*alvo.max
    if ty=='buffg': return p.buff.get(k,(0,))[0]<=t and (alvo.hp>.3*alvo.max or len(viv)>1)
    if ty=='autocura': return p.hp<.6*p.f.vida
    if ty=='escudo': return (p.hp<.8*p.f.vida or len(viv)>=3) if h.get('proprio') else menor<.6
    if ty=='recuo': return alvo.x<=2 and solo
    if ty=='provoca': return p.papel=='tanque'
    if ty in('guarda','acalma'): return len(viv)>=3 or (solo and p.hp<.7*p.f.vida) or alvo.chefe
    if ty=='vira': return len(viv)>=3
    if ty=='invoca': return alvo.chefe or len(viv)>=2 or alvo.hp>.5*alvo.max
    if ty=='cura': return menor<(.45 if h.get('urg') or not p.grupo else .72)
    if ty=='curag': return p.grupo and sum(a.hp/a.f.vida<.8 for a in grupo if a.vivo)>=2
    if ty=='zonacura': return menor<.6 if not p.grupo else (sum(a.hp/a.f.vida<.9 for a in grupo if a.vivo)>=2 or menor<.7)
    if ty=='zona': return len(perto)>=2 or alvo.chefe
    return False
def passo(p,mobs,t,grupo):
    f=p.f; p.en=min(f.en,p.en+f.en_s*(1+p.soma('en_s',t))*DT); viv=[m for m in mobs if m.hp>0 and m.vira<=t] or [m for m in mobs if m.hp>0]
    for d in p.dots:
        if d[0].hp>0 and t>=d[3] and d[2]>t: bate(p,d[0],dano(p,d[0],d[4],t,S[d[1]]),d[1]+' (aos poucos)'); d[3]+=1
    if p.zd and p.zd[0]>t and t>=p.zd[2]:
        for m in viv[:p.zd[3]]: bate(p,m,dano(p,m,p.zd[1],t),'Chão em Brasas')
        p.zd[2]+=1
    if p.zona and p.zona[0]>t and t>=p.zona[2]:
        for a in grupo:
            if a.vivo: cura(p,a,p.zona[1])
        p.zona[2]+=1
    if not viv: return
    alvo=min(viv,key=lambda m:(m.x>f.alc,m.hp))
    for i in p.inv:
        if i[0]>t and t>=i[3]: bate(p,alvo,dano(p,alvo,i[1],t,S[i[4]]),i[4]); i[3]+=i[2]; alvo.dotf[i[4]]=t+1.5
    p.inv=[i for i in p.inv if i[0]>t]
    if p.vinc and t>=p.t_cria: bate(p,alvo,dano(p,alvo,p.vinc,t),'Vínculo'); p.t_cria=t+S['Vínculo']['iv']/(1+p.soma('vel',t))
    if p.cast:
        if t>=p.cast[1]: k=p.cast[0]; p.cast=None; solta(p,k,alvo,mobs,t,grupo); p.t_acao=t+.3
        return
    if t<p.t_acao: return
    vel=1+p.soma('vel',t)+p.pressa*p.pas.get('pressa',0)
    for k in p.bars[min(8,max(1,sum(m.x<=f.alc+3 for m in viv)))-1]:
        h=S[k]; q=p.L[k]
        if p.cd.get(k,0)>t or p.en<v(h['en'],q) or not quer(p,k,alvo,mobs,t,grupo): continue
        p.en-=v(h['en'],q); p.gasto_en+=v(h['en'],q); c=v(h['conj'],q)*f.conj/vel; p.cd[k]=t+c+v(h['rec'],q)
        if c>0: p.cast=(k,t+c)
        else: solta(p,k,alvo,mobs,t,grupo); p.t_acao=t+(.4 if h['t'] not in('dano','provoca') else max(.6,.9*f.iv/vel) if f.tipo=='fis' and not h.get('mag') else .9/(1+(vel-1)*.5))
        return
    if t>=p.t_bas and alvo.x<=f.alc:
        d=dano(p,alvo,1,t); bate(p,alvo,d,'Golpe comum'); p.golpes+=1
        if p.pas.get('segunda'): bate(p,alvo,dano(p,alvo,p.pas['segunda'],t),'Segunda arma')
        p.en=min(f.en,p.en+(.025*f.en if d>0 else 0)); p.t_bas=t+f.iv/vel
        if p.tem('Ímpeto'): p.imp=min(10,p.imp+1)
        if p.pas.get('presa'): p.presa=min(10,p.presa+1)
        if p.pas.get('pressa'): p.pressa=min(10,p.pressa+1)
def leva(p,m,t,x=None,mag=False):
    f=p.f; d=m.atq if x is None else x
    if x is None and p.rng.random()>max(.4,p_acerto(m.m.des,m.n,f.esq,f.n)-p.soma('esq',t)): return
    d*=(1-(m.fraco[1] if m.fraco[0]>t else 0))*(1-reduz(f.res if mag else f.df,m.n))*max(.3,1+p.soma('sofre',t))*p.rng.uniform(.9,1.1)
    if p.esc>0 and p.esc_t>t: a=min(p.esc,d); p.esc-=a; d-=a
    p.hp-=d; p.recebido+=d
    if p.hp<=0: p.vivo=False
def longos(g,m):
    for p in g:
        for k in('Bênção','Passo Ligeiro'):
            if p.tem(k): solta(p,k,m,[m],0,g)
def saida(n,nome,q=1,seg=60,seed=0,det=False,**troca):
    rng=random.Random(seed*17+n+q); p=P(n,nome,rng,grupo=True,**troca); ms=[M(n,1) for _ in range(q)]
    for m in ms: m.hp=m.max=1e12; m.chefe=q==1
    longos([p],ms[0]); t=0
    while t<seg: passo(p,ms,t,[p]); t+=DT
    return p if det else p.dano/seg
def md(f,r=6): return sum(f(i) for i in range(r))/r
def solo(n,nome,q=1,seed=0,lim=240,**troca):
    rng=random.Random(seed*7919+n*31+q); p=P(n,nome,rng,papel='dano',**troca); ms=[M(n,10+i*.7 if p.f.alc>5 else 1) for i in range(q)]; longos([p],ms[0]); t=0
    while t<lim and p.vivo and any(m.hp>0 for m in ms):
        n0=sum(m.hp>0 for m in ms); passo(p,ms,t,[p]); mt=n0-sum(m.hp>0 for m in ms)
        if mt and p.pas.get('vida_morte'): cura(p,p,mt*p.pas['vida_morte']*p.f.vida)
        batem(ms,[p],t,rng); t+=DT
    return t,1-max(0,p.hp)/p.f.vida,not p.vivo,p
def batem(ms,g,t,rng,mort=None):
    for m in ms:
        if m.hp<=0 or m.st>t: continue
        s=1-(m.lento[1] if m.lento[0]>t else 0)
        if m.x>1.05:
            if m.preso<=t and m.calmo<=t: m.x-=3*s*DT
            continue
        if m.preso>t or m.calmo>t: continue
        m.t-=DT*(1-(m.lento[1]*.3 if m.lento[0]>t else 0))
        if m.t<=0:
            m.t=m.m.iv
            if m.vira>t:
                o=[x for x in ms if x is not m and x.hp>0]
                if o: o[0].hp-=m.atq*2; g[-1].dano+=0
                continue
            if m.alvo is None or not m.alvo.vivo:
                o=[p for p in g if p.vivo]
                if not o: return
                m.alvo=g[0] if g[0].vivo else rng.choice(o)
            al=m.alvo; leva(al,m,t)
            if mort is not None and not al.vivo: mort.append(al.nome)
def bando(n,comp,q=10,seed=0,lim=240):
    rng=random.Random(seed*31337+n+q); g=[P(n,c,rng,grupo=True) for c in comp]; g[0].papel='tanque'; ms=[M(n,1) for _ in range(q)]; t=0; mort=[]; longos(g,ms[0])
    while t<lim and any(p.vivo for p in g) and any(m.hp>0 for m in ms):
        n0=sum(m.hp>0 for m in ms)
        for p in g:
            if p.vivo and (t>2 or p is g[0]): passo(p,ms,t,g)
        mt=n0-sum(m.hp>0 for m in ms); a=g[0]
        if mt and a.vivo and a.pas.get('vida_morte'): cura(a,a,mt*a.pas['vida_morte']*a.f.vida)
        batem(ms,g,t,rng,mort); t+=DT
    return t,not any(m.hp>0 for m in ms),len(mort)
def boss(n,comp,seed=0,lim=900,vida=3,forca=1):
    rng=random.Random(seed*104729+n); g=[P(n,c,rng,grupo=True) for c in comp]; b=M(n,1,chefe=True); b.hp=b.max=b.m.vida*150*vida; atq=b.m.atq*4.2*forca; area=b.m.atq*2.2*forca; t=0; prox=8; mort=0
    tq=next((p for p in g if p.papel=='tanque'),None) or max(g,key=lambda p:p.f.vida/(1-reduz(p.f.df,n))); tq.papel='tanque'; longos(g,b); b.t=1.5
    while t<lim and b.hp>0 and any(p.vivo for p in g):
        for p in g:
            if p.vivo: passo(p,[b],t,g)
        for p in g:
            if p.vivo and p.tem('Ressuscitar') and p.cd.get('Ressuscitar',0)<=t and p.en>=40:
                m=next((a for a in g if not a.vivo),None)
                if m: p.en-=40; p.cd['Ressuscitar']=t+30; p.t_acao=t+2; m.vivo=True; m.hp=m.f.vida*.6; m.buff={}
        if b.st<=t and b.calmo<=t:
            b.t-=DT*(1-(b.lento[1]*.3 if b.lento[0]>t else 0))
            if b.t<=0:
                b.t=2.0; al=tq if tq.vivo else max((p for p in g if p.vivo),key=lambda p:p.dano,default=None)
                if al:
                    s=next((p for p in g if p.vivo and p.tem('Intercessão') and p.cd.get('Intercessão',0)<=t),None)
                    if al.hp<.25*al.f.vida and s and s.en>=30: s.en-=30; s.cd['Intercessão']=t+60; al.imune=t+8
                    if getattr(al,'imune',0)<=t:
                        leva(al,b,t,atq if rng.random()<p_acerto(b.m.des*1.3,n+3,al.f.esq,n)-al.soma('esq',t) else 0.); mort+=not al.vivo
        if t>=prox:
            prox+=10
            for p in g:
                if p.vivo and rng.random()<.55: leva(p,b,t,area,mag=True); mort+=not p.vivo
        t+=DT
    return t,b.hp<=0,mort,g
def bm(n,comp,reps=10,**k):
    r=[boss(n,comp,s,**k) for s in range(reps)]; return round(sum(x[0] for x in r)/reps),round(sum(x[1] for x in r)/reps,2),round(sum(x[2] for x in r)/reps,1)
def bd(n,comp,q,reps=6):
    r=[bando(n,comp,q,s) for s in range(reps)]; return round(sum(x[0] for x in r)/reps),round(sum(x[1] for x in r)/reps,2),round(sum(x[2] for x in r)/reps,1)
def ehp(f): return f.vida/(1-reduz(f.df,f.n))
def caca(n,nome,reps=10):
    """monstros por minuto cacando so: luta + 4 s de caminhada + descanso"""
    r=[solo(n,nome,1,s) for s in range(reps)]; T=sum(x[0] for x in r)/reps; V=max(0,sum(x[1] for x in r)/reps); E=sum(x[3].f.en-x[3].en for x in r)/reps; f=r[0][3].f; p=r[0][3]
    reg=.004*(T+4)
    if p.tem('Cura') and V>reg:
        g=(V-reg)*f.vida/(f.cura*v(S['Cura']['m'],p.L['Cura'])*(1+p.pas.get('cura',0))); E+=g*v(S['Cura']['en'],p.L['Cura']); V=reg
    desc=max(max(0,V-reg)/.04,max(0,E-f.en_s*4)/(f.en*.05)); return 60/(T+4+desc),T,V
if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 99
    for n,k in C.items():
        p=saida(N,n,1,60,0,det=True); f=p.f; q=saida(N,n,6,60,0,det=True); s=[solo(N,n,1,i) for i in range(12)]; w=[solo(N,n,3,i) for i in range(8)]
        print(f"{n:12s} um {md(lambda i:saida(N,n,1,60,i)):5.0f} seis {md(lambda i:saida(N,n,6,60,i),3):5.0f} | vida {f.vida:5.0f} efetiva {ehp(f):5.0f} golpes/s {1/f.iv:.2f} real {p.golpes/60:.2f} FOR{f.a['FOR']} AGI{f.a['AGI']} DES{f.a['DES']} VIT{f.a['VIT']} INT{f.a['INT']} GRA{f.a['GRA']} | solo {sum(x[0] for x in s)/12:4.1f}s perde {sum(x[1] for x in s)/12:.2f} | 3 mobs {sum(x[0] for x in w)/8:4.1f}s perde {sum(x[1] for x in w)/8:.2f} m{sum(x[2] for x in w)/8:.1f} en {p.gasto_en/60:.0f}/s")
        if '-v' in sys.argv: print('    barra',p.bar); print('    um',{a:round(b/p.dano*100) for a,b in sorted(p.por.items(),key=lambda x:-x[1])}); print('    seis',{a:round(b/q.dano*100) for a,b in sorted(q.por.items(),key=lambda x:-x[1])})
