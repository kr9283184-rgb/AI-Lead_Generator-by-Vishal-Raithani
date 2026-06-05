#!/bin/bash

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
PGDATA="$BACKEND_DIR/pgdata"
VENV="$BACKEND_DIR/venv"

cleanup() {
    echo ""
    echo "Shutting down..."
    kill $BACKEND_PID $CELERY_PID $FRONTEND_PID 2>/dev/null
    /usr/lib/postgresql/18/bin/pg_ctl -D "$PGDATA" stop -m fast 2>/dev/null
    redis-cli shutdown 2>/dev/null
    exit 0
}
trap cleanup SIGINT SIGTERM

mkdir -p "$BACKEND_DIR/uploads"

echo "=== LeadForge ==="
echo ""

echo "[1/4] Redis..."
redis-cli ping > /dev/null 2>&1 && echo "  already running" || { redis-server --daemonize yes > /dev/null 2>&1; sleep 1; echo "  started"; }

echo "[2/4] PostgreSQL..."
if /usr/lib/postgresql/18/bin/pg_ctl -D "$PGDATA" status > /dev/null 2>&1; then
    echo "  already running"
else
    if [ ! -d "$PGDATA" ]; then
        /usr/lib/postgresql/18/bin/initdb -D "$PGDATA" > /dev/null 2>&1
        echo "unix_socket_directories = '/tmp'" >> "$PGDATA/postgresql.conf"
    fi
    /usr/lib/postgresql/18/bin/pg_ctl -D "$PGDATA" -l "$PGDATA/logfile" start
    sleep 2
    echo "  started"
fi

echo "[3/4] Database..."
for i in $(seq 1 10); do pg_isready -h localhost -q && break; sleep 1; done
createdb -h localhost lead_generate 2>/dev/null || true
cd "$BACKEND_DIR"
"$VENV/bin/alembic" upgrade head
echo "  ready"

echo "[4/4] Application..."
cd "$BACKEND_DIR"
nohup "$VENV/bin/uvicorn" app.main:app --host 127.0.0.1 --port 8000 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!

nohup "$VENV/bin/celery" -A app.tasks.celery_app worker -l info --concurrency=1 > /tmp/celery.log 2>&1 &
CELERY_PID=$!

cd "$FRONTEND_DIR"
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!

sleep 5

echo ""
echo "=============================="
echo "  Running on localhost"
echo "=============================="
echo ""
echo "  Frontend:    http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs:    http://localhost:8000/docs"
echo "  Health:      http://localhost:8000/health"
echo ""
echo "  Logs: tail -f /tmp/{backend,celery,frontend}.log"
echo "  Stop:  Ctrl+C"
echo "=============================="

wait
