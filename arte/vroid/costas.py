import bpy,sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); 
s=open(H+"/filme_tudo.py",encoding="utf8").read(); 
import cena,armas
print("COSTAS",json.dumps({n:[round(x,4) for x in getattr(armas,n)] for n in("GREAT_AT","GREAT_WAY","STAFF_BACK","STAFF_WAY","BACK_CENTER","BOW_BACK","SHIELD_CENTER")}))
