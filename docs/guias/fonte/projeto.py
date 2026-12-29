# -*- coding: utf-8 -*-
from comum import *
L=[]; w=L.append
w(f'''<header class="capa"><p class="k">Gehena (nome provisório) · {HOJE}</p><h1>Guia do projeto</h1>
<p class="lead">O que já foi feito, com quais ferramentas, o que é preciso ter no computador e como usar cada parte. Serve para quem chega agora e para quem volta depois de um tempo.</p></header>''')
w('<h2>1. Resumo</h2>'+ul(['Gehena é um jogo online em 3D com câmera de cima. O client é feito em Unity, e o servidor é próprio, em C#.','Já dá para criar conta e personagem, lutar, subir de nível, escolher entre quatro classes, formar grupo e conversar. É um mapa só, com arte provisória no cenário e nos monstros.','<b>Para rodar no seu PC</b>, instale quatro programas (seção 5) e siga os três passos da seção 6.','As 16 segundas classes estão no Guia de RPG e no simulador. <b>Ainda não estão no jogo.</b>','O servidor ainda não foi posto na internet. Tudo foi testado num computador só.']).replace('<ul>','<ul class="top">'))
w(fotos([('criacao','Criação: corpo, pele, olhos, cabelo, cor e nome'),('escolha','Escolha entre até quatro personagens'),('luta','Luta contra um bando de lobos'),('bolsa','Bolsa com as armas do Aprendiz')],2))
w('<h2>2. O que já foi feito</h2>'+tab(['Parte','O que existe hoje'],[
['Contas','E-mail e senha protegida (Argon2id), convite para criar conta, limite de tentativas, sessão que pode ser encerrada'],
['Personagens','Até quatro por conta, dois corpos, 8 cabelos por corpo, 8 peles, 10 cores de cabelo, 5 de olhos, nome único'],
['Movimento','Por clique ou WASD. O personagem anda na hora, e o servidor confere e corrige'],
['Luta','Alvo por clique ou Tab, golpe comum, habilidades, conjuração, esquiva, obstáculos que tapam a visão. Quem decide tudo é o servidor'],
['Classes','Aprendiz até o nível 10. Depois Espadachim, Mago, Clérigo ou Arqueiro, com três habilidades cada. Seis atributos, nível de personagem até 60 e de classe até 30'],
['Armas','Facas, espadas, machado, martelo, cajado, varinha, adaga, cetro e arco com flechas que acabam. Cada arma tem guarda e golpes próprios'],
['Grupo','Até 8 pessoas, com experiência igual para todos e bônus que cresce com o grupo'],
['Conversa','Perto, do grupo e em particular. Dá para silenciar alguém'],
['Animação','169 movimentos em cada corpo: andar, correr, lutar, guardar a arma, sentar, gestos parado. 13 expressões de rosto'],
['Monstros','Nove, com três jeitos de agir (calmo, agressivo e em bando). Aparecem como blocos, à espera da arte'],
['Mapa','Um: o Pátio dos Aprendizes'],
['Servidor de verdade','Instalação pronta por contêineres, com cópia diária e volta automática. Ensaiada numa máquina de teste'],
['Regras do futuro','16 segundas classes, 192 habilidades, fórmulas e simulador. Também em C# e C++ na pasta `motor/`'],
['História','Pesquisa e propostas em andamento, fora desta cópia']],[19,81]))
w('<h3>Linha do tempo</h3>'+tab(['Dia','O que entrou'],[
['24/12/2026','Servidor, protocolo, client provisório e pesquisa de história. Contas, personagens e tela de entrada'],
['25/12/2026','Movimento com resposta imediata, instalação por contêineres, convites. Luta, classes, atributos, elementos, nível de classe, grupo, obstáculos e conversa por canal'],
['26/12/2026','Personagens 3D. Movimentos de todas as armas das quatro classes. Bolsa, equipar armas e flechas'],
['27/12/2026','Corpos masculino e feminino, criação de personagem e telas novas'],
['28/12/2026','Movimentos refeitos para os corpos novos'],
['29/12/2026','Os três guias, o motor de RPG em separado, os conversores do Armagedon e os arquivos de trabalho da arte']],[14,86]))
svg='''<svg viewBox="0 0 760 330" font-family="Segoe UI" font-size="13">
<defs><marker id="s" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="#6a6157"/></marker></defs>
<g fill="#fdf9ee" stroke="#c99a3d" stroke-width="1.3"><rect x="10" y="95" width="190" height="96" rx="5"/><rect x="300" y="20" width="200" height="86" rx="5"/><rect x="300" y="160" width="200" height="86" rx="5"/><rect x="590" y="90" width="160" height="86" rx="5"/><rect x="300" y="280" width="200" height="40" rx="5"/><rect x="10" y="280" width="190" height="40" rx="5"/></g>
<g stroke="#6a6157" stroke-width="1.4" fill="none" marker-end="url(#s)"><path d="M200 120L296 70"/><path d="M200 168L296 198" marker-start="url(#s)"/><path d="M500 66L586 110"/><path d="M500 200L586 156"/><path d="M400 280L400 250"/><path d="M105 280L105 195"/></g>
<g font-weight="600" fill="#7a1f2e" font-size="14.5"><text x="24" y="120">Client (Unity)</text><text x="314" y="45">Contas (Gehena.Api)</text><text x="314" y="185">Mundo (Gehena.World)</text><text x="604" y="115">Banco</text><text x="314" y="305">content/</text><text x="24" y="305">shared/</text></g>
<g fill="#231c1a"><text x="24" y="142">Mostra o jogo e pede</text><text x="24" y="160">ações. Não decide dano</text><text x="24" y="178">nem posição.</text><text x="314" y="66">Entrar, personagens e o</text><text x="314" y="84">bilhete para o mundo</text><text x="314" y="206">Decide tudo, 20 vezes</text><text x="314" y="224">por segundo</text><text x="604" y="137">PostgreSQL 18</text><text x="604" y="155">Contas e progresso</text><text x="384" y="305">mapas e números</text><text x="86" y="305">regras dos dois</text></g>
<g fill="#6a6157" font-size="11.5"><text x="212" y="78">HTTPS</text><text x="222" y="170">TLS</text></g></svg>'''
w('<h2>3. Como as peças conversam</h2><figure>'+svg+'</figure><p>Você entra pela API de contas. Ela confere a senha e entrega um bilhete que vale uma vez só, por 30 segundos. Com ele, o client entra no mundo. As regras de andar e lutar ficam em `shared/`, e os dois lados usam o mesmo código. Por isso o personagem responde na hora, e a palavra final continua com o servidor.</p>')
w('<h2>4. As pastas</h2>'+tab(['Pasta','O que tem'],[
['`client/`','O projeto da Unity. A cena é `Assets/_Game/Jogo`'],['`server/`','Contas, mundo, leitura do conteúdo, banco e testes'],['`shared/`','Regras e mensagens usadas pelos dois lados'],['`content/`','Mapas, monstros, pessoas e números de equilíbrio, em texto simples'],['`db/`','As mudanças do banco, em ordem. Nunca edite uma já aplicada'],['`infra/`','O que instala o servidor na internet'],
['`motor/`','Classes, habilidades e fórmulas do guia de RPG, em dados, C# e C++, e os conversores do Armagedon'],['`arte/`','Arquivos de trabalho: VRoid, Blender, scripts de movimento, armas, cabelos e vídeos'],['`tools/`','Robôs de carga, balanceamento, simulador das 16 classes'],['`docs/`','Decisões, etapas, arte, instalação, história e estes guias']],[16,84]))
w('<h2>5. O que precisa para funcionar</h2>'+tab(['Programa','Versão usada','Para quê','Quando'],[
['Git','Qualquer versão atual','Baixar o projeto','Sempre, ou baixe o ZIP'],['.NET SDK','10','Servidor, testes e robôs','Sempre'],['Docker Desktop','29.9','O banco de dados','Para jogar com conta'],['Unity','6000.6.3f1, com Windows Build Support','Abrir e gerar o jogo','Para jogar'],
['Python','3.14, com Pillow e PyYAML','Simulador, conversores e guias','Só para essas partes'],['Blender','5.3','Corpos, armas e movimentos','Só para arte'],['VRoid Studio','2.3','Editar corpos, rostos e cabelos','Só para arte'],['Git Bash','Vem com o Git','Rodar os arquivos `.sh`','Só para arte e provas']],[19,24,38,19]))
w('<p>Foi testado em Windows 11. O servidor também é conferido em Linux.</p>')
w('<h2>6. Rodar pela primeira vez</h2><h3 class="passo">Instale e baixe</h3>'+cod('''
winget install Git.Git Microsoft.DotNet.SDK.10 Docker.DockerDesktop Unity.UnityHub
git clone https://github.com/WillenWorks/gehena-importacao.git
cd gehena-importacao
''')+'<p>Se preferir, use o botão "Code" e "Download ZIP" na página do repositório. O download tem cerca de 440 MB, quase tudo arte, e ocupa 620 MB depois de aberto. No Unity Hub, instale a versão 6000.6.3f1.</p>')
w('<h3 class="passo">Ligue o servidor</h3><p>Com o Docker Desktop aberto:</p>'+cod('./gehena.ps1 rodar')+'<p>Espere aparecer "Mundo aberto" e "Contas em https://127.0.0.1:7780". Deixe a janela aberta; Ctrl+C desliga. Se o Windows não deixar rodar o arquivo, use `powershell -ExecutionPolicy Bypass -File gehena.ps1 rodar`.</p>')
w('<h3 class="passo">Prepare o client e jogue</h3>'+cod('./gehena.ps1 preparar-client      # em outra janela')+'<p>Na Unity, abra a pasta `client`, a cena `Assets/_Game/Jogo` e aperte Play. Crie uma conta com qualquer e-mail: no seu PC ele não é conferido. Para gerar o executável, use o menu Gehena, "Gerar jogo para Windows".</p>')
w('<h2>7. Jogar</h2>'+tab(['Tecla','O que faz','Tecla','O que faz'],[['Clique','Ir ou atacar','C','Ficha e atributos'],['WASD','Andar','K','Habilidades'],['Tab','Próximo alvo','B','Bolsa'],['1 a 3','Usar habilidade','G','Trocar de arma'],['Botão direito','Girar a câmera','X','Sentar para recuperar'],['Roda','Aproximar. Com Ctrl, vai ao rosto','E','Mostrar expressões'],['Enter','Falar','Esc','Largar o alvo ou abrir o menu']],[15,36,10,39]))
w('<p>No nível 10, fale com o Mestre do Pátio para escolher a classe. Para testar as classes sem demorar, ligue o servidor com `./gehena.ps1 rodar -Experiencia 50`.</p>')
w('<h2>8. Comandos do dia a dia</h2>'+tab(['Comando','O que faz'],[['`./gehena.ps1 rodar`','Banco, contas e mundo neste PC'],['`./gehena.ps1 rodar -Experiencia 50`','O mesmo, com experiência 50 vezes maior'],['`./gehena.ps1 preparar-client`','Copia regras, mapas e endereço para a Unity. Repita quando mudar `shared/` ou um mapa'],['`./gehena.ps1 validar`','Confere tudo em `content/` e aponta erros'],['`./gehena.ps1 testar`','Compila e roda os testes'],['`./gehena.ps1 rodar-sem-banco`','Só o mundo, para os robôs'],['`./gehena.ps1 robos 100 30`','100 robôs por 30 segundos'],['`python motor/gerar.py`','Refaz os dados do motor depois de mudar o simulador'],['`dotnet run --project motor/testes`','Confere o motor em C#']],[40,60]))
w('<h2>9. Testes</h2><p>São 212. Sem banco, 19 aparecem como ignorados e os outros 193 rodam. Para rodar todos:</p>'+cod('''
docker compose -f infra/compose.dev.yml up -d
$db = "Host=127.0.0.1;Port=5433;Username=postgres"
$env:GEHENA_TEST_DB = "$db;Password=somente-dev;Database=postgres"
./gehena.ps1 testar
''')+'<p>Repeti a lista completa 11 vezes numa cópia limpa. Em nove, os 212 passaram. Em duas, falhou um teste. Na vez em que anotei o nome, foi `Servidor_de_verdade_confirma_o_pedido_no_ponto_certo_do_caminho`, com o PC ocupado: a diferença foi de 0,67 m para um limite de 0,60. Ele mede tempo real. Se falhar só ele, feche o que estiver pesado e repita.</p>')
w('<h3>Quanto o servidor aguenta</h3>'+tab(['Pessoas simuladas','Tempo típico por ciclo','1% piores','Rede por pessoa'],[['100, em grupos e lutando','0,9 ms','4,9 ms','11,5 KB/s'],['300, só andando','4,0 ms','8,4 ms','9,5 KB/s']],[34,26,18,22],'num')+'<p>O limite de um ciclo é 50 ms. As medidas são de 24 e 25/12, com robôs no mesmo PC e o servidor preso a dois núcleos. Falta medir num servidor de verdade.</p>')
w('<h2>10. Mudar o jogo sem programar</h2><p>Quase todo número e conteúdo está em `content/`. Um nome errado ou um campo a mais é acusado pelo `validar`. Depois de mudar, valide e ligue o servidor de novo.</p>')
w('<h3>Um monstro novo</h3>'+cod('''
# content/monstros/chacal.yaml
id: chacal
nome: Chacal
nivel: 7
familia: fera              # praga, fera, sombra, barro ou caido
comportamento: bando       # passivo, agressivo ou bando
corpo: 0.45                # metade da largura, em metros
fonte: animal comum        # de onde veio a ideia; é obrigatório
''')+'<p>A vida, o ataque e a defesa saem do nível. Para ele aparecer, ponha uma linha em `content/povoamento/patio_dos_aprendizes.yaml`:</p>'+cod('- { monstro: chacal, x: 48.5, z: 30.5, raio: 5, quantos: 4, volta_em: 20 }'))
w('<h3>Um mapa</h3><p>É um desenho em texto. A primeira linha é o norte, e cada letra é um metro:</p>'+cod('''
id: beco
nome: Beco da Lâmpada
celula: 1
---
############
#....L.....#
#..S.......#
#......~~..#
############
''')+tab(['Letra','O que é'],[['`#`','Parede. Ninguém passa e nada atravessa'],['`.`','Chão'],['`~`','Sal. Não dá para andar, mas flecha e magia passam'],['`L` e `O`','Lâmpada e oliveira'],['`S`','Onde se entra. Precisa de pelo menos uma']],[16,84])+'<p>O nome do arquivo é o `id`. Hoje só o mapa inicial é usado: falta construir a passagem de um mapa para outro.</p>')
w('<h3>Os números</h3><p>`content/balanceamento/` guarda classes, habilidades, armas e grupo, com explicação em cada arquivo. Depois de mexer, rode `python tools/balanceamento/classes.py`, que testa 126 jeitos de distribuir pontos.</p>')
w('<h2>11. Arte e movimentos</h2>'+ul(['<b>Corpos, rostos e cabelos</b> são feitos no VRoid Studio (`arte/vroid/*.vroid`) e exportados em `.vrm`.','<b>Blender</b> ajusta a proporção, junta as peças e aplica os movimentos, tudo por scripts. O principal é `arte/vroid/aventureiros.sh`, que refaz os dois corpos do começo ao fim.','<b>O resultado</b> vai para `client/Assets/_Game/Art/Pessoa`. Depois, na Unity, use o menu Gehena, "Recriar cena provisória".','<b>Os scripts têm caminhos fixos</b> do PC de origem (`C:/WillenWorks/Gehena-Arte`). Copie `arte/` para lá ou troque o caminho.','<b>As regras de estilo</b> estão em `docs/GUIA_DE_ARTE.md`. Os pedidos prontos para desenhar as classes estão em `docs/guias/Prompts de arte conceitual.txt`.']))
w('<h2>12. Pôr na internet</h2><p>Precisa de uma máquina Linux com Docker, um domínio e as portas 80, 443 e 7777 abertas. O passo a passo completo está em `docs/INSTALACAO.md`. Em resumo:</p>'+cod('''
./infra/publicar.ps1 -Servidor root@MAQUINA -SoEnviar      # no PC
./operar.sh preparar DOMINIO IPV4:7777                     # no servidor, em /opt/gehena
./operar.sh atualizar VERSAO
./operar.sh convidar 5
''')+'<p>Faltam, antes de abrir para outras pessoas: confirmar e-mail, recuperar senha, exportar e apagar a conta, termos de uso e política de privacidade.</p>')
w('<h2>13. Quando algo dá errado</h2>'+tab(['O que aparece','O que fazer'],[['"O banco não subiu"','Abra o Docker Desktop, espere ele ficar pronto e repita'],['"Não foi possível alcançar o servidor"','Veja se a janela do `rodar` está aberta. Depois repita `preparar-client`: o certificado pode ter mudado'],['"Falta o mapa"','Rode `./gehena.ps1 preparar-client`'],['"Conteúdo com problemas"','Leia a lista: ela diz o arquivo e o motivo'],['Erros de código na Unity logo ao abrir','Rode `preparar-client` antes de abrir o projeto'],['Um teste falha e na repetição passa','Veja a seção 9']],[36,64]))
w('<h2>14. O que falta</h2>'+tab(['Etapa','O que entra','Pronta quando'],[['Terminar 1 e 2','Arte de roupas e monstros, itens de cabeça, som, dano no instante do golpe, instalação na internet','Cinco pessoas jogam 20 minutos e querem repetir'],['3. Evolução','Saque, lojas, peso, refino, missões e Códice. É onde entram as decisões do Guia de RPG','Do nível 1 ao 15 sem comando de administrador e sem item duplicado'],['4. Fatia completa','Avarim, três campos, masmorra, chefe, troca, amigos, arte final','Quatro pessoas saem do nível 1 e vencem o chefe do nível 30'],['5. Beta fechado','Instalador, atualização, painel, alertas e revisão de segurança','Uma semana no ar sem perda de dados, com 100 pessoas']],[17,48,35]))
w('<h2>15. Regras da casa e direitos</h2>'+ul(['O client pede, o servidor decide.','Nenhum arquivo do Ragnarok, do rAthena ou do Armagedon entra no repositório. Os conversores leem esses arquivos, mas o que eles geram fica com quem os rodou.','Arte, som ou texto de terceiros só entra depois de registrado em `docs/ASSETS.md`.','Nenhuma senha no Git. As que aparecem nos guias servem só para o banco de teste do próprio PC.','<b>Direitos:</b> hoje, "© WillenWorks. Todos os direitos reservados". Combine com o Will antes de usar em outro projeto.','<b>Personagens:</b> por decisão do Will, estão aqui como foram exportados. Dentro dos `.vrm` ainda aparece "redistribuição não permitida": combine com o Will antes de pôr os personagens em outro jogo.']))
w('<h2>16. Onde está cada documento</h2>'+tab(['Documento','Assunto'],[['`docs/guias/2 Guia de RPG.pdf`','As 16 segundas classes, habilidades, fórmulas e testes'],['`docs/guias/3 Levar o motor para o Armagedon.pdf`','Como reaproveitar o Armagedon com este motor'],['`docs/guias/Guia de Classes do Will.txt`','O texto original das classes'],['`docs/DECISOES_TECNICAS.md`','46 decisões e o motivo de cada uma, com as medições'],['`docs/ETAPAS.md`','O que está feito e o que falta, item por item'],['`docs/CLASSES.md`','As classes, a luta e o grupo que estão no jogo hoje'],['`docs/GUIA_DE_ARTE.md`','Estilo, corpos, movimentos e armas'],['`docs/INSTALACAO.md`','Servidor na internet, cópias e atualização'],['`motor/README.md`','O pacote do motor em detalhes']],[46,54]))
grava('projeto','Gehena: guia do projeto',L)
