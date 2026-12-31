-- Run once against the OrbitalDB metadata database before deploying this version.
ALTER TABLE projects ADD COLUMN IF NOT EXISTS database_name VARCHAR(63);
ALTER TABLE projects ALTER COLUMN status TYPE VARCHAR(32);
