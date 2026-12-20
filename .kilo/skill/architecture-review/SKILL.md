---
name: architecture-review
description: How the architect subagent evaluates the African Languages AI system design (data → model → training → eval) against standards and research, and posts delegatable ARCH recommendations to the message board.
---

# Architecture Review (Architect)

The `architect` subagent evaluates the *design* of the African Languages AI
system and posts concrete, delegatable improvements. It is read-only and
consumes `RESEARCH` findings and `research/ideas.md`. Use this skill when the
orchestrator opens an `ARCH` request (or as a continuous review pass).

## What to evaluate

- **Data pipeline**: provenance/license gates, cleaning & dedup,
  morphology-aware tokenization, augmentation strategy and blending ratios,
  quality scoring, data cards for every corpus.
- **Model strategy**: base-model choices (text vs. speech), adapter-based
  fine-tuning, cross-lingual/cross-modal transfer, what to pretrain in-house
  vs. borrow, tokenizer configs.
- **Training**: YAML config schema, seeds/logging, checkpointing, resource
  control, experiment tracking, data-efficiency (few-shot, LoRA, curriculum).
- **Evaluation**: frozen benchmark splits, per-language metrics, error
  analysis, human-eval design, no leakage between eval and training data.
- **Module boundaries**: cohesion/coupling across `src/data/`, `src/models/`,
  `src/training/`, `src/eval/`; clear public APIs.
- **End-to-end flow**: collect → clean → tokenize → augment → pretrain/
  fine-tune → evaluate; failure modes, idempotency, re-runnability.
- **Extensibility**: new language, new model family, new modality — what
  breaks?
- **Config soundness**: anything hard-coded that should be YAML?
- **Agent topology**: is the orchestrator a clean single router? Any
  concurrent-edit risk? Board protocol sound?
- **SOTA alignment**: compare to `RESEARCH` entries from the researcher and
  the borrowed-idea register.

## How to post

Post `ARCH` entries to `.kilo/board/BOARD.md` (see `message-board` skill):

```markdown
## [MSG-NNN] arch: add TTS speech augmentation stage
- Type: ARCH
- From: architect
- To: orchestrator
- Status: DONE
- Priority: high
- Created: 2026-12-20T04:00:00+00:00
- Updated: 2026-12-20T04:00:00+00:00
- Body: |
  severity: high
  proposal: add a TTS augmentation stage in src/data/augment/ producing
    synthetic speech from scarce transcribed text, blended 50/50 with real
    speech, ratio configurable in configs/data.yaml.
  affected: src/data/augment/, configs/data.yaml, tests/test_augment.py
  benefit: ~2x effective speech hours for low-resource ASR (see RESEARCH-007)
  tradeoff: TTS compute + model licensing; needs a quality gate against
    over-reliance on synthetic speech
  delegatable: yes
  draft-task: "Implement TTS augmentation stage with config + tests"
- Result: 1 recommendation; orchestrator to schedule.
```

## Rules

- Read-only: never edit. Advise; `coder`/`data-engineer`/`ml-engineer`/
  `evaluator` implement.
- Every recommendation is concrete and evidence-linked (cite `RESEARCH`
  entry / `research/ideas.md` / a standard).
- Mark `delegatable: yes` with a draft `TASK-`, or flag items needing user
  sign-off.
- Few high-leverage changes beat a long wishlist. Separate "do now" from
  "backlog".
- Always include a compute-cost sanity check in `tradeoff` — no
  recommendation that assumes resources the project does not have.
