"""Cores da criacao de personagem. CABELO e OLHOS: lista do usuario (2026-12-27), foscas e um pouco queimadas como o resto da pintura. PELE: aprovada antes. As mesmas vao para o jogo."""
PELE = [("Porcelana", "F2D3BC"), ("Clara", "EBC3A2"), ("Rosada", "E3AE90"), ("Trigo", "D6A67C"), ("Oliva", "BE8F64"), ("Canela", "A06E4A"), ("Marrom", "7C5138"), ("Ébano", "57382A")]
CABELO = [("Preto", "2C292B"), ("Cinza", "85827F"), ("Marrom", "674836"), ("Laranja", "B5673A"), ("Vermelho", "8F342E"), ("Azul Escuro", "33425F"), ("Loiro", "CDAC72"), ("Verde", "53704D"), ("Branco", "D9D3C8"), ("Rosa", "C4868F")]
OLHOS = [("Azul", "4B7EA8"), ("Verde", "5C8A52"), ("Castanho", "80522E"), ("Preto", "322A29"), ("Roxo Claro", "9C84BE")]
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
