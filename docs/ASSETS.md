# Registro de arte, som e bibliotecas

Nada de terceiros entra no repositório sem uma linha aqui.

## Arte e som

| Arquivo | Origem | Licença | Data | Comando ou observação |
|---|---|---|---|---|
| `client/Assets/_Game/Art/Greybox/*` | Feito por código (`ProjectSetup.cs`) | Próprio | 24/12/2026 | Provisório; será substituído |
| `client/Assets/_Game/Art/Pessoa/*` (corpos, cabelos, pinturas, armas, movimentos e expressões) | Corpos, rostos e cabelos feitos no VRoid Studio: os corpos `aventureiro_m` e `aventureira_f` (com ajuda do Claude) e 7 cabelos por sexo pelo criador do jogo; preparo, armas e movimentos feitos por código no Blender 5.3 | Próprio. Os itens que vêm no VRoid Studio podem ter uso comercial, salvo os que tragam cláusula própria ([regras](https://vroid.com/en/studio/guidelines)); item de outra pessoa segue a licença dela | 27/12/2026 | Fontes em `arte/vroid` e `arte/armas`: `aventureiros.sh` faz tudo na ordem. Os movimentos são nossos |
| `client/Assets/_Game/UI/Fontes/Cinzel.ttf` | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/cinzel) | SIL OFL 1.1 | 24/12/2026 | Títulos. A licença acompanha o arquivo |
| `client/Assets/_Game/UI/Fontes/EBGaramond.ttf` | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/ebgaramond) | SIL OFL 1.1 | 24/12/2026 | Textos. A licença acompanha o arquivo |
| `arte/vroid`, `arte/cabelos`, `arte/corpo_*`, `arte/moldes`, `arte/armas` | Corpos e cabelos do VRoid Studio, pelo criador do jogo, com itens gratuitos; o resto por código no Blender 5.3 | Próprio. Os `.vrm` foram exportados sem permissão de redistribuição: ver `arte/README.md` | 29/12/2026 | Arquivos de trabalho; o jogo não os usa |
| `arte/desenhos/*` | Gemini, a pedido do criador do jogo | Próprio | 25/12/2026 | Referência para os corpos anteriores |
| `docs/guias/*` | Guias e fotos do jogo | Próprio | 29/12/2026 | Não entram no jogo |

## Bibliotecas

| Nome | Uso | Licença |
|---|---|---|
| MessagePack para C# 3.1.12 | Mensagens | MIT |
| Npgsql 10.0.4 | Postgres | PostgreSQL License |
| NSec 26.4.0 e libsodium 1.0.22 | Senhas | MIT e ISC |
| ASP.NET Core 10 | API de contas | MIT |
| YamlDotNet 18.1.2 | Leitura de conteúdo | MIT |
| xUnit v3 4.0.4 | Só testes | Apache 2.0 |
| Unity URP e Input System | Client | Unity Companion License |

## Textos

Nenhuma tradução protegida pode ser copiada para o jogo.
