-- 0004: convite para criar conta. Cada um serve uma vez.
-- Só quem administra o banco cria convites; a API apenas confere e marca como usado.
CREATE TABLE auth.invite(
  code_hash bytea PRIMARY KEY, note text NOT NULL DEFAULT '',
  created_at timestamptz NOT NULL DEFAULT now(),
  used_at timestamptz, used_by uuid REFERENCES auth.account);
GRANT SELECT, UPDATE (used_at, used_by) ON auth.invite TO gehena_api;
