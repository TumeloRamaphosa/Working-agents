# Studex OS — AI Agent Operating System

> Black & Gold luxury AI agent fleet. 10 specialized agents running on Daytona VM, powered by OpenRouter AI gateway.

## System Overview

```
Studex OS
├── goal_manager.py       — Centralized SQLite goal manager (persistent goals, budgets, token tracking)
├── agent_runner.py       — Per-agent LLM runner (OpenRouter API, per-agent model routing)
├── api/
│   └── brain_api.py      — Flask API (port 3777): memory, earnings, BM25 search
├── dashboard/
│   └── index.html        — Black & Gold command center dashboard
├── wallets/             — 50 Ethereum wallets (10 active, 40 on-demand)
└── agents/
    └── AGENT_CONFIG.json — Agent identity, color, specialty config
```

## The 10 Agents

| Agent | Name | Specialty | Model |
|-------|------|-----------|-------|
| agent-01 | Atlas Financial | DCF valuations, SaaS metrics, investment research | claude-3-sonnet |
| agent-02 | Fortis Code | Full-stack code, reviews, React/TypeScript | command-r-plus |
| agent-03 | Nexus Data | Data pipelines, ML pipelines, analytics | gemini-pro-1.5 |
| agent-04 | Vault Web3 | Smart contracts, DeFi, token launches | claude-3-opus |
| agent-05 | Pulse Growth | Lead gen, SEO, CRM automation | gemini-pro-1.5 |
| agent-06 | Sync Automation | CI/CD, DevOps, scripting | command-r |
| agent-07 | Prism Design | UI/UX, brand, design systems | gpt-4o-mini |
| agent-08 | Sprint PM | Sprint planning, risk, roadmap | gemini-pro-1.5 |
| agent-09 | Shield Security | Pen testing, smart contract audits | claude-3-sonnet |
| agent-10 | Omni Support | Strategy, legal, CFO advisory | gemini-pro-1.5 |

## Quick Start

```bash
# 1. Add your OpenRouter key
cp .env.example .env.openrouter
# Edit .env.openrouter and add: OPENROUTER_API_KEY=sk-or-v1-...

# 2. Start the Brain API
python3 api/brain_api.py &

# 3. Serve the dashboard
cd dashboard && python3 -m http.server 3778 &

# 4. Run an agent
AGENT_ID=agent-01 python3 agent_runner.py
```

## Dashboard

Dashboard at `http://<vm-ip>:3778` — Black & Gold luxury UI showing:
- Per-agent earnings in USDC
- Active task status
- Revenue breakdown
- Recent transactions
- Brain memory search

## Goal Manager

```bash
# Set a goal for an agent
python3 goal_manager.py set agent-01 "Research 5 SaaS competitors and build DCF model"

# Check status
python3 goal_manager.py status

# List all goals
python3 goal_manager.py list

# Pause/resume/complete
python3 goal_manager.py pause agent-01
python3 goal_manager.py resume agent-01
python3 goal_manager.py complete agent-01
```

## Architecture

- **Goal Manager**: SQLite persistence, token budgets, continuation prompts
- **Agent Runner**: OpenRouter API, httpx, per-agent model selection
- **Brain API**: Flask + CORS, BM25 full-text search, earnings ledger
- **Dashboard**: Vanilla JS, auto-refresh 15s, no build step
- **Wallets**: Ethereum HD wallets per agent, stored in `wallets/` directory

## API Keys

Place in `.env.openrouter`:
```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

## Studex Group

Built for [Studex Group](https://studex.ai) — premium African export empire.
Black & Gold. Speed-focused. Production.
