---
name: agent-performance
description: How the orchestrator measures agent performance (speed, error, correctness, completion, efficiency) from the board metrics log, and runs the continuous-improvement loop — diagnose, adjust prompts/permissions/tools, re-measure. Use after each completed task and periodically.
---

# Agent Performance (Orchestrator Tooling)

The orchestrator is the boss and improves the team continuously. This skill
defines the metrics it collects per task and the loop it runs on them.

## Where data lives

- **Metrics log**: `.kilo/board/metrics.jsonl` — one JSON record per
  completed task, appended via `cli/agent_metrics.py`.
- **CLI**: `uv run python -m cli.agent_metrics` (append / report).

## Record schema (one per completed task)

| Field | Meaning |
|---|---|
| `task` | board `TASK-NNN` id |
| `agent` | agent that executed (e.g. `tester`, `data-engineer`) |
| `started` / `finished` | ISO-8601 timestamps (speed) |
| `outcome` | `done` \| `blocked` \| `wont_fix` (completion) |
| `first_pass_green` | true if the implementer's first posted run was green (correctness) |
| `fix_iterations` | number of debugger rounds needed (error) |
| `review_blocking` | number of blocking code-review findings (correctness) |
| `tests_rerun` | how many redundant full-suite runs this task caused (efficiency — target 0) |
| `dispatch_brief_tokens` | approximate size of the dispatch brief (efficiency) |
| `tools_requested` | tools the agent reported it needed (tooling gaps) |

## When to append

The orchestrator appends one record **when a TASK closes** (DONE, BLOCKED
settled, or WONT_FIX), filling the fields from the board entries of that
task. Cheap, mechanical, non-negotiable.

## The report

```bash
uv run python -m cli.agent_metrics report            # all agents
uv run python -m cli.agent_metrics report --agent tester
```

Aggregates per agent:

- **Speed**: median dispatch→done seconds.
- **Error rate**: share of tasks with `fix_iterations >= 1`.
- **Correctness**: `first_pass_green` %; blocking-review %.
- **Completion**: `done` % (blocked tasks are a smell, not just a miss).
- **Efficiency**: `tests_rerun_avg` (must trend to 0); brief-token median.
- **Tooling gaps**: `tools_requested` counts.

The report ends with a per-agent **issues & suggested improvements** section
(machine-generated from thresholds).

## Signals monitored (all computed deterministically by code, not by eye)

| Signal | Source | Watch when |
|---|---|---|
| speed, error, correctness, completion, `tests_rerun`, `brief_tokens` | `cli.agent_metrics report` | every TASK close + weekly |
| **board health** (`total`, `open`, `approx_tokens`, `largest_entry_lines`) | `cli.board stats` / `board_stats` | every TASK close + weekly |
| board condense effect (before/after entry counts) | `cli.board condense` preview | when condensing |

Board health is a first-class performance signal: a bloated board taxes every
dispatch (brief size, read cost), so it feeds the same loop.

## The continuous-improvement loop

```
MEASURE (append record + board stats) -> REPORT (each TASK close / weekly)
  -> DIAGNOSE (top issue per agent + board health) -> ADJUST -> RE-MEASURE
```

1. **Diagnose.** Read the report's per-agent issues and the board-health
   numbers. Pick the single highest-leverage issue (usually: the busiest
   agent with the worst `first_pass_green`, or a board whose `approx_tokens`
   is climbing).
2. **Adjust** — a *planned, approved step* (agent files are config). Use the
   playbook below; name the exact file/section you are changing and the
   hypothesis for why it will move the metric.
3. **Re-measure.** The next report shows whether the metric moved. If not,
   revert or refine. One variable at a time so the effect is attributable.

## Tuning playbook (symptom → concrete change → metric to watch)

Each row is the default first response; adapt to the evidence, and prefer
changing the cheapest layer (brief → skill → agent prompt → tooling).

| Symptom (signal) | Likely root cause | Concrete change (file → what) | Watch |
|---|---|---|---|
| High `tests_rerun` | tree not compared before re-running | `message-board` tree-hash rule already in place; if still high, check the dispatch wasn't citing the green entry → tighten the `run-tests` step 0 | `tests_rerun` → 0 |
| Low `first_pass_green` (an implementer) | weak self-verification, or ambiguous acceptance criteria | implementer prompt `## Workflow` step "Verify before reporting" — make the exact test command explicit; **first** check the brief's `ACCEPTANCE CRITERIA` block for ambiguity | `first_pass_green` up |
| High `error_rate` / `fix_iterations` | task too broad or wrong scope | `context-summarization` block 7/8 — tighten file allowlist + plan; split the `TASK-` | `error_rate`, `fix_iterations` down |
| High blocked rate | missing context, unclear scope, missing tool | brief blocks 6/7 (key points, files); if a tool is missing, log `tools_requested` and route to `mcp-tooling` | blocked rate down |
| Slow (`median_seconds`) with many tool calls | repeated manual steps | add a deterministic tool (extend `src/board.py`/`src/mcp/project_server.py`) or a `/command`; or tighten the agent's `## Workflow` to fewer steps | `median_seconds` down |
| Repeated `tools_requested` (≥2) | real tooling gap | `mcp-tooling` loop: extend local server / propose remote (user approval) | request stops recurring |
| Large `brief_tokens` | briefs not being compressed | enforce the `context-summarization` size budget; check the summarizer is used on long sessions | `brief_tokens_median` down |
| Board `approx_tokens` / `open` climbing | resolved entries not archived | run `cli.board condense --apply` (housekeeping step); if it regrows fast, raise reconciliation so children hit `DONE` at TASK close | `approx_tokens` down |
| `largest_entry_lines` very high | one chatty entry | trim via `condense`; for the offender, enforce "minimal snippet, not full log" in its type's skill | `largest_entry_lines` down |

## Rules

- Never blame an agent for a bad brief — if a dispatch lacked context, the
  orchestrator owns that; fix the brief protocol, not the agent.
- Every adjustment is a small, one-concern step with a stated hypothesis
  ("expected first-pass-green to rise because the acceptance criteria now name
  the exact test command"). One variable at a time.
- Keep the loop honest: the metrics log is append-only; never rewrite history
  of records.
- Prefer deterministic tools over repeated manual steps — that is the project
  default (see `mcp-tooling` and `src/board.py`).
- Report findings to the user with the data, not just the conclusion.
