# -*- coding: utf-8 -*-
import base64,html,re
from pathlib import Path
AQUI=Path(__file__).resolve().parent; HOJE='29 de dezembro de 2026'
def tab(cab,linhas,larg=None,cls=''):
    col='<colgroup>'+''.join(f'<col style="width:{w}%">' for w in larg)+'</colgroup>' if larg else ''
    return f'<table class="{cls}">{col}<thead><tr>'+''.join(f'<th>{c}</th>' for c in cab)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in l)+'</tr>' for l in linhas)+'</tbody></table>'
def foto(n,cls=''):
    f=next((AQUI/'fotos').glob(n+'.*')); return f'<img class="{cls}" src="data:image/{"png" if f.suffix==".png" else "jpeg"};base64,{base64.b64encode(f.read_bytes()).decode()}">'
fotos=lambda l,n,cls='': f'<figure><div class="fotos" style="--n:{n}">'+''.join(f'<div>{foto(a,cls)}<p>{t}</p></div>' for a,t in l)+'</div></figure>'
cod=lambda s: '<pre><code>'+html.escape(s.strip('\n'))+'</code></pre>'
ul=lambda l: '<ul>'+''.join(f'<li>{x}</li>' for x in l)+'</ul>'
OK='<span class="v s">testado</span>'; NAO='<span class="v a">falta fazer</span>'
def grava(nome,titulo,partes):
    corpo=re.sub(r'`([^`]+)`',lambda m:'<code>'+html.escape(m[1],False)+'</code>','\n'.join(partes)) ; (AQUI/f'{nome}.html').write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf8"><title>{titulo}</title><style>{(AQUI/"estilo.css").read_text(encoding="utf8")}</style>{corpo}',encoding='utf8')
    print(nome,len(re.sub('<[^>]+>',' ',corpo).split()),'palavras')
