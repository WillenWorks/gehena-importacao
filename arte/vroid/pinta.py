"""Repinta as texturas do VRoid nas nossas cores. python pinta.py"""
from PIL import Image, ImageFilter; import os
SKIN=(236,194,164); HAIR={"m":(92,68,52),"f":(98,58,46)}
def each(p,f): i=Image.open(p).convert("RGBA"); r,g,b,a=i.split(); return i,(r,g,b,a)
def tone(ch,ref,to,k): return ch.point([max(0,min(255,round(to*(v/ref)**k))) for v in range(256)])
def nofaixa(i):      # o corpo feminino do VRoid traz uma faixa preta pintada; vira o tom liso da pele, para a cava da roupa nao mostrar a ponta dela
    m=i.convert("L").point(lambda v:255*(v<120)); n=4; q=m.resize((i.width//n,i.height//n),Image.BOX).point(lambda v:255*(v>200)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(11))
    print("FAIXA",sum(q.histogram()[128:])*n*n,"pontos trocados",q.getbbox())
    if not q.getbbox(): return i
    m=q.resize(i.size,Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)); return Image.composite(Image.new("RGBA",i.size,(251,235,221,255)),i,m)
import sys
for k in sys.argv[1:] or "mf":
    s,d=f"trabalho/tex_{k}/",f"trabalho/pin_{k}_"
    for n,o in (("_04","rosto"),("_10","corpo")):
        i,(r,g,b,a)=each(s+n+".png",0)
        if o=="corpo": i=nofaixa(i); r,g,b,a=i.split()
        ref=(251,235,221); Image.merge("RGBA",[tone(c,q,t,e) for c,q,t,e in zip((r,g,b),ref,SKIN,(1.5,1.25,1.15))]+[a]).save(d+o+".png")
    for n,o in (("_13","cabelo"),("_12","nuca")):
        i,(r,g,b,a)=each(s+n+".png",0); L=i.convert("RGB").convert("L"); m=L.resize((1,1),Image.BOX).getpixel((0,0)) if n=="_13" else 72
        L=L.filter(ImageFilter.GaussianBlur(2)); Image.merge("RGBA",([tone(L,m,t,.55) for t in HAIR[k[0]]] if n=='_13' else [Image.new('L',i.size,round(t*.72)) for t in HAIR[k[0]]])+[a]).save(d+o+".png")
    for n,o,q in (("_02","iris",.92),("_06","branco",.93),("_01","boca",.80),("_07","sobr",.9),("_09","cilio",.85),("_03","brilho",.9),("_08","cilio2",.9)):
        i,(r,g,b,a)=each(s+n+".png",0); Image.merge("RGBA",[c.point(lambda v,q=q:round(v*q)) for c in (r,g,b)]+[a]).save(d+o+".png")
