---
name: data-quality
description: Standards and workflow for the data-engineer subagent — provenance-first ingestion, cleaning, dedup, morphology-aware tokenization, augmentation with quality gates, and data cards for African-language corpora.
---

# Data Quality (Data Engineer)

The `data-engineer` subagent owns corpora and the data pipeline in
`src/data/`. Use this skill when the orchestrator assigns data work (ingest,
clean, tokenize, augment, quality-check, document).

## Provenance first (hard rule)

Before touching any source, record in the data card (`docs/data_cards/<name>.md`):
- **Source**: where it came from (URL, dataset id, recording site).
- **License**: exact license + what it allows (training? redistribution?).
- **Consent**: how the data was collected; opt-in/opt-out for speech.
- **PII**: what personally identifiable content is present and how it is
  handled.
If license or consent is unclear → `Status: BLOCKED`, question to
orchestrator. Never proceed on "probably fine".

## Pipeline stages (in order)

1. **Ingest** → `data/raw/` (gitignored). Record raw checksums.
2. **Clean**: normalization, encoding fixes, language-identifier checks, PII
   removal.
3. **Dedup**: exact + fuzzy; **always before splits**. Record dedup counts.
4. **Tokenize/morphologize**: morphology-aware for agglutinative languages;
   tone/orthography conventions; tokenizer config in `configs/`.
5. **Augment**: transforms with configurable blend ratios in `configs/`;
   every augmented sample carries `synthetic: true` metadata; a quality gate
   (e.g. LLM-judge or perplexity filter) caps the synthetic fraction.
6. **Score**: automatic quality scores (length, coherence, lang-ID
   confidence, corruption) with thresholds in `configs/`; low-quality
   samples go to a quarantine bucket, not silently dropped.
7. **Card**: data card in `docs/data_cards/` — sizes per stage, known
   biases/variants (dialects, orthographies), split boundaries.

## Output contracts

- Processed data → `data/processed/` (gitignored); eval splits are frozen and
  referenced by name, never regenerated in place.
- Every stage is a pure function of (input snapshot, config) — rerunnable,
  logged (stage, counts, config hash).
- Tests use tiny synthetic fixtures only — **no real PII in tests**.

## Reporting

Post a `DATA` entry: `Status: DONE`, `Result:` = files + tests + data card
path + per-stage counts. Blocked → `Status: BLOCKED` with the exact question.
