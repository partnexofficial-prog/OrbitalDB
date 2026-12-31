-- Existing projects remain unassigned; new customer projects are linked to their owner.
ALTER TABLE projects ADD COLUMN owner_id VARCHAR(36) REFERENCES users(id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS ix_projects_owner_id ON projects (owner_id);
