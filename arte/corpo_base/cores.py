"""Mesma pessoa com outras cores de cabelo e olhos. Uso: blender --background corpo_base.blend --python cores.py -- <pasta>"""
import sys, os, runpy
OUT = sys.argv[sys.argv.index("--") + 1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [OUT, "nada"]
g = runpy.run_path(os.path.join(HERE, "fotos.py")); bpy, shoot, face, rig = g["bpy"], g["shoot"], g["face"], g["rig"]
rig.animation_data_create(); a = bpy.data.actions["parado"]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; g["sc"].frame_set(20)
import numpy as np
LOOKS = (("443F3D", "6B3A33"), ("8A4A2B", "4E6B3A"), ("C9A66B", "3C5E7A"), ("8E8A93", "8A5A1E"))          # cabelo, olhos
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
code = lambda h: lin(np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)]))
def recolor(n, hair, eyes):
    """A mesma conta do jogo: o alfa da pintura diz o que muda de cor."""
    src = bpy.data.images.load(os.path.join(HERE, n + "_jogo.png")); src.alpha_mode = "CHANNEL_PACKED"; a = np.array(src.pixels[:], dtype=np.float32).reshape(-1, 4); m = a[:, 3:4]; rgb = lin(a[:, :3])
    a[:, :3] = srgb(np.where(m < .25, rgb * code(eyes) / code("6B3A33"), np.where(m < .75, rgb * code(hair) / code("443F3D"), rgb))); a[:, 3] = 1
    out = bpy.data.images.new(n + hair, *src.size); out.pixels[:] = a.ravel(); return out
for i, mood in enumerate((0, 3, 6, 9)):
    for n, m in (("corpo", "Corpo"), ("rosto", "Rosto")):
        img = recolor(n, *LOOKS[i])
        for node in bpy.data.materials[m].node_tree.nodes:
            if node.type == "TEX_IMAGE": node.image = img
    face(mood); shoot(f"cor{i}", (20, -18, 12, -25)[i], 5, 0.56, (560, 560), (0, -0.01, 1.56))
