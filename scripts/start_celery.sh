#!/bin/bash
cd /home/hacker/Documents/lead\ generate/backend
source /home/hacker/Documents/lead\ generate/backend/venv/bin/activate
nohup celery -A app.tasks.celery_app worker -l info --concurrency=1 > /tmp/celery.log 2>&1 &
echo "Celery: $!"
