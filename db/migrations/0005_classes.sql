-- 0005: seis atributos e habilidades por classe.
-- Vigor passa a ser o MP do Espadachim, e o atributo vira Vitalidade.
ALTER TABLE game.character RENAME COLUMN vigor TO vitality;
ALTER TABLE game.character ADD COLUMN agility smallint NOT NULL DEFAULT 5 CHECK (agility >= 5);
-- Os pontos livres saem do nível e do que foi gasto. Guardar os dois abriria espaço para se contradizerem.
ALTER TABLE game.character DROP COLUMN attribute_points, DROP COLUMN skill_points;
