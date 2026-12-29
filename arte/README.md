# Arte de trabalho

Os arquivos que geram os personagens, as armas e os movimentos do jogo. O jogo usa só o resultado, em `client/Assets/_Game/Art/Pessoa`.

| Pasta | O que tem |
|---|---|
| `vroid/` | Os dois corpos (`aventureiro_m`, `aventureira_f`), os cabelos, os corpos prontos com movimentos (`leve_m.blend`, `leve_f.blend`) e os scripts que montam tudo |
| `corpo_medio/` | O molde e os movimentos de todas as armas |
| `armas/` | Modelos, pintura e provas das armas. Comece por `LEIA.txt` |
| `cabelos/` | Estudos de cabelo por código, anteriores aos do VRoid |
| `corpo_base/`, `moldes/` | Os corpos anteriores, ainda usados por alguns scripts |
| `desenhos/` | Desenhos de referência feitos no Gemini |

**Refazer os corpos do jogo:** `vroid/aventureiros.sh`. **Só os movimentos:** `vroid/faz_novo.sh`. Precisa de Blender 5.3 e Git Bash. No máximo três Blenders por corpo ao mesmo tempo: mais que isso estoura a memória.

**Os scripts têm caminhos fixos**, `C:/WillenWorks/Gehena-Arte` e `C:/WillenWorks/Gehena`. Copie esta pasta para lá ou troque os caminhos.

**Direitos.** Corpos e cabelos foram feitos no VRoid Studio com itens gratuitos. Por decisão do Will, estão aqui como foram exportados. Dentro dos `.vrm` ainda aparece "redistribuição não permitida": combine com o Will antes de pôr os personagens em outro jogo, e confira as [regras do VRoid](https://vroid.com/en/studio/guidelines). Os modelos de estudo de terceiros ficaram fora do repositório.
