"""Quem aparece no filme: cabelo, cor do cabelo, pele e olhos."""
import sys, os; from PIL import Image; import pinta, cores as C
LOOK = dict(M1=(1, 1, 0), M2=(4, 3, 1), M3=(6, 1, 4), M4=(0, 6, 0), M5=(10, 0, 5), M6=(2, 5, 2), M7=(9, 1, 5), M8=(3, 4, 0), F1=(5, 2, 2), F2=(11, 1, 6), F3=(1, 7, 1), F4=(2, 3, 0), F5=(3, 0, 3), F6=(8, 5, 1), F7=(0, 1, 7), F8=(5, 0, 2), F9=(1, 4, 3), F10=(7, 2, 4))
if __name__ == "__main__":
    cb, rs = Image.open("corpo_cores.png"), Image.open("rosto_cores.png")
    for n, (h, s, e) in LOOK.items(): d = os.path.join(sys.argv[1], n); os.makedirs(d, exist_ok=True); c = (C.CABELO[h][1], C.OLHOS[e][1], C.PELE[s][1]); open(d + "/cor.txt", "w").write(c[0]); pinta.dye(cb, *c).save(d + "/corpo.png"); pinta.dye(rs, *c).save(d + "/rosto.png")
