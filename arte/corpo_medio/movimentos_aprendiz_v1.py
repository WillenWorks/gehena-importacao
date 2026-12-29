"""Luta do Aprendiz: quem nunca segurou uma arma. Serve para faca e espada curta. Rodado depois de movimentos.py.
O corpo dele: peso atras, joelhos para dentro, braco duro longe do corpo, a outra mao sem saber onde ficar. Erra pelo excesso e e puxado pela arma."""
GREEN = (0, .030, -.050, -8, 2, -2, 0, -.19, -.45, 1.17, .04, -.50, .86, .34, -.27, 1.24, -.3, -.5, .8, 3)
LEAD0, REAR0, TOES_IN = -.085, .075, (.030, -7, -9, .040, 9, -12)
def green(base=GREEN, **k): return move(base, **k)
def nervous(t):
    """Sobe e desce depressa, a ponta da arma treme e o olhar vai e volta."""
    b, w, lag = (1 - math.cos(2 * TAU * t)) / 2, math.sin(TAU * t), math.sin(TAU * (t - .15)); tiny = math.sin(5 * TAU * t)
    return fighter(green(x=.012 * w, z=-.052 - .016 * b, hip=-10 - 2.5 * w, chest=2 + 3 * lag, lean=-2 + 1.5 * b, tip=1.5 * w, rz=1.17 - .018 * b + .004 * tiny, rwx=.04 + .05 * lag + .022 * tiny, rwz=.86 + .03 * tiny, lx=.34 + .012 * lag, lz=1.24 - .030 * b, heel=3 + 3 * b), head=7 - 2 * b, palm=.6, lead=(LEAD0, 0, 0), rear=(REAR0, 0), feet=TOES_IN, look=(7 * lag, 2 * w))
bake("aprendiz_guarda", 1.5, nervous)
def rookie(name, seconds, keys, lead=((0, LEAD0, 0, 0),), rear=((0, REAR0, 0),), **k): act(name, seconds, [(0, *GREEN), *keys, (seconds, *GREEN)], lead=lead, rear=rear, feet=TOES_IN, palm=((0, .6),), **k)
# 1. Talho: puxa demais para tras, gira de olhos arregalados, a arma leva o corpo junto e ele da um passo para nao cair. Encosta em 0,38 s.
rookie("aprendiz_talho", 1.10, [
    (.10, *green(y=.030, z=-.062, hip=-20, chest=-10, lean=2, tip=-3, rx=-.34, ry=-.28, rz=1.16, rwx=-.45, rwy=-.35, rwz=.80, lx=.23, ly=-.36, lz=1.18, heel=2)),
    (.21, *green(y=.044, z=-.040, hip=-40, chest=-34, lean=-3, tip=-7, rx=-.52, ry=.02, rz=1.27, rwx=-.62, rwy=.55, rwz=.55, lx=.16, ly=-.42, lz=1.22, heel=0)),
    (.29, *green(y=.030, z=-.044, hip=-38, chest=-36, lean=0, tip=-6, rx=-.53, ry=.00, rz=1.27, rwx=-.75, rwy=.55, rwz=.34, lx=.18, ly=-.40, lz=1.21, heel=8)),
    (.38, *green(y=-.050, z=-.074, hip=6, chest=8, lean=12, tip=4, rx=-.12, ry=-.64, rz=1.17, rwx=-.12, rwy=-.98, rwz=.12, lx=.36, ly=-.12, lz=1.20, heel=30)),
    (.46, *green(x=.024, y=-.066, z=-.082, hip=34, chest=36, lean=17, tip=11, rx=.25, ry=-.50, rz=1.05, rwx=.88, rwy=-.46, rwz=-.05, lx=.50, ly=.08, lz=1.20, heel=42)),
    (.56, *green(x=.040, y=-.060, z=-.088, hip=42, chest=42, lean=19, tip=14, rx=.32, ry=-.36, rz=1.02, rwx=.95, rwy=-.12, rwz=-.14, lx=.54, ly=.12, lz=1.25, heel=40)),
    (.70, *green(x=.026, y=-.030, z=-.096, hip=28, chest=28, lean=20, tip=8, rx=.22, ry=-.38, rz=1.00, rwx=.80, rwy=-.55, rwz=.05, lx=.47, ly=-.02, lz=1.17, heel=26)),
    (.86, *green(x=.006, y=.008, z=-.076, hip=4, chest=10, lean=10, tip=1, rx=-.04, ry=-.42, rz=1.05, rwx=.25, rwy=-.72, rwz=.60, lx=.34, ly=-.18, lz=1.16, heel=10)),
    (.99, *green(z=-.060, hip=-9, chest=3, lean=4, rx=-.15, rz=1.10))], cut=True,
    lead=((0, LEAD0, 0, 0), (.27, LEAD0, 0, 0), (.33, -.13, .035, -10), (.39, -.17, 0, 0), (.74, -.17, 0, 0), (.83, -.12, .025, 6), (.92, LEAD0, 0, 0)),
    rear=((0, REAR0, 0), (.44, REAR0, 0), (.52, .02, .05), (.60, -.02, 0), (.84, -.02, 0), (.92, .03, .03), (1.0, REAR0, 0)),
    head=((0, 7), (.24, -4), (.40, 4), (.58, 8), (.9, 7)), look=((0, 0, 0), (.24, 4, -3), (.40, -6, 4), (.56, -22, 8), (.80, -6, 2), (1.1, 0, 0)))
# 2. Pancada: como quem prega um prego, de olhos fechados; o peso da arma puxa o tronco para baixo e ele a levanta de volta. Encosta em 0,42 s.
rookie("aprendiz_pancada", 1.15, [
    (.11, *green(y=.018, z=-.088, hip=-8, chest=2, lean=10, rx=-.20, ry=-.34, rz=1.06, rwx=.02, rwy=-.55, rwz=.80, lx=.24, ly=-.30, lz=1.08, heel=8)),
    (.23, *green(y=.030, z=-.018, hip=-12, chest=-6, lean=-6, rx=-.26, ry=-.16, rz=1.60, rwx=-.10, rwy=.20, rwz=1, lx=.26, ly=-.28, lz=1.40, heel=14)),
    (.33, *green(y=.046, z=.000, hip=-13, chest=-9, lean=-13, tip=-2, rx=-.20, ry=.02, rz=1.74, rwx=-.05, rwy=.88, rwz=.42, lx=.25, ly=-.26, lz=1.48, heel=20)),
    (.42, *green(y=-.030, z=-.096, hip=-3, chest=6, lean=24, rx=-.10, ry=-.68, rz=1.22, rwx=.02, rwy=-.90, rwz=.42, lx=.36, ly=.02, lz=1.18, heel=28)),
    (.49, *green(y=.000, z=-.158, hip=0, chest=8, lean=44, rx=-.06, ry=-.60, rz=.80, rwx=.05, rwy=-.92, rwz=-.42, lx=.42, ly=.16, lz=1.12, heel=26)),
    (.60, *green(y=.006, z=-.164, hip=1, chest=8, lean=47, rx=-.05, ry=-.56, rz=.75, rwx=.06, rwy=-.90, rwz=-.46, lx=.42, ly=.18, lz=1.12, heel=24)),
    (.74, *green(y=.022, z=-.128, hip=-3, chest=6, lean=33, rx=-.09, ry=-.48, rz=.84, rwx=.05, rwy=-.98, rwz=-.10, lx=.38, ly=.06, lz=1.10, heel=16)),
    (.89, *green(y=.034, z=-.066, hip=-8, chest=2, lean=4, rx=-.15, ry=-.38, rz=1.10, rwx=.02, rwy=-.72, rwz=.62, lx=.33, ly=-.16, lz=1.16, heel=6)),
    (1.02, *green(y=.026, z=-.050, lean=1, rz=1.15))], cut=True,
    lead=((0, LEAD0, 0, 0), (.30, LEAD0, 0, 0), (.36, -.11, .05, -8), (.42, -.14, 0, 0), (.80, -.14, 0, 0), (.88, -.11, .025, 5), (.97, LEAD0, 0, 0)),
    head=((0, 7), (.22, 5), (.33, 12), (.42, 10), (.60, -8), (.80, 0), (1.0, 7)), look=((0, 0, 0), (.33, -8, 3), (.44, -14, 6), (.62, 0, 0), (1.15, 0, 0)))
# 3. Cutucada: estica o braco o mais longe que da, com o resto do corpo fugindo e o rosto virado; puxa de volta correndo. Encosta em 0,34 s.
rookie("aprendiz_cutucada", 0.98, [
    (.10, *green(y=.030, z=-.070, hip=-18, chest=-6, lean=3, rx=-.23, ry=-.28, rz=1.12, rwx=.03, rwy=-.82, rwz=.55, lx=.25, ly=-.30, lz=1.20, heel=2)),
    (.20, *green(y=.046, z=-.078, hip=-26, chest=-15, lean=2, tip=-2, rx=-.29, ry=-.14, rz=1.14, rwx=.06, rwy=-.95, rwz=.26, lx=.20, ly=-.34, lz=1.24, heel=0)),
    (.26, *green(y=.040, z=-.080, hip=-24, chest=-15, lean=4, tip=-2, rx=-.29, ry=-.14, rz=1.14, rwx=.05, rwy=-.98, rwz=.18, lx=.20, ly=-.32, lz=1.25, heel=4)),
    (.34, *green(y=.020, z=-.100, hip=10, chest=20, lean=24, tip=-4, rx=-.07, ry=-.84, rz=1.09, rwx=.02, rwy=-1, rwz=-.02, lx=.38, ly=.14, lz=1.28, heel=16)),
    (.42, *green(y=.028, z=-.106, hip=12, chest=22, lean=26, tip=-5, rx=-.06, ry=-.85, rz=1.08, rwx=.02, rwy=-1, rwz=-.04, lx=.39, ly=.17, lz=1.30, heel=15)),
    (.54, *green(y=.060, z=-.080, hip=-8, chest=2, lean=2, tip=0, rx=-.20, ry=-.36, rz=1.16, rwx=.05, rwy=-.90, rwz=.40, lx=.30, ly=-.14, lz=1.30, heel=0)),
    (.66, *green(y=.066, z=-.060, hip=-14, chest=-2, lean=-6, rx=-.22, ry=-.28, rz=1.20, rwx=.04, rwy=-.62, rwz=.78, lx=.26, ly=-.26, lz=1.26, heel=0)),
    (.82, *green(y=.036, z=-.058, hip=-11, chest=1, lean=0, rx=-.18, ry=-.37, rz=1.15))],
    lead=((0, LEAD0, 0, 0), (.24, LEAD0, 0, 0), (.29, -.13, .035, -10), (.34, -.17, 0, -4), (.46, -.17, 0, 0), (.52, -.11, .05, 0), (.60, -.05, 0, 0), (.74, -.05, 0, 0), (.81, -.07, .015, 0), (.88, LEAD0, 0, 0)),
    head=((0, 7), (.20, 0), (.34, -12), (.44, -12), (.60, 4), (.9, 7)), look=((0, 0, 0), (.20, 4, 0), (.34, 34, 10), (.44, 36, 10), (.60, 4, 0), (.98, 0, 0)))
