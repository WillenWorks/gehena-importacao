"""Cenas do filme: titulo, equipamento, cabelo (ele, ela), cor (ele, ela), olho, sequencia (movimento, de, ate), camera (giro de, ate, inclinacao, tamanho, altura[, osso])."""
STEP=2; LOOPS={"parado","andar","correr","guarda","conjurar"}
f=lambda a,s0=0,s1=None:(a,s0,s1); c=lambda t,kit,cab,cor,olho,cam,*seq,**k:dict(titulo=t,kit=kit,cabelo=cab,cor=cor,olho=olho,cam=cam,seq=seq,**k)
CENAS=[
 c("Parado, respirando: a volta inteira","nada",(0,0),(2,4),(2,2),(20,380,10,2.05,.90),f("parado",0,4)),
 c("Rosto: bravo, esforço, grito, dor, surpresa, alegria","nada",(2,1),(6,9),(0,4),(25,-25,4,.62,.09,"head"),f("parado",0,4.2),rosto=["bravo","esforco","grito","dor","surpreso","alegria"]),
 c("Andar","nada",(3,2),(0,7),(1,0),(75,30,8,2.1,.88),f("andar",0,2.4)),
 c("Correr, cabelo comprido","nada",(7,1),(1,6),(2,1),(110,40,10,2.1,.86),f("correr",0,2.4)),
 c("Correr, visto da câmera do jogo","nada",(5,4),(4,5),(3,2),(200,130,47,2.3,.82),f("correr",0,2.2)),
 c("Espada e escudo","gladio+escudo",(1,6),(3,0),(1,3),(35,35,14,2.15,.84),f("escudo_guarda",0,.4),f("escudo_talho"),f("escudo_estocada")),
 c("Espada de duas mãos","montante",(6,2),(8,2),(0,2),(40,40,14,2.25,.80),f("montante_guarda",0,.4),f("montante_talho"),f("montante_varre")),
 c("Martelo","martelo",(4,5),(5,3),(2,1),(-30,-30,14,2.2,.82),f("martelo_guarda",0,.3),f("martelo_marreta"),f("martelo_roda")),
 c("Adaga do Mago","adaga",(3,7),(7,9),(4,0),(35,35,12,2.05,.86),f("adaga_guarda",0,.3),f("adaga_descida"),f("adaga_diagonal")),
 c("Cajado: conjurar e disparar","cajado",(7,3),(8,8),(4,4),(35,10,14,2.55,.98),f("cajado_conjurar",0,1.3),f("cajado_cravar")),
 c("Arco","arco",(5,4),(6,1),(1,3),(-55,-20,12,2.25,.92),f("arco_guarda",0,.3),f("arco_atirar"),f("arco_atirar")),
 c("Sentar para descansar","nada",(2,0),(9,4),(0,1),(40,10,16,1.75,.50),f("sentar_mago"),f("sentado_mago",0,1.4)),
 c("Lutando, na câmera do jogo","gladio",(0,7),(2,5),(2,0),(45,45,47,2.35,.72),f("lamina_guarda",0,.3),f("lamina_talho"),f("lamina_reves"),f("lamina_fundo")),
]
