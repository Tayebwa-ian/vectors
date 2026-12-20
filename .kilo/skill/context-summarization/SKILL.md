---
name: context-summarization
description: Step-by-step protocol for compressing session context into a dispatch brief for subagents — mandatory-include blocks, ruthless exclusion rules, fidelity checklist. Use whenever the orchestrator prepares to dispatch a task, or via /digest.
---

# Context Summarization Protocol

The goal is a **dispatch brief**: the minimum context that lets a subagent
produce a correct result, with none of the noise that slows it down or
distracts it. Summarization may cut noise. It may **never** cut correctness.

## When to use

- Before the orchestrator dispatches any subagent (mandatory — see
  `orchestrator-policy` §2).
- When a session has grown long and context must be reduced before continuing.
- Via the `/digest` command for on-demand compression.

Small, fresh contexts: the orchestrator builds the brief inline using this
protocol. Large or long-running contexts: dispatch the **summarizer**
subagent to produce it.

## The dispatch brief (8 mandatory blocks, in order)

Every brief MUST contain all eight blocks. Omitting any is a fidelity failure.

1. **Agent identity & role** — one line: who the subagent is and its one
   job.
2. **System constraints** — the conventions the task must respect (typed
   code, config-driven, no dead code, tests ship with the feature, no
   secrets/PII, repo structure rules).
3. **User's original prompt** — verbatim. If it is very long, a faithful
   1–2 line paraphrase **plus** a pointer to the board entry where the full
   prompt is copied.
4. **Project objectives** — mission + the relevant locked decisions from
   `AGENTS.md`, 1–3 bullets.
5. **User preferences** — everything the user has stated that bears on this
   task (plan-first, no unrequested pushes, language priorities, style).
6. **Project key points** — current `TASK-` state, the last green `TEST` entry
   id + its `tree_hash`, open `BLOCKED` items, related `RESEARCH`/`ARCH` ids
   (ids + one-line statuses, not full bodies).
7. **Relevant files** — an allowlist of repo-relative paths, each with a
   one-line "why relevant". File **contents** only for critical snippets,
   capped at ~20 lines each.
8. **Reviewed plan** — the approved step template for this exact task,
   verbatim (goal, where, files, approach, verify, gate).

## Step-by-step method (follow in order)

1. **Extract the goal.** Read the assigned task + the approved plan. Write
   the goal and acceptance criteria in one sentence each.
2. **Build the 8 blocks.** Fill each mandatory block in the order above.
3. **Derive the file allowlist.** From the plan's `Files:` and the acceptance
   criteria, list every file the subagent will read or write. Nothing else
   goes in block 7.
4. **Cut ruthlessly.** For each remaining piece of context ask: *"If the
   subagent does not have this, will the result change?"* If no → delete it.
   Apply the exclusion rules below.
5. **Compress.** Replace logs with summary lines, full board dumps with ids
   + statuses, absolute paths with repo-relative paths, repeated facts with a
   single mention.
6. **Run the fidelity checklist.** Before dispatch, verify every item below.
   Fix any failure and re-check.
7. **Record the brief.** Note the approximate token size in the metrics log
   (`dispatch_brief_tokens`) and keep the brief on the board (link it from the
   `TASK-`) so it is reproducible.

## Ruthless exclusion rules

- **Conversation history.** Only extracted objectives and preferences survive;
  the back-and-forth itself is cut.
- **File contents outside the allowlist.** Never include a file body the task
  does not touch.
- **Full board dumps.** Only ids + statuses. The subagent reads the board
  directly if it needs more.
- **Full test logs.** Only the summary line + the failing test identifiers.
- **Repeated facts.** State once.
- **Rejected alternatives.** At most one line, and only if a reader could be
  misled without it.
- **Speculative context.** "Might need" and "maybe" items are cut unless the
  plan explicitly names them.

## Fidelity checklist (gate before dispatch)

- [ ] All 8 mandatory blocks present, in order.
- [ ] User's original prompt present (verbatim or faithful paraphrase + board
      pointer).
- [ ] Project objectives + relevant locked decisions present.
- [ ] User preferences present.
- [ ] Last green `TEST` id + `tree_hash` present (or explicit "no green run
      yet").
- [ ] File allowlist matches the plan's `Files:`; no extra file bodies.
- [ ] Acceptance criteria unambiguous (the subagent can state "done" without
      asking).
- [ ] No PII, no secrets, no full logs.
- [ ] Size within budget (target: brief ≤ ~25% of the raw context size).
- [ ] When in doubt, **include** — cutting noise is allowed, cutting
      correctness is not.

## Quote-don't-paraphrase rule

Anything spec-adjacent — acceptance criteria, metric definitions, exact
thresholds, locked decisions — is quoted **verbatim** from its source, not
summarized. Paraphrasing is allowed for background and rationale only.
