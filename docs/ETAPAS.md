# Etapas

Só se avança quando o critério é cumprido. Sem datas, porque o ritmo depende da curadoria.

## 0. Provas (em andamento)

- [x] Repositório, regras, protocolo, banco versionado, testes e integração contínua
- [x] Client gerado conversa com o servidor por TLS
- [x] 100 e 300 robôs neste PC
- [ ] 100 robôs na VPS (pede autorização antes)
- [ ] Imagem-mestra de estilo aprovada
- [ ] Um personagem, do Gemini até andar na Unity
- [ ] Unity 6.7 LTS e módulo IL2CPP

## 1. Núcleo (em andamento)

- [x] Contas com senha em Argon2id, limite de tentativas e sessão que pode ser encerrada
- [x] Até 4 personagens por conta, com nome único e lista de nomes reservados
- [x] Bilhete de entrada de uso único, válido por 30 segundos
- [x] Tela de entrada: entrar, criar conta, escolher, criar e apagar personagem
- [x] Previsão de movimento no client: o personagem anda na hora, e o servidor corrige se discordar
- [x] Silenciar jogador pelo nome na conversa, e voltar a ouvir pelo menu (Esc)

Antes de abrir para outras pessoas:

- [ ] Confirmar e-mail e recuperar senha (precisa de uma conta de envio)
- [x] Convite para criar conta
- [ ] Exportar e apagar a conta, termos e política de privacidade
- [x] Instalação por contêineres, com cópia diária e volta automática, ensaiada numa máquina de teste ([INSTALACAO.md](INSTALACAO.md))
- [ ] Instalação na VPS

**Pronta quando:** duas pessoas em casas diferentes andam juntas e, ao voltar, estão no mesmo lugar.

## 2. Combate (em andamento, testado só neste PC)

- [x] Alvo por clique ou Tab, perseguição e golpe básico do Aprendiz
- [x] Vida, dano, erro e Graça, decididos no servidor pelas fórmulas do balanceamento
- [x] Oito monstros simples: coelho, raposa, lobo, javali e urso, neutros, e três com elemento
- [x] Cair, levantar na entrada e recuperar a vida em paz; a vida fica gravada
- [x] Aprendiz até o nível 10, com Fôlego, Golpe Forte e Primeiros Socorros
- [x] Espadachim, Mago, Clérigo e Arqueiro, com três habilidades cada e troca de classe por conversa ([CLASSES.md](CLASSES.md))
- [x] Seis atributos, nível de personagem e nível de classe, com os pontos de cada um, tudo gravado
- [x] Elementos nas magias e nos monstros
- [ ] Ajustar o balanceamento depois de jogar
- [x] Grupo de até 8: convite, opções de quem lidera, experiência em partes iguais com bônus crescente e faixa de nível, nos dois níveis ([CLASSES.md](CLASSES.md#mob-e-grupo))
- [x] Pessoas com modelo 3D, animações e expressões, no lugar dos blocos; todas com o corpo base, de regata e short, por enquanto
- [x] Corpo de anime e movimentos próprios: gestos de quem está parado (bocejar, olhar em volta), cabelo, saia e lamparina que balançam; medidas de referência em [GUIA_DE_ARTE.md](GUIA_DE_ARTE.md)
- [x] Rosto esculpido, com expressões em movimento e cores de olhos e cabelo que podem mudar (tecla E mostra as expressões)
- [x] Corpo base aprovado, com 78 ossos, variações de movimento e expressões durante a luta
- [x] Aprendiz com faca e espada curta: guarda e três golpes próprios, pegada fechada no cabo, andar e correr sem escorregar
- [x] Guardar e sacar a arma, respirar parado, e sentar para recuperar, cada classe do seu jeito (tecla X)
- [x] Espadachim: espada curta com e sem escudo, faca, machado com e sem escudo, espada de duas mãos e vembrassa, com três golpes por arma.
- [x] Mago com cajado de duas mãos: três golpes, seta branca que persegue o alvo, conjurar com a pedra acesa e soltar a magia cravando a base no chão
- [x] Mago com varinha, com ou sem vembrassa: três golpes de braço e punho, seta branca menor, conjurar com a ponta girando e soltar apontando com força.
- [x] Mago com adaga, ponta para baixo, com ou sem vembrassa: três golpes de perto, conjurar com a palma esquerda aberta e soltar com o coice da mão.
- [x] Clérigo com cetro, com ou sem vembrassa: três golpes que soltam a seta branca, erguer o cetro para conjurar e apontar para soltar
- [x] Clérigo com martelo, sozinho, com vembrassa ou com escudo: três golpes de perto, sem seta. As habilidades dele conjuram: 1 s na Cura, 0,5 s em Passo Ligeiro e Bênção
- [x] Arqueiro com arco e flecha: puxada com o cotovelo alto, corda que segue os dedos, flecha que voa da corda e crava, e a mão que busca outra na aljava. Andando, ele abaixa o arco sem largar o alvo e volta a atirar quando para; Esc larga
- [x] Arqueiro sem flechas (bate com o próprio arco) e com faca de mateiro, com ou sem vembrassa: três golpes cada
- [x] Armas no servidor: bolsa gravada no banco (tecla B), equipar com as regras de cada classe (tecla G troca), alcance, dano e velocidade por arma, golpe físico ou seta de luz ([CLASSES.md](CLASSES.md#armas-e-bolsa)). Decidido: não há andar devagar; com alvo marcado o Arqueiro corre com o arco baixo
- [x] Flechas que se gastam, arco que vira porrete quando acabam, e o Mestre do Pátio que repõe até existirem lojas
- [x] Corpos masculino e feminino, com 8 cabelos cada, no lugar do corpo base
- [x] Abertura, login, escolha entre até 4 personagens e criação simples: sexo, pele, olhos, cabelo, cor do cabelo e nome
- [x] Movimentos refeitos para os corpos novos, 169 em cada um: braço fora do corpo, pés plantados, andar mais calmo, guardar e sacar com a mão no cabo
- [ ] Decidir se o Aprendiz distribui atributos na criação
- [ ] Itens de cabeça
- [ ] Roupas e monstros com arte; os monstros ainda são blocos
- [ ] Prender os pés até o golpe sair e mostrar o dano no contato, com o equilíbrio recalculado
- [ ] Som e impacto
- [x] Esquiva como falha da mira, avisada na tela, sem tecla própria
- [x] Conversa do grupo e mensagem privada
- [x] Largura do corpo, obstáculos, direção, câmera, conjuração e recarga conferidos por testes e no jogo ([CLASSES.md](CLASSES.md#como-a-luta-funciona))

**Pronta quando:** cinco pessoas jogam 20 minutos e querem repetir.

## 3. Evolução

Saque, lojas, peso e pilhas na bolsa, refino, missões, Códice, livro-caixa.
**Pronta quando:** do nível 1 ao 15 sem comando de administrador e sem item duplicado.

## 4. Fatia completa

Avarim, três campos, masmorra, chefe, 18 habilidades, grupo, troca, amigos, denúncia, arte final.
**Pronta quando:** quatro pessoas saem do nível 1 e vencem o chefe do nível 30.

## 5. Beta fechado

Launcher, atualização, cópias testadas, painel, alertas, revisão de segurança.
**Pronta quando:** uma semana no ar sem perda de dados, com 100 simultâneos.

## 6. Expansão

Definir com os dados do beta.
