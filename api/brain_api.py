#!/usr/bin/env python3
"""
STUDEX OS - THE OBSIDIAN BRAIN API
Central memory, learning, and agent coordination
"""

import os
import json
import uuid
import hashlib
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
import bm25s
import markdown2

app = Flask(__name__)
CORS(app)

BRAIN_DIR = "/home/daytona/studex-os/obsidian-brain"
AGENT_CONFIG = "/home/daytona/studex-os/agents/AGENT_CONFIG.json"
STUDEX_LOGS = "/home/daytona/studex-os/logs"

# ─── HELPERS ────────────────────────────────────────────────

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def get_date():
    return datetime.now().strftime("%Y-%m-%d")

def load_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except:
        return default or {}

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def today_daily_log():
    date = get_date()
    path = f"{BRAIN_DIR}/00-master-brain/{date}.md"
    template = f"""# {date} Daily Brain Log

## Agents Active Today
- Agent 01 (Atlas Financial): 
- Agent 02 (Fortis Code): 
- Agent 03 (Nexus Data): 
- Agent 04 (Vault Web3): 
- Agent 05 (Pulse Growth): 
- Agent 06 (Sync Automation): 
- Agent 07 (Prism Design): 
- Agent 08 (Sprint PM): 
- Agent 09 (Shield Security): 
- Agent 10 (Omni Support): 

## Earnings Summary
Total Today: $0.00 | Total Week: $0.00
Best Performer: None

## Wins
- 

## Losses / Blockers
- 

## Market Intel
- 

## Obsidian Insights (BM25 Memory)
- 

## System Events
- 

## Tomorrow's Priorities
- 

---
*Studex OS Obsidian Brain*
"""
    if not os.path.exists(path):
        ensure_dir(os.path.dirname(path))
        with open(path, 'w') as f:
            f.write(template)
    return path

# ─── BRAIN INDEX (BM25) ─────────────────────────────────────

class ObsidianBrain:
    def __init__(self):
        self.corpus = {}  # doc_id -> content
        self.agents = {}
        self.transactions = []
        self.load()
    
    def load(self):
        # Load agent configs
        config = load_json(AGENT_CONFIG, {"agents": []})
        self.agents = {a["id"]: a for a in config.get("agents", [])}
        
        # Load knowledge entries
        knowledge_path = f"{BRAIN_DIR}/00-master-brain/knowledge.json"
        self.knowledge = load_json(knowledge_path, [])
        
        # Load recent daily logs for BM25 index
        master_dir = f"{BRAIN_DIR}/00-master-brain"
        for filename in os.listdir(master_dir):
            if filename.endswith(".md") and filename != "DAILY_TEMPLATE.md":
                path = os.path.join(master_dir, filename)
                doc_id = filename.replace(".md", "")
                with open(path) as f:
                    self.corpus[doc_id] = f.read()
    
    def add_knowledge(self, agent_id, content, category="general"):
        entry = {
            "id": str(uuid.uuid4())[:8],
            "agent_id": agent_id,
            "content": content,
            "category": category,
            "created": datetime.now().isoformat(),
            "views": 0,
            "useful": 0
        }
        # Ensure knowledge is always a list
        if not isinstance(self.knowledge, list):
            self.knowledge = []
        self.knowledge.append(entry)
        # Keep last 500
        self.knowledge = self.knowledge[-500:]
        
        # Also add to today's daily log
        date = get_date()
        log_path = f"{BRAIN_DIR}/00-master-brain/{date}.md"
        if os.path.exists(log_path):
            with open(log_path, 'a') as f:
                f.write(f"\n- [{agent_id}] {content}")
        
        knowledge_path = f"{BRAIN_DIR}/00-master-brain/knowledge.json"
        save_json(knowledge_path, self.knowledge)
        return entry
    
    def search(self, query, top_k=5):
        """BM25 search across all brain content"""
        if not self.corpus:
            return []
        
        docs = list(self.corpus.values())
        doc_ids = list(self.corpus.keys())
        
        try:
            corpus_tokens = bm25s.tokenize(docs)
            query_tokens = bm25s.tokenize(query)
            scores = bm25s.retrieve(query_tokens, corpus_tokens, k=top_k)
            
            results = []
            for i, (doc_id, score) in enumerate(zip(doc_ids, scores[0])):
                results.append({
                    "doc_id": doc_id,
                    "score": float(score),
                    "content": self.corpus[doc_id][:500] + "..." if len(self.corpus[doc_id]) > 500 else self.corpus[doc_id]
                })
            return results
        except:
            return []
    
    def log_earning(self, agent_id, amount_usdc, task_type, description):
        entry = {
            "id": str(uuid.uuid4())[:12],
            "agent_id": agent_id,
            "amount": amount_usdc,
            "currency": "USDC",
            "task_type": task_type,
            "description": description,
            "timestamp": datetime.now().isoformat(),
            "date": get_date()
        }
        self.transactions.append(entry)
        
        # Save to transaction log
        tx_dir = f"{BRAIN_DIR}/05-revenue"
        ensure_dir(tx_dir)
        tx_file = f"{tx_dir}/transactions.json"
        save_json(tx_file, self.transactions[-1000:])  # Keep last 1000
        
        return entry

brain = ObsidianBrain()

# ─── API ROUTES ──────────────────────────────────────────────

@app.route("/")
def index():
    return jsonify({
        "name": "Studex OS - Obsidian Brain API",
        "version": "1.0",
        "status": "running",
        "agents": len(brain.agents),
        "knowledge_entries": len(brain.knowledge),
        "transactions": len(brain.transactions)
    })

@app.route("/agents")
def list_agents():
    return jsonify(list(brain.agents.values()))

@app.route("/agents/<agent_id>")
def get_agent(agent_id):
    return jsonify(brain.agents.get(agent_id, {}))

@app.route("/brain/search")
def search_brain():
    query = request.args.get("q", "")
    top_k = int(request.args.get("k", 5))
    results = brain.search(query, top_k)
    return jsonify({"query": query, "results": results})

@app.route("/brain/learn", methods=["POST"])
def learn():
    data = request.json
    agent_id = data.get("agent_id", "unknown")
    content = data.get("content", "")
    category = data.get("category", "general")
    entry = brain.add_knowledge(agent_id, content, category)
    return jsonify({"status": "learned", "entry": entry})

@app.route("/brain/stats")
def brain_stats():
    date = get_date()
    today_tx = [t for t in brain.transactions if t.get("date") == date]
    today_earnings = sum(t.get("amount", 0) for t in today_tx)
    
    # Weekly earnings
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    week_tx = [t for t in brain.transactions if t.get("date", "") >= week_ago]
    week_earnings = sum(t.get("amount", 0) for t in week_tx)
    
    # Best agent today
    agent_earnings = {}
    for t in today_tx:
        aid = t.get("agent_id", "unknown")
        agent_earnings[aid] = agent_earnings.get(aid, 0) + t.get("amount", 0)
    best_agent = max(agent_earnings, key=agent_earnings.get) if agent_earnings else None
    
    return jsonify({
        "date": date,
        "today_earnings_usdc": today_earnings,
        "week_earnings_usdc": week_earnings,
        "best_agent_today": best_agent,
        "total_transactions": len(brain.transactions),
        "knowledge_entries": len(brain.knowledge),
        "active_agents": len(brain.agents)
    })

@app.route("/earnings/log", methods=["POST"])
def log_earning():
    data = request.json
    entry = brain.log_earning(
        agent_id=data.get("agent_id"),
        amount_usdc=float(data.get("amount", 0)),
        task_type=data.get("task_type", "unknown"),
        description=data.get("description", "")
    )
    return jsonify({"status": "logged", "entry": entry})

@app.route("/earnings/summary")
def earnings_summary():
    date = get_date()
    today_tx = [t for t in brain.transactions if t.get("date") == date]
    by_agent = {}
    for t in today_tx:
        aid = t.get("agent_id", "unknown")
        if aid not in by_agent:
            by_agent[aid] = {"total": 0, "count": 0, "tasks": []}
        by_agent[aid]["total"] += t.get("amount", 0)
        by_agent[aid]["count"] += 1
        by_agent[aid]["tasks"].append(t.get("description", "")[:100])
    
    return jsonify({
        "date": date,
        "by_agent": by_agent,
        "total_today": sum(t.get("amount", 0) for t in today_tx)
    })

@app.route("/daily-log")
def get_daily_log():
    date = request.args.get("date", get_date())
    path = f"{BRAIN_DIR}/00-master-brain/{date}.md"
    if os.path.exists(path):
        with open(path) as f:
            content = f.read()
        return jsonify({"date": date, "content": content})
    else:
        today_daily_log()
        return jsonify({"date": date, "content": "New log created", "new": True})

@app.route("/daily-log/update", methods=["POST"])
def update_daily_log():
    data = request.json
    date = data.get("date", get_date())
    section = data.get("section", "")
    content = data.get("content", "")
    path = f"{BRAIN_DIR}/00-master-brain/{date}.md"
    
    if os.path.exists(path):
        with open(path) as f:
            lines = f.readlines()
        
        # Find section and update
        in_section = False
        updated = False
        new_lines = []
        for line in lines:
            if line.strip().startswith(f"## {section}"):
                in_section = True
                new_lines.append(line)
                new_lines.append(f"{content}\n")
                updated = True
                continue
            elif in_section and line.startswith("## "):
                in_section = False
            if not in_section:
                new_lines.append(line)
        
        if not updated:
            with open(path, 'a') as f:
                f.write(f"\n## {section}\n{content}\n")
        else:
            with open(path, 'w') as f:
                f.writelines(new_lines)
    
    return jsonify({"status": "updated", "date": date, "section": section})

# ─── INIT ────────────────────────────────────────────────────

@app.route("/init")
def init():
    """Initialize daily log"""
    today_daily_log()
    return jsonify({"status": "initialized", "date": get_date()})

if __name__ == "__main__":
    today_daily_log()
    print("Studex OS Obsidian Brain API starting on port 3777...")
    app.run(host="0.0.0.0", port=3777, debug=False)

