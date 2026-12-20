# Research Questions & Hypotheses Register

Hypotheses and research questions the orchestrator raises proactively and the
**researcher** investigates. Desk research only — no experiments (see source
policy in `.kilo/skill/research/SKILL.md`).

**Statuses:** `OPEN` → `INVESTIGATING` (researcher dispatched) →
`ANSWERED` (findings posted) → `APPLIED` (adopted, see `research/ideas.md`) or
`DROPPED` (with one-line reason).

| id | Question / hypothesis | Why it matters | Status | Owner | Board ref | Raised | Updated |
|---|---|---|---|---|---|---|---|
| RQ-001 | Which base multilingual model family (Aya-class, XLM-R-class, NLLB-class) gives the best low-resource African text results per unit of compute, and does the ranking hold across language families (tone languages vs. agglutinative)? | Determines the default base-model choice before any fine-tuning spend | OPEN | orchestrator | — | 2026-12-20 | 2026-12-20 |
| RQ-002 | How much effective training data does TTS-synthesized speech add for low-resource African ASR, and what is the measured quality floor/ceiling before synthetic data degrades performance? | Sets the augmentation strategy and its quality gate for the speech track | OPEN | orchestrator | — | 2026-12-20 | 2026-12-20 |

## Rules

- The orchestrator keeps **at least 2 questions OPEN** at all times and adds
  new ones after each `TASK` close, any `BLOCKED` state, or the weekly
  challenge pass (see `orchestrator-policy`).
- A question must name *why it matters* — if the answer would not change a
  decision, it does not go in the register.
- Every `ANSWERED` question gets a one-line "answer" appended under its row
  (below the table) and either `APPLIED` or `DROPPED` with the reason.
- The researcher must name the question id in every `RESEARCH` entry that
  answers one.

## Answer log

- (none yet)
