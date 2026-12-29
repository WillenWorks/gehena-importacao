"""Junta varias fotos numa folha: junta.py <pasta> <saida> <colunas> <largura> nome nome ..."""
import sys, os; from PIL import Image
D, OUT, C, W, *N = sys.argv[1:]; C, W = int(C), int(W); I = [Image.open(os.path.join(D, n + ".png")).convert("RGB") for n in N]; w, h = I[0].size; s = Image.new("RGB", (w * C, h * -(-len(I) // C)))
for i, m in enumerate(I): s.paste(m, (i % C * w, i // C * h))
s.resize((W, round(s.height * W / s.width)), Image.LANCZOS).save(OUT)
