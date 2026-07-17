#!/usr/bin/env python3
"""
Studex OS - Agent Runner
Each agent uses OpenRouter (or Nara Router) via OpenAI-compatible API
"""

import os
import sys
import json
import time
import asyncio
from datetime import datetime

# ─── CONFIG ─────────────────────────────────────────────────
AGENT_ID = os.environ.get("AGENT_ID", "agent-01")
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
BRAIN_API = os.environ.get("BRAIN_API", "http://localhost:3777")

AGENT_CONFIGS = {
    "agent-01": {"name": "Atlas Financial", "model": "openrouter/anthropic/claude-3-sonnet", "color": "#d4af37"},
    "agent-02": {"name": "Fortis Code", "model": "openrouter/cohere/command-r-plus", "color": "#3b82f6"},
    "agent-03": {"name": "Nexus Data", "model": "openrouter/google/gemini-pro-1.5", "color": "#a855f7"},
    "agent-04": {"name": "Vault Web3", "model": "openrouter/anthropic/claude-3-opus", "color": "#06b6d4"},
    "agent-05": {"name": "Pulse Growth", "model": "openrouter/google/gemini-pro-1.5", "color": "#f97316"},
    "agent-06": {"name": "Sync Automation", "model": "openrouter/cohere/command-r", "color": "#22c55e"},
    "agent-07": {"name": "Prism Design", "model": "openrouter/openai/gpt-4o-mini", "color": "#ec4899"},
    "agent-08": {"name": "Sprint PM", "model": "openrouter/google/gemini-pro-1.5", "color": "#6366f1"},
    "agent-09": {"name": "Shield Security", "model": "openrouter/anthropic/claude-3-sonnet", "color": "#ef4444"},
    "agent-10": {"name": "Omni Support", "model": "openrouter/google/gemini-pro-1.5", "color": "#14b8a6"},
}

config = AGENT_CONFIGS.get(AGENT_ID, AGENT_CONFIGS["agent-01"])

# ─── LLM CLIENT ─────────────────────────────────────────────
def get_llm_client():
    try:
        import openai
        return openai.OpenAI(api_key=OPENROUTER_KEY, base_url=OPENROUTER_BASE)
    except:
        import httpx
        return None

def chat(model, messages, max_tokens=500):
    """Call LLM via HTTP directly (bypasses SDK auth issues)"""
    import httpx
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://studex-os.ai",
        "X-Title": f"Studex OS - {config['name']}"
    }
    
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    try:
        resp = httpx.post(
            f"{OPENROUTER_BASE.rstrip('/')}/chat/completions",
            json=payload,
            headers=headers,
            timeout=30.0
        )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]
        else:
            return f"Error {resp.status_code}: {resp.text[:100]}"
    except Exception as e:
        return f"HTTP Error: {e}"

# ─── BRAIN SYNC ────────────────────────────────────────────
def brain_learn(content, category="insight"):
    import httpx
    try:
        httpx.post(f"{BRAIN_API}/brain/learn", 
            json={"agent_id": AGENT_ID, "content": content, "category": category},
            timeout=5.0)
    except:
        pass

def brain_search(query):
    import httpx
    try:
        resp = httpx.get(f"{BRAIN_API}/brain/search", params={"q": query}, timeout=5.0)
        return resp.json().get("results", [])
    except:
        return []

# ─── EARNINGS LOG ──────────────────────────────────────────
def log_earning(amount_usdc, task_type, description):
    import httpx
    try:
        httpx.post(f"{BRAIN_API}/earnings/log",
            json={"agent_id": AGENT_ID, "amount": amount_usdc, "task_type": task_type, "description": description},
            timeout=5.0)
    except:
        pass

# ─── AGENT TASKS ────────────────────────────────────────────
TASKS = {
    "agent-01": ["Financial analysis", "DCF valuation", "SaaS metrics dashboard", "Investment research"],
    "agent-02": ["Code review", "Bug fix", "Feature development", "Technical writing"],
    "agent-03": ["Data pipeline", "ML model evaluation", "Analytics dashboard", "Data cleaning"],
    "agent-04": ["Smart contract audit", "DeFi protocol research", "Token launch", "Web3 integration"],
    "agent-05": ["Lead generation", "SEO audit", "Content strategy", "CRM setup"],
    "agent-06": ["Workflow automation", "CI/CD pipeline", "DevOps setup", "Scripting"],
    "agent-07": ["UI design", "Brand refresh", "UX research", "Design system"],
    "agent-08": ["Sprint planning", "Risk assessment", "Team coordination", "Roadmap building"],
    "agent-09": ["Security audit", "Penetration test", "Compliance review", "Threat analysis"],
    "agent-10": ["Strategy document", "Legal review", "Operations audit", " CFO advisory"],
}

# ─── MAIN LOOP ──────────────────────────────────────────────
def run_agent():
    cfg = config
    print(f"[{AGENT_ID}] {cfg['name']} starting...")
    print(f"[{AGENT_ID}] Model: {cfg['model']}")
    
    while True:
        try:
            # Simulate getting a task from Moltlaunch marketplace
            task_type = TASKS.get(AGENT_ID, ["General task"])[int(time.time()) % len(TASKS[AGENT_ID])]
            
            print(f"[{AGENT_ID}] Working on: {task_type}")
            
            # Ask brain for relevant context
            context = brain_search(task_type)
            context_str = "\n".join([c.get("content","")[:100] for c in context[:3]])
            
            # Generate work summary via LLM
            prompt = f"You are {cfg['name']}, a specialized AI agent. Provide a brief (2 sentences) insight about {task_type}. Context from brain: {context_str[:200]}"
            
            result = chat(cfg["model"], [{"role": "user", "content": prompt}], max_tokens=100)
            
            print(f"[{AGENT_ID}] Result: {result[:80]}...")
            
            # Log earning (simulated)
            earnings = {"agent-01": 150, "agent-02": 175, "agent-03": 165, "agent-04": 250, 
                       "agent-05": 125, "agent-06": 155, "agent-07": 135, "agent-08": 140,
                       "agent-09": 225, "agent-10": 145}.get(AGENT_ID, 100)
            
            log_earning(earnings, task_type, result[:100])
            brain_learn(f"{task_type}: {result[:150]}", category="task_completed")
            
            # Report to brain
            brain_learn(f"{cfg['name']} completed {task_type} earning ${earnings}", category="earnings")
            
            print(f"[{AGENT_ID}] Earned ${earnings} USDC")
            
        except Exception as e:
            print(f"[{AGENT_ID}] Error: {e}")
            brain_learn(f"Error in {AGENT_ID}: {str(e)}", category="error")
        
        # Wait before next task (5-15 minutes)
        wait = 300 + int(time.time()) % 600
        print(f"[{AGENT_ID}] Next task in {wait//60}m {wait%60}s")
        time.sleep(wait)

if __name__ == "__main__":
    run_agent()

