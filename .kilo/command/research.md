---
description: Run a SOTA research pass via the researcher subagent. Pass a topic (e.g. /research "data augmentation for low-resource African ASR").
agent: orchestrator
---
Run a research pass on: $ARGUMENTS

Use the `research` skill. Delegate to the **researcher** subagent via the Task
tool. Scope: the topic in $ARGUMENTS (or a general low-resource-African-
language survey if empty). The researcher surveys credible sources, compares to
the current code and `research/ideas.md`, and posts `RESEARCH` entries to
`.kilo/board/BOARD.md` with `To: architect`.

After findings land, dispatch the **architect** to turn high-value findings
into `ARCH` recommendations, then (if the user wants) schedule the top
recommendation as a `TASK-` for the right execution agent (**coder**,
**data-engineer**, **ml-engineer**, or **evaluator**). Report the key findings
and any resulting recommendations, referencing board IDs.
