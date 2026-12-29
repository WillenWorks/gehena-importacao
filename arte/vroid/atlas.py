"""Junta as pinturas de cada corpo numa folha so. python atlas.py -> trabalho/atlas_<k>.png, cores no jogo: cabelo = tom de cinza x cor; iris = R (cor) e G (brilho); pele = pintura na cor de referencia."""
SIZE=2048; PAD=8
# nome: (x, y, largura, altura, ladrilhos em u, ladrilhos em v)
BOX={"rosto":(0,0,1024,1024,1,1),"corpo":(1024,0,1024,1024,1,1),"cabelo":(0,1024,512,768,2,1.5),"nuca":(0,1792,256,256,1,1),"pano":(256,1792,128,128,1,1),"linha":(256,1920,128,128,1,1),
     "branco":(512,1024,512,256,1,1),"brilho":(512,1280,512,256,1,1),"boca":(512,1536,512,512,1,1),"iris":(1024,1024,1024,512,1,1),"cilio":(1024,1536,1024,256,1,1),"sobr":(1024,1792,1024,256,1,1)}
def leva(nome,u,v):
    """Da pintura solta para a folha (v para cima, como no Blender e na Unity)."""
    x,y,w,h,tu,tv=BOX[nome]; return (x+PAD+u/tu*(w-2*PAD))/SIZE,1-(y+PAD+(1-v/tv)*(h-2*PAD))/SIZE
def main():
    from PIL import Image,ImageFilter
    lut=lambda ch,f: ch.point([max(0,min(255,round(f(v)))) for v in range(256)]); gray=lambda L,a: Image.merge("RGBA",[L]*3+[a])
    for k in "mf":
        s=f"trabalho/tex_{k}/"; op=lambda n: Image.open(s+n+".png").convert("RGBA"); pin=lambda n: Image.open(f"trabalho/pin_{k}_{n}.png").convert("RGBA"); P={n:pin(n) for n in("rosto","corpo","branco","brilho","boca","cilio")}
        h=op("_13"); L=h.convert("RGB").convert("L"); m=L.resize((1,1),Image.BOX).getpixel((0,0)); L=L.filter(ImageFilter.GaussianBlur(2)); P["cabelo"]=gray(lut(L,lambda v:255*.75*(v/m)**.55),Image.new("L",L.size,255))
        n=op("_12"); P["nuca"]=gray(Image.new("L",n.size,round(255*.75*.72)),n.getchannel("A")); b=op("_07"); P["sobr"]=gray(lut(b.convert("RGB").convert("L"),lambda v:255*.75*.58*(max(v,1)/75)**.4),b.getchannel("A"))
        i=op("_02"); L=i.convert("RGB").convert("L"); w=lambda v:max(0,(v/255-.40)/.60)*.75; P["iris"]=Image.merge("RGBA",[lut(L,lambda v:255*(.10+.95*min(v/255/.40,1)**.9)*(1-w(v))/1.05),lut(L,lambda v:238*w(v)),Image.new("L",L.size,0),i.getchannel("A")])
        g=P["brilho"]; P["brilho"]=Image.merge("RGBA",[c.filter(ImageFilter.MaxFilter(9)) for c in g.split()[:3]]+[g.getchannel("A")])
        P["pano"]=Image.new("RGBA",(64,64),(204,187,153,255)); P["linha"]=Image.new("RGBA",(64,64),(46,31,27,255)); out=Image.new("RGBA",(SIZE,SIZE),(128,100,85,255))
        for n,(x,y,w_,h_,tu,tv) in BOX.items():
            im=P[n]; iw,ih=w_-2*PAD,h_-2*PAD; tw,th=round(iw/tu),round(ih/tv); im=im.resize((tw,th),Image.LANCZOS if n!="iris" else Image.BOX); full=Image.new("RGBA",(iw,ih)); c0={"nuca":138,"sobr":111,"brilho":230}.get(n)
            if c0:      # onde e transparente a cor continua a mesma: sem beirada escura de longe
                a_=im.getchannel("A"); f_=Image.new("RGB",im.size,(c0,)*3); im=Image.merge("RGBA",[*Image.composite(im.convert("RGB"),f_,a_.point(lambda v:255*(v>200))).split(),a_])
            for a in range(int(tu+.99)):
                for c in range(int(tv+.99)): full.paste(im,(a*tw,ih-(c+1)*th))
            big=Image.new("RGBA",(w_,h_)); 
            for dx in(0,2*PAD,PAD):      # a beirada se repete na folga, para a cor do vizinho nao entrar
                for dy in(0,2*PAD,PAD): big.paste(full,(dx,dy))
            for e in range(PAD):
                big.paste(big.crop((PAD,0,PAD+1,h_)),(e,0)); big.paste(big.crop((w_-PAD-1,0,w_-PAD,h_)),(w_-1-e,0))
            for e in range(PAD):
                big.paste(big.crop((0,PAD,w_,PAD+1)),(0,e)); big.paste(big.crop((0,h_-PAD-1,w_,h_-PAD)),(0,h_-1-e))
            out.paste(big,(x,y))
        out.save(f"trabalho/atlas_{k}.png"); print("ATLAS",k)
if __name__=="__main__": main()
