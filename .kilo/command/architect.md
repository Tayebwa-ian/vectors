---
description: Request a design evaluation and improvement recommendations via the architect subagent. Pass a focus area (e.g. /architect "data augmentation strategy"), or omit to review the whole system.
agent: orchestrator
---
Review the design for: $ARGUMENTS

Use the `architecture-review` skill. Delegate to the **architect** subagent via
the Task tool. Scope: the focus area in $ARGUMENTS, or a full-system review if
empty. The architect reads `.kilo/board/BOARD.md` (including `RESEARCH`
findings from the researcher) and `research/ideas.md`, evaluates the design
(data → model → training → eval), and posts `ARCH` recommendations with
`To: orchestrator`.

Triage the `ARCH` entries: approve and schedule the top `delegatable: yes`
recommendations as `TASK-` for the right execution agent (**coder**,
**data-engineer**, **ml-engineer**, or **evaluator**), defer the rest, and flag
any needing user sign-off. Report the recommendations and what you scheduled,
referencing board IDs.
