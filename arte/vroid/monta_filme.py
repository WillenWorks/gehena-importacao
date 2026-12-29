"""Junta os quadros dele e dela, com o titulo de cada cena, e manda para o ffmpeg. python monta_filme.py <pasta dos quadros> <saida.mp4>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; n, cuts = json.load(open(os.path.join(D, "cortes.json"))); W, H, T = 560, 680, 40
lost = [f"{k}_{i:04d}" for i in range(n) for k in "mf" if not os.path.exists(os.path.join(D, f"{k}_{i:04d}.png"))]
if lost: sys.exit(f"faltam {len(lost)} quadros: {lost[:5]}")
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 2}x{H + T}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for (a, title, count) in cuts:
    strip = Image.new("RGB", (W * 2, T), (24, 21, 20)); ImageDraw.Draw(strip).text((14, 6), title, font=font, fill=(236, 222, 196))
    for i in range(a, a + count):
        im = Image.new("RGB", (W * 2, H + T)); im.paste(strip, (0, 0))
        for j, k in enumerate("mf"): im.paste(Image.open(os.path.join(D, f"{k}_{i:04d}.png")).convert("RGB"), (j * W, T))
        ff.stdin.write(im.tobytes())
ff.stdin.close(); print("VIDEO", OUT, n, "quadros", round(n / 30, 1), "s", "saida", ff.wait())
