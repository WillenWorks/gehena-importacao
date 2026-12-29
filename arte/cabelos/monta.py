"""Junta os quadros do filme: giro dos 18 (6 x 3, com nome), caminhada dos compridos e a folha de fotos. Uso: monta.py <pasta v> <saida> <giro|passo|folha>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
V, OUT, KIND = sys.argv[1:]; F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21); BG = (58, 55, 57)
T = dict(M1="Curto natural", M2="Lados raspados", M3="Espetado", M4="Cachos curtos", M5="Médio repartido", M6="Meio preso", M7="Longo solto", M8="Rabo baixo", F1="Joãozinho", F2="Chanel", F3="Crespo com faixa", F4="Médio ondulado", F5="Marias-chiquinhas", F6="Rabo curto alto", F7="Longo liso", F8="Longo ondulado", F9="Trança no ombro", F10="Rabo alto longo")
def grid(names, cols, w, h, pic, path):
    rows = -(-len(names) // cols); im = Image.new("RGB", (cols * w, rows * (h + 32)), BG); d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        x, y = i % cols * w, i // cols * (h + 32); im.paste(Image.open(pic(n)).convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); d.text((x + w / 2, y + h + 14), f"{n} · {T[n]}", font=F, fill=(226, 218, 206), anchor="mm")
    im.save(path)
os.makedirs(OUT, exist_ok=True)
if KIND == "giro": [grid(list(T), 6, 300, 372, lambda n: f"{V}/{n}/giro_{i:03d}.png", f"{OUT}/g_{i:03d}.png") for i in range(120)]
elif KIND == "passo": [grid(["F8", "F10", "M7", "F9", "F5"], 5, 360, 450, lambda n: f"{V}/{n}/passo_{i:03d}.png", f"{OUT}/p_{i:03d}.png") for i in range(len([q for q in os.listdir(V + "/F5") if q.startswith("passo")]))]
elif KIND == "folha":
    for s, L in (("M", [n for n in T if n[0] == "M"]), ("F", [n for n in T if n[0] == "F"])):
        w, h = 300, 372; cols = 4 if s == "M" else 5; rows = 2; im = Image.new("RGB", (cols * w * 2, rows * (h + 32)), BG); d = ImageDraw.Draw(im)
        for i, n in enumerate(L):
            for j, k in enumerate((12, 58)): im.paste(Image.open(f"{V}/{n}/giro_{k:03d}.png").convert("RGB"), ((i % cols * 2 + j) * w, i // cols * (h + 32)))
            d.text(((i % cols * 2 + 1) * w, i // cols * (h + 32) + h + 14), f"{n} · {T[n]}", font=F, fill=(226, 218, 206), anchor="mm")
        im.save(f"{OUT}/folha_{s}.png")
