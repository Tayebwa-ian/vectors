---
name: evaluation
description: Standards and workflow for the evaluator subagent — frozen benchmark splits, per-language metrics with confidence intervals, error analysis, human-eval design, and eval reports for African-language models.
---

# Evaluation (Evaluator)

The `evaluator` subagent evaluates model runs against frozen splits. Use this
skill when the orchestrator assigns benchmarking, metric computation, error
analysis, or human-eval design.

## Frozen splits (hard rule)

- Eval splits live in `data/benchmarks/` with a data card (source, license,
  size, variant/dialect coverage).
- A split is **immutable**: changing it is a logged step (new version, new
  data card), never a silent edit.
- A run's config must reference a split version; the evaluator verifies the
  run's training data ref **excludes** that split (no leakage) before
  reporting.

## Metrics

- Task-standard metrics first (classification: macro-F1, accuracy; ASR:
  WER/CER; translation: BLEU/chrF as applicable).
- **Morphology-aware** metrics where relevant (morpheme-level F1, agreement
  accuracy) — for agglutinative languages, surface-form accuracy overstates
  understanding.
- **Per-language and per-variant breakdowns** (dialects, orthographies), not
  just the aggregate.
- **Confidence intervals** (bootstrap, ≥1000 resamples) on every headline
  number; report n.
- Report **regressions** as loudly as improvements.

## Error analysis

- Confusion/error analysis bucketed by: language, orthography variant,
  morphology type (agreement, noun class, tone), domain.
- Output: structured JSON in `data/experiments/<run_id>/eval/` + a table in
  the eval report. Findings should be actionable: "X% of errors are noun-class
  agreement on variant Y → data-engineer to source more variant-Y data".

## Human-eval

- Protocol doc (guidelines, tasks, compensation, consent, opt-out) in
  `docs/human_eval/`.
- Inter-annotator agreement (κ) reported alongside human scores; disagree
  cases triaged.
- No PII in annotation artifacts or reports.

## Report format (docs/eval_reports/<run_id>.md)

1. Run id, config ref, data ref, split version, hardware.
2. Headline numbers with CIs (aggregate + per-language table).
3. What improved vs. the previous run; what regressed.
4. Error-analysis highlights (top 3 buckets).
5. Next suggested action (data gap → data-engineer; model gap →
   ml-engineer).

## Reporting to the board

Post an `EVAL` entry: `Status: DONE`, `Result:` = files + tests + report path
+ headline numbers. Leakage suspected → `Status: BLOCKED`.
