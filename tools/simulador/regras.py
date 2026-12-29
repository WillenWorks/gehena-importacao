"""Sistema novo (proposta de 28/12/2026): atributos, formulas, classes e habilidades. Nao usa nada do jogo atual."""
ATR=('FOR','AGI','DES','VIT','INT','GRA')
BASE=5; PTS=5
def custo(x): return 1+x//20                      # subir de x para x+1
def gasto(x): return sum(custo(i) for i in range(BASE,x))
def pontos(n): return PTS*(n-1)
def distribui(meta,n):
    """caminha na direcao da meta: compra sempre o atributo mais atrasado em relacao a ela"""
    a={k:BASE for k in ATR}; p=pontos(n)
    while True:
        c=[(((a[k]-BASE)/(meta[k]-BASE)),-meta[k],k) for k in meta if a[k]<min(99,meta[k]) and custo(a[k])<=p]
        if not c: break
        k=min(c)[2]; p-=custo(a[k]); a[k]+=1
    return a,p
# ---- experiencia
def xp_monstro(n): return 5*n+10
def mortes_nivel(n): return 5+1.6*n**1.5          # monstros do proprio nivel para subir de n para n+1
def xp_nivel(n): return round(xp_monstro(n)*mortes_nivel(n))
def dif(d):                                       # d = nivel do monstro - nivel da pessoa
    if d>10: return .6
    if d>0: return 1+.04*min(d,5)
    if d>=-5: return 1
    if d>=-10: return .8
    if d>=-20: return .4
    if d>=-30: return .15
    return .05
C1,C2=30,40
def mortes_classe(etapa,c): return 3.3*c**1.5 if etapa==1 else 13.9*c**1.5
def classe_no_nivel(n):
    """(etapa, nivel de classe) de quem caca monstros do proprio nivel"""
    if n<10: return 0,n
    et,c,ac=1,1,0.
    for l in range(10,n):
        ac+=mortes_nivel(l)
        while True:
            if et==1 and c==C1: et,c=2,1; continue
            if et==2 and c==C2: break
            q=mortes_classe(et,c)
            if ac<q: break
            ac-=q; c+=1
    if et==1 and c==C1: et,c=2,1
    return et,c
# ---- ficha
VIDA={'Aprendiz':10,'Espadachim':14,'Clérigo':12,'Arqueiro':10.5,'Mago':8.5}
ARMAS={ # nome:(fator do ataque, intervalo, principal, apoio, alcance, tipo)
 'faca':(1.0,1.2,'FOR','DES',1,'fis'),'adaga':(1.05,1.05,'FOR','AGI',1,'fis'),'espada':(1.15,1.2,'FOR','AGI',1,'fis'),'montante':(1.45,1.5,'FOR','AGI',1,'fis'),
 'machado1':(1.17,1.35,'FOR','VIT',1,'fis'),'machado2':(1.75,1.75,'FOR','VIT',1,'fis'),'martelo1':(1.15,1.35,'FOR','GRA',1,'fis'),'martelo2':(1.7,1.7,'FOR','GRA',1,'fis'),
 'lanca1':(1.12,1.25,'FOR','VIT',2,'fis'),'lanca2':(1.65,1.75,'FOR','VIT',2.5,'fis'),'soqueira':(1.0,.95,'FOR','AGI',1,'fis'),
 'cajado2':(1.65,1.6,'INT','GRA',9,'mag'),'cajado1':(1.4,1.4,'INT','GRA',9,'mag'),'varinha':(1.15,1.2,'INT','AGI',9,'mag'),'cetro':(1.3,1.4,'GRA','INT',8,'mag'),
 'arco':(1.15,1.3,'DES','AGI',10,'fis')}
ESCUDO={'':(0,0,1),'leve':(5,1,1.03),'pesado':(10,2,1.06)}  # defesa fixa, defesa por faixa de nivel, peso no intervalo
ARMAD={'pesada':(7,2),'media':(4,3),'leve':(2.5,4)}
BONUS={ # +1 a cada 2 niveis de classe, nesta ordem
 'Espadachim':('FOR','VIT','FOR','AGI','VIT','FOR','DES','VIT','FOR','AGI','VIT','FOR','DES','VIT','FOR'),
 'Mago':('INT','DES','INT','INT','GRA','INT','DES','INT','VIT','INT','DES','INT','GRA','INT','DES'),
 'Clérigo':('GRA','VIT','INT','GRA','VIT','GRA','INT','GRA','VIT','GRA','INT','GRA','VIT','INT','GRA'),
 'Arqueiro':('DES','AGI','DES','VIT','AGI','DES','AGI','DES','DES','AGI','DES','VIT','AGI','DES','FOR')}
from classes16 import C as _C
BONUS.update({k:v['bonus'] for k,v in _C.items()})
def tier(n): return max(1,n//10*10)
def refino(n): return min(5,n//18)
class Ficha: pass
def ficha(n,base,segunda,meta,arma,armadura,escudo='',attrs=None):
    f=Ficha(); et,c=classe_no_nivel(n); a=dict(attrs) if attrs else distribui(meta,n)[0]
    if et==0: base=segunda=None
    b={k:0 for k in ATR}
    if et>=1:
        for k in BONUS[base][:(c if et==1 else C1)//2]: b[k]+=1
    if et==2:
        for k in BONUS[segunda][:c//2]: b[k]+=1
    t={k:a[k]+b[k] for k in ATR}; f.n,f.et,f.c,f.base,f.bonus,f.a=n,et,c,a,b,t
    f.nome='Aprendiz' if et==0 else base if et==1 else segunda
    if et==0: arma,armadura,escudo='faca','leve',''
    W=ARMAS[arma]; f.arma=arma; f.alc=W[4]; f.tipo=W[5]; r=1+.02*refino(n); T=tier(n)
    f.atq_arma=round((10+2*T)*W[0]*r)
    f.mult=1+(t[W[2]]+t[W[3]]/2)/100
    f.poder=(f.atq_arma+n)*f.mult
    f.poder_mag=f.poder if W[5]=='mag' else ((10+2*T)*r+n)*(1+(max(t['INT'],t['GRA'])+min(t['INT'],t['GRA'])/2)/100)
    f.cura=((10+2*T)*(1.2 if arma=='cetro' else 1)*r+n)*(1+(t['GRA']+t['INT']/2)/100)
    d,m=ARMAD[armadura]; E=ESCUDO[escudo]
    f.df=(10+d*T)*r+2*t['VIT']+(E[0]+E[1]*T if escudo else 0); f.res=(10+m*T)*r+t['INT']+t['GRA']
    f.vida=(80+VIDA[base or 'Aprendiz']*n)*(1+t['VIT']/100)
    f.en=(50+3*n)*(1+t['INT']/100); f.en_s=.015*f.en*(1+t['GRA']/100)
    f.vel=1+t['AGI']/150; f.iv=W[1]*E[2]/f.vel
    f.conj=1/(1+t['DES']/150); f.crit=.02+t['GRA']/400+t['DES']/800; f.acerto=t['DES']; f.esq=t['AGI']
    f.controle=100/(100+t['GRA'])
    return f
def reduz(df,na): return df/(df+100+8*na)
# ---- monstros comuns
class Mob: pass
def monstro(n,chefe=False):
    m=Mob(); m.n=n; m.vida=30+12*n+.7*n*n; m.atq=7+2.3*n+.012*n*n; m.iv=1.6; m.df=10+1.6*n; m.agi=5+.35*n; m.des=5+.45*n
    m.xp=xp_monstro(n); return m
def p_acerto(at,na,ag,nd): return max(.4,min(1,.92+(at-ag)/300+(na-nd)*.01))
if __name__=='__main__':
    print('custo ate',{x:gasto(x) for x in (20,40,60,70,80,90,99)},'pontos 99:',pontos(99))
    ac=0
    for n in range(1,100):
        if n in (1,5,10,15,20,25,30,35,40,41,45,50,60,70,80,90,99): print(n,classe_no_nivel(n),round(ac),'mortes',round(ac/300,1),'h a 5/min', xp_nivel(n))
        ac+=mortes_nivel(n)
