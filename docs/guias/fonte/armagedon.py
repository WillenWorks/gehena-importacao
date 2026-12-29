# -*- coding: utf-8 -*-
from comum import *
L=[]; w=L.append
w(f'''<header class="capa"><p class="k">Gehena · motor de RPG · {HOJE}</p><h1>Levar o motor do Gehena para o Armagedon</h1>
<p class="lead">Guia para quem cuida do Armagedon (client em Unity e servidor rAthena) reaproveitar o que já foi feito usando as classes, as fórmulas e as ferramentas do Gehena. As classes são ideia do Will. A escolha do que usar, e como, é do dono do Armagedon.</p></header>''')
w('<h2>1. Resumo</h2>'+ul(['O pacote está na pasta `motor/` do repositório do Gehena. Tem as 21 classes, 192 habilidades e 16 armas em um arquivo de dados, as fórmulas em C# para a Unity e em C++ para o rAthena, e três conversores.',
'<b>Para reciclar mapas e monstros no nosso motor, siga o caminho B.</b> Os 95 mapas e os 132 monstros do Armagedon já foram convertidos e abriram no servidor do Gehena. Dois mapas foram jogados no client.',
'<b>Para manter o jogo atual no ar, siga o caminho A.</b> Itens, missões, forja e Códice continuam no rAthena, e só as classes e as regras mudam. É o caminho com menos coisa para refazer.',
'Dá para começar pelo A com uma classe só e usar os mesmos dados no B depois.','Nada foi alterado no Armagedon. Os testes usaram cópias.','<b>Permissão de uso:</b> o repositório diz "Todos os direitos reservados". Combine com o Will antes de usar (seção 9).']).replace('<ul>','<ul class="top">'))
w('<h2>2. O que vem no pacote</h2>'+tab(['Peça','Para que serve','Onde fica'],[
['Dados','Atributos, armas, classes, habilidades e valores do nível 1 e do 5, prontos para qualquer linguagem','`motor/dados/gehena_rpg.json`'],
['Pacote da Unity','Os mesmos dados e todas as fórmulas em C# puro, sem depender de cena nem de outro pacote. Unity 2021.3 ou mais nova','`motor/unity/com.willenworks.gehena.motor`'],
['Cabeçalho C++','As mesmas contas para o servidor, em C++17, sem dependências, mais uma ponte para as habilidades do rAthena','`motor/cpp`'],
['Conversor de mapas','Lê o `map_cache` do rAthena e grava mapas do Gehena','`motor/conversores/mapas.py`'],
['Conversor de monstros','Lê `mob_db` e os scripts de nascimento e grava monstros e povoamento','`motor/conversores/monstros.py`'],
['Gerador para o rAthena','Transforma uma classe em rascunho de `skill_db`, `skill_tree` e código C++','`motor/conversores/rathena.py`'],
['Testes','2.376 contas de conferência, iguais nas três linguagens','`motor/testes`'],
['Simulador','Onde os números nasceram. Mude aqui e rode `python motor/gerar.py` para atualizar tudo','`tools/simulador`']],[19,50,31]))
w('<h2>3. Os três caminhos</h2>'+tab(['','A. Ficar no rAthena','B. Mudar para o motor do Gehena','C. Só os dados'],[
['A ideia','O servidor continua o mesmo. Entram as classes, as habilidades e as fórmulas','O conteúdo do Armagedon passa a rodar no servidor e no client do Gehena','Usar o JSON e as fórmulas em outro motor'],
['Aproveita','Tudo: itens, missões, forja, Códice, montarias, telas','Mapas, monstros, povoamento, modelos 3D, efeitos e cenários','As ideias e os números'],
['Precisa refazer','A lógica das habilidades que não são golpe simples, os ícones e os efeitos','Passagem entre mapas, itens, lojas, missões, forja, montarias e as segundas classes','Todo o resto'],
['Sobre o código','Segue preso ao rAthena, que é GPL v3','Servidor próprio, em C#, sem código do rAthena','Depende do motor'],
['Risco','Baixo: uma classe por vez','Alto: é trocar o servidor','Médio']],[14,29,32,25]))
w('<p><b>Minha recomendação:</b> fazer uma classe piloto pelo A. O Cavaleiro sobre o Comandante é a melhor escolha, porque as duas classes já se parecem. Se a piloto agradar, decidir se o jogo fica no rAthena ou se muda para o B.</p>')
w('<h2>4. O que já foi testado</h2>'+tab(['Teste','Resultado'],[
['Contas em C#','2.376 casos, nenhum diferente do simulador'],['Contas em C++','2.376 casos, nenhum diferente do simulador'],
['Pacote na Unity','Abriu e calculou uma ficha num projeto vazio, Unity 6000.6.3f1. O Armagedon usa a 6000.6.0f1'],
['Código gerado para o rAthena','Cavaleiro e Bruxo, juntos, compilaram contra os cabeçalhos do Emulador-Armagedon'],
['Dados gerados para o rAthena','24 habilidades aceitas pelo validador do Armagedon e carregadas pelo servidor de mapas, que ficou pronto sem erro. Feito numa cópia'],
['Mapas','95 convertidos e aceitos pelo validador do Gehena'],['Monstros','132 espécies convertidas, com 11.257 monstros espalhados em 70 mapas'],
['Servidor do Gehena com tudo isso','96 mapas ligados juntos, usando 154 MB de memória, com 50 robôs no mapa inicial e nenhuma queda'],
['No jogo','Os campos `ava_sul01` e `vila_orc` jogados no client: entrar, andar, conversar, sair e voltar ao mesmo lugar']],[29,71]))
w('<h3>O que não foi testado</h3>'+ul(['Usar as habilidades novas dentro do Armagedon. O código compila e os dados carregam, mas ninguém lutou com elas.','Trocar as fórmulas de dano do rAthena pelas do Gehena (seção 7).','Colocar os cenários e modelos 3D do Armagedon no client do Gehena. O passo 5 do caminho B é um exemplo que ainda não rodou.']))
w('<h2>5. Caminho A: classes novas no rAthena</h2><h3 class="passo">Prepare uma cópia</h3><p>Trabalhe num ramo separado do servidor e do client. Faça uma cópia do banco antes de mexer em atributos.</p>')
w('<h3 class="passo">Gere o rascunho de uma classe</h3>'+cod('''
# classe do Gehena, Job do servidor, primeiro número livre, pasta de saída
python motor/conversores/rathena.py cavaleiro Comandante 7300 saida/cavaleiro
''')+'<p>As habilidades do Armagedon vão até o número 7214, e o limite do servidor é 8192 (`MAX_SKILL`). Comece em 7300 e reserve a faixa em `docs/AO_ID_REGISTRY.md`. O registro hoje reserva só de 7000 a 7199.</p>')
w(tab(['Sai pronto','Fica por sua conta'],[['Números, nomes, custo, recarga, conjuração, alcance, área, elemento, arma exigida, árvore e a porcentagem de dano dos golpes','Reforços, curas, invocações, enfraquecimentos e estados. Cada um pede um status próprio ou uma classe `SkillImpl`'],['No Cavaleiro: 8 golpes de 15 habilidades. No Bruxo: 5 de 9','As habilidades "a definir" do guia de RPG: 3 no Cavaleiro e 2 no Bruxo']],[50,50],'orcx'))
w('<h3 class="passo">Coloque os dados no servidor</h3><p>Para experimentar, copie o conteúdo de `skill_db.yml` e `skill_tree.yml` para os arquivos de mesmo nome em `db/import`. Para valer, junte com os de `db/db_ao`. A árvore gerada soma com a que o Job já tem; tire as habilidades antigas que não quiser mais.</p>')
w('<h3 class="passo">Ligue o código</h3><p>Copie os três arquivos de `motor/cpp` e o `.hpp` gerado para `src/ao/skills`. Em `ao_skill_factory.cpp`, inclua o arquivo gerado junto dos outros e ponha isto no começo de `create_skill()`:</p>'+cod('if( auto s = gehena::ro::create_cavaleiro( skill_id ) ) return s;')+'<p>Cada classe gerada é um arquivo e uma linha dessas. Compile o servidor de personagens e o de mapas juntos.</p>')
w('<h3 class="passo">Confira</h3>'+cod('''
$env:AO_SERVER_ROOT = "C:\\caminho\\Emulador-Armagedon"
python tools/ao/ao_db_validate.py
''')+'<p>O validador tem um caminho fixo do computador de origem; a variável acima aponta para a sua pasta. Rode antes e depois de mudar, para separar os avisos antigos dos novos. Depois suba o servidor de mapas e procure "24 entries" (ou o seu número) na leitura de `db/import/skill_db.yml`.</p>')
w('<h3 class="passo">Mostre no client</h3>'+tab(['Arquivo do client','O que mudar'],[
['`Packages/manifest.json`','Acrescentar o pacote do motor, para usar nomes, textos e números iguais aos do guia'],['`Networking/Protocol/RathenaPacketIds.cs`','Os números das habilidades novas, em `AoSkillIds`'],['`UI/Player/SkillPageCatalog.cs`','A página da classe no livro de habilidades'],['`Networking/Character/JobDisplayCatalog.cs`','O nome da classe, se mudar'],['`World/Visuals/PlayerVisualCatalog.cs`','O traje da classe'],['`World/Combat/*SkillVfx.cs`','Os efeitos. Muitos dos atuais servem de ponto de partida']],[42,58]))
w('<p>Linha do pacote no `manifest.json` (o caminho pode ser relativo ao projeto) e um exemplo de uso:</p>'+cod('"com.willenworks.gehena.motor": "file:../../gehena-importacao/motor/unity/com.willenworks.gehena.motor"')+cod('''
using Gehena.Motor;

var ficha = Rules.Compute(new Build {
    Class = "cavaleiro", Weapon = "espada_2m", Armor = Armor.Heavy,
    Level = 60, ClassLevel = 9, Refine = 3,
    // Força, Agilidade, Destreza, Vitalidade, Intelecto, Graça
    Attributes = new[] { 65, 52, 5, 40, 5, 5 }
});
var golpe = Catalog.Skills["golpe_pesado"];
texto.text = $"{golpe.Name}: {golpe.Value("poder", 5):P0} de dano";
vida.text = $"Vida: {ficha.Health:0}";
''')+'<p>O client só mostra. Quem decide dano, custo e recarga continua sendo o servidor.</p>')
w('<h2>6. Caminho B: o conteúdo no motor do Gehena</h2><p>Siga primeiro o Guia do Projeto para deixar o Gehena rodando. Trabalhe numa cópia sua do repositório: o do Gehena não guarda arquivos do Armagedon nem do rAthena.</p>')
w('<h3 class="passo">Converta mapas e monstros</h3>'+cod('''
# de dentro da pasta do Gehena; A é a pasta do client e S a do servidor do Armagedon
python motor/conversores/mapas.py    "A/Assets/StreamingAssets/MapCache" content/mapas
python motor/conversores/monstros.py "S/db/db_ao/mob_db_ao.yml" "S/npc/custom/armagedon" content
./gehena.ps1 validar
''')+'<p>O segundo conversor precisa do PyYAML (`pip install pyyaml`). Para trazer só alguns mapas, escreva os nomes no fim do primeiro comando.</p>')
w(tab(['No Armagedon','No Gehena'],[['Chão e água rasa','Chão. Dá para andar'],['Parede (1)','Parede. Tapa golpe, flecha e visão'],['Vão (5)','Não anda, mas flecha e magia passam'],['Entrada do mapa','Escolhida no centro da maior área ligada. Ajuste o `S` à mão'],['Nível do monstro','Igual até o 60. Os 46 acima disso foram rebaixados para 60, o limite de hoje, com o nível original anotado'],['Vida, ataque e defesa','Não vêm. No Gehena saem do nível, pelas fórmulas'],['Raça e elemento','Traduzidos para as famílias e os elementos do Gehena'],['Habilidades e saque do monstro','Não vêm. O Gehena ainda não tem os dois']],[34,66]))
w('<p>Onze mapas citados nos scripts não existem no client (`avarim` e dez `wm_*`, que parecem versões antigas). Os monstros deles ficaram de fora.</p>')
w('<h3 class="passo">Escolha o mapa inicial</h3><p>Ele está em `FirstMap`, no arquivo `server/Gehena.Content/GameContent.cs`. Troque também o nome em `ShowBackdrop`, em `client/Assets/_Game/Core/Game.cs`, que desenha o fundo da tela de entrada. Os testes do Gehena usam o mapa original: deixe-o em `content/mapas`.</p><p>Copie também o Mestre do Pátio, de `content/npcs/patio_dos_aprendizes.yaml`, para um arquivo com o nome do mapa novo. É ele quem troca a classe e dá flechas.</p>')
w('<h3 class="passo">Prepare o client e jogue</h3>'+cod('./gehena.ps1 rodar -Experiencia 50\n./gehena.ps1 preparar-client     # em outra janela; depois abra a pasta client na Unity')+'<p>Neste ponto o mapa aparece em blocos: é a arte provisória do Gehena, até entrarem os modelos do Armagedon.</p>')
w('<h3 class="passo">Copie a arte que for sua</h3><p>Cenários, monstros e efeitos do Armagedon são projetos da Unity com URP, como o Gehena. Copie as pastas com os arquivos `.meta` juntos, para não perder as ligações. Só os monstros em `GameContent/Mobs` somam 928 MB: traga aos poucos. Veja antes a seção 9, sobre licenças.</p>')
w('<h3 class="passo">Troque os blocos pelo cenário</h3><p>Uma célula do Armagedon vira um metro no Gehena, com X em X e Y em Z. O tamanho visual da célula muda de mapa para mapa no client atual (`VisualCellSize`), então o cenário precisa de escala. Exemplo ainda não testado, para `ShowMap`, em `Game.cs`:</p>'+cod('''
var cenario = Resources.Load<GameObject>("Cenarios/" + map.Id);
if (cenario != null)
{
    // esconde os blocos
    foreach (var r in _mapView.GetComponentsInChildren<MeshRenderer>()) r.enabled = false;
    var novo = Instantiate(cenario, _mapView.transform);
    // celulaVisual: o VisualCellSize daquele mapa
    // origemDoMapa: o canto da célula 0,0 no cenário original
    novo.transform.localScale = Vector3.one / celulaVisual;
    novo.transform.position = -origemDoMapa / celulaVisual;
}
''')+'<p>O Gehena trata o chão como plano. Um cenário com relevo precisa de um raio para baixo que ajuste a altura dos personagens. O Armagedon já faz isso em `World/Grid/GroundHeightResolver.cs`.</p>')
w('<h3 class="passo">Troque os monstros de bloco pelos modelos</h3><p>O corpo provisório é montado em `Beast`, chamado por `client/Assets/_Game/World/EntityView.cs`. O id do monstro convertido é o AegisName em minúsculas, então `ALHORI` vira `alhori`. Uma tabela de id para prefab, como o `MobVisualCatalog` do Armagedon, resolve.</p>')
w('<h3>O que o Gehena ainda não tem</h3>'+tab(['Sistema','Hoje no Gehena','No Armagedon'],[['Passagem entre mapas','Não existe. Vários mapas rodam juntos, mas ninguém muda de um para outro','Pronto'],['Itens, saque e lojas','Só armas iniciais e flechas','651 itens, com lojas'],['Missões, forja, refino e Códice','Não existem','Prontos'],['Montarias e companheiros','Não existem','Cavalo, águia, onça e robô'],['Segundas classes','Só no guia e no simulador','12 classes'],['Contas, personagens, luta, grupo e conversa','Prontos e testados','Prontos']],[29,42,29]))
w('<p>A passagem entre mapas é a primeira peça a construir. Sem ela, os mapas convertidos ficam separados.</p>')
w('<h2>7. As fórmulas dentro do rAthena</h2><p>Os seis atributos do Gehena cabem nos seis do rAthena: Força é STR, Agilidade AGI, Vitalidade VIT, Intelecto INT, Destreza DEX e Graça ocupa o lugar de LUK. Há dois jeitos de usar:</p>')
w(ul(['<b>Só as classes.</b> As porcentagens do guia entram sobre o ataque do rAthena. É o que o gerador faz. Rápido, mas o equilíbrio medido no simulador não vale, porque a conta por baixo é outra.','<b>Motor inteiro.</b> As contas do rAthena são trocadas pelas de `gehena_motor.hpp`. O equilíbrio passa a ser o do guia, mas é preciso rever itens, monstros e as 12 classes atuais.']))
w(tab(['O que muda','Função do rAthena','Conta do motor'],[['Custo para subir atributo','`PC_STATUS_POINT_COST`, em `src/map/pc.cpp`','`cost_to_raise`'],['Pontos por nível','`db/import/statpoint.yml`','`points_at`'],['Ataque','`status_base_atk` e `battle_calc_weapon_attack`','`compute().power`'],['Ataque mágico','`status_base_matk_min` e `_max`','`compute().magic_power`'],['Vida, energia, defesa e crítico','`status_calc_pc_sub` e `status_calc_misc`','`compute()`'],['Dano da habilidade','`calculateSkillRatio` de cada uma','`value(habilidade, "poder", nível)`'],['Redução pela defesa','`battle_calc_defense_reduction`','`reduction`'],['Experiência por nível','`BaseExp` e `JobExp` em `job_stats.yml`','`xp_to_level` e `kills_to_class_level`'],['Penalidade por diferença de nível','`db/import/level_penalty.yml`','`xp_factor`'],['Grupo','`conf/battle/party.conf`','`group_share`']],[29,42,29]))
w('<p>Se for pelo motor inteiro, faça nessa ordem, uma linha por vez, e compare a ficha do jogo com `Rules.Compute` da Unity. Se os dois números baterem, a troca está certa.</p>')
w('<h2>8. Que classe aproveita qual</h2><p>Correspondência que sugiro pelas habilidades que existem hoje na árvore do servidor. É ponto de partida, não regra.</p>'+tab(['No guia do Will','Mais perto no Armagedon','O que reaproveitar'],[
['Aprendiz','Aventureiro','Golpes simples e primeiros socorros'],['Espadachim','Soldado','Contenção, Guarda, Desafio e Vigor'],['Mago','Mago','Lanças de gelo e de fogo, choque e barreira'],['Clérigo','Acólito','Cura, passos leves, purificação'],['Arqueiro','Arqueiro','Tiro duplo, chuva de setas e mira'],
['Cavaleiro','Comandante','Impacto de espada, contra-ataque, Brado. As lanças viram um caminho entre vários. A montaria combina, se o Will quiser'],['Templário','Paladino','Quase tudo: escudo divino, bênção, sacrifício e julgamento com o escudo'],['Mercenário','Executor, com parte do Ladino e do Pirata','Venenos, corpo de fumaça, golpe gêmeo. Trocar katar por duas adagas'],['Ferreiro','Engenheiro e Comerciante','Fabricar e melhorar arma, perícia com machados, martelo, redemoinho de machado'],
['Bruxo','Arcano','Campo elétrico, grande trovão, dilúvio, queda astral'],['Shaman','Sem equivalente','A invocação do Cientista serve de base técnica'],['Feiticeiro','Arcano e Mago','Canhão espectral, colapso rubro, fratura telúrica'],['Necromante','Ceifador','Levante dos mortos, sussurro, arrancar alma. Trocar a foice por cajado'],
['Sacerdote','Clérigo','Quase tudo: curas, reforços, reviver, santuário'],['Druida','Sem equivalente','A marca no chão do Clérigo e a invocação do Cientista'],['Monge','Exorcista (punhos)','Sequência, fúria e punho sagrado'],['Oráculo','Exorcista (livro)','Excomungar, veredicto e confissão'],
['Caçador','Patrulheiro','Olhar do gavião, instinto, seta precisa. A captura de essência é nova'],['Atirador','Coringa e Pirata','Acorde perfurante, nove setas, gatilho duplo, ricochete'],['Domador','Patrulheiro','Domar, mergulho da águia, bote da onça'],['Armadilheiro','Patrulheiro','As quatro armadilhas e o engenho']],[17,27,56]))
w('<p>O Patrulheiro cobre três classes do guia. Ele teria de ser dividido em Caçador, Domador e Armadilheiro. Já o Cientista, o Coringa e o Pirata não têm classe igual no guia: podem continuar como estão ou ceder habilidades.</p>')
w('<h2>9. Cuidados antes de usar</h2>'+ul(['<b>Permissão do Gehena.</b> O repositório diz "Todos os direitos reservados". Combine com o Will, por escrito, o que está liberado e em que condições.','<b>GPL do rAthena.</b> O servidor do Armagedon é GPL v3. Quem distribui o servidor com o nosso `.hpp` dentro precisa oferecer o conjunto pela mesma licença. A permissão do Will tem de aceitar isso para o caminho A. Em caso de dúvida, vale consultar um advogado.','<b>Origem da arte.</b> Só leve para o Gehena arte, som e efeito com origem e licença conhecidas. Nada do Ragnarok pode entrar.','<b>Pacotes comprados.</b> Arte da Asset Store segue a licença de quem comprou e não pode ser posta num repositório compartilhado sem conferir os termos.','<b>Personagens do Gehena.</b> Os corpos vêm do VRoid Studio, e estão aqui como foram exportados, por decisão do Will. Dentro dos `.vrm` ainda aparece "redistribuição não permitida": combine com o Will antes de pôr os personagens em outro jogo.','<b>Arquivos convertidos.</b> Mapas e monstros do Armagedon não foram postos no repositório do Gehena. Cada um gera os seus.']))
w('<h2>10. Ordem de trabalho sugerida</h2>'+tab(['Etapa','O que fazer','Pronta quando'],[['1','Combinar a permissão de uso e escolher A ou B','Está escrito no repositório'],['2','Pôr o pacote da Unity no client e mostrar uma ficha','A tela mostra os mesmos números do guia'],['3','Cavaleiro com os oito golpes no lugar do Comandante','Alguém usa os oito numa luta'],['4','Reforços e estados do Cavaleiro','A classe inteira funciona, menos as "a definir"'],['5','Jogar e comparar com o Comandante de hoje','Quem testou prefere a nova'],['6','Decidir: mais classes no A, ou passagem entre mapas no B','Decisão escrita'],['7','Uma classe por vez, uma de cada base primeiro','Cavaleiro, Bruxo, Sacerdote e Caçador prontos']],[9,54,37],'d'))
w('<h2>11. O que o dono do Armagedon decide</h2>'+ul(['Ficar no rAthena ou mudar de servidor.','Usar as 16 classes, algumas, ou só ideias soltas.','Trocar o motor inteiro ou só as classes.','O que fazer com os personagens que já existem quando a classe mudar. Devolver os pontos é o mais justo.','Os nomes. Os do guia são do Will e das minhas sugestões, e podem ser outros no Armagedon.']))
w('<p class="nota">Os conceitos, a história e os números de cada classe estão no Guia de RPG. Como instalar e usar o Gehena está no Guia do Projeto. Os dois ficam na mesma pasta deste arquivo.</p>')
grava('armagedon','Levar o motor do Gehena para o Armagedon',L)
