---
name: message-board
description: Protocol for the shared agent message board used by the orchestrator and its subagents to coordinate and share errors, test results, and review notes.
---

# Message Board Protocol

The agentic team for the African Languages AI project coordinates through a
single file-based message board at `.kilo/board/BOARD.md`. This skill defines
how to read, post, and route messages so that information (especially errors)
flows automatically between the orchestrator and its subagents.

## When to use

- Before starting any multi-step work, the orchestrator opens a `TASK-` entry.
- Any subagent that discovers a problem or produces a result writes a `MSG-`
  entry and updates the parent `TASK-`.
- Errors observed by one agent MUST be posted so the responsible agent can pick
  them up without being re-told by the orchestrator.

## How to read the board

1. Open `.kilo/board/BOARD.md`.
2. Scan entries from the bottom up for items where `To` includes you or `ALL`
   and `Status` is `OPEN` or `IN_PROGRESS`.
3. Never delete entries. Update in place: change `Status`, append to `Body`,
   set `Updated` and `Result`.

## How to post

Append a new block above the `<!-- New entries go above this line. -->`
marker. Get the next sequential ID from the deterministic tool rather than
counting by hand: `uv run python -m cli.board next-id --prefix MSG` (or
`board_next_id` via the MCP `project` server). Minimal template:

```markdown
## [MSG-NNN] short-title
- Type: TEST | BUG | REVIEW | GIT | CODER | RESEARCH | ARCH | COORD | INFO
- From: <your-agent-name>
- To: <target-agent> | ALL
- Status: OPEN | IN_PROGRESS | BLOCKED | DONE | WONT_FIX
- Priority: high | normal | low
- Created: 2026-08-17T13:39:05+02:00
- Updated: 2026-08-17T13:39:05+02:00
- Body: |
  What happened, with the minimal relevant snippet and repo-relative file paths.
  (TEST entries only) tree_hash: <git HEAD or dirty-hash>
- Result: one-line outcome (when DONE)
```


## Tree hash (no-duplicate-tests rule)

Every `TEST` entry records the state of the tree it verified:

- `tree_hash`: `git rev-parse HEAD` (or `dirty-<sha256 of git diff>` when the
  working tree is dirty) captured at the moment the suite ran.
- **Before any verification dispatch**, the orchestrator computes the current
  `tree_hash` and compares it to the last green `TEST` entry's `tree_hash`:
  - identical → the tree is already verified; **cite that entry, do not
    re-run** the suite (count `tests_rerun: 0`);
  - different → a verification run is justified.
- The `tester` always stamps `tree_hash` in its `TEST` entry.

This is what keeps the team fast: a green tree stays green without spending
minutes re-proving it.

## Timestamps & status lifecycle

- **Timestamps (mandatory):** every entry's `Created` and `Updated` MUST be an
  exact ISO-8601 datetime with timezone offset (e.g. `2026-08-17T13:39:05+02:00`),
  never a date-only value. This lets us trace posting order and archive the board in order.
- **Status lifecycle:** an agent sets its entry to `DONE` as soon as its assigned
  work is finished — the tester stamps `DONE` (not just `PASS`) once the suite is
  green; the code-reviewer stamps `DONE` (not just `APPROVED`) once approved;
  `BUG`/`CODER`/`RESEARCH`/`ARCH` likewise `DONE` on completion. `PASS` /
  `APPROVED` / `CHANGES_REQUESTED` are TRANSIENT states.
- **Orchestrator reconciliation:** when a parent `TASK-` is complete, the
  orchestrator stamps ALL its child `PASS` / `APPROVED` / `CHANGES_REQUESTED`
  entries to `DONE`. (`WONT_FIX` is also terminal.) This keeps the board
  archivable, since `cli/board.py condense` archives only `DONE`/`WONT_FIX`.

## Routing (automatic forwarding)

The orchestrator enforces this pipeline. If you are the orchestrator, apply it:

1. A `TEST` entry that reports failures -> open a `BUG` entry assigned to
   `debugger` and link the failing output. (test errors -> debug)
2. A `BUG` fix -> reopen/verify with the `tester` (green required).
3. Green `TEST` on changed code -> open a `REVIEW` entry for `code-review`.
4. Approved `REVIEW` -> open a `GIT` entry for `git-manager`.
5. `RESEARCH` findings -> open an `ARCH` entry for `architect` (it consumes
   the findings and produces design recommendations).
6. `ARCH` recommendation marked `delegatable: yes` -> open a `TASK-` for
   `coder` (new code) or `debugger` (fix); `ARCH` needing sign-off -> ask user.
7. `BLOCKED` items stay with the orchestrator, which decides next action.
8. Any task that reaches a terminal state (TASK closed DONE / BLOCKED settled /
   WONT_FIX) → the orchestrator appends one metrics record:
   `uv run python -m cli.agent_metrics append …` (schema in the
   `agent-performance` skill).

## Size management (deterministic — do not hand-edit the file)

A large board costs every agent tokens to read. The board is managed by the
deterministic core in `src/board.py`, exposed two equivalent ways:

- **CLI**: `uv run python -m cli.board <stats|next-id|condense>`
- **MCP** (`project` server): `board_stats`, `board_next_id`, `board_snapshot`
- **Command**: `/board <stats|next-id|condense [--apply]>`

Both routes call the same pure, tested functions (see `tests/test_board.py`),
so behaviour is identical and deterministic. Use them instead of manually
appending/renumbering/archiving:

- **`stats` / `board_stats`** — health metrics: total/open/terminal counts,
  per-status and per-type breakdowns, entry line count, and an approximate
  token size. The orchestrator watches `approx_tokens` and `open` and condenses
  when the board is long (rule of thumb: condense when `approx_tokens` > ~4k or
  before a context-heavy handoff).
- **`next-id` / `board_next_id`** — the next sequential `MSG-NNN`/`TASK-NNN`
  ID. Call it before posting so IDs never collide.
- **`condense`** — safe and idempotent. Resolved entries (`DONE`/`WONT_FIX`)
  are moved to `.kilo/board/BOARD.archive.md` as one-line summaries (never
  deleted); open entries keep their header + fields with long `Body:` blocks
  trimmed to a bounded number of lines. Preview first (`condense`), then apply
  (`condense --apply`). Because it is idempotent, running it twice is a no-op.

The orchestrator condenses as routine housekeeping as part of the
continuous-optimization loop (`agent-performance` skill), not ad hoc.

## Rules of thumb

- Post the *minimal* error snippet, never a full log.
- Always reference files with repo-relative paths (e.g. `src/board.py:120`).
- If you cannot act, set `Status: BLOCKED` and say why; do not silently drop it.
- One issue per message; split multi-problem reports into separate entries.
