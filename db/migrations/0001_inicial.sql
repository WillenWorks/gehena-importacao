-- 0001: modelo inicial.
-- auth: contas. game: personagens e itens. econ: livro-caixa. audit: ações da administração.
-- Conteúdo (monstros, itens, mapas) não mora aqui: fica em content/.
CREATE SCHEMA auth; CREATE SCHEMA game; CREATE SCHEMA econ; CREATE SCHEMA audit;

CREATE TABLE auth.account(
  id uuid PRIMARY KEY DEFAULT uuidv7(),
  email text NOT NULL, password_hash text NOT NULL CHECK (password_hash LIKE '$argon2id$%'),
  age_band text NOT NULL CHECK (age_band IN ('under_16','16_17','adult')),
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','locked','banned','deleted')),
  created_at timestamptz NOT NULL DEFAULT now(), deleted_at timestamptz);
CREATE UNIQUE INDEX account_email_uq ON auth.account (lower(email));
CREATE TABLE auth.refresh_session(
  id uuid PRIMARY KEY DEFAULT uuidv7(), account_id uuid NOT NULL REFERENCES auth.account,
  token_hash bytea NOT NULL UNIQUE, expires_at timestamptz NOT NULL, revoked_at timestamptz);
CREATE INDEX ON auth.refresh_session(account_id);

CREATE TABLE game.character(
  id uuid PRIMARY KEY DEFAULT uuidv7(), account_id uuid NOT NULL,
  slot smallint NOT NULL CHECK (slot BETWEEN 1 AND 4),
  name text NOT NULL CHECK (char_length(name) BETWEEN 3 AND 20),
  class_id text NOT NULL, level smallint NOT NULL DEFAULT 1 CHECK (level BETWEEN 1 AND 60),
  xp bigint NOT NULL DEFAULT 0 CHECK (xp >= 0),
  strength smallint NOT NULL DEFAULT 5, dexterity smallint NOT NULL DEFAULT 5, vigor smallint NOT NULL DEFAULT 5,
  intellect smallint NOT NULL DEFAULT 5, faith smallint NOT NULL DEFAULT 5,
  attribute_points smallint NOT NULL DEFAULT 0 CHECK (attribute_points >= 0),
  skill_points smallint NOT NULL DEFAULT 0 CHECK (skill_points >= 0),
  hp int NOT NULL, resource int NOT NULL, gold bigint NOT NULL DEFAULT 0 CHECK (gold >= 0),
  map_id text NOT NULL, pos_x real NOT NULL, pos_z real NOT NULL,
  version int NOT NULL DEFAULT 1, saved_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(), deleted_at timestamptz,
  CHECK (least(strength,dexterity,vigor,intellect,faith) >= 5));
CREATE UNIQUE INDEX character_name_uq ON game.character (lower(name)) WHERE deleted_at IS NULL;
CREATE UNIQUE INDEX character_slot_uq ON game.character (account_id, slot) WHERE deleted_at IS NULL;
CREATE TABLE auth.game_ticket(
  ticket_hash bytea PRIMARY KEY, account_id uuid NOT NULL REFERENCES auth.account,
  character_id uuid NOT NULL REFERENCES game.character, expires_at timestamptz NOT NULL, used_at timestamptz);
CREATE TABLE game.character_skill(
  character_id uuid NOT NULL REFERENCES game.character ON DELETE CASCADE, skill_id text NOT NULL,
  level smallint NOT NULL CHECK (level BETWEEN 1 AND 5), hotbar smallint CHECK (hotbar BETWEEN 1 AND 16),
  PRIMARY KEY (character_id, skill_id));
CREATE UNIQUE INDEX skill_hotbar_uq ON game.character_skill (character_id, hotbar) WHERE hotbar IS NOT NULL;
CREATE TABLE game.item_instance(
  id uuid PRIMARY KEY DEFAULT uuidv7(), template_id text NOT NULL,
  owner_id uuid NOT NULL REFERENCES game.character,
  container text NOT NULL CHECK (container IN ('bag','equip','stash','mail','market')),
  slot smallint NOT NULL CHECK (slot >= 0), quantity int NOT NULL CHECK (quantity > 0),
  refine smallint NOT NULL DEFAULT 0 CHECK (refine BETWEEN 0 AND 10),
  affixes jsonb NOT NULL DEFAULT '[]', bound boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT item_slot_uq UNIQUE (owner_id, container, slot) DEFERRABLE INITIALLY IMMEDIATE);
CREATE TABLE game.quest_progress(
  character_id uuid NOT NULL REFERENCES game.character ON DELETE CASCADE, quest_id text NOT NULL,
  state text NOT NULL CHECK (state IN ('active','ready','done')), counters jsonb NOT NULL DEFAULT '{}',
  updated_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (character_id, quest_id));
CREATE TABLE game.codex_page(
  character_id uuid NOT NULL REFERENCES game.character ON DELETE CASCADE, page_id text NOT NULL,
  found_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (character_id, page_id));

CREATE TABLE econ.operation(
  op_id uuid PRIMARY KEY, kind text NOT NULL, at timestamptz NOT NULL DEFAULT now());
CREATE TABLE econ.entry(
  op_id uuid NOT NULL REFERENCES econ.operation, line smallint NOT NULL,
  character_id uuid NOT NULL, gold_delta bigint NOT NULL DEFAULT 0, item_id uuid, template_id text,
  qty_delta int NOT NULL DEFAULT 0, PRIMARY KEY (op_id, line));
CREATE INDEX ON econ.entry(character_id); CREATE INDEX ON econ.entry(item_id) WHERE item_id IS NOT NULL;
CREATE TABLE audit.admin_action(
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, at timestamptz NOT NULL DEFAULT now(),
  staff_id uuid NOT NULL, action text NOT NULL, target text NOT NULL, reason text NOT NULL);

-- Papéis sem login: quem instala o servidor cria os usuários e os associa, com senha fora do Git.
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'gehena_api') THEN CREATE ROLE gehena_api NOLOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'gehena_world') THEN CREATE ROLE gehena_world NOLOGIN; END IF;
END $$;

GRANT USAGE ON SCHEMA auth, game TO gehena_api;
GRANT SELECT, INSERT, UPDATE ON auth.account, auth.refresh_session, auth.game_ticket TO gehena_api;
GRANT SELECT, INSERT ON game.character TO gehena_api;
GRANT USAGE ON SCHEMA auth, game, econ TO gehena_world;
GRANT SELECT, UPDATE (used_at) ON auth.game_ticket TO gehena_world;
GRANT SELECT, INSERT, UPDATE, DELETE ON game.item_instance, game.character_skill, game.quest_progress, game.codex_page TO gehena_world;
GRANT SELECT, UPDATE ON game.character TO gehena_world;
GRANT SELECT, INSERT ON econ.operation, econ.entry TO gehena_world;
