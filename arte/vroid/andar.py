"""O andar solto (terceira versao): passada comprida e calma, o peso passa de um pe para o outro, quadril e ombros giram ao contrario, cotovelo e mao chegam depois.
blender -b --disable-autoexec leve_<k>.blend --python andar.py -- <m|f> <andar_k.npz>   so calcula; quem grava e novo.py + aplica_novo.py"""
import sys,os
k_,SAI_=sys.argv[-2:]; H_=os.path.dirname(os.path.abspath(__file__)); s_=open(H_+"/anime.py",encoding="utf8").read(); exec(s_[:s_.index("PASSO=dict(")]); SAI=SAI_
D2=2*TAU
def andar(t):
    p=P(); c=math.cos(TAU*(t-.01)); lat=lambda d:math.sin(TAU*(t+d)); A=1.2 if F else .85; baque=lambda d:math.cos(D2*(t-.115-d))      # baque: 1 quando o peso cai no pe, d: atraso
    p.at=Vector((.024*lat(.02),-.020+.006*math.sin(D2*(t-.05)),0))
    p.set("hips",("X",6+1.2*baque(.0)),("Y",-4.6*A*lat(.04)),("Z",-9.5*c)); p.set("spine",("X",-1.5+1.4*baque(.03)),("Y",4.0*A*lat(.025)),("Z",7.5*math.cos(TAU*(t-.03)))); p.set("chest",("X",(-.5 if F else 1.2)+1.9*baque(.06)),("Y",3.0*A*lat(-.01)),("Z",11.5*math.cos(TAU*(t-.055)))); p.set("head",("X",(-2.5 if F else -4)-2.6*baque(.09)),("Y",-2.6*A*lat(-.04)),("Z",-8.5*math.cos(TAU*(t-.075))))
    for side,off in(("l",0),("r",.5)):
        o=lambda d:math.cos(TAU*(t+off-d)); g=o(.045); e=o(.125); h=o(.19); f=-g      # f: 1 com a mao na frente
        dobra=(21 if F else 22)-(12 if F else 13)*e
        if F: p.braco(side,10.5+1.5*f,-1-23*g,dobra,7,11+4*h,-1.6*baque(.05)+1.2*f); p.mao(side,-8+8*h,4-10*h)
        else: p.braco(side,9.5+1.0*f,-1-24*g,dobra,1,10+4*h,-1.8*baque(.05)+1.2*f); p.mao(side,2+6*h,4-9*h)
    return p
PASSO=dict(apoio=.615,chega=-.292 if not F else -.280,anda=.98 if not F else .94,fora=2 if F else 6,junto=trilho(.036 if F else .058),firme=.25,assenta=150,
    pe=[(0,-20),(.05,-9),(.10,0),(.34,0),(.42,6),(.50,18),(.56,35),(.615,51),(.67,58),(.74,36),(.80,12),(.86,-5),(.94,-20),(1,-20)],
    dobra=[(0,9),(.05,14),(.10,19),(.15,19),(.20,15),(.26,9),(.32,5),(.38,6),(.43,9),(.50,16),(.57,29),(.615,41)],peso=[(0,8),(.05,4),(.12,3),(.30,4),(.42,.8),(.50,2.5),(.615,.2)],
    coxa=[(.71,18),(.80,31),(.89,32),(.955,28)],joelho=[(.71,66),(.80,54),(.89,25),(.955,8)])
SEG=.96 if F else 1.0; g=Gait(andar,**PASSO); N=round(SEG*FPS); B_=["hips","spine","chest","head"]+[b+s for s in(".l",".r") for b in("clavicula","upperarm","lowerarm","wrist","hand","upperleg","lowerleg","foot","toes")]; out={b:[] for b in B_}; h=[]; z=[]; j=[]
for f in range(N+1):
    p=g(0. if f==N else f/N); [out[b].append([list(r) for r in p.e.get(b,Quaternion()).to_matrix()]) for b in B_]; q=p.world("hips")[1]; h.append(tuple(q)); a,b_,c_=(p.world(x)[1] for x in("upperleg.l","lowerleg.l","foot.l")); j.append(math.degrees((b_-a).angle(c_-b_))); z.append(q.z)
np.savez(SAI,h=np.array(h),**out); print("ANDAR",k,"m/s",round(PASSO["anda"]*LEGK/SEG,2),"joelho",[round(x) for x in j[::5]],"sobe e desce cm",round((max(z)-min(z))*100,1))
if os.environ.get("DEBUG"):
    for q in(0,.05,.1,.15,.2,.3,.4,.5,.6):
        o=[]
        for t in(q,): p=andar(t); h_=p.world("upperleg.l")[1]; a=g.planted("l",q); L=g.reach_of(smooth(g.dobra,q,0,0)); o.append((round(a.y-h_.y,3),round(a.z,3),round(a.z+math.sqrt(L*L-(a.x-h_.x)**2-(a.y-h_.y)**2)-h_.z,3),round(g.high(t)*LEGK,3)))
        print("ANDAR quer",q,o)
