"""python tiras.py <video.mp4> <plano.json> <saida_prefixo> [a|b] [regex]: cada movimento em 9 instantes, 2 colunas"""
import json,sys,subprocess,re
from PIL import Image,ImageDraw,ImageFont
V,PL,OUT=sys.argv[1:4]; lado=sys.argv[4] if len(sys.argv)>4 else "a"; rx=re.compile(sys.argv[5] if len(sys.argv)>5 else "."); d=json.load(open(PL,encoding="utf8")); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",12); W,H,T=600,720,44; w,h=104,125; N=9
need={}; rows=[]
for p in d["plano"]:
    if not rx.search(p["acao"]): continue
    fs=[p["ini"]+round((p["n"]-1)*i/(N-1)) for i in range(N)]; rows.append((p["acao"],fs)); [need.setdefault(x,None) for x in fs]
x0=0 if lado=="a" else W; q=subprocess.Popen(["ffmpeg","-v","error","-i",V,"-vf",f"crop={W}:{H}:{x0}:{T},scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); i=0
while True:
    b=q.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    if i in need: need[i]=Image.frombytes("RGB",(w,h),b)
    i+=1
R=8
for s in range(0,len(rows),2*R):
    im=Image.new("RGB",(2*N*w+10,R*(h+15)),(20,20,20)); dr=ImageDraw.Draw(im)
    for j,(a,fs) in enumerate(rows[s:s+2*R]):
        c,r=divmod(j,R); X=c*(N*w+10); Y=r*(h+15); dr.text((X+3,Y),a,font=f,fill=(255,230,170)); [im.paste(need[x],(X+k*w,Y+15)) for k,x in enumerate(fs) if need[x]]
    im.save(f"{OUT}_{s//(2*R):02d}.png")
print(len(rows))
