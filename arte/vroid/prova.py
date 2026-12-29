"""Tiras de conferencia. blender -b <blend> --python prova.py -- <k> <pasta> <parte> <partes> <regex> [yaw] [quadros] [inclinacao]"""
import sys,os,re
A=sys.argv[sys.argv.index("--")+1:]; k,OUT,PART,OF,RX=A[:5]; YAW=A[5] if len(A)>5 else "cena"; NQ=int(A[6]) if len(A)>6 else 9; PIT=float(A[7]) if len(A)>7 else 12
H=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True); s=open(H+"/filme_tudo.py",encoding="utf8").read(); __file__=H+"/filme_tudo.py"; sys.argv=[*sys.argv[:sys.argv.index("--")+1],k,OUT,PART,OF]
exec(s[:s.index("plano=[]")]); exec(s[s.index("SOL=[]"):s.index("for ci,c in enumerate(CENAS):\n    if dono")]); R_=float(os.environ.get("RES","1")); sc.render.resolution_x,sc.render.resolution_y=int(130*R_),int(156*R_); sc.eevee.taa_render_samples=6
import json; KITS={}; it={}
for c in CENAS:
    if c.get("perto"): continue
    for m in c["m"]: it.setdefault(m[0],c)
it=[(a,c) for a,c in it.items() if re.search(RX,a)]
for o in bpy.data.objects:
    if o.name.startswith("Cabelo") and o.name!="Cabelo0": o.hide_render=True
for n,(a,c) in enumerate(it):
    if n%int(OF)!=int(PART): continue
    if c["kit"] not in KITS: KITS[c["kit"]]=Kit(c["kit"])
    for x,y in KITS.items(): y.ver(x==c["kit"])
    L=bpy.data.actions[a].frame_range[1]
    for q in range(NQ):
        f=L*q/(NQ-1); f=min(f,L-.01); t=f/FPS; pose(a,t); bpy.context.view_layer.update(); KITS[c["kit"]].em(a,t); cena.rosto(a,t); y0=c["yaw"][0] if YAW=="cena" else float(YAW); y0=35 if YAW=="cena" and c["titulo"]=="O modelo novo" else y0; tira(f"{OUT}/{a}_a_{q}.jpg".replace("_a_","_a"),y0,PIT,c["size"]*1.02,Vector((0,0,c["z"])))
if int(PART)==0: json.dump([a for a,_ in it],open(OUT+"/lista.json","w"))
