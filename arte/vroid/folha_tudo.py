"""python folha_tudo.py <pasta> <k>: folhas da amostra, com o nome de cada movimento"""
import json,os,sys
from PIL import Image,ImageDraw,ImageFont
D,k=sys.argv[1:3]; raw=open(f"{D}/plano_{k}.json","rb").read(); d=json.loads(raw.decode("utf8","ignore")); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",13); it=[]
for p in d["plano"]:
    g=[i for i in range(p["ini"],p["ini"]+p["n"]) if os.path.exists(f"{D}/{k}a_{i:05d}.jpg") and os.path.exists(f"{D}/{k}b_{i:05d}.jpg")]
    if g: it.append((p["acao"],g[len(g)//2]))
W,H=150,180; C=6; R=5
for n in range(0,len(it),C*R):
    s=Image.new("RGB",(C*(2*W+6),R*(H+18)),(20,20,20)); q=ImageDraw.Draw(s)
    for j,(a,i) in enumerate(it[n:n+C*R]):
        x,y=j%C*(2*W+6),j//C*(H+18); q.text((x+4,y),a,font=f,fill=(255,230,180))
        for z,v in enumerate("ab"): s.paste(Image.open(f"{D}/{k}{v}_{i:05d}.jpg").convert("RGB").resize((W,H),Image.LANCZOS),(x+z*W,y+18))
    s.save(f"{D}/folha_{k}_{n//(C*R)}.png")
print(len(it),"de",len(d["plano"]))
