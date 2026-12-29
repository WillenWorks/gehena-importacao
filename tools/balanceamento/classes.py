"""Simulador das classes: testa TODAS as formas de distribuir os pontos (de 25% em 25%) e procura a que domina.
Rodar: python tools/balanceamento/classes.py   (menos de um minuto), com a arma que cada classe recebe vestida
       python tools/balanceamento/classes.py --armas   compara as armas e o que vai no braço esquerdo

Caça  = monstros do mesmo nível abatidos por minuto, andando e descansando entre as lutas.
Duelo = quanto do trabalho contra um monstro forte (4x a vida, 1,5x o golpe) a pessoa faz antes de cair; 1,0 é vencer raspando.
"""
import itertools, random
import yaml  # pip install pyyaml
from pathlib import Path
from multiprocessing import Pool

AT = ('FOR', 'AGI', 'DES', 'VIT', 'INT', 'FE')

# ---------------------------------------------------------------- os mesmos arquivos que o servidor lê
PASTA = Path(__file__).resolve().parents[2] / 'content' / 'balanceamento'
SIGLA = dict(forca='FOR', agilidade='AGI', destreza='DES', vitalidade='VIT', intelecto='INT', fe='FE')
NOMES = dict(aprendiz='Aprendiz', espadachim='Espadachim', mago='Mago', clerigo='Clérigo', arqueiro='Arqueiro')

# O mesmo ritmo de shared/Gehena.Rules/Progression.cs, em minutos a 4,5 abates por minuto.
def nivel_de_classe(n):
    """Nível de classe de quem chegou ao nível n de personagem caçando monstros do próprio nível."""
    falta = lambda l: (.5 + .5 * l ** 1.5) * 4.5 * (10 + 3 * l)
    classe = lambda c: falta(10 + (c - 1) / .58) / .58
    c, sobra = 1, 0
    for l in range(10, n):
        sobra += falta(l)
        while c < 30 and sobra >= classe(c): sobra -= classe(c); c += 1
    return c

def carrega(n):
    """As classes com as habilidades no nível que se tem no nível n, com os pontos de classe divididos por igual."""
    parte = min(4, (nivel_de_classe(n) - 1) / 3) / 4
    meio = lambda v: v[0] + (v[1] - v[0]) * parte
    ler = lambda n: yaml.safe_load((PASTA / n).read_text(encoding='utf8'))
    arm = ler('armas.yaml'); itens = {i['id']: i for i in arm['itens']}
    cl = {}
    for r in ler('classes.yaml'):
        c = dict(dano={SIGLA[k]: v for k, v in r['dano'].items()}, hp0=r['vida_base'], hpl=r['vida_por_nivel'], df=r['defesa_por_nivel'], mult=r['multiplicador_ataque'],
                 iv=r['intervalo_ataque'], mp0=r['recurso_base'], mpl=r['recurso_por_nivel'], golpes=[], bencao={})
        for h in ler('habilidades.yaml'):
            if h['classe'] != r['id']: continue
            b = dict(id=h['id'], custo=h['custo'], recarga=h['recarga']); ef = h.get('efeitos', {})
            if h['tipo'] in ('golpe', 'magia'): c['golpes'].append({**b, 'mult': meio(h['valor']) * h.get('golpes', 1), 'conjura': h.get('conjuracao', 0), 'mag': h['tipo'] == 'magia', 'rng': h.get('alcance', 0), 'flechas': h.get('flechas', 0)})
            elif h['tipo'] == 'cura': c['cura'] = {**b, 'conjura': h.get('conjuracao', 0), 'parte' if h.get('da_vida') else 'mult': meio(h['valor'])}
            elif 'dano_sofrido' in ef: c['resistir'] = {**b, 'corta': -meio(ef['dano_sofrido']), 'dura': h['duracao']}
            else:
                # Reforço longo: conta como sempre ligado, e o custo sai da volta do MP.
                for k, v in ef.items(): c['bencao'][k] = c['bencao'].get(k, 0) + meio(v)
                c['bencao']['mp_s'] = c['bencao'].get('mp_s', 0) + h['custo'] / h['duracao']
        cl[NOMES[r['id']]] = veste(c, r['id'], *[itens[i] for i in arm['iniciais'][r['id']]['veste']])
        cl[NOMES[r['id']]]['conjuntos'] = [(a['nome'] + (' + ' + itens[b]['nome'] if b else ''), veste(c, r['id'], a, *([itens[b]] if b else [])))
            for a in itens.values() if a['lugar'] == 'arma' and r['id'] in a['classes'] for b in [None] + a.get('aceita', [])]
    return cl

def veste(c, classe, *itens):
    """A classe com a arma e o braço esquerdo já somados, como Gear.Of em C#."""
    a = itens[0]; c = dict(c, rng=a['alcance'], mag=a.get('magico', False), prec=0, sofre=0)
    for i in itens:
        c['mult'] *= i.get('dano', 1); c['iv'] /= i.get('velocidade', 1) * i.get('velocidade_por_classe', {}).get(classe, 1)
        c['prec'] += i.get('precisao', 0); c['sofre'] += i.get('dano_sofrido', 0)
    # Habilidade que gasta flecha só sai do arco; com magia de longe, a luta abre de longe seja qual for a arma.
    c['golpes'] = [g for g in c['golpes'] if a.get('usa_flechas') or not g['flechas']]
    longe = [g['rng'] for g in c['golpes'] if g['mag']]
    if longe: c['rng'] = max(c['rng'], min(longe) - 1)
    return c
NIVEIS = (11, 25, 40)
POR_NIVEL = {n: carrega(n) for n in (10,) + NIVEIS}
CL = POR_NIVEL[25]
def um(mult, custo, recarga, conjura=0, mag=False): return [dict(id='x', mult=mult, custo=custo, recarga=recarga, conjura=conjura, mag=mag)]
# Evoluções: só o que muda. Servem para conferir se os atributos dão caminhos diferentes, não são a lista final.
EVO = {
 'Espadachim resistente': ('Espadachim', dict(dano=dict(FOR=.6, VIT=.4))),
 'Espadachim veloz':      ('Espadachim', dict(dano=dict(FOR=.45, AGI=.55), mult=.97)),
 'Espadachim mágico':     ('Espadachim', dict(dano=dict(FOR=.5, INT=.5), mult=1.08, mp0=60, mpl=5)),
 'Mago arcano':           ('Mago', dict()),
 'Mago de batalha':       ('Mago', dict(dano=dict(INT=.5, FOR=.5), rng=1.5, iv=1.1, mult=1.0, hpl=16, df=2.2, golpes=um(1.9, 9, 3.5))),
 'Clérigo de cura':       ('Clérigo', dict(dano=dict(FE=.8, INT=.2), mag=True, rng=8, mult=.62, golpes=um(1.45, 10, 1.5, 1.3, True))),
 'Clérigo de punhos':     ('Clérigo', dict(dano=dict(FOR=.6, AGI=.4), mult=.95)),
 'Arqueiro certeiro':     ('Arqueiro', dict()),
 'Arqueiro veloz':        ('Arqueiro', dict(dano=dict(DES=.5, AGI=.5), mult=.98)),
 'Arqueiro místico':      ('Arqueiro', dict(dano=dict(DES=.45, INT=.55), mult=1.05, mp0=65, mpl=5)),
}
P = dict(dano=125, agi_vel=330, agi_esq=.42, agi_meia=130, vit_hp=135, vit_df=.50, des_hit=.0022, hit=.86, conj=170, int_mp=130, fe_mp=75, fe_graca=.0022, fe_desc=90)

def custo(v): return 1 if v < 30 else 2 if v < 50 else 3 if v < 70 else 4

def pontos(w, nivel):
    p = 3 * (nivel - 1); a = dict.fromkeys(AT, 5); gasto = dict.fromkeys(AT, 0)
    usa = [k for k in AT if w.get(k)]
    while usa:
        k = min(usa, key=lambda q: (gasto[q] + custo(a[q]) / 2) / w[q])
        if custo(a[k]) > p: break
        p -= custo(a[k]); gasto[k] += custo(a[k]); a[k] += 1
    return a

def ficha(c, a, n):
    vel = 1 + a['AGI'] / P['agi_vel']; b = c['bencao']
    return dict(
        hp=(c['hp0'] + c['hpl'] * (n - 1)) * (1 + a['VIT'] / P['vit_hp']),
        df=10 + c['df'] * n + P['vit_df'] * a['VIT'],
        golpe=(10 + 2.2 * n) * (1 + sum(a[k] * v for k, v in c['dano'].items()) / P['dano']) * (1 + b.get('dano', 0)),
        iv=c['iv'] / vel / (1 + b.get('velocidade', 0)),
        hit=1 if c['mag'] else min(.98, P['hit'] + P['des_hit'] * a['DES'] + b.get('precisao', 0) + c['prec']),
        conj=1 / (1 + a['DES'] / P['conj'] + a['AGI'] / (P['conj'] * 3)),
        graca=.05 + P['fe_graca'] * a['FE'],
        apanha=.92 - P['agi_esq'] * a['AGI'] / (a['AGI'] + P['agi_meia']),
        mp=(c['mp0'] + c['mpl'] * (n - 1)) * (1 + a['INT'] / P['int_mp']),
        volta=.018 * (1 + a['FE'] / P['fe_mp']), gasta=b.get('mp_s', 0),
        desc=(1 + a['FE'] / P['fe_desc']) / 22,
        cura=(12 + 2.6 * n) * (1 + (a['FE'] * .8 + a['INT'] * .2) / P['dano']))

def monstro(n, vida=1, golpe=1):
    return dict(hp=(50 + 11.5 * n + .2 * n * n) * vida, golpe=(5.5 + 1.12 * n + .006 * n * n) * golpe, df=6 + 1.6 * n)

def passa(df, n): k = 50 + 10 * n; return k / (k + df)

def luta(c, f, m, n, r, hp, mp):
    """Devolve (tempo, vida, mp, parte do monstro vencida)."""
    t = 0; h = m['hp']; gs = c['golpes']; cu = c.get('cura'); rs = c.get('resistir')
    gs = gs or [dict(mult=0, custo=1e9, recarga=1e9, conjura=0, mag=False)]
    prox = 0; bate = .4 + max(0, c['rng'] - 1.5) / 4; rg = [0] * len(gs); rc = rr = 0; corta_ate = -1; curando = False
    pd = passa(m['df'], n); pj = passa(f['df'], n)
    while True:
        if prox <= bate:
            dt = prox - t; t = prox; mp = max(0, min(f['mp'], mp + (f['mp'] * f['volta'] - f['gasta']) * dt))
            if curando:      # a cura chega no fim da conjuração; depois vem a pausa
                hp = min(f['hp'], hp + (f['hp'] * cu['parte'] if 'parte' in cu else f['cura'] * cu['mult'])); mp -= cu['custo']; rc = t + cu['recarga']; prox = t + .5; curando = False; continue
            if cu and t >= rc and mp >= cu['custo'] and hp < f['hp'] * .55: curando = True; prox = t + cu['conjura'] * f['conj']; continue
            if rs and t >= rr and mp >= rs['custo'] + gs[0]['custo'] and h > m['hp'] * .4:
                mp -= rs['custo']; rr = t + rs['recarga']; corta_ate = t + rs['dura']; prox = t + .4; continue
            mult = c['mult']; espera = f['iv']; magia = c['mag']
            prontos = [i for i, g in enumerate(gs) if t >= rg[i] and mp >= g['custo']]
            if prontos:
                if len(gs) == 3:  # Mago: abre com a mais forte, segue com a mais rápida e, com pouco MP, usa a mais barata
                    quer = 0 if h == m['hp'] else 2 if mp > f['mp'] * .5 else 1
                    i = quer if quer in prontos else prontos[0]
                else: i = max(prontos, key=lambda k: gs[k]['mult'])
                g = gs[i]; mp -= g['custo']; magia = g['mag']; mult = g['mult'] * (1 if magia else c['mult'])
                if magia: espera = g['conjura'] * f['conj'] + .5
                rg[i] = t + g['recarga'] + g['conjura'] * f['conj']
            if magia or r.random() < f['hit']: h -= f['golpe'] * mult * pd * r.uniform(.95, 1.05) * (1.5 if r.random() < f['graca'] else 1)
            if h <= 0: return t + espera * .5, hp, mp, 1
            prox = t + espera
        else:
            dt = bate - t; t = bate; mp = max(0, min(f['mp'], mp + (f['mp'] * f['volta'] - f['gasta']) * dt))
            if r.random() < f['apanha']: hp -= m['golpe'] * pj * r.uniform(.9, 1.1) * (1 + c['sofre'] - (rs['corta'] if t < corta_ate else 0))
            if hp <= 0: return t, 0, mp, 1 - h / m['hp']
            bate = t + 1.5
            if t > 240: return t, hp, mp, 1 - h / m['hp']

def avalia(arg):
    nome, c, w, n, minutos = arg
    r = random.Random(7); a = pontos(w, n); f = ficha(c, a, n); m = monstro(n)
    t = 0; hp, mp = f['hp'], f['mp']; k = q = 0
    while t < minutos * 60:
        dt, hp, mp, fim = luta(c, f, m, n, r, hp, mp); t += dt
        if hp <= 0: q += 1; hp, mp = f['hp'], f['mp']; t += 45; continue
        k += 1; t += 3      # três segundos andando até o próximo: andando nada volta
        # Com menos de 40% da vida, ou sem MP para dois golpes, senta até quase encher.
        falta = max(.9 - hp / f['hp'] if hp < f['hp'] * .4 else 0, 0); cu = c.get('cura')
        if falta and cu:
            while hp < f['hp'] * .8 and mp > cu['custo'] * 2: hp += f['hp'] * cu['parte'] if 'parte' in cu else f['cura'] * cu['mult']; mp -= cu['custo']; t += 1.5
            falta = max(.9 - hp / f['hp'], 0)
        d = falta / f['desc']
        if c['mag'] and mp < f['mp'] * .15: d = max(d, .6 / (f['volta'] * 3))
        if d: t += 2.2      # sentar, se acomodar e levantar
        t += d; hp = min(f['hp'], hp + f['hp'] * f['desc'] * d); mp = min(f['mp'], mp + f['mp'] * f['volta'] * 3 * d)
    forte = monstro(n, 4, 1.5); du = 0
    for _ in range(25):
        dt, h2, _, parte = luta(c, f, forte, n, r, f['hp'], f['mp'])
        du += parte if h2 <= 0 else 1 + h2 / f['hp']
    return nome, n, w, a, k / (t / 60), du / 25, q

# ---------------------------------------------------------------- elementos
# Cada um dos seis naturais vence dois e perde para dois; luz, trevas e psíquico giram entre si.
VENCE = {'fogo': ('gelo', 'natureza'), 'água': ('fogo', 'terra'), 'gelo': ('água', 'natureza'), 'raio': ('água', 'gelo'),
         'terra': ('fogo', 'raio'), 'natureza': ('raio', 'terra'), 'luz': ('trevas',), 'trevas': ('psíquico',), 'psíquico': ('luz',), 'neutro': ()}
FORTE, FRACO = 1.4, .7

def elemento(ataque, alvo):
    if ataque == 'neutro' or alvo == 'neutro': return 1
    return FORTE if alvo in VENCE[ataque] else FRACO if ataque == alvo or ataque in VENCE[alvo] else 1

def mostra_elementos():
    nat = list(VENCE)[:6]
    assert all(sum(d in VENCE[a] for a in nat) == 2 == len(VENCE[d]) for d in nat)
    print('\nELEMENTOS: média do melhor golpe de cada trio contra os seis naturais, e o que fica sem vantagem')
    linhas = []
    for trio in itertools.combinations(nat, 3):
        melhor = {d: max(elemento(a, d) for a in trio) for d in nat}
        linhas.append((sum(melhor.values()) / 6, trio, [d for d in nat if melhor[d] < FORTE]))
    for m, trio, sem in sorted(linhas, reverse=True): print(f"  {'+'.join(trio):24} {m:.2f}  sem vantagem: {', '.join(sem)}")

def mostra_apoio():
    print('\nCLÉRIGO AJUDANDO UM ALIADO (caça do aliado com as bênçãos, sem contar a cura)')
    b = {k: v for k, v in CL['Clérigo']['bencao'].items() if k != 'mp_s'}; w = {'Espadachim': {'FOR': .5, 'VIT': .5}, 'Mago': {'INT': .75, 'DES': .25}, 'Arqueiro': {'DES': .75, 'AGI': .25}}
    for nome, d in w.items():
        so, com = (avalia((nome, c, d, 25, 60)) for c in (CL[nome], {**CL[nome], 'bencao': b}))
        print(f"  {nome:11} caça {so[4]:.2f} -> {com[4]:.2f} (+{(com[4]/so[4]-1)*100:.0f}%), duelo {so[5]:.2f} -> {com[5]:.2f}")

def mostra_armas():
    print('ARMAS: melhor caça e melhor duelo de cada conjunto entre as 126 distribuições, e o golpe comum sozinho (dano por segundo, com os erros)')
    tarefas = [((nome, i), c['conjuntos'][i][1], w, n, 12) for n in (11, 25) for nome, c in POR_NIVEL[n].items() if nome != 'Aprendiz' for i in range(len(c['conjuntos'])) for w in todas()]
    with Pool(6) as pool: res = pool.map(avalia, tarefas, chunksize=16)
    for nome, c in POR_NIVEL[25].items():
        for i, (arma, _) in enumerate(c['conjuntos']):
            texto = ''
            for n in (11, 25):
                g = [x for x in res if x[0] == (nome, i) and x[1] == n]
                if not g: continue
                melhor = max(g, key=lambda x: x[4]); du = max(x[5] for x in g); k = POR_NIVEL[n][nome]['conjuntos'][i][1]; f = ficha(k, melhor[3], n)
                texto += f"  n{n}: caça {melhor[4]:.2f} {curto(melhor[2]):15} duelo {melhor[5]:.2f} (até {du:.2f}) golpe {f['golpe'] * k['mult'] * f['hit'] / f['iv']:5.1f}/s |"
            if texto: print(f'  {nome:11} {arma:32}{texto}')

def curto(w): return '+'.join(f"{k}{int(v*100)}" for k, v in sorted(w.items(), key=lambda x: -x[1]) if v)

def todas():
    for combo in itertools.product(range(5), repeat=6):
        if sum(combo) == 4: yield {k: v / 4 for k, v in zip(AT, combo) if v}

def main():
    tudo = dict(CL); tudo.pop('Aprendiz')
    for nome, (base, muda) in EVO.items(): tudo[nome] = {**POR_NIVEL[40][base], **muda}
    for n in (11, 15, 20, 25, 30, 40, 60): print(f'nível {n}: classe {nivel_de_classe(n)}', end='   ')
    print()
    tarefas = [('Aprendiz', CL['Aprendiz'], w, n, 25) for w in ({}, {'FOR': 1}, {'VIT': 1}, {'INT': 1}, {'FE': 1}, {'FOR': .5, 'VIT': .5}, {'AGI': 1}) for n in (1, 4, 7, 10)]
    for nome, c in tudo.items():
        for n in (NIVEIS if nome in CL else (40,)): tarefas += [(nome, POR_NIVEL[n].get(nome, c), w, n, 25) for w in todas()]
    with Pool(6) as pool: res = pool.map(avalia, tarefas, chunksize=12)
    print('APRENDIZ (caça por minuto, duelo, quedas em 25 min)')
    for x in res:
        if x[0] == 'Aprendiz': print(f"  nível {x[1]:2} {curto(x[2]) or 'sem gastar pontos':18} {x[4]:.1f}  {x[5]:.2f}  {x[6]}")
    print('\nCLASSES: melhor caça, e quantas das 126 distribuições ficam a até 10% dela')
    for nome in tudo:
        for n in NIVEIS:
            g = [x for x in res if x[0] == nome and x[1] == n]
            if not g: continue
            g.sort(key=lambda x: -x[4]); top = g[0][4]; perto = [x for x in g if x[4] >= .9 * top]
            pr = max(CL.get(nome, tudo[nome])['dano'], key=tudo[nome]['dano'].get); puro = next(x for x in g if x[2] == {pr: 1})
            du = max(g, key=lambda x: x[5]); pior = g[-1]
            print(f"  {nome:22} n{n}: {top:.2f} {curto(g[0][2]):20} duelo {g[0][5]:.2f} | perto {len(perto):3} | puro {pr} {puro[4]/top*100:3.0f}% duelo {puro[5]:.2f} | melhor duelo {du[5]:.2f} {curto(du[2]):20} caça {du[4]/top*100:3.0f}% | pior {pior[4]/top*100:3.0f}% {curto(pior[2])}")
    mostra_elementos(); mostra_apoio()

def csv():
    """Fichas que o teste do servidor compara com as fórmulas em C#."""
    linhas = ['# Gerado por: python tools/balanceamento/classes.py --csv', '# classe,nivel,forca,agilidade,destreza,vitalidade,intelecto,fe,vida,golpe,defesa,graca,intervalo,precisao,conjuracao,esquiva,mp,mp_por_segundo,descanso,cura,parte_do_golpe,dano_sofrido']
    ids = {v: k for k, v in NOMES.items()}
    for nome, w, n in (('Aprendiz', {'FOR': .5, 'VIT': .5}, 8), ('Espadachim', {'FOR': .5, 'VIT': .25, 'AGI': .25}, 25), ('Mago', {'INT': .75, 'DES': .25}, 40), ('Clérigo', {'FE': .5, 'FOR': .5}, 25), ('Arqueiro', {'DES': .5, 'AGI': .5}, 60)):
        a = pontos(w, n); f = ficha({**CL[nome], 'bencao': {}}, a, n)
        linhas.append(','.join([ids[nome], str(n)] + [str(a[k]) for k in AT] + [f'{f[k]:.5f}' for k in ('hp', 'golpe', 'df', 'graca', 'iv', 'hit', 'conj')] + [f"{.92 - f['apanha']:.5f}", f"{f['mp']:.5f}", f"{f['mp'] * f['volta']:.5f}", f"{f['desc']:.5f}", f"{f['cura']:.5f}", f"{CL[nome]['mult']:.5f}", f"{1 + CL[nome]['sofre']:.5f}"]))
    destino = PASTA.parents[1] / 'server' / 'tests' / 'Gehena.Tests' / 'simulador.csv'
    destino.write_text('\n'.join(linhas) + '\n', encoding='utf8', newline='\n')

if __name__ == '__main__':
    import sys
    csv() if '--csv' in sys.argv else mostra_armas() if '--armas' in sys.argv else main()
