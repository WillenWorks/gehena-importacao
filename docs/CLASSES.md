# Classes, atributos e elementos

**Estado: aprovado e no jogo, testado só neste PC.** Os valores ficam em `content/balanceamento/` e são lidos pelo servidor e por
`python tools/balanceamento/classes.py`, que testa 126 formas de distribuir os pontos em cada classe. As evoluções ainda são só simulação.
Nomes são provisórios.

## Regras de evolução

- **Aprendiz:** níveis 1 a 10, atributos distribuídos pelo jogador, sem pontos de classe. Golpe Forte e Primeiros Socorros desde o início.
- **Troca de classe:** no nível 10, conversando com um NPC. Os pontos de atributo voltam nessa hora, para ninguém ser punido pelo que escolheu como Aprendiz.
- **Dois níveis.** O de personagem vai até o 60 e dá 3 pontos de atributo por nível. O de classe começa no 1 na troca, vai até o 30 e dá 1 ponto de classe por nível.
- A mesma experiência conta para os dois, cada um com a sua curva. O Aprendiz não tem nível de classe.
- **Ritmo**, caçando monstros do próprio nível: a classe sobe sempre mais devagar que o personagem, cerca de 6 níveis para cada 10. Personagem 15 é classe 4, 20 é 6, 25 é 9, 30 é 12, 40 é 18 e 60 é 30.
- As três habilidades iniciais completas usam 12 pontos (classe 13, perto do personagem 31). O que sobra fica guardado para as próximas.
- **Novas habilidades**, por decisão do criador do jogo, virão das evoluções ou serão abertas por pré-requisitos.
- **Habilidades** vão até o nível 5. O ponto de classe melhora o efeito da habilidade escolhida.
- Subir um atributo custa 1 ponto até 30, 2 até 50, 3 até 70 e 4 depois.

## Seis atributos

| Atributo | O que dá | Quem costuma querer |
|---|---|---|
| Força | Dano corpo a corpo | Espadachim, Clérigo de combate, Mago de batalha |
| Agilidade | Velocidade de ataque e esquiva | Espadachim veloz, Arqueiro veloz, Clérigo de punhos |
| Destreza | Dano à distância, precisão e conjuração mais curta | Arqueiro, e um pouco para todos |
| Vitalidade | Vida e defesa | Espadachim resistente, e quem luta de perto |
| Intelecto | Dano mágico e tamanho do MP | Mago, Espadachim mágico, Arqueiro místico |
| Fé | Cura, MP que volta mais rápido, Graça (golpe crítico) e recuperação | Clérigo, e quem quer lutar sem pausa |

O atributo que se chamava Vigor passa a ser Vitalidade, porque Vigor agora é o MP do Espadachim. Agilidade é nova.

**O dano usa dois atributos**, um forte e um fraco. A evolução muda essa mistura, e é isso que abre caminhos:

| Classe | Mistura | Exemplos de evolução testados no nível 40 |
|---|---|---|
| Espadachim | Força 80, Destreza 20 | resistente (Força 60, Vitalidade 40); veloz (Agilidade 55, Força 45); mágico (Força 50, Intelecto 50) |
| Mago | Intelecto 80, Fé 20 | arcano (igual); de batalha (Intelecto 50, Força 50) |
| Clérigo | Força 55, Fé 45 | de cura (Fé 80, Intelecto 20); de punhos (Força 60, Agilidade 40) |
| Arqueiro | Destreza 80, Força 20 | certeiro (igual); veloz (Destreza 50, Agilidade 50); místico (Intelecto 55, Destreza 45) |

## Habilidades

A tecla (1 a 3) ou o clique na barra arma a mira, e o clique no alvo usa. As que só valem em si (Primeiros Socorros, Resistir e Mira) saem na hora.
Valores do nível 1 para o nível 5; o simulador usa o nível que se costuma ter em cada fase, com os pontos divididos por igual.

| Classe (MP) | Habilidade | Efeito | MP | Recarga |
|---|---|---|---|---|
| Aprendiz (Fôlego) | Golpe Forte | 150% do golpe | 7 | 4 s |
| | Primeiros Socorros | cura 12% da própria vida | 10 | 10 s |
| Espadachim (Vigor) | Golpe Violento | 160% a 220%, de perto | 10 | 5 s |
| | Estocada | 120% a 160%, a até 4 m | 8 | 4 s |
| | Resistir | sofre 15% a 35% menos, por 10 s | 14 | 20 s |
| Mago (Mana) | Fogo | 185% a 220%, a mais forte, conjuração mais longa | 10 | 1 s |
| | Água | 150% a 180%, a mais barata, para lutas longas | 6 | 1 s |
| | Raio | 125% a 145%, a mais rápida | 9 | 1 s |
| Clérigo (Devoção) | Cura | 80% a 120% da cura da ficha, em si ou em aliado; cresce com a Fé; conjura em 1 s | 16 | 6 s |
| | Passo Ligeiro | anda e ataca 5% a 11% mais rápido, 3 min; conjura em 0,5 s | 15 | — |
| | Bênção | 6% a 14% mais dano e 4% a 8% mais precisão, 3 min; conjura em 0,5 s | 20 | — |
| Arqueiro (Estamina) | Flecha Forte | 140% a 220% | 10 | 5 s |
| | Tiro Duplo | dois tiros seguidos, 100% a 120% cada | 13 | 8 s |
| | Mira | 6% a 14% mais precisão, 2 min | 12 | — |

## Armas e bolsa

Regras do criador do jogo; os números são proposta e ficam em [armas.yaml](../content/balanceamento/armas.yaml). Quem decide o que cada um veste, o alcance e a velocidade é o servidor.

| Classe | Arma | Alcance | Golpe comum | Dano | Velocidade | Braço esquerdo |
|---|---|---|---|---|---|---|
| Aprendiz | Faca Simples | 1 m | físico | −5%, +5% de precisão | normal | vembrassa |
| | Espada de Treino | 1 m | físico | normal | normal | vembrassa |
| Espadachim | Espada Curta | 1 m | físico | normal | normal | escudo ou vembrassa |
| | Punhal | 1 m | físico | −5%, +5% de precisão | normal | vembrassa |
| | Machado | 1 m | físico | +16% | −13% | escudo |
| | Espada de Duas Mãos | 1 m | físico | +27% | −20% | nada |
| Mago | Cajado | 3 m | seta de luz | +27% | −15% | nada |
| | Varinha | 3 m | seta de luz | normal | normal | vembrassa |
| | Adaga Cerimonial | 1 m | físico | +50% | normal | vembrassa |
| Clérigo | Cetro | 3 m | seta de luz | −14% | normal | vembrassa |
| | Martelo | 1 m | físico | −5% | −5% | escudo ou vembrassa |
| Arqueiro | Arco | 8 m | físico | normal | normal | nada |
| | Arco sem flechas | 1 m | físico | −40% | normal | nada |
| | Faca de Mateiro | 1 m | físico | −5%, +5% de precisão | normal | vembrassa |

- **Golpe físico** pode ser esquivado; a seta de luz não erra. O dano da arma vale para o golpe comum, não para as habilidades.
- **Escudo:** 12% menos dano sofrido; ataca 6% mais devagar, e só 3% no caso do Clérigo.
- **Vembrassa:** 4% menos dano sofrido; só o Mago e o Clérigo sentem o peso, 5% mais devagar.
- **Trocar:** a tecla B abre a bolsa, e G passa para a próxima arma, que volta com o que levava no braço esquerdo. Trocar atrasa o próximo golpe em 0,8 s, para não render um golpe a mais. Conjurando ou caído, não se troca. O que não combina com a arma nova volta para a bolsa.
- **Flechas:** cada tiro gasta 1, e o Tiro Duplo 2, mesmo que o alvo se esquive. Sem flechas, ele bate com o próprio arco e as habilidades de tiro recusam.
- **Até existirem lojas e achados:** o Mestre do Pátio entrega todas as armas da classe na troca, fica com as de Aprendiz e completa as flechas até 300 quando se pede.
- Faca com escudo e machado com vembrassa não entram porque ainda não têm movimento próprio.

## Elementos

Neutro, seis naturais e três do espírito. Vantagem causa 140%, desvantagem 70%, o resto 100%.

| Elemento | Vence | Perde para |
|---|---|---|
| Fogo | Gelo, Natureza | Água, Terra |
| Água | Fogo, Terra | Gelo, Raio |
| Gelo | Água, Natureza | Fogo, Raio |
| Raio | Água, Gelo | Terra, Natureza |
| Terra | Fogo, Raio | Água, Natureza |
| Natureza | Raio, Terra | Fogo, Gelo |

Luz vence Trevas, Trevas vence Psíquico, Psíquico vence Luz. Atacar com o mesmo elemento do alvo também é desvantagem.
Hoje só as magias e os monstros têm elemento. Quando houver equipamento, a arma dará o elemento do golpe e a armadura o de quem apanha.
Os monstros iniciais, como lobos e coelhos, são neutros.

Nenhum trio de elementos tem vantagem contra os seis. Fogo, Gelo e Raio empata como o pior dos 20 trios: só cobre três.
Fogo, Água e Raio cobre cinco, e só não tem vantagem contra Raio.

## O que o simulador mostra

Abates por minuto, sozinho, contra monstros neutros do mesmo nível, com a primeira arma de cada classe e a melhor distribuição encontrada:

| Nível | Espadachim | Mago | Clérigo | Arqueiro |
|---|---|---|---|---|
| 11 | 4,4 | 4,8 | 4,3 | 4,8 |
| 25 | 4,8 | 5,1 | 4,6 | 5,2 |
| 40 | 5,1 | 5,0 | 4,7 | 4,8 |

Já conta que andando nada volta e que sentar e levantar tomam 2,2 s (26/12/2026). `--armas` compara todos os conjuntos: dentro de cada classe, ficam a até 12% uns dos outros,
menos a faca do Arqueiro, que rende cerca de dois terços do arco e serve para quando o bicho encosta.

- **Tudo num atributo só** rende de 84% a 90% da melhor caça no nível 40 e de 88% a 100% no 25. Dá para jogar, mas não domina.
- **As magias cresciam demais.** Com o nível real de habilidade, o Mago passava os outros em 26% no nível 25; o crescimento delas foi reduzido.
- **A melhor caça e a melhor resistência** contra um monstro forte pedem distribuições diferentes em todas as classes.
- **Clérigo ajudando um aliado**, sem contar a cura, na média dos níveis: Espadachim caça 20% mais, Arqueiro 24%, Mago 2%.

**No servidor de verdade**, com pontos espalhados e habilidades no nível 1, cada classe no nível 11 vence sozinha um monstro neutro de nível 12
em 7 a 11 segundos e perde de 16% a 27% da vida (60 lutas por classe); o Clérigo é o mais lento.

**Limites:** o simulador é um contra um, sem recuo nem posicionamento e sem elementos. Só jogar mostra se é divertido.

## Papel de cada classe em combate

**Direção do criador do jogo (26/12/2026)**, a ajustar aos poucos, junto com os itens e os monstros. Os números de hoje ainda não seguem tudo:

- **Clérigo** luta pior que o Espadachim, mesmo contando a própria cura. Com as armas, o simulador passou a dar a ele uma caça de 2% a 7% menor, já com o tempo de conjurar a cura.
- **Mago e Arqueiro** rendem o mesmo entre si, mas só enquanto mantêm distância. O simulador ainda não mede distância.

## Mob e grupo

**Direção do criador do jogo (25/12/2026):** mobar, isto é, puxar vários monstros e levá-los andando até quem vai matá-los, faz parte do jogo.
O Mago sofrer quando é cercado não é defeito. Escolher o que puxar e para onde depende da velocidade de quem puxa e da do monstro.
Conjuração e outros custos de tempo impedem que muita Mana vire uma metralhadora de magias.

**Como está hoje**, medido no servidor em 40 tentativas por classe: no nível 10, Espadachim e Mago puxam os 4 ursos e os levam até o meio do pátio, sempre vivos,
perdendo 18% e 25% da vida. Parado no meio deles, o Mago sobrevive 33% das vezes. Só as raposas vivem espalhadas, por serem a zona do Aprendiz.

- Pessoa anda a 4,5 m/s e monstro a 4. O monstro desiste a 16 m de casa ou após 8 s sem alcançar ninguém: é o limite de até onde se leva um mob.
- Sem grupo, a experiência se divide pelo dano de cada um.

### Grupo

Até 8 pessoas. Só quem lidera convida. Os números estão em [grupo.yaml](../content/balanceamento/grupo.yaml).

- **Divisão igual:** cada monstro rende o mesmo para todos os que estão vivos e a até 30 m dele, mesmo sem ter batido, no nível de personagem e no de classe.
- **Faixa de nível:** até 10 níveis entre o maior e o menor. Passando disso, cada um ganha pelo próprio dano, sem bônus, e o painel avisa.
- **O valor conta pelo maior nível** entre os que estão perto: levar alguém novo a um lugar fraco não vira atalho.
- **Bônus:** cresce com o número de pessoas por perto, e cada uma soma mais que a anterior.

| Pessoas perto | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Bônus sobre o monstro | 0% | 20% | 42% | 66% | 92% | 120% | 150% | 182% |
| Parte de cada pessoa | 100% | 60% | 47% | 42% | 38% | 37% | 36% | 35% |

- **Quem lidera** pode desligar a divisão igual (cada um pelo próprio dano, sem bônus), passar a liderança e retirar alguém. Todos são avisados.
- **Quem cai ou sai do jogo guarda o lugar**, por quanto tempo for, até sair do grupo ou ser retirado. Faixa de nível, bônus e divisão são refeitos na hora em que alguém cai, volta, morre ou se levanta, e o grupo é avisado.
- Se quem lidera ficar 1 minuto fora, a liderança passa adiante. Quem foi retirado enquanto estava fora volta sem grupo. O grupo só se desfaz sozinho depois de meia hora sem ninguém no jogo.
- **Fora da faixa de nível** continua sendo um grupo, com painel e conversa, mas cada um evolui sozinho. Nos dois casos, a experiência conta para o personagem e para a classe.
- **Convite** vale 20 s. Quem recusa não recebe outro da mesma pessoa por 30 s, e quem foi silenciado não consegue convidar quem o silenciou.

**Medido no servidor**, nível 10, com monstros de sobra e cada um no lugar que mais lhe rende, em experiência por minuto e por pessoa, contra a média de quem caça só:
Espadachim e Clérigo 1,6 vez; Espadachim e Arqueiro 1,5; Mago e Arqueiro 1,1, quase o mesmo que sozinhos; as quatro classes 2,2; oito pessoas 2,8 (26/12, já com as armas).
(Números antigos, de 1,7 a 3,3, estavam inflados: o robô que caçava só às vezes ficava parado diante de uma parede.)
É um teto: no Pátio, com só 3 ou 4 monstros de cada tipo, falta monstro para um grupo grande.
Com a tabela inicial (20% fixos por pessoa) e o renascimento real, quatro pessoas ganhavam só 1,1 vez. Os mapas de verdade precisam de lugares cheios para grupos.

**Limites:** o grupo vive na memória do servidor. Some se ele reiniciar e ainda não atravessa mapas.

## Como a luta funciona

Quem decide é sempre o servidor. O client só antecipa o movimento e mostra.

- **Esquiva** é a falha da mira de quem ataca: aparece "Esquivou" sobre quem escapou, sem dano. Não há tecla de esquiva. A Agilidade aumenta a de quem é atacado, e a precisão vem da Destreza. Magia não erra. Uma habilidade passiva que aumente a esquiva fica para uma classe futura.
- **Corpo:** cada monstro tem uma largura (campo `corpo` do arquivo dele; o coelho tem 60 cm e o urso 1,70 m), e pessoas têm 60 cm. O alcance é medido do centro de quem bate até a borda do corpo do alvo, então bicho grande alcança e é alcançado de mais longe. A mesma largura define onde o clique vale. Corpos não bloqueiam a passagem uns dos outros, para o mob poder cercar.
- **Ver para lutar** (regra do criador do jogo): só se combate o que está à vista, a até 16 m e sem parede no meio. O monstro percebe a pessoa a até 6 m, também sem parede no meio.
  - Golpe e flecha: clicar no que está longe ou escondido faz o personagem andar até ver e alcançar. Com Shift, ele espera parado o alvo aparecer.
  - Magia: não mira no que está fora de vista. Depois que a conjuração começa, acerta mesmo que o alvo fuja para longe, para trás de uma parede ou de volta para casa. Quando houver vários mapas, a regra vale também para quem trocar de mapa.
  - O quadro do alvo mostra a distância e "fora de vista".
- **Obstáculos:** parede impede andar, bater, atirar, conjurar e ser visto. Sal, lâmpada e oliveira só impedem andar: flecha e magia passam. Ninguém anda com o corpo dentro da parede.
- **Direção:** quem ataca, cura ou fortalece vira sozinho para o alvo e continua virado até andar. Não existe golpe pelas costas.
- **Em guarda ou em paz:** a pessoa entra em guarda ao escolher um alvo, conjurar, bater ou apanhar, e fica em paz 4 s depois do último golpe, sem alvo. Em guarda, a arma está na mão; em paz, guardada: arma curta na cintura, escudo, arco e cajado nas costas. Se o golpe vier antes do fim do saque, a arma já aparece na mão: sacar nunca atrasa a luta.
- **Descanso** (regra do criador do jogo), em `Combat.cs`:

  | Como está | Vida | MP |
  |---|---|---|
  | Andando | nada | nada |
  | Parado, em paz | um terço do ritmo de quem está sentado | ritmo normal |
  | Parado, em guarda | nada | ritmo normal |
  | Sentado, depois de 1 s | inteira em cerca de 22 s | três vezes o normal |

  A tecla X senta e levanta. Só senta quem está parado e em paz. Andar, atacar ou levar um golpe, mesmo errado, levanta. Cada classe senta do seu jeito.
- **Arqueiro andando:** com arco e flechas nas mãos, andar não larga o alvo. Ele abaixa o arco, não atira em movimento, e volta a atirar de onde parar, assim que o tiro recarrega. Não corre atrás sozinho: para isso, clica-se de novo no alvo. Esc larga; parado 3 s sem alcançar, também.
- **Câmera:** o botão direito gira. "Para cima" no teclado é sempre o fundo da tela, em qualquer giro. Contra a parede, o personagem para ou desliza, e nunca dá a volta no prédio. O que uma parede esconde não pode ser clicado nem escolhido com Tab.

**Tempos de uma habilidade**, todos visíveis:

| Momento | Regra | O que aparece |
|---|---|---|
| Mira | a tecla ou a barra arma, o clique usa; magia exige ver o alvo | borda dourada na barra, círculo do alcance no chão |
| Espera | chega perto e espera o golpe anterior acabar, por até 1,5 s | borda clara na barra |
| Conjuração | encurta com Destreza e Agilidade; andar cancela, apanhar e perder o alvo de vista não; o MP só é gasto se sair | barra própria com o nome, e barra sobre a cabeça dos outros |
| Pausa | 0,5 s depois de magia, cura ou reforço; um golpe inteiro depois de golpe | sombra na barra toda |
| Recarga | própria de cada habilidade | sombra e segundos no botão |
| Falha | o servidor diz o motivo | aviso no alto: andou, alvo se foi, fora de alcance ou com parede, sem MP |

**Conversa:** Enter abre, Tab troca entre Perto, Grupo e a última pessoa em particular. Também valem `/g`, `/p Nome`, `/r` (responder) e `/l` (perto).
Mensagem privada chega a qualquer distância. Quem silenciou alguém não recebe nada dessa pessoa, e ela não fica sabendo.

## Para depois

Provocar, atrasar monstros, dar resistência a um aliado e magia em área ficam para as evoluções ou para habilidades com pré-requisito, e não entram agora.
