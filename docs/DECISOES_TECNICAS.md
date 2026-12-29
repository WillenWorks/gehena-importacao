# Decisões técnicas

| # | Decisão | Motivo | Situação |
|---|---|---|---|
| 1 | Servidor próprio em C# (.NET 10), sem Unity e sem rAthena | Regras próprias, Postgres, código comum com o client, leve na VPS | Aprovada em 24/12/2026 |
| 2 | PostgreSQL 18, separado de outros sistemas | Transações para ouro e itens; testado | Aprovada em 24/12/2026 |
| 3 | TCP com TLS atrás de `IConnection` | Simples e criptografado; trocar não mexe nas regras | Provada: jogo gerado conectou em TLS 1.3 |
| 4 | MessagePack 3.1, com código gerado na compilação e lista fechada de tipos | Mensagem de jogador nunca é confiável; não cria tipos em execução | Em uso. A versão 4 é recente; reavaliar depois |
| 5 | `shared/` vira DLL para a Unity, não código-fonte | A Unity não precisa rodar o gerador nem conhecer o C# mais novo | Em uso |
| 6 | Um mapa, uma thread, 20 ciclos por segundo; estado 10 vezes por segundo | Sem travas nas regras | Em uso |
| 7 | Mapa em texto, lido igual pelos dois lados | Evita o defeito do projeto anterior, em que cada lado calculava um caminho | Em uso. Um editor virá com a arte |
| 8 | Personagem só existe depois que o client avisa que carregou | No projeto anterior, o jogador apanhava na tela de carregamento | Em uso, com teste |
| 9 | Modo `--dev` sem banco aceita bilhete sem senha, mas só escuta neste PC | Não dá para abrir por engano na internet | Em uso |
| 10 | Unity 6000.6.3f1 por enquanto; destino 6.7 LTS | É a versão instalada. Trocar cedo, antes de haver arte | **Pendente**: instalar a 6.7 LTS |
| 11 | Client gerado em Mono por enquanto; destino IL2CPP | O módulo IL2CPP não está instalado | **Pendente** |
| 12 | Senhas com Argon2id da libsodium (pacote NSec), 32 MiB e 3 voltas | Acima do mínimo da OWASP (19 MiB, 2 voltas); no máximo duas ao mesmo tempo, para não disputar processador com o mundo | Em uso; formato conferido com outro programa |
| 13 | Sessão é um código aleatório guardado como hash, válido por 12 horas | Dá para encerrar na hora, o que um token assinado (JWT) não permite | Em uso |
| 14 | Limite de tentativas na memória da API | Há uma API só; reiniciar apenas zera a contagem | Em uso |
| 15 | Sem certificado próprio, a API só responde ao proxy informado | Senha nunca passa aberta pela rede por erro de instalação | Em uso, com teste |
| 16 | Nome só com letras, primeira maiúscula, único sem contar acento | Impede imitar o nome de outra pessoa | Em uso |
| 17 | Uma conta joga com um personagem por vez | Evita vantagem de quem abre vários jogos com a mesma conta | Em uso |
| 18 | Contas só para maiores de 18 por enquanto; a data não é guardada, só a faixa | Controle dos pais e conversa restrita ainda não existem | Em uso; rever antes de abrir ao público |
| 19 | Só o Input System na Unity, sem o sistema antigo | A primeira base ficou no antigo, e mouse e teclado não chegavam ao jogo | Corrigido; a prova automática agora usa mouse e teclado simulados |
| 20 | Previsão em `shared/Gehena.Rules`, comparada por ciclos desde o pedido, e não por horário | Usa as mesmas regras do servidor, é testada sem a Unity e não depende de relógios acertados | Feito; protocolo passou à versão 2 |
| 21 | Silenciar vale para a conta inteira da outra pessoa, mas a lista só mostra o nome silenciado | Trocar de personagem não fura o silêncio, e a lista não revela quais personagens são da mesma pessoa | Feito; até 200 nomes por conta, filtrados no servidor |
| 22 | O bilhete traz o endereço do mundo e a impressão do certificado dele | O jogo só conhece a API, já conferida por HTTPS; trocar máquina ou certificado do mundo não exige distribuir outro jogo | Em uso |
| 23 | Uma imagem só, feita no PC e enviada por SSH, sem registro de imagens | Não ocupa os 2 núcleos da VPS compilando nem depende de serviço pago | Em uso |
| 24 | Conta só com convite, criado por quem administra o banco | A API fica exposta à internet antes de haver confirmação de e-mail; nem ela consegue fabricar convites | Em uso |
| 25 | Certificado do mundo próprio, criado na instalação | O mundo não precisa de domínio nem da renovação a cada 90 dias | Em uso |
| 26 | O client persegue o alvo; o servidor só bate se o personagem está parado, ao alcance e sem parede no meio | Mantém a previsão de movimento intacta e não confia no client para alcance, ritmo ou dano | Feito; protocolo passou à versão 3 |
| 27 | Monstro que perde o alvo, se afasta 16 m de casa ou passa 8 s sem alcançar volta com a vida cheia, sem apanhar no caminho | Impede vencer um monstro forte arrastando-o ou batendo de um lugar inalcançável | Em uso; os números são para calibrar jogando |
| 28 | Quem sai do jogo caído ou ferido volta assim | Sair não pode servir de cura | Em uso, com teste |
| 29 | Os golpes vão junto do estado, uma vez para cada pessoa que vê | Vida e número de dano chegam no mesmo instante | Em uso, com teste |
| 30 | Classes, habilidades, monstros e NPCs são arquivos YAML, lidos também pelo simulador | Calibrar não exige programar, e a conta do simulador é conferida contra a do servidor em cada teste | Em uso |
| 31 | O servidor manda a ficha pronta, com os textos das habilidades | O client não refaz conta nem mostra número diferente do que vale | Em uso; protocolo passou à versão 4 |
| 32 | Mudança de velocidade só vale a partir do próximo pedido de andar | Mantém a previsão de movimento exata com o Passo Ligeiro | Em uso, com teste |
| 33 | Habilidade pedida segura o golpe básico até a recarga acabar, por no máximo 1,5 s | O golpe básico no meio atrasava a próxima magia em mais de 1 s | Em uso |
| 34 | A experiência se divide pelo dano que cada um causou | Ajudar vale, e o último golpe não leva tudo; vale para quem está sem grupo | Em uso, com teste |
| 35 | Experiência multiplicada só existe com `--dev` | Permite testar as classes em minutos sem risco de ir ao servidor de verdade | Em uso |
| 36 | Personagem e classe têm níveis separados, alimentados pela mesma experiência | Dá um caminho próprio às habilidades e às futuras evoluções, e o bônus de grupo vale para os dois | Em uso; protocolo passou à versão 5 |
| 37 | O grupo vive na memória do mapa, ligado ao personagem e não à conexão | Quem cai volta sem novo convite; gravar no banco só compensa quando houver vários mapas | Em uso, com teste; protocolo na versão 6 |
| 38 | Experiência do grupo igual para todos, contada pelo maior nível, com bônus crescente por pessoa | Quem segura, cura ou puxa ganha como quem mata, e levar um novato a lugar fraco não rende mais | Em uso, com teste |
| 39 | A curva da classe é a do personagem dividida por um ritmo (0,58) | Garante que a classe seja mais lenta em qualquer nível, e calibrar é mudar um número só | Em uso, com teste |
| 40 | O lugar no grupo espera quem saiu do jogo, sem prazo | Só perde o lugar quem sai ou é retirado; o que depende de quem está no jogo é refeito a cada queda e volta | Em uso, com teste |
| 41 | Alcance até a borda do corpo do alvo, com a largura no arquivo de cada monstro | Sem isso, para bater num urso era preciso ficar dentro dele | Em uso; o equilíbrio medido não mudou |
| 42 | Só parede tapa golpe, magia e visão; andar considera a largura do corpo | Ninguém atravessa quina com meio corpo, e atirar por cima do sal é esperado | Em uso, com teste |
| 43 | O teclado pede um passo reto calculado em `MapGrid.Step`, com deslize | Um destino do outro lado de uma parede fina fazia o personagem dar a volta no prédio | Em uso, com teste |
| 44 | Uma mensagem só de conversa, com canal; o servidor avisa de tudo, menos do silêncio | Quem foi silenciado não pode descobrir isso mandando mensagem privada | Em uso, com teste; protocolo na versão 7 |
| 45 | Magia começada só depende de o alvo estar vivo; mirar exige ver, e golpe exige alcançar na hora | Regra do criador do jogo. O servidor confere alcance e visão ao começar, então não dá para mirar através da parede com um client alterado | Em uso, com teste |
| 46 | A postura (em paz, em guarda ou sentada) é decidida no servidor e vai em cada estado | Todos veem a mesma pessoa sacar, guardar e sentar; o client não consegue descansar em luta | Em uso, com teste; protocolo na versão 8 |

## Medições da base (24/12/2026)

Robôs com conexão TLS real, na mesma máquina; servidor preso a 2 núcleos do PC. Limite por ciclo: 50 ms.

| Robôs | Típico | 1% piores | Pior | Rede por jogador | Quedas |
|---|---|---|---|---|---|
| 100 | 0,6 ms | 4,4 ms | 15,0 ms | 8,5 KB/s | 0 |
| 300 | 4,0 ms | 8,4 ms | 12,4 ms | 9,5 KB/s | 0 |

Falta repetir na VPS. Não há monstros nem combate nestes números, e cada medição durou cerca de 20 segundos.

Com combate (25/12/2026), nas mesmas condições: 100 robôs, dos quais boa parte lutando contra 15 monstros: típico 0,8 ms, 1% piores 4,6 ms, pior 12,9 ms, 9,7 KB/s por jogador, nenhuma queda.

Com classes e habilidades (25/12/2026), nas mesmas condições: 100 robôs, metade já nas quatro classes, num mapa com 33 monstros: típico 0,8 ms, 1% piores 4,4 ms, pior 23,5 ms, 10,3 KB/s por jogador, nenhuma queda.

Com grupos (25/12/2026), nas mesmas condições: 100 robôs, todos em grupos de até 8: típico 0,8 ms, 1% piores 5,0 ms, pior 22,1 ms, 10,8 KB/s por jogador, nenhuma queda.

Com largura do corpo, visão, conversa por canal e conjuração à vista (25/12/2026), nas mesmas condições: 100 robôs em grupos: típico 0,9 ms, 1% piores 4,9 ms, pior 22,6 ms, 11,5 KB/s por jogador, nenhuma queda.
