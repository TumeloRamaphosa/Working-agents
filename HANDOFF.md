# Studex OS — Handoff Document
**Created:** June 29, 2026
**Status:** Planning complete — ready for implementation

---

## What We Did Today

Studied 15 GitHub repos + 7 share links to find skill patterns for the Studex OS agent system.

---

## Repos Cloned to /workspace/repos/

| Repo | Path | Purpose |
|------|------|---------|
| agency-agents | /workspace/repos/agency-agents | 232 personas, 16 divisions, NEXUS orchestration |
| gbrain | /workspace/repos/gbrain | Garry Tan'"'"'s brain (146K pages, knowledge graph + vector hybrid) |
| gstack | /workspace/repos/gstack | 14+ skills: /ship, /spec, /plan, /review, /qa, /diagram, /setup-deploy |
| headroom | /workspace/repos/headroom | LLM context optimization (Python SDK + Rust core + proxy) |
| ponytail | /workspace/repos/ponytail | "Lazy senior dev" plugin - YAGNI→stdlib→native→deps ladder |
| huashu-design | /workspace/repos/huashu-design | Design asset library + animation system for narrated presentations |
| obsidian-skills | /workspace/repos/obsidian-skills | 5 skills: obsidian-markdown, obsidian-bases, json-canvas, obsidian-cli, defuddle |
| hyperframes | /workspace/repos/hyperframes | 19 skills: HTML→MP4 video framework (HeyGen) |
| tencentdb-agent-memory | /workspace/repos/tencentdb-agent-memory | 4-tier symbolic memory for agents (L0 raw → L3 persona) |
| karpathy-llm-wiki | /workspace/repos/karpathy-llm-wiki | Wiki knowledge system (raw/ → wiki/ pipeline) |
| openclaw-marketing-skills | /workspace/repos/openclaw-marketing-skills | 37 marketing skills (CRO, SEO, paid ads, email, data connectors) |
| claude-goal | /workspace/claude-goal | Goal-centric agent framework (SKILL.md + OBJECTIVE.md + SYSTEM_PROMPT.md) |
| Banking-Token-Management-System | /workspace/Banking-Token-Management-System | Flask + SQLite banking token system with Redis/middleware/cache |

---

## Key Patterns Discovered

### 1. NEXUS Pipeline (agency-agents)
7-phase orchestration: Discovery → Strategy → Foundation → Build → Hardening → Launch → Operate
Dev↔QA loop with retry logic. 7 handoff templates. Integrates with Claude Code, Codex, Copilot, etc.

### 2. GBrain Knowledge Graph (gbrain)
- Two engines: PGLite (embedded Postgres WASM) vs Postgres+pgvector
- 43 curated skills for signal, ingest, enrich, query, cron, reports, voice
- Minions job queue (BullMQ-shaped, Postgres-native)
- Hybrid search: vector + BM25 + RRF fusion
- Knowledge graph edges: self-wiring typed links (attended, works_at, invested_in, founded)
- Benchmark: +31.4 P@5 over vector-only RAG

### 3. Headroom Context Optimization (headroom)
- Python SDK + Rust core (compression transforms, tokenizers, CCR)
- Rust proxy server for API call interception
- Plugins: openclaw, opencode, hermes
- TypeScript SDK + agent evaluations

### 4. Symbolic Memory (tencentdb-agent-memory)
- L0 (raw) → L1 (atomic facts) → L2 (scene blocks) → L3 (persona)
- Mermaid canvas for task state tracing
- Benchmarks: -61% tokens, +52% success (short-term); 48%→76% accuracy (long-term)
- SQLite+sqlite-vec storage, BM25+vector+RRF retrieval

### 5. Ponytail "Lazy Senior Dev" (ponytail)
6 skills: ponytail, ponytail-review, ponytail-audit, ponytail-debt, ponytail-gain, ponytail-help
YAGNI → stdlib → native → existing deps → minimal new code

### 6. GStack Workflow Skills (gstack)
14+ skills including:
- /ship: test→coverage→plan→pre-landing→Greptile→adversarial review→version bump→CHANGELOG→PR
- /spec: vague intent → executable spec (5 phases, GitHub issues, Claude Code spawning)
- /plan-ceo-review, /plan-eng-review, /plan-design-review
- /investigate, /review, /qa, /design-consultation, /design-shotgun
- /diagram: mermaid + excalidraw + SVG/PNG
- /setup-deploy: auto-detect Fly.io/Render/Vercel/Netlify/Heroku/GitHub Actions
- /document-generate: Diataxis framework (tutorial/how-to/reference/explanation)
- /sync-gbrain: keep gbrain indexed with repo code

### 7. Hyperframes Video (hyperframes)
19 skills for HTML→MP4. data-* timing attributes, GSAP timelines, deterministic rendering.
CLI: init, lint, validate, preview, render. Node.js 22+, FFmpeg required.

### 8. Obsidian Skills (obsidian-skills)
Wikilinks, embeds, callouts, properties, Mermaid, LaTeX. Bases for tabular data (views, filters, formulas).
CLI vault interaction. Defuddle for clean markdown extraction.

### 9. Karpathy LLM Wiki (karpathy-llm-wiki)
raw/ → wiki/ pipeline. Ingest, Query, Lint operations. Mermaid diagrams in index.
Full traceability and lossless recovery.

### 10. Marketing Skills (openclaw-marketing-skills)
37 skills. Data connectors pull live Google Ads, Search Console, Meta Ads, X/Twitter data.
Top 3 actions, not 40-item lists. Output not instructions.

### 11. Goal Framework (claude-goal)
3-file system: SKILL.md (orchestration) + OBJECTIVE.md (current goal) + SYSTEM_PROMPT.md (persona)

---

## Integration Opportunities for Studex OS

### HIGH PRIORITY

1. **Integrate gbrain into Obsidian Brain** (port 3777)
   - Replace Flask simple DB with gbrain'"'"'s PGLite engine
   - Add knowledge graph (entity linking, typed edges)
   - Add hybrid search (vector + BM25 + RRF)
   - 43 skills for signal, cron, reports, voice
   - Benefit: The Obsidian Brain becomes a real knowledge graph, not just a Flask toy DB

2. **Integrate tencentdb-agent-memory into CashClaw agents**
   - Each of 10 agents gets 4-tier symbolic memory
   - L0: raw conversation logs, L1: atomic facts, L2: scene blocks, L3: persona
   - Benchmarks show -61% token usage, +52% success rate
   - Agents work better with less context noise

3. **Integrate agency-agents personas into CashClaw**
   - 232 specialized personas across 16 divisions
   - Use NEXUS pipeline for multi-agent orchestration
   - 7 handoff templates for agent-to-agent communication
   - CashClaw agents become specialized, not generic

4. **Integrate gstack /ship + /qa into Daytona agent workflow**
   - /ship skill: automated test→coverage→Greptile→adversarial review→PR
   - /qa skill: structured quality assurance
   - /spec skill: turn vague goals into executable specs
   - Currently agents just run — need structured Dev↔QA loop

### MEDIUM PRIORITY

5. **Integrate ponytail into all coding agents**
   - Enforce YAGNI → stdlib → native → deps → minimal code
   - 6 skills: ponytail, ponytail-review, ponytail-audit, ponytail-debt, ponytail-gain, ponytail-help

6. **Integrate hyperframes for agent video output**
   - CashClaw agents can produce Hyperframes videos
   - 19 skills covering product launches, explainers, PR videos, motion graphics
   - Output format for marketing agents

7. **Integrate obsidian-skills for knowledge management**
   - Obsidian CLI for vault manipulation
   - Bases for tabular data (agent state, metrics)
   - JSON Canvas for visual representation
   - Defuddle for clean web content extraction

8. **Integrate headroom for context optimization**
   - Smart context compression for long conversations
   - Cache aligner for repeated patterns
   - Semantic cache for agent memory optimization

### LOWER PRIORITY

9. **Integrate karpathy-llm-wiki for research agents**
   - raw/ → wiki/ knowledge compilation
   - Research agents build structured wikis instead of dumping raw links

10. **Integrate openclaw-marketing-skills into marketing agents**
    - 37 skills for CRO, SEO, paid ads, email, data connectors
    - Live Google Ads / Meta Ads data connectors
    - Top 3 actions prioritization framework

---

## What Was Already Running

- Daytona sandbox: f0cf8407-7a63-4d77-a933-21408883609f
- 10 CashClaw agents (PIDs 321-339) on Daytona VMs
- Obsidian Brain Flask API on port 3777
- Dashboard: https://4ylmshwccz1y.space.minimax.io
- Today'"'"'s logged earnings: $1,665 USDC
- Brain API key: bQf7kLp9xYz2hJ8mVn3wX6

---

## Goal Manager (goal_manager.py)

Installed at: /home/daytona/studex-os/goal_manager.py

Commands:
  python3 goal_manager.py list                    # Show all active goals
  python3 goal_manager.py set <agent> <goal>     # Set goal for agent
  python3 goal_manager.py status <agent>          # Show agent goal + tokens
  python3 goal_manager.py done <agent>             # Mark goal complete
  python3 goal_manager.py remove <agent>          # Remove goal

Current goals set:
  - Atlas Financial (agent-01): Analyze headroom repo for LLM context optimization integration points (50K tokens)
  - Atlas Financial (agent-02): Build Ponytail skill integration for coding standards enforcement (50K tokens)
  - Atlas Financial (agent-04): Deploy 3 new token contracts on Base testnet using agency-agents (100K tokens)

---

## Share Links (Google → GitHub redirects)

The share.google links were redirecting to GitHub. The actual repos are:
1. kepano/obsidian-skills → Agent skills for Obsidian CLI
2. heygen-com/hyperframes → HTML to MP4 video framework
3. TencentCloud/TencentDB-Agent-Memory → 4-tier symbolic memory
4. Astro-Han/karpathy-llm-wiki → Karpathy-style wiki knowledge system
5. LeoYeAI/openclaw-marketing-skills → 37 marketing skills for OpenClaw

---

## Next Steps (Priority Order)

1. **Migrate Obsidian Brain from Flask toy DB to gbrain PGLite**
   - Read /workspace/repos/gbrain/src/core/pglite-engine.ts
   - Design Studex OS schema (Studex Meat, Coffee, Global Markets entities)
   - Integrate 43 gbrain skills into brain API

2. **Give CashClaw agents 4-tier memory (tencentdb-agent-memory)**
   - Deploy SQLite+sqlite-vec per agent
   - L0: raw logs, L1: atomic facts, L2: scene blocks, L3: persona
   - Monitor token savings and success rate improvement

3. **Integrate NEXUS pipeline into Daytona VM orchestration**
   - Use agency-agents division structure for agent specialization
   - Implement 7-phase pipeline for complex tasks
   - Use 7 handoff templates for agent communication

4. **Add gstack /ship and /qa skills to agent workflow**
   - Automated test→coverage→Greptile→adversarial review→PR
   - Structured QA with pass/fail verdicts

5. **Build marketing agent with hyperframes + openclaw-marketing-skills**
   - Produce video content (product launches, explainers)
   - Pull live ad data (Google Ads, Meta Ads connectors)
   - Output: top 3 actions, not 40-item lists

---

## Key Files Reference

### agency-agents
- nexus-strategy.md: 7-phase pipeline, 7 handoff templates
- agent-activation-prompts.md: Ready-to-use prompts
- divisions.json: 16 divisions with icons/colors

### gbrain
- src/core/operations.ts: 90 operations contract
- src/core/pglite-engine.ts: PGLite implementation
- src/schema.sql: Full DB schema (1425 lines)
- skills/RESOLVER.md: 43 skills organized by category

### gstack
- docs/skills.md: Complete skill index (1263 lines)
- ship/SKILL.md: /ship workflow (1417 lines)
- spec/SKILL.md: /spec workflow (2359 lines)
- careful/SKILL.md: Safety guardrails

### tencentdb-agent-memory
- L0→L1→L2→L3 pyramid architecture
- Benchmarks: -61% tokens, +52% success (short-term)

### headroom
- headroom/__init__.py: Python SDK (323 lines)
- crates/headroom-core/: Rust compression transforms

### ponytail
- hooks/ponytail-mode-tracker.js: Mode tracking
- 6 SKILL.md files: Lazy senior dev workflow

### hyperframes
- 19 skills, CLI tools, GSAP animation system
- Deterministic HTML→MP4 rendering

### obsidian-skills
- Wikilinks, embeds, callouts, frontmatter patterns
- Bases: tabular data with views/filters/formulas

