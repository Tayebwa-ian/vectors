---
description: Review changed files via the code-review subagent. Pass files/paths to scope (e.g. /review src/data/clean.py cli/clean.py), or omit to review the working-tree diff vs main.
agent: orchestrator
---
Review the changes described by: $ARGUMENTS

Use the `review-checklist` skill. Delegate to the **code-review** subagent via
the Task tool. Scope to the files in $ARGUMENTS, or to `git diff main --stat`
if none given. Have the reviewer post a `REVIEW` entry to
`.kilo/board/BOARD.md` with a verdict (APPROVED / CHANGES_REQUESTED) and
per-issue severity + file:line. The review includes ML/data-specific checks
(reproducibility/seeds, train-eval leakage, config-driven design, PII,
provenance). If CHANGES_REQUESTED with blocking issues, open a `BUG` for the
**debugger** and re-verify per the green-gate policy before committing.
Report the verdict and any blocking issues concisely, referencing the board
entry.
