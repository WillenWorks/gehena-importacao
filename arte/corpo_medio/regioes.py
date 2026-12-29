"""Lugares do corpo usados por quem modela e por quem pinta: braco, mao, dedos, e onde cada pedaco da pele cai na pintura (256 x 256)."""
import math, medidas_molde as MM
NECK_Y, NECK_Z = 12, 744
D = MM.D; S = MM.S; mz, my = MM.Z, MM.Y
SX, SZ = D["shoulder"][0] * S, mz(D["shoulder"][1]); LU, LF, LH = (v * S for v in D["arm"]); SY = my(D["side"] - 8)
W0 = 378; HK = LH / 112; WX = SX + LU + LF                                             # punho
def hand(x, y=0.0, z=0.0): return (WX + (x - W0) * HK, SY + y * HK, SZ + z * HK)      # mao aberta, palma para baixo: x para a ponta dos dedos, -y para o polegar, z costas da mao
# cada dedo: base no punho, no, juntas e ponta (x, y, z, grossura)
FINGERS = {
    "indicador": [(390, -8, 0, 9.0), (431, -25.5, 1.5, 9.8), (445, -28.5, 1.5, 8.4), (458, -31, .5, 8.6), (465, -32, -.5, 7.6), (472, -32.8, -1.6, 7.6), (483, -33.5, -4, 6.0)],
    "medio": [(390, -2, 1.5, 9.0), (435, -8.2, 3.5, 10.2), (450, -9.2, 3.2, 8.7), (465, -10, 1.8, 8.9), (473, -10.4, .4, 7.8), (481, -10.7, -1, 7.8), (493, -11, -3.6, 6.1)],
    "anelar": [(390, 4, 1.5, 8.8), (432, 9, 2.5, 9.8), (446, 10.6, 2.3, 8.3), (459, 12, 1, 8.5), (467, 12.7, -.3, 7.5), (474, 13.2, -1.6, 7.5), (485, 13.8, -4.2, 5.9)],
    "minimo": [(390, 10, 0, 8.4), (424, 24.5, -.5, 8.8), (435, 27.6, -.8, 7.2), (445, 30, -1.6, 7.4), (451, 31.2, -2.6, 6.5), (457, 32.2, -3.6, 6.5), (466, 33.4, -5.6, 5.2)]}
JOINTS = (1, 3, 5)                                                                    # onde dobram
THUMB = [(388, -10, -3, 10), (400, -24, -8, 11.2), (413, -37, -12, 9.6), (421, -44, -14, 8.6), (428, -50, -15.5, 9.0), (437, -57, -17.5, 8.0), (446, -63.5, -20, 5.8)]
BOX = dict(pescoco=(120, 196, 132, 56), braco_f=(122, 0, 130, 26), braco_t=(122, 27, 130, 26), perna_f=(122, 54, 30, 98), perna_t=(153, 54, 30, 98), torso_f=(184, 54, 33, 66), torso_t=(218, 54, 33, 66), orelha=(186, 124, 32, 46), mao_c=(0, 130, 60, 60), mao_p=(61, 130, 60, 60), pe_c=(0, 193, 44, 62), pe_f=(46, 193, 66, 30), pe_d=(46, 225, 66, 30))
A0, A1 = 55, WX + 12; AS = 129 / (A1 - A0); LS = .27; TS = .30; HS_ = .462 / HK; FS = .40; FY = my(D["foot"][0][0]) + 12; NZ = MM.CHIN + 82
def uv(where, x, y, z):
    """Ponto do lado esquerdo do corpo -> lugar na pintura."""
    b = BOX[where]
    if where == "pescoco": u, v = 1 + math.degrees(math.atan2(max(x, 0), NECK_Y - y)) / 180 * 130, (862 - z) * .44      # enrolado: 0 na frente, 180 na nuca
    elif where.startswith("braco"): u, v = (x - A0) * AS, 13 - (z - SZ) * AS
    elif where.startswith("perna"): u, v = 1 + (x - 6) * LS, 97 - z * LS
    elif where.startswith("torso"): u, v = 1 + x * TS, (NZ - z) * TS
    elif where.startswith("mao"): u, v = 1 + (x - WX + 10 * HK) * HS_, 35 + (y - SY) * HS_
    elif where == "pe_c": u, v = 2 + (x - 40) * FS, (FY - y) * FS + 1
    else: u, v = 1 + (FY - y) * FS, 28 - z * FS
    return b[0] + min(max(u, .2), b[2] - .2), b[1] + min(max(v, .2), b[3] - .2)
def where(x, y, z, n):
    if z < mz(D["crotch"]) - 10:
        if z < 34 or (z < 74 and y < my(D["joints"]["foot"][2]) - 34): return "pe_c" if n[2] > .55 else "pe_f" if n[0] > 0 else "pe_d"
        return "perna_f" if n[1] < 0 else "perna_t"
    if x > WX - 4 * HK: return "mao_c" if n[2] > -.38 else "mao_p"
    if z > NECK_Z and x < 74: return "pescoco"
    if x > SX - 6 and z < SZ + 60: return "braco_f" if n[1] < 0 else "braco_t"
    return "torso_f" if n[1] < 0 else "torso_t"
# ------------------------------------------------------------ regata: decote e cavas
def _curve(p, n):
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(p) - 1); k = min(int(f), len(p) - 2); t = f - k; q = [p[max(k - 1, 0)], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]]
        out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(*q)))
    return out
def neckline(front):
    n = D["neckline"]; x, y = n[0]; top = [(x, y - 40), (x, y)]
    return top + _curve([(a, b) for a, b in n] if front else [(x, y), (x * .86, y + 7), (x * .55, y + 11), (0, y + 12)], 24)[1:]
ARM_Y = D["shoulder"][1] + 84; _T = D["shirt"][0][0]; _W = max(r[1] for r in D["shirt"][:12])
def arm_x(y): t = min(max((y - _T) / (ARM_Y - _T), 0), 1); return _W * (.77 + .06 * t + .17 * t ** 5)
