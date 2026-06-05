#!/bin/bash
cd /home/hacker/Documents/lead\ generate/frontend
nohup npm run dev > /tmp/frontend.log 2>&1 &
echo "Frontend: $!"
