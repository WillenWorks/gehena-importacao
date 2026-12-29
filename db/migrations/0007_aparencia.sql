-- 0007: a aparência escolhida na criação. São posições nas listas de Gehena.Rules.Look; a API confere antes de gravar.
-- Quem já existia fica com a aparência comum.
ALTER TABLE game.character
  ADD COLUMN female boolean NOT NULL DEFAULT false,
  ADD COLUMN skin smallint NOT NULL DEFAULT 1 CHECK (skin BETWEEN 0 AND 31),
  ADD COLUMN eyes smallint NOT NULL DEFAULT 2 CHECK (eyes BETWEEN 0 AND 31),
  ADD COLUMN hair smallint NOT NULL DEFAULT 0 CHECK (hair BETWEEN 0 AND 31),
  ADD COLUMN hair_color smallint NOT NULL DEFAULT 2 CHECK (hair_color BETWEEN 0 AND 31);
