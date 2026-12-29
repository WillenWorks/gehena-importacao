import sys; from novo import *; import ajusta
C=Corpo(sys.argv[1]); C.pulso=C.le("sacar",True).E["hand.r"][10]
for a,s,rg in(("erguer_espadachim",".l",range(0,80,6)),("levantar",".r",range(0,108,8))):
    m,_=faz(C,a); print(a)
    for q in rg: hj=m.P("upperleg"+s)[q]; print("  ",q,"quadril",m.h[q].round(2).tolist(),"coxa em",hj.round(2).tolist(),"joelho",m.P("lowerleg"+s)[q].round(2).tolist(),"pe",m.P("foot"+s)[q].round(2).tolist(),"outro pe",m.P("foot"+(".r" if s==".l" else ".l"))[q].round(2).tolist())
