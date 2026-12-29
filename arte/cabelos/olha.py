import sys; from PIL import Image
W,o,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); N=sys.argv[4].split(","); V=[int(c) for c in sys.argv[5]]; k=len(V); w,h=420,480; s=Image.new("RGB",(w*k*cols,h*(-(-len(N)//cols))))
for i,n in enumerate(N):
    for j,q in enumerate(V): s.paste(Image.open(f"{W}/v/{n}/Cabelo_{n}_{q}.png").convert("RGB"),((i%cols*k+j)*w,i//cols*h))
f=min(1,1900/s.width); s.resize((int(s.width*f),int(s.height*f)),Image.LANCZOS).save(W+"/"+o)
