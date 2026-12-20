# docs/

Human-readable, non-source documentation. Keep this index current as docs are
added. Code-of-record lives in `src/`, `cli/`, `configs/`; agent config lives
in `.kilo/`; this directory is for methodology, reports, and decisions.

| File | What it is | Owner |
|---|---|---|
| `agents-workflow.md` | **Canonical map of how the agents work together** — roles, the board, the operating loop, the task pipeline, research loop, continuous improvement, deterministic tools. Read this first to orient. | orchestrator |
| `mcp-proposals.md` | Proposed MCP servers (local/remote) with a security assessment, pending user approval. Local-first policy in `.kilo/skill/mcp-tooling/`. | orchestrator |
| `data_cards/` (as built) | One card per corpus: source, license, consent, PII handling, sizes, known variants. | data-engineer |
| `eval_reports/` (as built) | Per-run eval reports: metrics + CIs, per-language breakdown, error analysis, next action. | evaluator |
| `human_eval/` (as built) | Human-eval protocol, guidelines, agreement metrics. | evaluator |

## Conventions

- **Update docs in the same step as the code change** they describe.
- **One idea, one place.** If a fact is written in a skill, the doc links to
  it rather than copying it (avoid drift). `agents-workflow.md` is the map and
  intentionally does not restate skill rules.
- No PII, no secrets, no full logs in docs.
- Reports reference their inputs (config ref, data ref, run id, board ids) so
  they are reproducible.
