---
description: Build or extend a corpus / data pipeline stage via the data-engineer subagent. Pass a description (e.g. /data "ingest and dedup the Hausa web corpus, add data card").
agent: orchestrator
---
Run the data work described by: $ARGUMENTS

Use the `data-quality` skill. Delegate to the **data-engineer** subagent via
the Task tool. Scope: the corpus/pipeline stage described in $ARGUMENTS.
The data-engineer reads the relevant design note on `.kilo/board/BOARD.md`
(open a `TASK-NNN` first if none exists), checks license/consent before
touching any source, implements the stage in `src/data/` + `configs/`, ships
tests with synthetic fixtures, updates the data card, and self-verifies.

After the data-engineer reports, run the standard pipeline: **tester** to
verify green (only if needed per the green-gate policy), **debugger** only if
red, **code-review** for the `REVIEW`, then **git-manager** to commit (push
only if asked). Report files added/changed, data card path, per-stage counts,
and test status, referencing board IDs. If an `ARCH` recommendation from the
architect applies, prefer delegating that design rather than improvising.
