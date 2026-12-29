# Guia de arte: iluminura sombria

Personagens 3D estilizados com pintura à mão, num mundo que lembra manuscritos medievais.

**Paleta de partida:** tinta `#1E1A1C`, pergaminho `#CDB88A`, vinho `#8E2434`, ouro velho `#D9A441`, azul `#2F4C7A`, sal `#B9C6CC`.

**Regras**

1. O ouro é reservado ao que importa: objetivo, saque raro, poder sagrado.
2. Personagem e inimigo sempre mais claros ou mais saturados que o chão.
3. Silhueta reconhecível com 64 pixels de altura.
4. Uma cor dominante por região.
5. Sem símbolos de religiões atuais, sem texto hebraico decorativo.

**Personagens, decidido em 25/12/2026; corpos trocados em 27/12/2026**

- 3D de anime com a cabeça 30% maior que a do modelo original, visto em 360 graus: tem de ficar bem de cima, de frente, de lado e de costas. Pintura lisa, sem pixel; sombra em dois tons e contorno marrom-vinho.
- Dois corpos, masculino e feminino, desenhos próprios feitos no VRoid Studio (`aventureiro_m` e `aventureira_f`) e preparados no Blender. Cabelo, roupa e arma são peças separadas, que se trocam. A figura feminina é evidente, mas discreta.
- Os mesmos ossos e os mesmos movimentos nos dois, ajustados ao tamanho de cada um. A largura para a luta é igual.
- Oito cabelos por sexo. Cabelo comprido pesa, encosta no corpo e chega depois da cabeça, com pouco movimento.
- Cores da criação: 8 peles em tons humanos, da mais clara à mais escura; 10 cabelos (preto, cinza, marrom, laranja, vermelho, azul escuro, loiro, verde, branco, rosa); 5 olhos (azul, verde, castanho, preto, roxo claro). A lista está em `shared/Gehena.Rules/Look.cs`: cor nova entra no fim, nunca no meio.
- Nenhuma cor precisa de outra pintura: a cor de cada ponto da malha diz o que ele é, e o sombreador tinge (`Tinta.hlsl`).
- Expressões são movimentos do rosto, e ele passa de uma para outra. No jogo, a tecla E mostra todas.
- Treze expressões: neutro, esforço, dor, alegria, caído, piscando, bravo, triste, surpreso, desconfiado, sono, bocejo e grito. No golpe, na conjuração e na dor, o rosto muda junto com o movimento (`pessoa_expressoes.txt`).
- Silhueta: ombros mais largos que a cintura, cintura fina, pernas com 42% da altura, braços e pernas que afinam até a ponta. Nada de tubos.
- Pose: o peso fica numa perna só, quadril e ombros inclinam para lados opostos. Nunca simétrico.
- Movimento: prepara, passa do ponto e volta, a 60 quadros por segundo. O quadril começa, o peito acompanha e a arma chega por último. Cabelo e pano chegam depois do corpo.
- Cada ação comum tem 3 ou 4 variações, fora os movimentos exclusivos de habilidades. Hoje: quatro ataques, três conjurações com o seu jeito de soltar, três de apanhar e três gestos parado. As poses ainda serão escolhidas.
- Andar e correr: calcanhar, planta e ponta, nessa ordem; o pé no chão não escorrega e o joelho não estala. A passada acompanha a velocidade real.
- Golpe de arma: guarda firme, nunca medrosa, preparação visível e contato na hora do dano. Os dedos fecham no cabo, encostados uns nos outros. O Aprendiz tem três golpes: talho, estocada e pancada, esta também no Golpe Forte.
- Ombro, cotovelo, antebraço e punho ficam dentro do que uma pessoa consegue. Movimento novo passa por essa medida.
- Parado, respira calmo, igual em todas as classes: 14 vezes por minuto, a barriga avança 8 mm, o peito 4 mm, e ombros e quadril ficam quietos. Ninguém ofega. O corpo oscila devagar sobre os tornozelos, fora do ritmo do ar, e os olhos piscam.
- Parado por mais de 12 segundos, solta o ar e faz um gesto: boceja, puxando o dobro do ar, ou olha em volta.
- Todo movimento segue a anatomia e a física de um corpo de verdade, mesmo com a proporção estilizada (regra do criador do jogo).
- Toda arma tem dois lugares: a mão e onde fica guardada. A curta vai em bainha de couro presa ao cinto; escudo, arco e arma grande vão nas costas. Guardar é o saque ao contrário, e a mão pega o cabo no lugar exato em que ele está.
- Escudo: preso ao antebraço esquerdo por uma correia, com uma alça na mão. O punho fica reto; quem vira a face é o antebraço. A lâmina e o corpo nunca o atravessam, em nenhum quadro. Guardado, fica no meio das costas e sai pelo lado esquerdo do corpo enquanto a direita saca a espada.
- Espadachim luta com economia: o escudo fica entre ele e o inimigo até a hora do golpe, a força vem do passo e do quadril, e ele volta coberto. Com espada curta e escudo: estocada por trás do escudo, talho por cima dele, e investida (bate com o escudo e corta). Ao apanhar, apara com o escudo.
- Cada arma do Espadachim muda o corpo inteiro. Espada curta sozinha: de lado, pé direito na frente, e golpes que vão longe. Faca: baixo e perto, com a mão esquerda na frente abrindo caminho. Machado: arma com o corpo todo, deixa o peso cair e freia com as pernas. Duas mãos: cabo no quadril, ponta no rosto do inimigo, e o pé de trás passa à frente no golpe.
- Espada de duas mãos: a esquerda fecha 12,5 cm abaixo da direita, no mesmo cabo, em todos os quadros. Guardada, vai nas costas, com o punho atrás do ombro direito; a bainha só cobre a ponta, para a lâmina sair por cima do ombro.
- Golpe com fio: o fio vai na frente, sempre. A mão vira antes de o golpe descer, o braço está quase reto no contato e a lâmina passa do alvo. A mão puxa e a lâmina vem atrás dela, abrindo no fim; o punho não leva a lâmina à frente do antebraço. O pé da frente pousa junto com o golpe. `armas/confere_fio.py` mede: até 25 graus de erro no contato, 0 é o corte perfeito.
- O tipo de dano desenha o golpe. Corte: arco largo que atravessa. Perfuração: linha reta, braço e corpo atrás da ponta. Concussão (espada de duas mãos): cai de cima com o peso do corpo e para embaixo.
- Cajado do Mago: 1,77 m, raiz escura em volta de uma pedra clara. É porrete e lança a seta: pancada e varrida com as duas mãos, estocada com uma só. A haste corre dentro da mão direita. Conjurar: na frente do corpo, em pé, com a pedra acendendo. Soltar: ergue com a direita e crava a base no chão, com um círculo de luz. Guardado, fica atravessado nas costas, com a pedra atrás do ombro esquerdo.
- Varinha do Mago: 50 cm, da mesma raiz do cajado, com uma lasca da mesma pedra na ponta. Uma mão, corpo de lado e a ponta sempre no alvo; a mão esquerda fica aberta, livre ou com a vembrassa. Estalo, risco e a fundo; cada golpe acaba com a ponta no alvo, e é daí que sai a seta. A varinha só inclina no plano em que os dedos fecham, e o punho faz o resto. Fora da luta, num coldre fino no cinto.
- Adaga do Mago: 41 cm, dois gumes, a mesma pedra no botão do cabo. Sempre com a ponta para baixo; a mão esquerda vai na frente, aberta, livre ou com a vembrassa. Golpes: de cima, em diagonal e do centro do peito para a frente. A magia não passa pela lâmina: junta-se na palma esquerda e o coice joga a mão para trás e para cima. Bainha no quadril direito: a mão desce com o polegar para cima e puxa.
- Cetro do Clérigo: 68 cm, oliveira clara, uma lanterna de bronze na ponta com uma pedra cor de mel dentro. Uma mão. Os três golpes (desce, abre, ergue) acabam com a pedra no alvo, e dela sai a seta. Conjurar: cetro no alto e a outra palma aberta para cima. Soltar: aponta com força. Guardado, a lanterna vai num capuz de couro que pende do cinto. Sem cruz nem símbolo religioso.
- Martelo do Clérigo: ferro escuro com cintas de bronze, sempre em uma mão. O ferro bate com a face, nunca com o lado; no golpe que sobe, com a face de trás. Ele é desajeitado porque o peso puxa o corpo depois da pancada, nunca por medo. Conjurar e soltar são os mesmos gestos do cetro. Com escudo, os mesmos golpes, coberto.
- Arco do Arqueiro: 1,17 m, curvo, com a ponta virada para a frente. Um jeito só de atirar: ergue o arco, abre os dois braços, o cotovelo direito sobe para trás e acima do ombro, na linha da flecha, segura a mira um instante e solta em 0,50 s; pega outra flecha na aljava em 0,74 e encaixa em 1,11. A corda vem 51 cm e nunca sai dos dedos. No jogo o tiro acelera para caber entre dois disparos. Guardado, o arco fica nas costas, ao lado da aljava, e gira por fora da cabeça para chegar à mão.
- Arco sem flechas: passa para a mão direita e vira bastão: desce, volta e ponta. Aljava vazia nas costas.
- Faca de mateiro do Arqueiro: um gume, barriga larga, cabo de chifre; ferramenta antes de ser arma. Jeito de escoteiro: talho, lasca e bote, entrando e saindo. O arco fica nas costas.
- Seta de luz: branca no golpe comum; na magia, maior e da cor do elemento. Sai da pedra no contato, persegue o alvo e termina num clarão pequeno. Com o alvo colado, só o clarão.
- Vembrassa: couro com três lâminas de bronze no antebraço esquerdo; a mão fica livre e o jeito de lutar é o da arma.
- Nenhum golpe leva o quadril mais de 40 cm à frente: no jogo a pessoa luta a cerca de 0,95 m da beirada do bicho e não pode entrar nele.
- Cada classe senta do seu jeito: Aprendiz largado para trás, apoiado nas mãos; Espadachim com um joelho em pé; Mago de pernas cruzadas; Clérigo de joelhos; Arqueiro encolhido, com os braços sobre os joelhos.

**Alturas sem o cabelo:** 1,79 m os dois (estatura igual, escolha do criador do jogo, 27/12/2026). O que muda de um corpo para o outro (passada, lugar das armas nas costas, onde o cabelo encosta) está em `pessoa_m_medidas.txt` e `pessoa_f_medidas.txt`, gravados pela exportação. Toda peça nova é feita para os dois.
- O próprio personagem tem um aro dourado aos pés, para se achar na multidão.

**Limites:** o corpo tem duas versões, com os mesmos ossos: completa, de até 26 mil triângulos, só quando a pessoa ocupa mais de 30% da altura da tela, e leve, de até 15 mil já vestida (hoje 8,3 mil com cabelo e roupa de baixo; a completa tem 25,6 mil). Monstro 4 a 8 mil, chefe 25 mil, objeto 200 a 2 mil.

## Primeiro passo: a imagem-mestra

Gerar no Gemini, escolher uma e guardar o comando junto. Ela será anexada em todos os pedidos seguintes.

```
Cena de jogo isométrico, câmera a 45 graus. Praça de uma cidade antiga de
pedra clara, com escadarias e lâmpadas de óleo acesas, ao entardecer.
Personagens 3D estilizados com textura pintada à mão. Paleta: tinta preta,
pergaminho, vinho, ouro velho e azul lápis-lazúli. Clima solene e sombrio,
inspirado em iluminuras medievais. Chão menos saturado que os personagens.
Sem texto, sem interface, sem símbolos de religiões atuais.
```

## Segundo passo: o Aprendiz

```
Use a imagem anexada como estilo. Ficha do mesmo personagem em três vistas
alinhadas: frente, perfil e costas. Aprendiz jovem adulto, túnica de linho
curta, cinto de couro, lamparina apagada no cinto. Braços abertos em A, mãos
vazias, pernas separadas, roupa junto ao corpo, sem capa solta. Fundo cinza
liso, luz uniforme, sem sombra no chão, mesma altura nas três vistas.
```

Originais pesados (Blender, VRoid, imagens do Gemini) ficam em `arte/`. O jogo usa só o arquivo final.
