# Gehena (nome provisório)

MMORPG isométrico autoral, inspirado em textos judaicos e cristãos antigos. Servidor próprio em C#, client em Unity.

**Estado: etapas 1 e 2 em andamento.** Dá para criar conta e personagem, entrar, andar por clique ou WASD, lutar, subir de nível, distribuir pontos, escolher entre quatro classes no nível 10 e usar as habilidades delas, cair e se levantar, ver outras pessoas, conversar com quem está perto, com o grupo ou em particular, silenciar quem incomoda, formar grupo de até 8 pessoas com experiência dividida e voltar no mesmo lugar, num mapa provisório. Ainda não há itens, som nem arte final. O que falta está em [docs/ETAPAS.md](docs/ETAPAS.md). Para instalar o servidor, veja [docs/INSTALACAO.md](docs/INSTALACAO.md).

**Comece por aqui**, na pasta [docs/guias](docs/guias), em PDF:

1. **Guia do projeto:** o que foi feito, o que instalar e como usar.
2. **Guia de RPG:** as 16 segundas classes do Will, habilidades, fórmulas e sugestões. Ainda não estão no jogo.
3. **Levar o motor para o Armagedon:** como reaproveitar aquele projeto com este motor.

Esta é uma cópia de 29/12/2026 com o jogo, o motor, os personagens e os guias.

## Baixar

Use o botão **Code** e **Download ZIP**, ou:

```powershell
git clone https://github.com/WillenWorks/gehena-importacao.git
```

## Rodar no seu PC

Precisa de: [.NET SDK 10](https://dotnet.microsoft.com/download) (`winget install Microsoft.DotNet.SDK.10`), Docker Desktop aberto (para o banco) e Unity 6000.6.3f1.

```powershell
./gehena.ps1 rodar             # 1. banco, contas e mundo, só neste PC
./gehena.ps1 preparar-client   # 2. em outra janela; repetir quando shared/ ou os mapas mudarem
# 3. abrir a pasta client na Unity, cena Assets/_Game/Jogo, Play
```

Para testar carga, sem banco nem contas, no lugar do passo 1:

```powershell
./gehena.ps1 rodar-sem-banco
./gehena.ps1 robos 25 60       # em outra janela: 25 robôs por 60 segundos
```

Na primeira vez, o passo 1 cria o certificado de desenvolvimento em `.local/`, e o passo 2 ensina o client a confiar nele.

## Testes

```powershell
./gehena.ps1 testar
```

Os testes de banco precisam de um PostgreSQL 18. Sem ele, aparecem como **ignorados**:

```powershell
docker compose -f infra/compose.dev.yml up -d
$env:GEHENA_TEST_DB = "Host=127.0.0.1;Port=5433;Username=postgres;Password=somente-dev;Database=postgres"
```

## Pastas

| Pasta | O que tem |
|---|---|
| `shared/` | Regras e protocolo usados pelos dois lados, sem Unity |
| `server/` | Contas (`Gehena.Api`), mundo (`Gehena.World`), conteúdo, banco e testes |
| `client/` | Projeto Unity |
| `content/` | Mapas, monstros, nomes reservados e números de balanceamento, em texto |
| `db/migrations/` | Mudanças do banco, em ordem. Nunca editar uma já aplicada |
| `tools/` | Robôs de carga e simuladores |
| `motor/` | Classes, habilidades e fórmulas do Guia de RPG em JSON, C# e C++, e conversores. Ainda não está no jogo |
| `arte/` | Arquivos de trabalho dos personagens, armas e movimentos |
| `infra/` | Arquivos de contêiner |
| `docs/` | Guias em PDF, decisões, etapas e arte |

## Regras da casa

1. O client pede, o servidor decide.
2. Nenhum arquivo do Ragnarok, do rAthena ou do projeto anterior entra aqui. Os conversores de `motor/` leem esses arquivos, mas o que geram fica com quem os rodou.
3. Toda arte, som ou texto de terceiros é registrado em [docs/ASSETS.md](docs/ASSETS.md) antes de entrar.
4. Nenhuma senha no Git.

© WillenWorks. Todos os direitos reservados. Combine com o Will antes de usar em outro projeto.
