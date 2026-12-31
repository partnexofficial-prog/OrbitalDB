# OrbitalDB metadata migrations

Apply these SQL files once, in numerical order, to an existing metadata database before deploying the corresponding application revision:

1. `0002_project_database_name.sql` — project provisioning fields.
2. `0003_users.sql` — customer account table.

The initial project table is created by the application's SQLAlchemy metadata bootstrap. These SQL files are not run automatically by the API. Back up the metadata database before applying migrations.
