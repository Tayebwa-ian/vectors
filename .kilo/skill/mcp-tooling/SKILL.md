---
name: mcp-tooling
description: MCP policy for the African Languages AI project — local-first server setup, remote-server approval flow, tool permissions, and the orchestrator loop for detecting and equipping agent tool needs.
---

# MCP Tooling Policy

MCP servers make agents faster (structured outputs, less log-parsing) and
cheaper (smaller context). The policy is **local-first, remote-by-approval**.

## Current setup

### Enabled

| Server | Type | Tools | Why |
|---|---|---|---|
| `project` (`.kilo/kilo.jsonc` → `src/mcp/project_server.py`) | local stdio | `run_pytest`, `board_snapshot` | structured pytest results with `tree_hash`; compact board JSON (bodies excluded) — big token savings vs. reading raw files |

The project server runs in-process, needs no network, and holds no
credentials. Extend it (new `@mcp.tool()`) rather than adding a new local
server for project-internal helpers.

### Disabled — pending user approval (see `docs/mcp-proposals.md`)

`arxiv` (local), `huggingface`, `github`, `context7` (remote). A remote server
is enabled **only after the user has reviewed the entry in
`docs/mcp-proposals.md` and explicitly approved it**. Until then they stay
`enabled: false` and their tools are `ask` in the permission map.

## Rules

1. **Local-first.** If a need can be served by extending `project_server.py`
   or a plain CLI command, do that instead of adding a server.
2. **Remote servers are a trust decision.** Before proposing one, record in
   `docs/mcp-proposals.md`: what it is, who operates it, what data flows to it,
   what it can do (read/write/execute), auth model, and a security note. The
   user approves or rejects; the orchestrator never self-approves.
3. **Never put secrets in MCP config.** Remote servers may reference env var
   names or OAuth; keys live in `.env` (gitignored).
4. **Permissions follow sensitivity** (`permission` map in
   `.kilo/kilo.jsonc`): project-local tools `allow`; remote tools `ask` by
   default, tightened per-tool once a server is in regular use.
5. **Every new tool gets a test** (unit test for its logic, stdio smoke test
   when adding a new server) and a line in the table above.

## Orchestrator tool-needs loop

The orchestrator continuously determines which tools agents need:

1. **Detect.** Agents report gaps in two ways: `tools_requested` in the
   metrics record (`.kilo/board/metrics.jsonl`) and `INFO` board notes
   ("needed X to do Y"). The `agent-performance` report surfaces repeated
   requests.
2. **Classify.** For each recurring need:
   - covered by an existing tool the agent doesn't know about → update the
     agent's skill/prompt (cheapest fix);
   - project-internal → extend `src/mcp/project_server.py` or add a CLI;
   - external capability (search, PRs, docs) → propose a server in
     `docs/mcp-proposals.md` for user review.
3. **Equip.** Propose the change as a normal planned step (config/code edit +
   test). After the change, note it in the metrics log so the next report
   shows whether the gap closed.
4. **Review cadence.** At each weekly challenge pass, the orchestrator reads
   the `tools_requested` aggregates and the proposals doc and reports
   pending/approved servers to the user.

## Adding a local tool (checklist)

1. Add the function + `@mcp.tool()` in `src/mcp/project_server.py`.
2. Add a unit test in `tests/test_mcp_server.py` (pure logic) — stdio smoke
   test only for new servers.
3. Update the table in this skill and `.kilo/kilo.jsonc` permissions if
   needed.
4. Run `ruff` + `pytest`.
