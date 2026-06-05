#!/bin/bash
cd /home/hacker/Documents/lead\ generate/backend
nohup /home/hacker/Documents/lead\ generate/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
echo "Backend: $!"
sleep 12
curl -s http://localhost:8000/health
echo ""
