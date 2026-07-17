#!/bin/bash
# Studex OS - Agent Launcher
# Starts all 10 CashClaw agents

OPENROUTER_KEY="sk-nry-VAbaRXypbzKD64gZryJN6pACNoAGqRxTVJ3YhBR9MJA"
BRAIN_API="http://localhost:3777"

mkdir -p /home/daytona/studex-os/logs
mkdir -p /home/daytona/studex-os/agents

for i in $(seq -w 1 10); do
    AGENT_ID="agent-$i"
    LOG_FILE="/home/daytona/studex-os/logs/$AGENT_ID.log"
    
    echo "[$(date)] Starting $AGENT_ID..." >> $LOG_FILE
    
    # Start agent in background
    AGENT_ID=$AGENT_ID OPENROUTER_API_KEY=$OPENROUTER_KEY BRAIN_API=$BRAIN_API     nohup python3 /home/daytona/studex-os/agent_runner.py >> $LOG_FILE 2>&1 &
    
    echo "Launched $AGENT_ID (PID: $!)"
done

echo ""
echo "All 10 agents launched!"
echo "Logs at: /home/daytona/studex-os/logs/"
echo "Use: tail -f /home/daytona/studex-os/logs/agent-01.log to watch agent-01"

