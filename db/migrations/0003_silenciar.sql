-- 0003: quem cada conta silenciou.
-- Vale para a conta inteira da outra pessoa, para trocar de personagem não furar o silêncio.
-- A lista guarda o nome usado na hora: mostrar outro revelaria que os dois personagens são da mesma pessoa.
CREATE TABLE game.mute(
  account_id uuid NOT NULL, muted_account_id uuid NOT NULL, muted_name_key text NOT NULL, muted_name text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (account_id, muted_name_key, muted_account_id), CHECK (account_id <> muted_account_id));
GRANT SELECT, INSERT, DELETE ON game.mute TO gehena_world;
