-- 0006: a classe passa a ter nível e experiência próprios. É dela que saem os pontos de habilidade.
ALTER TABLE game.character
  ADD COLUMN class_level smallint NOT NULL DEFAULT 1 CHECK (class_level BETWEEN 1 AND 60),
  ADD COLUMN class_xp bigint NOT NULL DEFAULT 0 CHECK (class_xp >= 0);
-- Antes, cada nível acima do 10 dava um ponto de habilidade: quem já tinha classe fica com os mesmos pontos.
UPDATE game.character SET class_level = LEAST(GREATEST(level - 9, 1), 30) WHERE class_id <> 'aprendiz';
