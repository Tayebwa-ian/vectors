---
description: Implement a feature or write new code via the coder subagent. Pass a description (e.g. /code "add config loader for YAML experiment configs with tests").
agent: orchestrator
---
Implement the following via the coder subagent: $ARGUMENTS

Use the `implement` skill. Delegate to the **coder** subagent via the Task
tool. Scope: the feature described in $ARGUMENTS. The coder reads the relevant
design note on `.kilo/board/BOARD.md` (open a `TASK-NNN` first if none
exists), implements scoped changes in `src/`/`cli/`/`configs/`, ships tests,
and self-verifies.

Route to the right execution agent instead if the work is domain-specific:
**data-engineer** for corpora/`src/data/` work, **ml-engineer** for models or
training runs, **evaluator** for `src/eval/` and eval artifacts.

After the implementer reports, run the standard pipeline: **tester** to
verify green (only if needed per the green-gate policy), **debugger** only if
red, **code-review** for the `REVIEW`, then **git-manager** to commit (push
only if asked). Report files added/changed and test status, referencing board
IDs. If an `ARCH` recommendation from the architect applies, prefer
delegating that design rather than improvising.
