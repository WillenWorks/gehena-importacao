"""Todos os movimentos, por classe. Cada cena: titulo, equipamento, giro da camera de perto (de, ate), tamanho, altura, movimentos. Movimento: (acao, legenda[, segundos])."""
STEP=2; FPS=60; HOLD=.28
CICLO=("guarda","conjurar","conjurar_alto","conjurar_baixo","andar","correr","parado","parado_armado","parado_cajado","andar_armado","correr_armado")
def loop(a): return a in CICLO or a.startswith(("sentado_",)) or a.split("_")[-1] in("guarda","andar","correr","conjurar")
def c(t,kit,yaw,size,z,*m,**k): return dict(titulo=t,kit=kit,yaw=yaw if isinstance(yaw,tuple) else (yaw,yaw),size=size,z=z,m=m,**k)
def anda(p): return [(p+"_andar","Andar",2.5),(p+"_correr","Correr",1.86)]
def apara(p): return [(p+"_aparar","Aparar"),(p+"_aparar_alto","Aparar alto")]
G=lambda p,s=2.0:(p+"_guarda","Guarda",s)
def descanso(cl,n): return c(f"Descansar: {n}","nada",(50,15),1.95,.62,(f"sentar_{cl}","Sentar"),(f"sentado_{cl}","Sentado, descansando",3.2),(f"erguer_{cl}","Levantar"))
CENAS=[
 c("O modelo novo","nada",(20,380),2.05,.90,("parado","Parado: a volta inteira",6.4)),
 c("O modelo novo","nada",(25,-25),.66,.09,("parado","Expressões do rosto",9.6),rosto=["piscando","bravo","desconfiado","esforco","grito","dor","surpreso","alegria","sono","bocejo","caido"],perto=True),
 c("O modelo novo","nada",(40,-40),.86,.02,("parado","Os 8 cabelos",9.6),cabelos=True,perto=True),
 c("Dia a dia","nada",(30,-20),2.1,.90,("parado","Parado, respirando",4.3),("olhar","Olhar em volta"),("bocejar","Bocejar"),("interagir","Pegar ou mexer em algo")),
 c("Dia a dia","nada",(80,35),2.15,.88,("andar","Andar",4.0),("correr","Correr",3.72)),
 descanso("aprendiz","Aprendiz"),descanso("espadachim","Espadachim"),descanso("mago","Mago"),descanso("clerigo","Clérigo"),descanso("arqueiro","Arqueiro"),
 c("Apanhar e cair","nada",(45,45),2.35,.80,("apanhar","Apanhar de frente"),("apanhar_lado","Apanhar de lado"),("apanhar_baixo","Apanhar embaixo"),("cair","Cair"),("levantar","Levantar depois de cair")),
 c("Aprendiz: espada curta","espada",35,2.25,.86,("parado","Arma guardada",.5),("sacar","Sacar da cintura"),G("aprendiz",2.4),("aprendiz_talho","Golpe: talho"),("aprendiz_estocada","Golpe: estocada"),("aprendiz_pancada","Golpe: pancada"),("guardar","Guardar na cintura")),
 c("Aprendiz: faca e vembrassa","faca+vembrassa",(70,40),2.25,.86,("andar_armado","Andar com a arma na mão",2.5),("correr_armado","Correr com a arma na mão",1.86)),
 c("Espadachim: espada e escudo","gladio+escudo",40,2.25,.86,("parado","Arma e escudo guardados",.5),("escudo_sacar","Sacar"),G("escudo",1.6),("escudo_estocada","Golpe: estocada"),("escudo_talho","Golpe: talho"),("escudo_investida","Golpe: investida com o escudo"),*apara("escudo"),("escudo_guardar","Guardar")),
 c("Espadachim: espada e escudo","gladio+escudo",(70,40),2.25,.86,*anda("escudo")),
 c("Espadachim: espada curta","gladio",35,2.25,.86,G("lamina",1.5),("lamina_talho","Golpe: talho"),("lamina_reves","Golpe: revés"),("lamina_fundo","Golpe: estocada funda")),
 c("Espadachim: faca","punhal",35,2.2,.86,G("faca",2.2),("faca_estocada","Golpe: estocada"),("faca_corte","Golpe: corte"),("faca_abre","Golpe: corte aberto")),
 c("Espadachim: machado","machado",35,2.3,.88,G("machado",1.7),("machado_ceifa","Golpe: ceifa"),("machado_gancho","Golpe: gancho"),("machado_fenda","Golpe: fenda")),
 c("Espadachim: machado e escudo","machado+escudo",40,2.3,.88,G("escudo",.6),("escudo_fenda","Golpe: fenda por cima do escudo")),
 c("Espadachim: espada de duas mãos","montante",40,2.6,.92,("parado","Arma guardada nas costas",.5),("montante_sacar","Sacar das costas"),G("montante",1.8),("montante_talho","Golpe: talho"),("montante_varre","Golpe: varrida"),("montante_estocada","Golpe: estocada"),*apara("montante"),("montante_guardar","Guardar nas costas")),
 c("Espadachim: espada de duas mãos","montante",(70,40),2.5,.92,*anda("montante")),
 c("Mago: cajado","cajado",35,2.6,.98,("parado_cajado","Parado, com o cajado na mão",4.2),("cajado_guardar","Guardar nas costas"),("cajado_sacar","Sacar das costas"),G("cajado",2.1)),
 c("Mago: cajado","cajado",35,2.6,.98,("cajado_varrida","Golpe: varrida"),("cajado_estocada","Golpe: estocada"),("cajado_pancada","Golpe: pancada"),*apara("cajado"),("cajado_conjurar","Conjurar",2.8),("cajado_cravar","Soltar a magia: cravar no chão")),
 c("Mago: cajado","cajado",(70,40),2.6,.98,*anda("cajado")),
 c("Mago: varinha","varinha",35,2.2,.88,G("varinha",1.8),("varinha_estalo","Golpe: estalo"),("varinha_risco","Golpe: risco"),("varinha_fundo","Golpe: estocada funda"),*apara("varinha"),("varinha_conjurar","Conjurar",2.4),("varinha_disparar","Soltar a magia: apontar")),
 c("Mago: varinha","varinha",(70,40),2.2,.88,*anda("varinha")),
 c("Mago: adaga","adaga",-25,2.2,.88,("parado","Arma guardada",.5),("adaga_sacar","Sacar"),G("adaga",1.6),("adaga_descida","Golpe: descida"),("adaga_diagonal","Golpe: diagonal"),("adaga_peito","Golpe: no peito"),*apara("adaga"),("adaga_conjurar","Conjurar",2.4),("adaga_disparar","Soltar a magia: empurrar com a palma"),("adaga_guardar","Guardar")),
 c("Mago: adaga","adaga",(70,40),2.2,.88,*anda("adaga")),
 c("Clérigo: cetro","cetro",35,2.35,.90,G("cetro",2.0),("cetro_desce","Golpe: de cima"),("cetro_abre","Golpe: aberto"),("cetro_ergue","Golpe: de baixo"),*apara("cetro"),("cetro_conjurar","Conjurar",2.8),("cetro_disparar","Soltar a seta de luz")),
 c("Clérigo: cetro","cetro",(70,40),2.25,.88,*anda("cetro")),
 c("Clérigo: martelo","martelo",-30,2.35,.90,G("martelo",1.7),("martelo_marreta","Golpe: marretada"),("martelo_roda","Golpe: rodada"),("martelo_sobe","Golpe: de baixo"),*apara("martelo"),("martelo_conjurar","Conjurar",2.8),("martelo_disparar","Soltar a magia")),
 c("Clérigo: martelo","martelo",(70,40),2.25,.88,*anda("martelo")),
 c("Clérigo: martelo e escudo","martelo+escudo",40,2.35,.90,G("escudo_martelo",1.7),("escudo_martelo_marreta","Golpe: marretada"),("escudo_martelo_roda","Golpe: rodada"),("escudo_martelo_sobe","Golpe: de baixo"),("escudo_martelo_conjurar","Conjurar",2.8),("escudo_martelo_disparar","Soltar a magia")),
 c("Arqueiro: arco e flechas","arco",-45,2.35,.92,("parado","Arco guardado nas costas",.5),("sacar_arco","Sacar o arco"),G("arco",1.6),("arco_atirar","Atirar"),("arco_atirar","Atirar de novo"),*apara("arco"),("guardar_arco","Guardar o arco")),
 c("Arqueiro: arco e flechas","arco",(70,40),2.35,.90,*anda("arco")),
 c("Arqueiro: arco sem flechas","arcada",35,2.35,.90,G("arcada",1.6),("arcada_desce","Golpe: de cima"),("arcada_volta","Golpe: de volta"),("arcada_ponta","Golpe: com a ponta"),*apara("arcada")),
 c("Arqueiro: arco sem flechas","arcada",(70,40),2.35,.90,*anda("arcada")),
 c("Arqueiro: adaga de escoteiro e vembrassa","mateira+vembrassa",35,2.2,.86,G("mateira",2.4),("mateira_talho","Golpe: talho"),("mateira_lasca","Golpe: lasca"),("mateira_bote","Golpe: bote"),*apara("mateira")),
 c("Arqueiro: adaga de escoteiro e vembrassa","mateira+vembrassa",(70,40),2.2,.86,*anda("mateira")),
 c("Gerais: golpes simples","espada",35,2.3,.88,("parado_armado","Parado com a arma na mão",2.2),("golpe","Golpe"),("golpe_volta","Golpe de volta"),("estocada","Estocada"),("golpe_forte","Golpe forte"),("defender","Defender"),("ajeitar","Ajeitar a arma"),("vitoria","Vitória")),
 c("Gerais: magia","espada",35,2.3,.88,("conjurar","Conjurar",1.4),("lancar","Soltar a magia"),("conjurar_alto","Conjurar com a mão no alto",1.4),("lancar_alto","Soltar por cima"),("conjurar_baixo","Conjurar com a mão embaixo",1.4),("lancar_baixo","Soltar por baixo")),
 c("Versões antigas","montante",40,2.6,.92,("sacar_costas","Sacar das costas"),("guardar_costas","Guardar nas costas")),
 c("Versões antigas","arco",-45,2.35,.92,("atirar","Atirar, primeira versão")),
]
