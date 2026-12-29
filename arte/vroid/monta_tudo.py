"""Junta os dois angulos de cada quadro, com classe, movimento e contagem. python monta_tudo.py <pasta> <k> <saida.mp4>"""
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
D,k,OUT=sys.argv[1:4]; d=json.load(open(f"{D}/plano_{k}.json",encoding="utf8")); n=d["n"]; W,H,T,B=600,720,44,48
lost=[f"{v}_{i}" for i in range(n) for v in "ab" if not os.path.exists(f"{D}/{k}{v}_{i:05d}.jpg")]
if lost: sys.exit(f"faltam {len(lost)} quadros: {lost[:5]}")
F=lambda s,b="b":ImageFont.truetype(f"C:/Windows/Fonts/segoeui{b}.ttf",s); f1,f2,f3=F(21),F(24),F(15,""); fixo={"parado_cajado":"Parado, com o cajado na mão"}
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{2*W}x{T+H+B}","-r","30","-i","-","-c:v","libx264","-crf",(sys.argv[4] if len(sys.argv)>4 else "21"),"-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
def faixa(p):
    s=Image.new("RGB",(2*W,T+H+B),(24,21,20)); q=ImageDraw.Draw(s); q.text((16,8),("Ele" if k=="m" else "Ela")+"  ·  "+p["titulo"],font=f1,fill=(236,222,196)); c=f"movimento {p['ordem']} de {d['total']}"; q.text((2*W-16-q.textlength(c,font=f3),14),c,font=f3,fill=(170,158,140))
    t=fixo.get(p["acao"],p["legenda"]); q.text((16,T+H+6),t,font=f2,fill=(255,240,210)); q.text((28+q.textlength(t,font=f2),T+H+15),p["acao"],font=f3,fill=(150,138,122))
    if p["titulo"]!="O modelo novo" or p["ini"]==0: q.text((W+14,T+H+15) if q.textlength(t+p["acao"],font=f2)<W-60 else (2*W-140,T+H+15),"câmera do jogo",font=f3,fill=(170,158,140))
    return s
ler=lambda i:[Image.open(f"{D}/{k}{v}_{i:05d}.jpg").convert("RGB") for v in "ab"]
with ThreadPoolExecutor(6) as pool:
    for p in d["plano"]:
        s=faixa(p); R=range(p["ini"],p["ini"]+p["n"])
        for a in range(0,len(R),24):
            for x,y in pool.map(ler,R[a:a+24]): s.paste(x,(0,T)); s.paste(y,(W,T)); ff.stdin.write(s.tobytes())
ff.stdin.close(); print("VIDEO",OUT,n,"quadros",round(n/30,1),"s saida",ff.wait(),round(os.path.getsize(OUT)/1e6,1),"MB")
