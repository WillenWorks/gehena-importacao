import sys, os
from PIL import Image
D, OUT, *names = sys.argv[1:]; ims = [[Image.open(os.path.join(D, f"{n}_{i}.png")).convert("RGB") for i in range(5)] for n in names]; w, h = ims[0][0].size; s = Image.new("RGB", (w * 5, h * len(ims)))
for r, row in enumerate(ims):
    for c, im in enumerate(row): s.paste(im, (c * w, r * h))
s.save(OUT)
