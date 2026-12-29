-- 0002: o que a API de contas precisa.

-- Uma sessão é um código aleatório; sair da conta apaga a linha.
ALTER TABLE auth.refresh_session RENAME TO session;
ALTER TABLE auth.session DROP COLUMN revoked_at;
ALTER TABLE auth.session ADD COLUMN created_at timestamptz NOT NULL DEFAULT now();
CREATE INDEX ON auth.game_ticket(account_id);

-- Nome sem acento nem maiúscula: impede "Joao" ao lado de "João". Calculado por CharacterNames.Key.
ALTER TABLE game.character ADD COLUMN name_key text;
UPDATE game.character SET name_key = lower(name);
ALTER TABLE game.character ALTER COLUMN name_key SET NOT NULL;
DROP INDEX game.character_name_uq;
CREATE UNIQUE INDEX character_name_uq ON game.character (name_key) WHERE deleted_at IS NULL;

GRANT DELETE ON auth.session, auth.game_ticket TO gehena_api;
-- Apagar personagem é só marcar. A API continua sem poder mexer em ouro, nível ou posição.
GRANT UPDATE (deleted_at) ON game.character TO gehena_api;
