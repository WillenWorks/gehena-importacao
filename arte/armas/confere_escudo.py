"""O escudo contra a lamina, o corpo e o chao, quadro a quadro. Uso: blender --background <arquivo.blend> --python confere_escudo.py -- <movimentos> <arma>
lamina: pontos da arma a menos de 0,8 cm do disco; corpo: quanto a pele ou a roupa entra nele (fora o braco que o segura); punho: dobra e desvio, em graus; face: para onde olha."""
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import armas
ACTS, ARM = sys.argv[sys.argv.index("--") + 1:][:2]; rig = bpy.data.objects["Esqueleto"]; sc = bpy.context.scene; rig.animation_data_create(); w = armas.hang(rig, ARM); C = armas.SHIELD_CENTER
BODY = [bpy.data.objects[n] for n in ("Pele", "Roupa", "Regata", "Short", "Rosto") if n in bpy.data.objects]; blade = [v.co.copy() for v in w.data.vertices]; SKIP = {}
for o in BODY:
    m = o.modifiers.get("Contorno"); o.modifiers.remove(m) if m else None
    ids = {g.index for g in o.vertex_groups if g.name.endswith(".l") and g.name.split(".")[0].rstrip("123") in ("hand", "wrist", "indicador", "medio", "anelar", "minimo", "polegar", "torcao", "lowerarm", "cotovelo", "giro")}; SKIP[o.name] = {v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > .2}
def move(b): b = rig.pose.bones[b]; return b.matrix @ b.bone.matrix_local.inverted()
def depth(p):
    """Quanto o ponto esta dentro do disco (m), em coordenadas do escudo; < 0 fora."""
    r = math.hypot(p.x, p.y); mid = .036 * (1 - min(r / .23, 1) ** 1.6) + .004; half = .008; return min(.232 - r, half - abs(p.z - mid))
for name in ACTS.split(","):
    a = bpy.data.actions[name]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; last = int(a.frame_range[1]); cut, deep, wrist, low = [], [], 0, 9; faces = []
    for f in range(0, last + 1, 2):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); s = move(armas.SHIELD_BONE); inv = s.inverted(); h = move("handslot.r"); d = max(depth(inv @ (h @ p) - C) for p in blade); d2 = 0
        if d > -.008: cut.append((f, round((d + .008) * 100, 1)))
        for o in BODY:
            e = o.evaluated_get(dg); me = e.to_mesh(); d2 = max([d2, *[depth(inv @ v.co - C) for v in me.vertices if v.index not in SKIP[o.name]]]); e.to_mesh_clear()
        if d2 > .002: deep.append((f, round(d2 * 100, 1)))
        q = rig.pose.bones["wrist.l"].matrix.to_3x3() @ rig.pose.bones["wrist.l"].bone.matrix_local.to_3x3().inverted(); g = s.to_3x3(); wrist = max(wrist, math.degrees((q @ Vector((1, 0, 0))).angle(g @ Vector((1, 0, 0))))); n = (g @ Vector((0, 0, 1))).normalized(); faces.append((round(math.degrees(math.atan2(n.x, -n.y))), round(math.degrees(math.asin(n.z))))); low = min(low, min((s @ (C + Vector((.23 * math.cos(t / 3), .23 * math.sin(t / 3), 0)))).z for t in range(19)))
    print("ESCUDO", name, "| lamina", cut or "livre", "| corpo", deep or "livre", f"| punho {wrist:.0f} | baixo {low * 100:.0f} cm | face", faces[::max(len(faces) // 6, 1)], flush=True)
