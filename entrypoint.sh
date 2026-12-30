#!/bin/bash
set -e
echo "Starting the application..."
alembic upgrade head
echo "Running the seeders"
python -m app.seeders.role_seeder
python -m app.seeders.super_admin_seeder
exec "$@"