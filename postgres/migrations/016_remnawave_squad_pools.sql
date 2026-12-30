-- Membership is assigned manually. Until configured, no squad is selected.
ALTER TABLE remnawave_internal_squads
    ADD COLUMN pool_ids SMALLINT[] NOT NULL DEFAULT '{}';
