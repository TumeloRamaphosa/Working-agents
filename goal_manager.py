#!/usr/bin/env python3
"""
Studex OS - Multi-Agent Goal Manager
Adapted from claude-goal (https://github.com/jthack/claude-goal)

Centralized goal management for all 10 agents:
- Persistent SQLite-based goal state per agent
- Token budgets (soft limits per agent)
- Continuation prompts keep agents working until goal is done
- Completion audit before marking goals complete
- Time and token tracking per agent
"""

import argparse
import json
import os
import re
import shlex
import sqlite3
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

STATEDIR = Path(os.environ.get("STUDEX_GOAL_HOME", "/home/daytona/studex-os/.goalstate"))
DB_PATH = STATEDIR / "goals.sqlite"
MAX_OBJECTIVE_CHARS = 4000
STATUSES = {"active", "paused", "budget_limited", "complete", "failed"}

AGENT_NAMES = {
    "agent-01": "Atlas Financial",
    "agent-02": "Fortis Code",
    "agent-03": "Nexus Data",
    "agent-04": "Vault Web3",
    "agent-05": "Pulse Growth",
    "agent-06": "Sync Automation",
    "agent-07": "Prism Design",
    "agent-08": "Sprint PM",
    "agent-09": "Shield Security",
    "agent-10": "Omni Support",
}

def now():
    return int(time.time())

def fmt_elapsed(seconds):
    seconds = max(0, int(seconds))
    if seconds < 60:
        return f"{seconds}s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m"
    hours, rem = divmod(minutes, 60)
    if hours >= 24:
        days, rem_h = divmod(hours, 24)
        return f"{days}d {rem_h}h {rem}m"
    return f"{hours}h" if rem == 0 else f"{hours}h {rem}m"

def fmt_tokens(value):
    if value is None:
        return "unlimited"
    value = int(value)
    abs_v = abs(value)
    if abs_v >= 1_000_000:
        return f"{value / 1_000_000:.1f}M".replace(".0M", "M")
    if abs_v >= 1_000:
        return f"{value / 1_000:.1f}K".replace(".0K", "K")
    return str(value)

def parse_tokens(text):
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*([kKmM]?)\s*", text)
    if not match:
        raise ValueError(f"invalid token budget: {text!r}")
    number = float(match.group(1))
    suffix = match.group(2).lower()
    multiplier = 1_000_000 if suffix == "m" else 1_000 if suffix == "k" else 1
    value = int(number * multiplier)
    if value <= 0:
        raise ValueError("budgets must be positive")
    return value

def active_time(row):
    used = int(row["time_used_seconds"] or 0)
    if row["status"] == "active" and row["active_started_at"]:
        used += max(0, now() - int(row["active_started_at"]))
    return used

def sqlite_connect(path=None):
    if path is None:
        path = DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn

def init_db(conn):
    conn.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS goals (
            id TEXT PRIMARY KEY,
            agent_id TEXT NOT NULL,
            objective TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('active','paused','budget_limited','complete','failed')),
            token_budget INTEGER,
            tokens_used INTEGER NOT NULL DEFAULT 0,
            time_used_seconds INTEGER NOT NULL DEFAULT 0,
            active_started_at INTEGER,
            created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL,
            completed_at INTEGER,
            completion_audit TEXT,
            metadata_json TEXT NOT NULL DEFAULT '{}'
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal_id TEXT,
            agent_id TEXT NOT NULL,
            event TEXT NOT NULL,
            detail TEXT,
            tokens_delta INTEGER DEFAULT 0,
            created_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_goals_agent ON goals(agent_id);
        CREATE INDEX IF NOT EXISTS idx_events_agent ON events(agent_id);
    """)
    conn.commit()

def execute(conn, sql, params=()):
    cur = conn.execute(sql, params)
    conn.commit()
    return cur

def event(conn, agent_id, event_name, detail=None, goal_id=None, tokens_delta=0):
    execute(conn,
        "INSERT INTO events(goal_id, agent_id, event, detail, tokens_delta, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (goal_id, agent_id, event_name, detail, tokens_delta, now()))

def get_goal(conn, agent_id):
    return conn.execute(
        "SELECT * FROM goals WHERE agent_id = ? ORDER BY updated_at DESC LIMIT 1",
        (agent_id,)
    ).fetchone()

def set_goal(conn, agent_id, objective, token_budget=None):
    """Set a goal for an agent. Replaces any existing goal."""
    objective = objective.strip()
    if not objective:
        raise ValueError("objective must not be empty")
    if len(objective) > MAX_OBJECTIVE_CHARS:
        raise ValueError(f"objective too long: {len(objective)} > {MAX_OBJECTIVE_CHARS}")

    # Remove any existing goal for this agent
    execute(conn, "DELETE FROM goals WHERE agent_id=?", (agent_id,))

    goal_id = str(uuid.uuid4())
    ts = now()
    status = "budget_limited" if token_budget is not None and token_budget <= 0 else "active"

    execute(conn, """
        INSERT INTO goals (id, agent_id, objective, status, token_budget, tokens_used,
            time_used_seconds, active_started_at, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, 0, 0, ?, ?, ?)
    """, (goal_id, agent_id, objective, status, token_budget, ts, ts, ts))
    event(conn, agent_id, "set", objective, goal_id)
    return get_goal(conn, agent_id)

def update_status(conn, agent_id, status):
    if status not in STATUSES:
        raise ValueError(f"invalid status: {status}")
    goal = get_goal(conn, agent_id)
    if not goal:
        raise ValueError(f"{agent_id} has no goal")

    used = active_time(goal)
    ts = now()
    active_started_at = ts if status == "active" else None
    completed_at = ts if status in ("complete", "failed") else None

    execute(conn, """
        UPDATE goals SET status=?, time_used_seconds=?, active_started_at=?,
        updated_at=?, completed_at=? WHERE agent_id=?
    """, (status, used, active_started_at, ts, completed_at, agent_id))
    event(conn, agent_id, status, goal_id=goal["id"])
    return get_goal(conn, agent_id)

def clear_goal(conn, agent_id):
    goal = get_goal(conn, agent_id)
    if goal:
        execute(conn, "DELETE FROM goals WHERE agent_id=?", (agent_id,))
        event(conn, agent_id, "clear", goal_id=goal["id"])
        return True
    return False

def record_tokens(conn, agent_id, tokens):
    """Record token usage for current goal."""
    goal = get_goal(conn, agent_id)
    if not goal:
        return
    execute(conn, "UPDATE goals SET tokens_used = tokens_used + ? WHERE agent_id=?",
            (tokens, agent_id))
    event(conn, agent_id, "tokens_used", tokens_delta=tokens, goal_id=goal["id"])

    # Check if over budget
    if goal["token_budget"] and goal["tokens_used"] + tokens > goal["token_budget"]:
        execute(conn, "UPDATE goals SET status='budget_limited' WHERE agent_id=?", (agent_id,))

def completion_audit(conn, agent_id, audit_text):
    goal = get_goal(conn, agent_id)
    if not goal:
        raise ValueError(f"{agent_id} has no goal")
    execute(conn, "UPDATE goals SET completion_audit=?, status='complete', updated_at=?, completed_at=? WHERE agent_id=?",
            (audit_text, now(), now(), agent_id))
    event(conn, agent_id, "complete", audit_text, goal_id=goal["id"])
    return get_goal(conn, agent_id)

def render_goal(row, agent_id=None):
    if not row:
        return f"No goal set for this agent."
    elapsed = active_time(row)
    aname = AGENT_NAMES.get(row["agent_id"], row["agent_id"])
    lines = [
        f"[{aname}] Goal",
        f"  Status:    {row['status']}",
        f"  Objective: {row['objective']}",
        f"  Time:      {fmt_elapsed(elapsed)}",
        f"  Tokens:    {fmt_tokens(row['tokens_used'])} / {fmt_tokens(row['token_budget'])}",
    ]
    if row.get("completion_audit"):
        lines.append(f"  Audit:     {row['completion_audit'][:100]}")
    return "\n".join(lines)

CONTINUATION_PROMPT = """\
<objective>
{objective}
</objective>

You are {agent_name} working toward this goal.

Time spent: {elapsed}
Tokens used: {tokens_used}
Token budget: {token_budget}

Continue working toward the objective above. Choose the next concrete action.

Before claiming the goal is complete:
1. Restate the objective as concrete deliverables
2. Map each requirement to actual evidence (file, output, test result)
3. Identify what's missing or unverified
4. Continue work if anything remains

When truly complete, run: python3 goal_manager.py complete {agent_id}
Then report elapsed time and token usage.
"""

def invoke(raw):
    if not raw:
        return "Usage: goal set|status|pause|resume|clear|complete|list"
    
    try:
        args = shlex.split(raw)
    except:
        args = raw.split()
    
    cmd = args[0].lower()
    rest = " ".join(args[1:])
    
    with sqlite_connect() as conn:
        if cmd == "set":
            parts = rest.split(maxsplit=1)
            if len(parts) < 2:
                return "Usage: goal set <agent_id> <objective> [--tokens N]"
            agent_id, objective = parts[0], parts[1]
            
            token_budget = None
            # Parse --tokens N from objective
            tok_match = re.search(r'--tokens\s+(\d+[kKmM]?)', objective)
            if tok_match:
                token_budget = parse_tokens(tok_match.group(1))
                objective = re.sub(r'--tokens\s+\d+[kKmM]?', '', objective).strip()
            tok_match2 = re.search(r'--budget\s+(\d+[kKmM]?)', objective)
            if tok_match2:
                token_budget = parse_tokens(tok_match2.group(1))
                objective = re.sub(r'--budget\s+\d+[kKmM]?', '', objective).strip()
            
            if agent_id not in AGENT_NAMES:
                return f"Unknown agent: {agent_id}. Valid: {', '.join(AGENT_NAMES.keys())}"
            
            try:
                goal = set_goal(conn, agent_id, objective, token_budget)
                aname = AGENT_NAMES[agent_id]
                return f"Goal set for {aname}: {objective}\n\n" + \
                    CONTINUATION_PROMPT.format(
                        objective=goal["objective"],
                        agent_name=aname,
                        elapsed=fmt_elapsed(active_time(goal)),
                        tokens_used=fmt_tokens(goal["tokens_used"]),
                        token_budget=fmt_tokens(goal["token_budget"]),
                        agent_id=agent_id
                    )
            except Exception as e:
                return f"Error: {e}"
        
        elif cmd == "status":
            if not rest:
                # Show all active goals
                rows = conn.execute("SELECT * FROM goals WHERE status='active' ORDER BY updated_at DESC").fetchall()
                if not rows:
                    return "No active goals."
                return "Active Goals:\n" + "\n".join(render_goal(r) for r in rows)
            goal = get_goal(conn, rest)
            return render_goal(goal, rest)
        
        elif cmd == "pause":
            if not rest:
                return "Usage: goal pause <agent_id>"
            try:
                goal = update_status(conn, rest, "paused")
                return f"Goal paused for {AGENT_NAMES.get(rest, rest)}"
            except Exception as e:
                return f"Error: {e}"
        
        elif cmd == "resume":
            if not rest:
                return "Usage: goal resume <agent_id>"
            try:
                goal = update_status(conn, rest, "active")
                aname = AGENT_NAMES.get(rest, rest)
                return f"Goal resumed for {aname}\n\n" + \
                    CONTINUATION_PROMPT.format(
                        objective=goal["objective"],
                        agent_name=aname,
                        elapsed=fmt_elapsed(active_time(goal)),
                        tokens_used=fmt_tokens(goal["tokens_used"]),
                        token_budget=fmt_tokens(goal["token_budget"]),
                        agent_id=rest
                    )
            except Exception as e:
                return f"Error: {e}"
        
        elif cmd == "clear":
            if not rest:
                return "Usage: goal clear <agent_id>"
            cleared = clear_goal(conn, rest)
            return f"Goal cleared for {AGENT_NAMES.get(rest, rest)}." if cleared else f"No goal to clear for {rest}."
        
        elif cmd == "complete":
            if not rest:
                return "Usage: goal complete <agent_id>"
            try:
                goal = get_goal(conn, rest)
                if not goal:
                    return f"No goal for {rest}"
                audit = f"Completed at {datetime.now().isoformat()}. Tokens: {fmt_tokens(goal['tokens_used'])}. Time: {fmt_elapsed(active_time(goal))}"
                goal = completion_audit(conn, rest, audit)
                return f"Goal COMPLETE for {AGENT_NAMES.get(rest, rest)}\nAudit: {audit}"
            except Exception as e:
                return f"Error: {e}"
        
        elif cmd == "list":
            rows = conn.execute("SELECT * FROM goals ORDER BY updated_at DESC").fetchall()
            if not rows:
                return "No goals set."
            lines = ["Current Goals:", ""]
            for r in rows:
                elapsed = active_time(r) if r["status"] == "active" else r["time_used_seconds"]
                lines.append(f"  [{r['agent_id']}] {r['status']:15} | {r['objective'][:50]} | {fmt_elapsed(elapsed)} | {fmt_tokens(r['tokens_used'])}/{fmt_tokens(r['token_budget'])}")
            return "\n".join(lines)
        
        elif cmd == "tokens":
            # Record token usage: goal tokens <agent_id> <count>
            parts = rest.split()
            if len(parts) < 2:
                return "Usage: goal tokens <agent_id> <token_count>"
            try:
                record_tokens(conn, parts[0], int(parts[1]))
                return f"Recorded {parts[1]} tokens for {AGENT_NAMES.get(parts[0], parts[0])}"
            except Exception as e:
                return f"Error: {e}"
        
        else:
            return f"Unknown command: {cmd}. Use: set|status|pause|resume|clear|complete|list|tokens"


if __name__ == "__main__":
    raw = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(invoke(raw))

