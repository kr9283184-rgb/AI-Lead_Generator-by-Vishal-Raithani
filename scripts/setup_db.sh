#!/bin/bash
set -e

echo "Creating PostgreSQL database..."
createdb lead_generate 2>/dev/null || echo "Database already exists"

echo "Running Alembic migrations..."
cd backend
alembic upgrade head

echo "Database setup complete!"
