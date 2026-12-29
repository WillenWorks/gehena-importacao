# Motor de RPG do Gehena

As classes, habilidades, armas e fórmulas do [Guia de RPG](../docs/guias), prontas para usar em C#, C++ ou qualquer linguagem que leia JSON.

**Estado: experimental.** Os números foram testados em simulador, não em jogo. Nada daqui está ligado ao jogo atual, que usa `content/balanceamento/`. Os conceitos das 16 classes são do Will; os nomes de habilidades, números e fórmulas são sugestões.

| Pasta | O que tem |
|---|---|
| `dados/gehena_rpg.json` | 21 classes, 192 habilidades (28 ainda por definir), 16 armas, armaduras e escudos |
| `unity/com.willenworks.gehena.motor` | Pacote da Unity em C# puro (`Rules`, `Catalog`), Unity 2021.3 ou mais nova |
| `cpp/` | `gehena_motor.hpp` e `gehena_dados.hpp`, C++17 sem dependências; `gehena_rathena.hpp` é a ponte para as habilidades do rAthena |
| `conversores/` | Mapas, monstros e povoamento do rAthena para o Gehena, e classes do Gehena para o rAthena |
| `testes/` | 2.376 casos calculados pelo simulador, conferidos em C# e em C++ |

## Usar

Na Unity, em `Packages/manifest.json`:

```json
"com.willenworks.gehena.motor": "file:CAMINHO/gehena/motor/unity/com.willenworks.gehena.motor"
```

```csharp
using Gehena.Motor;

var ficha = Rules.Compute(new Build { Class = "bruxo", Weapon = "cajado_2m", Level = 60, ClassLevel = 9, Refine = 3 });
double dano = Rules.Damage(ficha.MagicPower, Catalog.Skills["tempestade"].Value("poder", 5), 0, 0, defesaDoAlvo, 60, true, false);
```

Em C++, ponha `cpp/` no caminho de inclusão e use `gehena::compute`, `gehena::damage` e `gehena::value`.

Porcentagens são frações: 0,1 é 10%, e 2,8 é um golpe de 280%. Cada valor de habilidade tem o número do nível 1 e o do nível 5; os do meio seguem em linha reta.

## Mudar um número

A fonte é `tools/simulador/` (`classes16.py` e `regras.py`). Não edite os arquivos gerados.

```powershell
python motor/gerar.py                    # refaz JSON, C#, C++ e casos de teste
dotnet run --project motor/testes        # confere o C#
```

O teste em C++ está em `testes/teste.cpp`, com o comando de compilação no topo. Quem mudar uma **fórmula**, e não só um número, precisa mudar também `Rules.cs` e `gehena_motor.hpp`: os casos acusam se um dos três ficar para trás.

## Conversores

```powershell
python motor/conversores/mapas.py    PASTA_MAPCACHE content/mapas
python motor/conversores/monstros.py mob_db_ao.yml PASTA_NPC content      # pede PyYAML; converta os mapas antes
python motor/conversores/rathena.py  cavaleiro Comandante 7300 saida
```

Cada um explica o uso no começo do arquivo. O passo a passo está em [3 Levar o motor para o Armagedon.pdf](../docs/guias). O que eles geram a partir de outro projeto não entra neste repositório.
