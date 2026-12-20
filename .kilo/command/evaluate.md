---
description: Evaluate a model run against frozen benchmark splits via the evaluator subagent. Pass a run id or eval scope (e.g. /evaluate "run id exp-014 on the frozen Swahili NER split v1").
agent: orchestrator
---
Run the evaluation described by: $ARGUMENTS

Use the `evaluation` skill. Delegate to the **evaluator** subagent via the
Task tool. Scope: the run id / eval scope in $ARGUMENTS. The evaluator reads
the relevant note on `.kilo/board/BOARD.md` (open a `TASK-NNN` first if none
exists), verifies the run's training data ref excludes the frozen eval split
(no leakage), implements/extends `src/eval/` + `configs/eval_*.yaml` if
needed, ships CPU-only unit tests, runs the evaluation, writes JSON + plots
to `data/experiments/<run_id>/eval/` and the eval report to
`docs/eval_reports/`, and self-verifies.

Headline numbers must carry bootstrap confidence intervals and per-language
breakdowns; regressions reported as loudly as improvements. After the
evaluator reports, run the standard pipeline: **tester** to verify green (only
if needed per the green-gate policy), **debugger** only if red, **code-review**
for the `REVIEW`, then **git-manager** to commit (push only if asked). Report
files changed, report path, and headline numbers, referencing board IDs.
