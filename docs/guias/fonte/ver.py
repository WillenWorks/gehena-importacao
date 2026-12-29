import sys; sys.path.insert(0,__import__('os').environ.get('PDFLIB','lib'))
import pypdfium2 as p
from PIL import Image
d=p.PdfDocument('rel.pdf'); n=len(d); print(n,'páginas')
ims=[d[i].render(scale=1.35).to_pil() for i in range(n)]
for k in range(0,n,3):
    g=ims[k:k+3]; W=sum(i.width for i in g)+10*(len(g)-1); s=Image.new('RGB',(W,g[0].height),'#888'); x=0
    for i in g: s.paste(i,(x,0)); x+=i.width+10
    s.save(f'v{k//3+1}.png')
