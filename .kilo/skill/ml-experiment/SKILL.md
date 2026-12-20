---
name: ml-experiment
description: Standards and workflow for the ml-engineer subagent — reproducible config-driven training/fine-tuning experiments for low-resource African text and speech (seeds, logging, checkpoints, resource control).
---

# ML Experiment (ML Engineer)

The `ml-engineer` subagent implements models and runs training experiments.
Use this skill when the orchestrator assigns model or training work.

## The reproducibility contract (non-negotiable)

An experiment is reproducible iff: **(config YAML, data snapshot ref, git
commit) → identical run**. Every run MUST:

1. **One YAML in `configs/`** (`configs/training/<run_id>.yaml` or a
   base+override pair) containing: data refs, base model, architecture
   selection, hyperparameters, seed, hardware note, budget (GPU-hours or
   max steps).
2. **All seeds set from config and logged**: global, python, numpy,
   torch/cuda, data loading/shuffling, dropout.
3. **A run manifest** at `data/experiments/<run_id>/manifest.json`: config
   hash, git commit, data snapshot ref, python/torch/CUDA versions, GPU
   model, start/end times.
4. **Per-step metrics logged** to `data/experiments/<run_id>/metrics.jsonl`.
5. **Checkpoints** saved per schedule in the config to
   `data/experiments/<run_id>/checkpoints/`.
6. **Credentials** sourced from `.env`/environment variables — never printed,
   logged, or written into configs (configs may name the env var, never the
   value).

## Data-scarce playbook (default assumptions)

- Prefer **adapter/LoRA fine-tuning** over full fine-tuning; prefer
  pretraining on in-house cleaned corpora before touching base weights.
- Measure **data efficiency** (metric vs. training-token count), not just
  final metric.
- Cross-lingual transfer: always report the high-resource source language in
  the config so transfers are auditable.
- Frozen eval data must be excluded from the data ref — check before launch.

## Tests

- Unit tests run on **CPU with tiny synthetic data**; a real training run is
  an integration test, gated by an explicit config flag, never in the default
  `pytest -q` path.
- Determinism test: run a tiny config twice in one test and compare metrics.

## Reporting

Post a `CODE`/`ML` entry: `Status: DONE`, `Result:` = files + tests + config
path + run id + headline metric. Budget exceeded → stop the run, post
`Status: BLOCKED` with the actual cost.
