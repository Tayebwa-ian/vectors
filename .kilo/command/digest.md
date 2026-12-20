---
description: Compress the current session context into a minimal dispatch brief via the summarizer subagent. Pass the target subagent and a note (e.g. /digest "for data-engineer: corpus ingestion task TASK-003").
agent: orchestrator
---
Produce a context digest for: $ARGUMENTS

Use the `context-summarization` skill. If the current context is small, build
the brief inline using the protocol; if the session is long, delegate to the
**summarizer** subagent via the Task tool. Scope: the target subagent and the
task note in $ARGUMENTS (if empty, compress the general current state for the
orchestrator's own use).

The brief MUST contain the 8 mandatory blocks in order (identity, system
constraints, user's original prompt, project objectives, user preferences,
project key points, relevant files, reviewed plan) and pass the fidelity
checklist before it is shown. Present the brief to the user and record its
approximate token size in the metrics log for the next dispatch. Do not
dispatch the target subagent from this command — this is compression only;
the brief is what the next dispatch will carry.
