import sys,os,glob
from PIL import Image
F,REF,OUT=sys.argv[1:4]
ref=Image.open(REF).convert('RGB'); k=ref.size[0]/2000
def r(x): 
    c=ref.crop(tuple(int(v*k) for v in (x-370,-0+0,x+370,1110))); return c.resize((414,620))
o=lambda n: Image.open(f'{F}/{n}.png').convert('RGB')
im=Image.new('RGB',(2080,1540),(200,205,210))
for i,x in enumerate((400,1000,1600)): im.paste(r(x),(i*520+50,0))
im.paste(o('jogo'),(1560,0))
for i,n in enumerate(('frente','perfil','costas','canto')): im.paste(o(n),(i*520,620))
for i,n in enumerate(('neutro','esforco','dor','alegria','caido','piscando')): im.paste(o('rosto_'+n),(i*320,1240))
im.save(OUT+'/vistas.png')
a=sorted(glob.glob(F+'/a_*.png')); im=Image.new('RGB',(1800,1080))
for i,p in enumerate(a[:15]): im.paste(Image.open(p).convert('RGB'),((i%5)*360,(i//5)*360))
im.save(OUT+'/acoes.png'); print([os.path.basename(p) for p in a])

im=Image.new('RGB',(2400,600))
for i,n in enumerate(('ng','pg','nj','pj')): im.paste(o(n).resize((600,600),Image.NEAREST),(i*600,0))
im.save(OUT+'/pixel.png')
