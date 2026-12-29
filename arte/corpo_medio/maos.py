"""Dedos em cada movimento. A mao que segura a arma fecha em volta do cabo (pega.json); a outra tem abertura propria. Rodado por corpo.py e rapido.py, depois dos movimentos."""
import json
FIST, SOFT, OPEN, GRIP = (82, 96), (24, 30), (4, 6), (68, 84)
# Dedos por movimento: os dois lados, ou (esquerdo, direito). A direita quase sempre segura a arma.
HANDS = {"parado": SOFT, "parado_cajado": (SOFT, GRIP), "andar": (30, 38), "correr": (62, 78), "apanhar": ((40, 50), FIST), "cair": (18, 24), "conjurar": ((20, 24), FIST), "conjurar_alto": ((16, 20), FIST), "conjurar_baixo": ((8, 12), FIST), "lancar_baixo": ((14, 18), FIST), "ajeitar": (SOFT, GRIP), "vitoria": (SOFT, GRIP), "defender": (OPEN, FIST), "lancar": (OPEN, FIST), "interagir": ((10, 14), GRIP), "levantar": (12, 16), "bocejar": (12, 16), "olhar": SOFT, "sacar": ((30, 38), GRIP), "guardar": ((30, 38), GRIP), "sacar_costas": ((34, 42), FIST), "guardar_costas": ((34, 42), FIST), "sacar_arco": (FIST, SOFT), "guardar_arco": (FIST, SOFT), "andar_armado": ((30, 38), GRIP), "correr_armado": ((62, 78), FIST), "aprendiz_guarda": ((60, 74), GRIP)}
def bend(name, side):
    h = HANDS.get(name, FIST); return h if not isinstance(h[0], tuple) else h[0 if side == "l" else 1]
GRASP = {int(k): v for k, v in json.load(open(os.path.join(HERE, "pega.json"))).items()}; MEET_ = ("indicador", "medio", "anelar", "minimo")
SEAT = {"aprendiz": (3, 5), "espadachim": (26, 34), "mago": (14, 20), "clerigo": (10, 14), "arqueiro": (22, 28)}      # dedos de quem descansa
for who, h in SEAT.items(): HANDS.update({f"{k}_{who}": h for k in ("sentar", "sentado", "erguer")})
EMPTY = {"atirar", "parado", "andar", "correr", "bocejar", "olhar", "sacar_arco", "guardar_arco", *[k for k in HANDS if k.startswith(("sentar_", "sentado_", "erguer_"))]}      # nada na mao direita
def holds(name, side):
    if name.startswith("arco_"): return side == "l"
    return side == "r" and name not in EMPTY or side == "l" and (name.startswith(("escudo_", "montante_", "cajado_")) and name not in ("cajado_andar", "cajado_correr"))      # a esquerda fecha na alca do escudo
HANDS.update({"lamina_guarda": ((58, 72), FIST), "faca_guarda": ((22, 30), FIST), "machado_guarda": ((50, 62), FIST)})
CLOSE = {"sacar": [(0, 0), (.09, 0), (.17, 1)], "guardar": [(0, 1), (.67, 1), (.78, 0)], "sacar_costas": [(0, 0), (.10, 0), (.20, 1)], "guardar_costas": [(0, 1), (.67, 1), (.78, 0)], "escudo_sacar": [(0, 0), (.09, 0), (.17, 1)], "escudo_guardar": [(0, 1), (.67, 1), (.78, 0)], "montante_sacar": [(0, 0), (.10, 0), (.20, 1)], "montante_guardar": [(0, 1), (.67, 1), (.78, 0)]}      # quando a mao fecha no cabo, ou solta
CLOSE.update({"cajado_sacar": [(0, 0), (.10, 0), (.20, 1)], "cajado_guardar": [(0, 1), (.70, 1), (.81, 0)]}); HANDS.update({"cajado_andar": ((30, 38), FIST), "cajado_correr": ((62, 78), FIST)})
CLOSE_L = {"cajado_estocada": [(0, 1), (.03, 1), (.12, 0), (.82, 0), (.98, 1)], "cajado_cravar": [(0, 1), (.05, 1), (.13, 0), (.74, 0), (.92, 1)], "cajado_sacar": [(0, 0), (.58, 0), (.70, 1)], "cajado_guardar": [(0, 1), (.03, 1), (.15, 0)]}      # quando a esquerda solta e volta a haste
WANDS_ = {"guarda": (12, 18), "estalo": (12, 18), "risco": (12, 18), "fundo": (12, 18), "conjurar": (6, 9), "disparar": (6, 9), "aparar": (10, 14), "aparar_alto": (10, 14), "andar": (30, 38), "correr": (62, 78)}; HANDS.update({"varinha_" + k: (v, FIST) for k, v in WANDS_.items()})      # com a varinha a esquerda fica aberta
RITES_ = {"guarda": (8, 12), "descida": (8, 12), "diagonal": (8, 12), "peito": (8, 12), "conjurar": (1, 2), "disparar": (1, 2), "aparar": (62, 76), "aparar_alto": (62, 76), "andar": (30, 38), "correr": (62, 78), "sacar": (24, 30), "guardar": (24, 30)}; HANDS.update({"adaga_" + k: (v, FIST) for k, v in RITES_.items()})      # com a adaga a esquerda vai na frente, aberta
CLOSE.update({"adaga_sacar": CLOSE["sacar"], "adaga_guardar": CLOSE["guardar"]})
CLERIC_ = {"cetro_guarda": (14, 20), "cetro_desce": (14, 20), "cetro_abre": (14, 20), "cetro_ergue": (14, 20), "cetro_conjurar": (10, 14), "cetro_disparar": (10, 14), "cetro_aparar": (30, 38), "cetro_aparar_alto": (30, 38), "cetro_andar": (24, 30), "cetro_correr": (62, 78),
    "martelo_guarda": (36, 46), "martelo_marreta": (36, 46), "martelo_roda": (36, 46), "martelo_sobe": (36, 46), "martelo_conjurar": (10, 14), "martelo_disparar": (10, 14), "martelo_aparar": (6, 9), "martelo_aparar_alto": (6, 9), "martelo_andar": (30, 38), "martelo_correr": (62, 78)}; HANDS.update({k: (v, FIST) for k, v in CLERIC_.items()})      # Clerigo: calmo com o cetro; com o martelo a esquerda abre e fecha para se equilibrar
BOW_ = ("arco_guarda", "arco_atirar", "arco_aparar", "arco_aparar_alto", "arco_andar", "arco_correr"); EMPTY |= set(BOW_); HANDS.update({k: (FIST, (20, 74)) for k in BOW_})      # Arqueiro: tres dedos na corda; a esquerda fecha no arco
HANDS["arco_correr"] = (FIST, (72, 88)); LOOSE_ = {"arcada_guarda": (22, 30), "arcada_desce": (22, 30), "arcada_volta": (22, 30), "arcada_ponta": (22, 30), "arcada_aparar": (8, 12), "arcada_aparar_alto": (8, 12), "arcada_andar": (30, 38), "arcada_correr": (62, 78), "mateira_guarda": (46, 58), "mateira_talho": (46, 58), "mateira_lasca": (46, 58), "mateira_bote": (46, 58), "mateira_aparar": (68, 82), "mateira_aparar_alto": (68, 82), "mateira_andar": (30, 38), "mateira_correr": (62, 78)}; HANDS.update({k: (v, FIST) for k, v in LOOSE_.items()})
def grasp_at(tilt):
    """Dobras da mao para a inclinacao da arma, entre duas da tabela."""
    ks = sorted(GRASP); tilt = min(max(tilt, ks[0]), ks[-1]); a = max(k for k in ks if k <= tilt); b = min((k for k in ks if k > a), default=a); u = (tilt - a) / (b - a) if b > a else 0
    return {f: [x + (y - x) * u for x, y in zip(GRASP[a][f], GRASP[b][f])] for f in GRASP[a]}
def grasp(a, side):
    """Quadro a quadro, os dedos acompanham o cabo quando a arma inclina dentro da mao."""
    s = 1 if side == "l" else -1; slot = "handslot." + side; r = REAL[slot]; cs = {c.array_index: c for bag in curves(a) for c in bag.fcurves if c.data_path == f'pose.bones["{slot}"].rotation_quaternion'}; first, last = map(int, a.frame_range)
    def tilt(f): q = r @ Quaternion([cs[i].evaluate(f) for i in range(4)]) @ r.inverted(); return s * ((math.degrees(2 * math.atan2(q.z, q.w)) + 180) % 360 - 180)
    fs = sorted({*range(first, last + 1, 2), last}); ts = [tilt(f) for f in fs]
    if max(ts) - min(ts) < .5: fs, ts = fs[:1], ts[:1]
    for f, t in zip(fs, ts):
        g = grasp_at(t)
        for name in MEET_:
            for i, bone in enumerate(BONES[name]): key(f"{bone}.{side}", f, world(f"{bone}.{side}", ("Z", s * g[name][3 + i]), ("Y", s * g[name][i])))      # primeiro para o lado, depois dobra
        x = g["polegar"]
        for bone, turn in zip(("polegar1.", "polegar2.", "polegar3."), ((("X", x[0]), ("Y", s * x[1]), ("Z", s * x[2])), (("Y", s * x[3]), ("Z", s * x[4])), (("Y", s * x[5]), ("Z", s * x[6])))): key(bone + side, f, world(bone + side, *turn))
def let_go(a, side):
    """Antes de pegar no cabo, ou depois de soltar, os dedos ficam meio abertos."""
    s = 1 if side == "l" else -1; first, last = map(int, a.frame_range); tracks = {c.data_path.split('"')[1] + str(c.array_index): c for bag in curves(a) for c in bag.fcurves if c.data_path.endswith("rotation_quaternion")}
    for name in (*MEET_, "polegar"):
        for i, bone in enumerate(BONES[name]):
            b = f"{bone}.{side}"; shut = {f: Quaternion([tracks[b + str(k)].evaluate(f) for k in range(4)]) for f in range(first, last + 1, 2)}; k_, wide, _ = LOOSE.get(name, (.6, 0, 0))
            open_ = Quaternion() if name == "polegar" else world(b, ("Y", s * (24 if i == 0 else 30 if i == 1 else 17) * k_), *([("Z", s * wide)] if i == 0 else []))
            for f, q in shut.items(): u = line((CLOSE_L if side == "l" else CLOSE).get(a.name) or CLOSE[a.name], f / FPS); key(b, f, open_.slerp(q if open_.dot(q) >= 0 else -q, u))
LOOSE = {"indicador": (.62, -3, 19), "medio": (.88, -1, 6), "anelar": (1.10, 2, -7), "minimo": (1.30, 6, -16)}      # solta, a mao fecha mais do minimo para o indicador; no punho os dedos se juntam em direcao a palma
# Dedos que mudam durante o movimento: (segundo, base, resto).
CURL = {("lamina_talho", "l"): [(0, 58, 72), (.20, 34, 44), (.36, 72, 86), (.85, 58, 72)], ("lamina_reves", "l"): [(0, 58, 72), (.33, 40, 52), (.85, 58, 72)], ("lamina_fundo", "l"): [(0, 58, 72), (.18, 46, 58), (.32, 10, 14), (.48, 14, 20), (.85, 58, 72)],
    ("faca_estocada", "l"): [(0, 22, 30), (.26, 40, 52), (.70, 22, 30)], ("faca_corte", "l"): [(0, 22, 30), (.27, 36, 46), (.72, 22, 30)], ("faca_abre", "l"): [(0, 22, 30), (.17, 6, 9), (.28, 48, 60), (.44, 52, 64), (1.0, 22, 30)],
    ("machado_fenda", "l"): [(0, 50, 62), (.26, 18, 24), (.44, 74, 88), (1.1, 50, 62)], ("machado_ceifa", "l"): [(0, 50, 62), (.26, 30, 40), (.44, 62, 76), (1.1, 50, 62)], ("machado_gancho", "l"): [(0, 50, 62), (.28, 60, 74), (.44, 20, 28), (1.1, 50, 62)],
    ("golpe", "l"): [(0, 74, 88), (.24, 52, 64), (.36, 86, 98), (.60, 80, 94), (.85, 74, 88)], ("golpe_volta", "l"): [(0, 74, 88), (.22, 60, 74), (.33, 86, 98), (.80, 74, 88)], ("golpe_forte", "l"): [(0, 74, 88), (.28, 30, 40), (.40, 86, 98), (.95, 74, 88)],
    ("estocada", "l"): [(0, 74, 88), (.22, 18, 24), (.33, 34, 44), (.48, 40, 52), (.75, 74, 88)], ("lancar", "l"): [(0, 20, 24), (.14, 48, 60), (.22, 0, 2), (.46, 5, 8), (.66, 50, 62), (.85, 74, 88)], ("apanhar", "l"): [(0, 74, 88), (.07, 14, 20), (.22, 40, 52), (.42, 74, 88)], ("apanhar_lado", "l"): [(0, 74, 88), (.07, 14, 20), (.24, 40, 52), (.46, 74, 88)],
    ("lancar_alto", "l"): [(0, 16, 20), (.18, 40, 52), (.30, 86, 98), (.95, 74, 88)], ("lancar_baixo", "l"): [(0, 8, 12), (.19, 46, 58), (.31, 4, 6), (.56, 10, 14), (.80, 74, 88)], ("apanhar_baixo", "l"): [(0, 74, 88), (.07, 20, 28), (.30, 50, 62), (.58, 74, 88)],
    ("defender", "l"): [(0, 74, 88), (.15, 4, 6), (1.05, 6, 9)], ("vitoria", "l"): [(0, 24, 30), (.35, 86, 98), (1.4, 86, 98), (1.9, 24, 30)], ("interagir", "l"): [(0, 24, 30), (.42, 6, 9), (.62, 40, 52), (.85, 46, 58), (1.3, 24, 30)], ("parado_armado", "l"): [(0, 74, 88)],
    ("aprendiz_talho", "l"): [(0, 60, 74), (.26, 14, 20), (.38, 50, 62), (.60, 16, 22), (.95, 60, 74)], ("aprendiz_pancada", "l"): [(0, 60, 74), (.28, 26, 34), (.42, 66, 80), (.56, 16, 22), (.95, 60, 74)], ("aprendiz_estocada", "l"): [(0, 60, 74), (.22, 10, 14), (.35, 40, 52), (.46, 14, 20), (.80, 60, 74)]}
CURL.update({("adaga_descida", "l"): [(0, 8, 12), (.18, 20, 26), (.36, 58, 72), (.85, 8, 12)], ("adaga_diagonal", "l"): [(0, 8, 12), (.18, 20, 26), (.36, 58, 72), (.85, 8, 12)], ("adaga_peito", "l"): [(0, 8, 12), (.36, 50, 62), (.85, 8, 12)], ("adaga_disparar", "l"): [(0, 1, 2), (.24, 0, 0), (.32, 14, 18), (.55, 6, 9), (.85, 8, 12)]})
CURL.update({("varinha_estalo", "l"): [(0, 12, 18), (.22, 34, 44), (.38, 5, 8), (.60, 8, 12), (.95, 12, 18)], ("varinha_risco", "l"): [(0, 12, 18), (.22, 40, 52), (.40, 5, 8), (.62, 8, 12), (.98, 12, 18)], ("varinha_fundo", "l"): [(0, 12, 18), (.24, 34, 44), (.42, 4, 6), (.64, 8, 12), (1.05, 12, 18)], ("varinha_disparar", "l"): [(0, 6, 9), (.17, 36, 46), (.31, 3, 5), (.60, 8, 12), (.95, 12, 18)]})
CURL.update({("martelo_marreta", "l"): [(0, 36, 46), (.34, 14, 20), (.50, 60, 74), (.68, 5, 8), (.95, 24, 30), (1.25, 36, 46)], ("martelo_roda", "l"): [(0, 36, 46), (.28, 20, 26), (.46, 52, 64), (.62, 6, 9), (.92, 24, 30), (1.25, 36, 46)], ("martelo_sobe", "l"): [(0, 36, 46), (.28, 40, 52), (.46, 30, 38), (.62, 4, 6), (.92, 20, 26), (1.25, 36, 46)],
    ("martelo_disparar", "l"): [(0, 10, 14), (.17, 34, 44), (.31, 8, 12), (.60, 20, 26), (1.0, 36, 46)], ("cetro_disparar", "l"): [(0, 10, 14), (.17, 34, 44), (.31, 5, 8), (.60, 10, 14), (1.0, 14, 20)]})
CURL.update({("arcada_ponta", "l"): [(0, 22, 30), (.19, 6, 9), (.36, 30, 38), (.90, 22, 30)], ("mateira_bote", "l"): [(0, 46, 58), (.17, 50, 62), (.32, 10, 14), (.50, 16, 22), (.90, 46, 58)], ("mateira_lasca", "l"): [(0, 46, 58), (.16, 60, 74), (.34, 22, 28), (.82, 46, 58)]})
CURL.update({("arco_atirar", "r"): [(0, 20, 74), (.495, 20, 74), (.525, 4, 8), (.62, 8, 12), (.72, 20, 74), (1.26, 20, 74)]})      # soltar e so abrir os dedos
WAVE = {("cetro_guarda", "l"): (4, 2.0), ("cetro_conjurar", "l"): (6, 1.4), ("martelo_conjurar", "l"): (6, 1.4), ("martelo_guarda", "l"): (6, 1.5), ("varinha_guarda", "l"): (5, 1.8), ("varinha_conjurar", "l"): (9, 1.2), ("parado", "r"): (4, 4.0), ("sentado_mago", "l"): (3, 5.0), ("sentado_mago", "r"): (3, 5.0), ("conjurar", "l"): (12, 1.4), ("conjurar_alto", "l"): (10, 1.4), ("conjurar_baixo", "l"): (8, 1.4), ("parado", "l"): (4, 4.0), ("andar", "l"): (5, .8), ("aprendiz_guarda", "l"): (4, .6)}      # dedos ondulando um depois do outro: (graus, volta em segundos)
def curl_at(name, side, s, i):
    one, two = bend(name, side); k = CURL.get((name, side)); w = WAVE.get((name, side))
    if k: one, two = line([(a, b) for a, b, _ in k], s), line([(a, b) for a, _, b in k], s)
    if w: d = w[0] * math.sin(TAU * (s / w[1]) - i * .8); one, two = one + d, two + d * 1.2
    return one, two
for a in [a for a in bpy.data.actions if ONLY is None or a.name in ONLY]:
    use(a); first, last = map(int, a.frame_range)
    for side, s in (("l", 1), ("r", -1)):
        if holds(a.name, side):
            grasp(a, side)
            if a.name in CLOSE or side == "l" and a.name in CLOSE_L: let_go(a, side)
            continue
        moving = (a.name, side) in CURL or (a.name, side) in WAVE
        for frame in (sorted({*range(first, last + 1, 3), last}) if moving else [first]):
            for i, (f, (k, wide, meet)) in enumerate(LOOSE.items()):
                one, two = curl_at(a.name, side, frame / FPS, i); fist = min(max((one - 12) / 62, 0), 1); k = lerp(k, 1, fist)
                for bone, deg in zip(BONES[f], (one * k, two * k * lerp(1.05, 1, fist), two * k * lerp(.55, .34 if f == "indicador" else .62, fist))): key(f"{bone}.{side}", frame, world(f"{bone}.{side}", *([("Z", s * meet * fist)] if bone.endswith("1") else []), ("Y", s * deg), *([("Z", s * wide * (1 - fist))] if bone.endswith("1") else [])))
# Polegar: aberto em descanso, dobrado por cima dos dedos no punho.
def thumb(side, first, closed):
    s = 1 if side == "l" else -1; m = Vector((s, 1, 1))
    def turn(a, b): return (Vector(a) * m).rotation_difference(Vector(b) * m)
    one, mid, both = (Quaternion().slerp(turn(a, b), closed) for a, b in (((13, -13, -4), (10, -9, -14)), ((15, -13, -3.5), (12, 9, -14)), ((18, -13.5, -4.5), (5, 22, -4))))      # contorna os dedos e deita por cima deles
    for bone, e in (("polegar1.", one), ("polegar2.", one.inverted() @ mid), ("polegar3.", mid.inverted() @ both)):
        r = rig.data.bones[bone + side].matrix_local.to_3x3().to_quaternion(); key(bone + side, first, r.inverted() @ e @ r)
for a in [a for a in bpy.data.actions if ONLY is None or a.name in ONLY]:
    use(a); first, last = map(int, a.frame_range)
    for side in "lr":
        if holds(a.name, side): continue
        for frame in (sorted({*range(first, last + 1, 3), last}) if (a.name, side) in CURL or (a.name, side) in WAVE else [first]): thumb(side, frame, min(max((curl_at(a.name, side, frame / FPS, 0)[0] - 12) / 62, 0), 1))
