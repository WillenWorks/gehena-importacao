# Simulador das 16 segundas classes

De onde saíram os números do Guia de RPG e do `motor/`. Só Python, sem dependências.

- `classes16.py`: classes, habilidades e textos. `python classes16.py` confere se está tudo coerente.
- `regras.py`: atributos, armas, fórmulas, experiência.
- `sim16.py`: a luta simulada. `dados16.py` mede a evolução de cada classe e `grupo16.py` mede grupos contra chefes; os dois gravam `.json` na pasta atual.

Depois de mudar algo, rode `python motor/gerar.py`. O simulador das classes que estão no jogo hoje é outro: `tools/balanceamento/classes.py`.
