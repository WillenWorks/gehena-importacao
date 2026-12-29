import sys,re
for k in"mf":
    L=[l.strip() for l in open(f"C:/WillenWorks/Gehena-Arte/vroid/trabalho/novo/medida_{k}.txt") if l.startswith("CORPO")]; v=lambda l:max(int(x) for x in re.findall(r':\s*(\d+)mm',l)); L.sort(key=v,reverse=True); print(k,len(L),"movimentos; braco no corpo mais de 10 mm:",sum(v(l)>10 for l in L)); lim=int(sys.argv[1]) if len(sys.argv)>1 else 10
    for l in L:
        if v(l)>lim or not l.endswith("{}") and "-j" in sys.argv: print("  ",l[8:])
    print("   chao:",[ (l.split()[2],int(re.search(r'chao\s*(-?\d+)',l)[1])) for l in L if int(re.search(r'chao\s*(-?\d+)',l)[1])<-9])
