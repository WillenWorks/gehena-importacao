"""TESTE: postura, andar e correr feitos direto no corpo do VRoid (nada copiado do corpo antigo).
blender -b --disable-autoexec <base>_<k>.blend --python anime.py -- <m|f> <saida.blend>"""
import bpy,sys,os,math,json,numpy as np
from mathutils import Vector,Quaternion,Matrix
k,SAI=sys.argv[-2:]; F=k=="f"; HERE=os.path.dirname(os.path.abspath(__file__)); rig=bpy.data.objects["Esqueleto"]; FPS=bpy.context.scene.render.fps; TAU=2*math.pi; rig.animation_data_create()
REST={b.name:b.head_local.copy() for b in rig.data.bones}; UP={b.name:b.parent.name if b.parent else None for b in rig.data.bones}; REAL={b.name:b.matrix_local.to_3x3().to_quaternion() for b in rig.data.bones}; ORDER=[b.name for b in rig.data.bones]
LEGK=REST["upperleg.l"].z/.722
MAIN={"root","hips","spine","chest","head"}|{b+s for b in("clavicula","upperarm","lowerarm","wrist","hand","upperleg","lowerleg","foot","toes","ombro","giro1","giro2","torcao","torcao2","torcao3") for s in(".l",".r")}|{b+i+s for b in("indicador","medio","anelar","minimo","polegar") for i in"123" for s in(".l",".r")}
# o motor de poses e a passada vem de corpo_medio/movimentos.py; so as contas, nenhum movimento
src=open(HERE+"/../corpo_medio/movimentos.py",encoding="utf8").read(); cut=lambda a,b:src[src.index(a):src.index(b,src.index(a))]
def shoulder(p,side): pass
exec(cut("AX = {","SMALL = {")); exec(cut("class Pose:","from respiracao")); exec(cut("def smooth(keys","# apoio: parte da volta"))
class P(Pose):
    def braco(s,side,abre,frente=0.,dobra=15.,fora=0.,gira=0.,ombro=0.):
        """abre: graus longe do corpo; frente > 0 leva a mao para a frente; dobra: cotovelo; fora: antebraco se afasta do quadril; gira: a palma vira para tras; ombro > 0 sobe."""
        g=1 if side=="l" else -1; c=5-ombro
        s.set("clavicula."+side,("Y",g*c)); s.set("upperarm."+side,("X",gira*.35),("Y",g*(90-abre-c)),("X",-frente)); s.set("lowerarm."+side,("Y",-g*fora),("Z",-g*dobra)); s.set("wrist."+side,("X",gira*.65))
    def mao(s,side,cai=0.,lado=0.): g=1 if side=="l" else -1; s.set("hand."+side,("Y",g*cai),("Z",-g*lado))
    def dedos(s,side,fecha=1.):
        """Mao solta: os dedos juntos, cada um um pouco mais fechado que o vizinho; o polegar encosta ao lado."""
        g=1 if side=="l" else -1
        for d,a,z in(("indicador",(9,16,9),1.5),("medio",(14,21,12),0),("anelar",(18,25,14),-2),("minimo",(20,28,16),-4)):
            for i,q in enumerate(a): s.set(f"{d}{i+1}.{side}",("Y",g*q*fecha),("Z",g*z*(i==0)))
        s.set("polegar1."+side,("Z",g*20),("Y",g*14)); s.set("polegar2."+side,("Z",g*10*fecha)); s.set("polegar3."+side,("Z",g*12*fecha))
    def apoia(s,side,joelho,pes):
        """Sobe ou desce o quadril ate a perna de apoio ficar com esta dobra no joelho."""
        u=(REST["upperleg.l"]-REST["lowerleg.l"]).length; l=(REST["lowerleg.l"]-REST["foot.l"]).length; L=math.sqrt(u*u+l*l+2*u*l*math.cos(math.radians(joelho)))
        for _ in range(4): s.at.z+=.3; pes(); h=s.world("upperleg."+side)[1]; s.at.z-=.3; h.z-=.3*LEGK; a=s.alvo[side]; s.at.z+=(a.z+math.sqrt(L*L-(a.x-h.x)**2-(a.y-h.y)**2)-h.z)/LEGK
        pes()
    def reach(s,first,second,last,target,*a,**w):
        if last.startswith("foot"): s.__dict__.setdefault("alvo",{})[last[-1]]=target.copy()
        Pose.reach(s,first,second,last,target,*a,**w)
def grava(nome,seg,at):
    old=bpy.data.actions[nome]; a=old.copy(); old.name=nome+"_antigo"; a.name=nome; a.use_fake_user=True; bag=a.layers[0].strips[0].channelbags[0]; last=round(seg*FPS); keep={}
    for c in list(bag.fcurves):
        b=c.data_path.split('"')[1] if '"' in c.data_path else ""
        if b in MAIN and "constraints" not in c.data_path: bag.fcurves.remove(c)
        elif not b.startswith("mecha"): v=c.evaluate(0); c.keyframe_points.clear(); c.keyframe_points.add(2); c.keyframe_points.foreach_set("co",[0,v,last,v]); c.update()      # dedos: a mao solta de antes, parada
        else: bag.fcurves.remove(c)
    rot,loc,prev={},[],{}
    for f in range(last+1):
        p=at(0. if f==last else f/last)
        for s in"lr":
            if "indicador1."+s not in p.e: p.dedos(s)
            q=p.e.get("wrist."+s,Quaternion()); q=Quaternion((q.w,q.x,0,0)).normalized()
            for b,w in(("torcao.",.36),("torcao2.",.70),("torcao3.",1)): p.e[b+s]=Quaternion().slerp(q,w)
            q=p.e.get("upperarm."+s,Quaternion()); tw=Quaternion((q.w,q.x,0,0)).normalized(); sw=q@tw.inverted(); p.e["ombro."+s]=Quaternion().slerp(sw if sw.w>=0 else -sw,.5)
            for b,w in(("giro1.",.12),("giro2.",.55)): p.e[b+s]=tw.inverted()@Quaternion().slerp(tw,w)
        for b in ORDER:
            if b not in MAIN: continue
            r=REAL[b]; q=r.inverted()@p.e.get(b,Quaternion())@r
            if b in prev and prev[b].dot(q)<0: q.negate()
            prev[b]=q; rot.setdefault(b,[]).append(tuple(q))
        loc.append(tuple(REAL["hips"].inverted()@(p.at*LEGK)))
    def write(way,rows):
        for i,col in enumerate(zip(*rows)): c=bag.fcurves.new(way,index=i); c.keyframe_points.add(len(col)); c.keyframe_points.foreach_set("co",[x for f,v in enumerate(col) for x in(f,v)]); c.keyframe_points.foreach_set("interpolation",[1]*len(col)); c.update()
    for b,rows in rot.items(): write(f'pose.bones["{b}"].rotation_quaternion',rows)
    write('pose.bones["hips"].location',loc); print("FEITO",k,nome,last)
def pe(p,side,x,y,**w):      # x e y em metros no chao, a partir do meio do corpo
    g=1 if side=="l" else -1; p.foot(side,(x*g-REST["foot."+side].x*g)/LEGK if False else (abs(x)-abs(REST["foot."+side].x))/LEGK,y/LEGK,**w)
# ---- parado: pes juntos, peso numa perna, bracos caindo ao lado do corpo
RESP=3; SEG=60/14*RESP
def parado(t):
    ar=.5-.5*math.cos(TAU*RESP*t); s=math.sin(TAU*t); s2=math.sin(TAU*t*2+.9); s3=math.sin(TAU*t+1.9); p=P()
    if F:
        p.at=Vector((-.034+.005*s,.004,0)); p.set("hips",("X",3),("Y",3.8+.6*s),("Z",5)); p.set("spine",("X",-4),("Y",-3.4-.4*s),("Z",-2)); p.set("chest",("X",-1-1.4*ar),("Y",-2.6-.4*s),("Z",-2+.6*s3)); p.set("head",("X",3+1.2*ar+.8*s2),("Y",5+1.0*s3),("Z",-3+2.5*s))
        p.apoia("r",5,lambda:(pe(p,"r",.052,.004,out=6),pe(p,"l",.064,-.040,out=2,knee=-8,pitch=2)))
        p.braco("r",10-.6*ar,-3+.8*s,16+1.5*ar,7,10,.8*ar); p.braco("l",9-.6*ar,1-.8*s,21+1.5*ar,8,14,.8*ar); p.mao("r",-10,4); p.mao("l",-13,6)
    else:
        p.at=Vector((-.030+.005*s,.002,0)); p.set("hips",("X",1),("Y",3.6+.5*s),("Z",7)); p.set("spine",("X",-3),("Y",-3-.4*s),("Z",-3)); p.set("chest",("X",1.5-1.6*ar),("Y",-2.4-.4*s),("Z",-3+.6*s3)); p.set("head",("X",.5+1.2*ar+.7*s2),("Y",2.2+.8*s3),("Z",-1+2.5*s))
        p.apoia("r",4,lambda:(pe(p,"r",.080,.012,out=12),pe(p,"l",.112,-.050,out=20,knee=3)))
        p.braco("r",7-.6*ar,-4+.8*s,17+1.5*ar,1,8,.8*ar); p.braco("l",6-.6*ar,0-.8*s,22+1.5*ar,1,10,.8*ar); p.mao("r",2,4); p.mao("l",2,6)
    return p
# ---- andar: um pe quase na frente do outro, quadril que passa o peso, braco solto que chega depois
def trilho(x): return (x-abs(REST["foot.l"].x))/LEGK
def andar(t):
    p=P(); c=math.cos(TAU*t); q=math.cos(TAU*(t-.03)); up=-math.cos(2*TAU*(t-.02)); w=math.sin(TAU*(t+.03)); A=1.25 if F else .8
    p.at=Vector((.016*w,-.012,0)); p.set("hips",("X",5),("Y",-3.9*A*w),("Z",-7.5*c)); p.set("spine",("X",-2.5),("Y",2.8*A*w),("Z",6*c)); p.set("chest",("X",(1. if F else 3.)-1.2*up),("Y",1.8*A*w),("Z",7.5*q)); p.set("head",("X",(-1 if F else -3)+1.4*up),("Y",-.9*A*w),("Z",-6*q))
    for side,off in(("l",0),("r",.5)):
        g=math.cos(TAU*(t+off-.05)); e=math.cos(TAU*(t+off-.14)); h=math.cos(TAU*(t+off-.20))      # ombro, cotovelo e mao, um atras do outro
        if F: p.braco(side,9,-2-19*g,20-9*e,7,10); p.mao(side,-9+3*h,3-7*h)
        else: p.braco(side,7,-2-21*g,21-11*e,0,8); p.mao(side,1,3-6*h)
    return p
PASSO=dict(apoio=.62,chega=-.2065,anda=.80,fora=2 if F else 6,junto=trilho(.040 if F else .066),firme=1.,assenta=150,
    pe=[(0,-17),(.05,-8),(.11,0),(.34,0),(.42,7),(.50,20),(.57,34),(.62,46),(.67,53),(.74,30),(.80,6),(.86,-8),(.94,-18),(1,-17)],
    dobra=[(0,8),(.05,13),(.10,18),(.15,19),(.20,17),(.25,14),(.30,12),(.35,11),(.40,12),(.45,17),(.50,25),(.57,33),(.62,43)],peso=[(0,5),(.12,4),(.30,4),(.42,.2),(.62,.2)],
    coxa=[(.71,18),(.80,29),(.89,30),(.955,26)],joelho=[(.71,64),(.80,53),(.89,24),(.955,8)])
# ---- correr: corpo inteiro inclinado para a frente, passada comprida, bracos dobrados que cruzam pouco
def correr(t):
    p=P(); c=math.cos(TAU*(t-.02)); q=math.cos(TAU*(t+.005)); late=-math.cos(2*TAU*(t-.21)); w=math.sin(TAU*t)
    p.at=Vector((.010*w,-.03,0)); p.set("hips",("X",14),("Y",-4*w),("Z",-13*c)); p.set("spine",("X",3),("Y",2.6*w),("Z",11*c)); p.set("chest",("X",3-2.5*late),("Y",2*w),("Z",15*q)); p.set("head",("X",-15+2.5*late),("Y",-.6*w),("Z",-13*q))
    for side,off in(("l",0),("r",.5)):
        g=math.cos(TAU*(t+off-.03)); e=math.cos(TAU*(t+off-.10)); h=math.cos(TAU*(t+off-.16))
        if F: p.braco(side,15,-10-38*g,82-14*e,9,8); p.mao(side,-6,-6*h)
        else: p.braco(side,14,-8-44*g,84-18*e,2,10); p.mao(side,0,-5*h)
    return p
def correr_(t):
    p=correr(t); [p.dedos(s,2.3) for s in"lr"]; return p
CORRIDA=dict(apoio=.28,chega=-.235,anda=2.30,fora=1 if F else 3,junto=trilho(.030 if F else .044),firme=12.,assenta=150,
    pe=[(0,-13),(.035,-6),(.07,0),(.12,3),(.17,15),(.22,35),(.28,57),(.35,80),(.45,92),(.55,78),(.64,44),(.73,12),(.82,-8),(.93,-15),(1,-13)],
    dobra=[(0,24),(.06,30),(.13,34),(.20,31),(.28,26)],peso=[(0,2),(.10,1),(.20,1),(.28,3)],
    coxa=[(.37,-17),(.50,10),(.63,43),(.75,57),(.86,47),(.95,31)],joelho=[(.37,50),(.50,92),(.61,105),(.75,78),(.86,42),(.95,25)])
grava("parado",SEG,parado); grava("andar",.74 if F else .80,Gait(andar,**PASSO)); grava("correr",.60 if F else .62,Gait(correr_,**CORRIDA))
def mede(g,n=40):
    ang=lambda a,b:math.degrees(a.angle(b)); o=[]
    for i in range(n):
        p=g(i/n); H=lambda b:p.world(b)[1]; o.append((ang(H("lowerleg.l")-H("upperleg.l"),H("foot.l")-H("lowerleg.l")),H("hips").z,abs(H("foot.l").x-H("foot.r").x)))
    j=[round(x[0]) for x in o]; z=[x[1] for x in o]; print("MEDE",k,"joelho",j[::4],"sobe e desce cm",round((max(z)-min(z))*100,1),"pes separados cm",round(sum(x[2] for x in o)/n*100,1))
mede(Gait(andar,**PASSO)); mede(Gait(correr_,**CORRIDA))
print("RITMO",k,"andar m/s",round(PASSO["anda"]*LEGK/(.74 if F else .80),2),"correr",round(CORRIDA["anda"]*LEGK/(.60 if F else .62),2))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAI),compress=True)
