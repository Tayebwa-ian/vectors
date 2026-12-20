# How the Agents Work Together

Canonical reference for the African Languages AI agentic team. This is the
map: *who does what, in what order, through which shared artifact, and how
results feed back.* The detailed rules live in the skills linked below — this
doc stays the single place to orient, and deliberately avoids restating them.

## 1. The team (roles)

Defined in `.kilo/agent/*.md`; roster also in `AGENTS.md` §4.

| Layer | Agents | May edit files? |
|---|---|---|
| **Primary** | `orchestrator` | no (plans, delegates, coordinates) |
| **Execution** | `coder`, `data-engineer`, `ml-engineer`, `evaluator`, `debugger` | yes (scoped) |
| **Read-only** | `researcher`, `architect`, `summarizer`, `tester`, `code-review`, `git-manager` | no |

One agent per concern; the orchestrator never lets two agents edit the same
file concurrently. Domain routing: corpora → `data-engineer`; models/training
→ `ml-engineer`; `src/eval/` + eval artifacts → `evaluator`; general features
→ `coder`; failures → `debugger`.

## 2. The shared artifact: the message board

Everything flows through `.kilo/board/BOARD.md` (protocol: `message-board`
skill). Entry types: `TASK-` (a unit of work), and `MSG-` with a `Type`
(`TEST`, `BUG`, `REVIEW`, `GIT`, `CODER`, `RESEARCH`, `ARCH`, `COORD`,
`INFO`).

- **Status lifecycle** drives the pipeline: `OPEN` → `IN_PROGRESS` →
  `DONE`/`WONT_FIX` (terminal). `PASS`/`APPROVED` are transient; the
  orchestrator reconciles children to `DONE` when the parent `TASK-` closes.
- **IDs** are assigned by the deterministic tool (`cli.board next-id` /
  `board_next_id`), never counted by hand.
- **Size** is managed deterministically (`cli.board stats`/`condense`,
  `board_stats`): resolved entries are archived, open bodies trimmed. A board
  is a *performance* signal, not just a log.

## 3. The operating loop (one step at a time)

```
PLAN → APPROVE → [SUMMARIZE] → EXECUTE step k → REPORT → (sign-off) → next
```

Full policy: `orchestrator-policy` skill. Non-negotiables:

1. **Plan before acting** — written plan, presented, approved.
2. **One step per turn** — small enough to review and verify by one command.
3. **Summarize before every dispatch** — the Task prompt *is* a dispatch brief
   (`context-summarization` skill): 8 mandatory blocks, noise cut, fidelity
   checklist passed. Long contexts go through the `summarizer` agent.
4. **Tests accompany new behavior**; a **green gate** (shared verification +
   `tree_hash`) protects any step touching `src/`, `cli/`, `tests/`.

## 4. The standard task pipeline

For non-trivial work, the orchestrator drives this (routing: `message-board`
skill §Routing; the full pipeline in `orchestrator` §9):

```
TASK open
  → (optional) RESEARCH (researcher) → ARCH (architect)
  → implement (coder / data-engineer / ml-engineer / evaluator) + tests
  → self-verify (implementer's green run is the gate)
  → if red: BUG (debugger) → re-verify
  → REVIEW (code-review) → if blocking: back to debugger
  → GIT (git-manager) → commit
  → TASK close + metrics record appended
```

Key shortcuts that keep it fast:
- **Green gate / tree_hash** — a green tree is cited, never re-proven
  (`message-board` §Tree hash). `tester` is dispatched only on real change or
  a reported red.
- **Shared verification** — the implementer's own targeted + full `pytest`
  run is the gate; no redundant tester dispatch on unchanged code.

## 5. Research loop (proactive)

The orchestrator keeps the project questioning its assumptions
(`orchestrator` §10; `research` skill):

- `research/questions.md` — hypothesis/question register (≥2 always open).
- `research/ideas.md` — adopted, attributed borrowed ideas.
- Cadence: new questions after each `TASK` close, on any `BLOCKED`, and a
  weekly architect "challenge pass" against a design assumption.
- **Source policy is locked**: authentic verifiable secondary sources only
  (papers with arXiv ID/DOI, government/standards bodies, top universities,
  top tech companies); no blogs; no experiments for minor investigations.
- The orchestrator *analyzes* findings (apply/adapt/drop) — they are never
  left on the board.

## 6. Continuous improvement (the boss's loop)

Measured by code, improved by small planned steps (`agent-performance` skill):

- **Per-task record** appended to `.kilo/board/metrics.jsonl` on every
  `TASK` close: speed, correctness (`first_pass_green`, review-blocking),
  completion (`outcome`), error (`fix_iterations`), efficiency
  (`tests_rerun`, `dispatch_brief_tokens`), tooling gaps (`tools_requested`).
- **Board health** is a first-class signal (`cli.board stats`).
- **Report → diagnose → adjust → re-measure**, one variable at a time, using
  the tuning playbook (symptom → concrete file/section change → metric).
- **Tooling** gaps are closed via the `mcp-tooling` loop: extend the local
  server, or propose a remote server for user approval.

## 7. Deterministic support tools (code, not vibes)

| Capability | Core (pure, tested) | CLI | MCP (`project`) | Command |
|---|---|---|---|---|
| board parse/IDs/stats/condense | `src/board.py` | `cli/board.py` | `board_*` | `/board` |
| agent metrics + diagnosis | `cli/agent_metrics.py` | `cli.agent_metrics` | — | — |
| structured pytest + `tree_hash` | — | `uv run pytest` | `run_pytest` | `/test` |

These exist so routine steps are reproducible and cheap on tokens. Prefer
extending them over new ad-hoc scripts (see `mcp-tooling`).

## 8. Where things live (quick index)

- Missions, locked decisions, structure: **`AGENTS.md`**
- Roles: **`.kilo/agent/`**
- Behaviors/protocols: **`.kilo/skill/`**
- User-facing entry points: **`.kilo/command/`**
- Shared state: **`.kilo/board/`** (BOARD.md, metrics.jsonl, BOARD.archive.md)
- Deterministic tooling: **`src/board.py`, `cli/board.py`,
  `cli/agent_metrics.py`, `src/mcp/project_server.py`**
- Research registers: **`research/questions.md`, `research/ideas.md`**
- This doc + reports/proposals: **`docs/`** (see `docs/README.md`)
