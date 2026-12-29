"""Quando a arma sai do lugar guardado (tira) e volta para ele (poe), em segundos. novo.py, filme_tudo.py e o jogo (Harness.cs: _take e _drop) usam os mesmos."""
CINTURA=(.17,.90); MONTANTE=(.30,.95); CAJADO=(.20,.92)
def de(arma): return MONTANTE if arma=="montante" else CAJADO if arma=="cajado" else CINTURA
# o relogio novo de cada um: (quadro novo, quadro de antes)
RELOGIO={"sacar":((0,0),(10,10),(46,34)),"adaga_sacar":((0,0),(10,10),(42,34)),"escudo_sacar":((0,0),(10,10),(47,36)),
 "guardar":((0,0),(54,40.2),(74,57)),"adaga_guardar":((0,0),(54,40.2),(74,57)),"escudo_guardar":((0,0),(54,40.2),(74,57)),
 "montante_sacar":((0,0),(18,12),(62,41)),"montante_guardar":((0,0),(57,42),(84,60)),"cajado_sacar":((0,0),(12,12),(60,44)),"cajado_guardar":((0,0),(55.2,43.2),(78,63))}
