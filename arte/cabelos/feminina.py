"""O corpo feminino e a mesma malha com outra forma, "feminina": os mesmos ossos, movimentos, armas e pintura servem para os dois.
Medidas do corpo: 1000 = altura; frente = -y. Medidas da cabeca: 735 = queixo, 1000 = topo."""
import math, os, sys, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import fio as F
from fio import MM, M, K, soft, lerp
sys.path.insert(0, F.BODY); import regioes as RG
from regioes import SX, SY, SZ, LU, LF, WX, mz, my, D
S = MM.S; J = {k: Vector((x * S, my(s), mz(y))) for k, (x, y, s) in D["joints"].items()}; KN, AN = J["lowerleg"], J["foot"]
def curve(p, x):
    if x <= p[0][0]: return p[0][1]
    for (a, u), (b, v) in zip(p, p[1:]):
        if x <= b: return u + (v - u) * soft((x - a) / (b - a))
    return p[-1][1]
WAIST = J["spine"].z + 14; HIP = J["hips"].z - 22; BUST = SZ - 62; CROTCH = mz(D["crotch"])
WX_ = [(CROTCH, 1.0), (HIP, 1.11), (WAIST - 34, .955), (WAIST + 12, .70), (WAIST + 62, .79), (SZ - 40, .865), (SZ + 40, .90)]
WY_ = [(CROTCH, 1.0), (HIP, 1.06), (WAIST - 30, .96), (WAIST + 8, .80), (WAIST + 60, .87), (SZ, .91), (SZ + 40, .94)]
def body(p, cloth=False):
    x, y, z = abs(p.x), p.y, p.z; s = 1 if p.x >= 0 else -1
    if z < CROTCH - 6 and not cloth or z < CROTCH - 6:                                    # perna: panturrilha e tornozelo mais finos; o pe um pouco menor
        o, i, b, f = [MM.smooth([(q[0], q[k]) for q in D["leg"]], 1000 - max(z, 60)) for k in range(1, 5)]; cx, cy = (o + i) / 2 * S, (my(b) + my(f)) / 2; k = curve([(20, .94), (AN.z + 10, .80), (AN.z + 90, .84), (KN.z, .84), (KN.z + 70, .97), (CROTCH - 6, 1.05)], z)
        if cloth: k = lerp(.965, 1, soft((z - CROTCH + 90) / 80))
        if z < 60: k = lerp(.94, k, soft((z - 24) / 30)); cy = lerp(J["foot"].y - 30, cy, soft((z - 24) / 30))
        return Vector((s * (cx + (x - cx) * k), cy + (y - cy) * k, z))
    if z > mz(D["neck"][0][0]) - 4 and x < 62 and not cloth:                              # pescoco mais fino, sem mexer na emenda com a cabeca
        w, b, f = [MM.smooth([(q[0], q[k]) for q in D["neck"]], 1000 - z) for k in (1, 2, 3)]; cy = (my(b) + my(f)) / 2; q = curve([(SZ + 14, .955), (SZ + 40, .76), (MM.CHIN - 6, .78), (MM.CHIN + 34, 1)], z); return Vector((p.x * q, cy + (y - cy) * q, z))
    arm = soft((x - SX + 34) / 46) * soft((z - SZ + 88) / 34); q = Vector((p.x * curve(WX_, z), 0, z)); mid = 6 * soft((z - WAIST) / 60); q.y = mid + (y - mid) * curve(WY_, z)
    front = soft((mid - y) / 26); g = math.exp(-((z - BUST) / (34 if z < BUST else 50)) ** 2); q.y -= 11 * front * g * (math.exp(-((x - 31) / 27) ** 2) if not cloth else max(math.exp(-((x - 29) / 34) ** 2), .85 * soft((48 - x) / 24)))      # busto discreto: na roupa, o pano atravessa reto de um lado ao outro
    if arm > 0:
        k = curve([(SX - 20, .84), (SX + 26, .72), (SX + LU * .6, .72), (SX + LU, .78), (SX + LU + 30, .78), (WX - 26, .84), (WX + 6, 1.0)], x); a = Vector((s * (x - 15 * soft((SX + LU - x) / LU)), SY + (y - SY) * k, SZ + (z - SZ) * k - 3 * soft((SX + 40 - x) / 50))); q = q.lerp(a, arm)
    return q
def head(p):
    """Maxilar e queixo mais estreitos, nariz menor, olhos um pouco maiores."""
    x, y, z = abs(p.x), p.y, p.z; s = 1 if p.x >= 0 else -1; front = soft((26 - y) / 40)
    k = curve([(735, .76), (752, .81), (775, .87), (800, .925), (832, .985), (850, 1)], z); x2 = lerp(x, x * k, front); z2 = z + 2.2 * soft((752 - z) / 16) * front; y2 = y + 2.6 * math.exp(-((z - 807) / 13) ** 2) * math.exp(-(x / 14) ** 2) * front
    if front > 0:
        ex, ez = M.GAZE, 853.5; r = math.hypot((x - ex) / 1.15, z - ez); e = .125 * soft((46 - r) / 24) * front; x2 += (x - ex) * e; z2 += (z - ez) * e * 1.15
    return Vector((s * x2, y2, z2))
def apply():
    for name in ("Pele", "Roupa", "Rosto"):
        o = bpy.data.objects[name]; me = o.data
        if me.shape_keys is None: o.shape_key_add(name="normal")
        key = me.shape_keys.key_blocks.get("feminina") or o.shape_key_add(name="feminina", from_mix=False); key.value = 0; pts = [v.co / K for v in me.vertices]
        if name == "Rosto": out = [F.to_body(head(F.from_body(p * K))) for p in pts]; details(me, out)
        else:
            ear = 118 / 1.2; out = []
            for p in pts: out.append((F.to_body(head(F.from_body(p * K))) if name == "Pele" and p.z > MM.CHIN + 26 and p.length and abs(p.x) > 60 else body(p, name == "Roupa") * K))
        for i, q in enumerate(out): key.data[i].co = q
def details(me, out):
    """Sobrancelha mais fina e mais alta; cilios de cima mais cheios, com a ponta puxada."""
    uv = me.uv_layers[0].data; at = {}
    for l in me.loops: at[l.vertex_index] = tuple(round(c, 4) for c in uv[l.index].uv)
    where = lambda n: sorted(i for i, u in at.items() if u == tuple(round(c, 4) for c in M.swatch(n))); u = K * MM.HS
    b = where("sobrancelha"); assert len(b) == 72, len(b)
    for s in range(2):
        for c in range(12):
            lo, md, hi = (b[s * 36 + r * 12 + c] for r in range(3)); m = (out[lo] + out[hi]) / 2; t = c / 11; k = lerp(.52, .44, t); up = Vector((0, 0, (1.6 + 2.2 * math.sin(math.pi * min(t * 1.2, 1))) * u))
            for i in (lo, md, hi): out[i] = m + (out[i] - m) * k + up
    n = where("linha"); first = [n[0], n[0] + 51]; assert n[101] == n[0] + 101
    for f in first:
        for c in range(17):
            lo, md, hi = (f + r * 17 + c for r in range(3)); t = min(c / 14, 1); d = out[hi] - out[lo]; out[hi] = out[hi] + d * (.18 + .60 * t); out[md] = out[md] + d * .1 * t
            if c >= 15:
                o = Vector((1 if out[hi].x > 0 else -1, .25, .55)) * (1.6 if c == 15 else 3.2) * u
                for i in (lo, md, hi): out[i] = out[i] + o
