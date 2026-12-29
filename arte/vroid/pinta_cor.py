"""Gera cabelo, nuca, sobrancelha e iris em todas as cores de cores.py. python pinta_cor.py -> trabalho/cor/"""
from PIL import Image,ImageFilter; from cores import *
lut=lambda ch,f: ch.point([max(0,min(255,round(f(v)))) for v in range(256)])
for k in "mf":
    s=f"trabalho/tex_{k}/"; op=lambda n: Image.open(s+n+".png").convert("RGBA")
    h=op("_13"); L=h.convert("RGB").convert("L"); m=L.resize((1,1),Image.BOX).getpixel((0,0)); L=L.filter(ImageFilter.GaussianBlur(2)); nk=op("_12"); sb=op("_07"); ir=op("_02"); IL=ir.convert("RGB").convert("L"); SL=sb.convert("RGB").convert("L")
    for i,(_,c) in enumerate(CABELO):
        c=rgb(c); d=f"trabalho/cor/{k}_{i}_"
        Image.merge("RGBA",[lut(L,lambda v,t=t:t*(v/m)**.55) for t in c]+[h.getchannel("A")]).save(d+"cabelo.png")
        Image.merge("RGBA",[Image.new("L",nk.size,round(t*.72)) for t in c]+[nk.getchannel("A")]).save(d+"nuca.png")
        Image.merge("RGBA",[lut(SL,lambda v,t=t:t*.58*(max(v,1)/75)**.4) for t in c]+[sb.getchannel("A")]).save(d+"sobr.png")
    def eye(t):      # escuro -> cor cheia -> brilho claro
        def f(v):
            v/=255; a=t*(.10+.95*min(v/.40,1)**.9); b=max(0,(v-.40)/.60)*.75; return a*(1-b)+238*b
        return f
    for i,(_,c) in enumerate(OLHOS): Image.merge("RGBA",[lut(IL,eye(t)) for t in rgb(c)]+[ir.getchannel("A")]).save(f"trabalho/cor/{k}_{i}_iris.png")
