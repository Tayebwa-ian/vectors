# AGENTS.md — African Languages AI Project

This file is the **source of truth** for mission, locked decisions, team, and
project structure. Every agent (see `.kilo/agent/`) MUST read this file before
any work.

## 1. Mission

Build AI models that **better understand local African languages** — both
**speech (spoken) and text** — so that the millions of Africans whose primary
languages are poorly supported by state-of-the-art AI can actually harness it.

### Why this is hard

- **Very little training data on the internet** for most African languages.
- African languages are **spoken more than written**; much knowledge exists
  only in oral tradition and everyday speech.
- **Sentence structure differs radically** between languages: agglutinative
  morphology, tonal systems, noun-class/agreement systems, and word order are
  not transferable from high-resource assumptions.

The project therefore studies **how best to learn these languages from
limited, diverse data**: extensive research on current methods, borrowing key
ideas from existing work (e.g. Meta's Aya/XLM-R/NLLB, Masakhane/AfriNLP
ecosystem, wav2vec2/XLSR/Whisper, low-resource NLP literature), and designing
**innovative, data-maximizing techniques** at every stage — data collection,
processing, pretraining, fine-tuning, and evaluation — for both speech and
text.

## 2. Locked decisions (change only with explicit user sign-off)

1. **Dual modality.** Both speech and text are in scope, forever. Any
   component must state which modality(ies) it serves.
2. **Data-scarce regime is the default assumption.** No design may assume
   large clean labeled corpora exist. Techniques that squeeze value out of
   limited data (augmentation, cross-lingual transfer, semi/self-supervised
   pretraining, synthetic data, phonological/orthographic modeling) are the
   core of this project.
3. **Research-driven, reproducible experiments.** Every experiment must be
   config-driven (YAML in `configs/`), seeded, logged, and rerunnable. No
   hard-coded model names, paths, or hyperparameters in source.
4. **Borrow with attribution.** Ideas borrowed from existing work (Meta,
   universities, community efforts) must be tracked in `research/` with
   source + what we adapt + why.
5. **Ethics & consent.** Data collection respects licenses, PII, and consent.
   No PII in committed data. Provenance (source, license, consent) recorded
   for every corpus.
6. **Pilot languages: TBD** (user to confirm; candidates: Swahili, Yoruba,
   Hausa, Zulu, Shona, Wolof, Igbo, Amharic). Until confirmed, code must be
   language-agnostic — no language name baked into general pipelines.
7. **Toolchain.** uv as package manager, Python (>=3.12) as the main language,
   Docker for containers when needed. CI (GitHub Actions) runs lint + tests on
   every pull request.
8. **Source authenticity.** Research findings rely on authentic, verifiable
   secondary sources only: peer-reviewed/preprint papers (arXiv ID or DOI),
   government & standards bodies, top universities, top tech companies.
   No blogs/forums/social media. Minor investigations are desk research only
   — no experiments.

## 3. Project structure map

| Path | Contents | Rule |
|---|---|---|
| `src/data/` | Ingestion, cleaning, dedup, tokenization/morphology, augmentation, quality checks, provenance | Language-agnostic core; per-language adapters as needed |
| `src/models/` | Model definitions, tokenizer configs, speech front-ends (feature extraction) | No hard-coded architectures for a specific run |
| `src/training/` | Training loops, run management, checkpoints, resource control | Everything driven by a config file |
| `src/eval/` | Benchmarks, metrics, per-language evaluation, error analysis, human-eval tooling | Eval outputs are artifacts, never retraining inputs without a logged split |
| `cli/` | CLI entry points (`python -m cli.<name>` or console scripts) | One command per file |
| `configs/` | YAML experiment configs (data, model, training, eval) | Single source of runtime parameters |
| `data/raw/`, `data/processed/`, `data/experiments/` | Corpus + experiment artifacts | **Gitignored**; not committed |
| `data/benchmarks/` | Frozen evaluation sets (small, license-checked) | Committed only if license allows; provenance recorded |
| `tests/` | pytest suite | Every new behavior gets a test |
| `docs/` | `agents-workflow.md` (how agents work together), `README.md` (index), `mcp-proposals.md`, data cards, eval reports | Updated in the same step as the code change; one idea lives in one place (link, don't duplicate) |
| `research/` | `questions.md` (hypothesis register), `ideas.md` (borrowed-idea register) | Orchestrator raises questions; researcher answers; ideas recorded on adoption |
| `src/mcp/` | Local stdio MCP server for the agent team | Extend for project-internal tools; remote servers need user approval |
| `.kilo/` | `agent/` (12 personas), `skill/` (15 skills), `command/` (13), `board/` (BOARD.md, metrics.jsonl, BOARD.archive.md) | Agent config, not source |
| `.github/workflows/` | CI: lint + tests on pull request | Runs on every PR |
| Root | `AGENTS.md`, `README.md` (once written), `pyproject.toml`, `uv.lock`, `Dockerfile` | This file governs scope |

## 4. Team roster

**Primary** (decomposes, plans, delegates; does not write code):
| Agent | Role |
|---|---|
| `orchestrator` | Decompose → plan → approve → one step → report; delegates to subagents; keeps the board current |

**Execution layer** (may edit files):
| Agent | Edits | When to dispatch |
|---|---|---|
| `coder` | yes | General features, data/model/training/eval code + tests |
| `data-engineer` | yes | Corpus building, cleaning, tokenization, augmentation, quality |
| `ml-engineer` | yes | Model implementation, reproducible training runs |
| `evaluator` | yes (`src/eval/` + eval outputs) | Benchmarks, metrics, error analysis, human-eval, plots |
| `debugger` | yes | Fix failures from `BUG` entries |

**Read-only layer** (advise, never edit):
| Agent | When to dispatch |
|---|---|
| `researcher` | Survey SOTA on African NLP/speech & low-resource learning; post `RESEARCH` findings with borrowable ideas |
| `architect` | Design the data→model→training→eval system; post delegatable `ARCH` recommendations |
| `summarizer` | Compress session context into a dispatch brief before a Task dispatch (long sessions) |
| `tester` | Run pytest, report pass/fail |
| `code-review` | Review changed files after green |
| `git-manager` | Stage, commit, branch/PR after approved review |

**Orchestrator tooling** (used by the orchestrator, not agents):
- `python -m cli.agent_metrics` — append/read per-task performance records
  (`.kilo/board/metrics.jsonl`); report feeds the continuous-improvement loop
  (`.kilo/skill/agent-performance/`).
- Local MCP server `src/mcp/project_server.py` (structured pytest + board
  snapshot); MCP policy in `.kilo/skill/mcp-tooling/`, remote-server
  proposals in `docs/mcp-proposals.md`.

## 5. Operating rules (summary)

- The orchestrator's full policy lives in `.kilo/skill/orchestrator-policy/`.
- Coordination happens on the file-based board `.kilo/board/BOARD.md`
  (protocol: `.kilo/skill/message-board/`).
- **Plan before acting**, one approved step at a time, tests accompany new
  behavior, and a green test run gates any step that touches `src/`, `cli/`,
  or `tests/`.
- **Summarize before dispatching.** Every Task dispatch carries a dispatch
  brief (`.kilo/skill/context-summarization/`) — 8 mandatory blocks, noise
  cut, fidelity checklist passed.
- **Verify without duplication.** `TEST` entries record a `tree_hash`; an
  unchanged green tree is cited, never re-run.
- **Measure and improve.** Each closed task appends a metrics record; the
  orchestrator runs the continuous-improvement loop
  (`.kilo/skill/agent-performance/`) — monitoring speed, correctness,
  completion, efficiency, **and board health**.
- **Keep state lean and deterministic.** The message board is managed by
  `src/board.py` / `cli/board.py` / the MCP `project` server (stats, next-id,
  condense); a green tree is cited, never re-run (`tree_hash`); routine steps
  are code, not manual edits.
- **No duplication.** One idea lives in one place in both code and docs;
  elsewhere link to it. Extend existing modules over parallel abstractions.
- **Research proactively.** The orchestrator keeps ≥2 open questions in
  `research/questions.md`, dispatches the researcher on the source policy in
  `.kilo/skill/research/`, and analyzes findings (apply/adapt/drop).
- LLM/GPU work: source credentials from `.env` (gitignored) or environment;
  never print, log, or commit keys.

## 6. Definition of an "experiment"

An experiment = (config file, data snapshot ref, model checkpoint, eval
results) — all reproducible from `configs/` + `data/` + `git` state. The
`evaluator` reports against frozen benchmark splits; the `ml-engineer` owns
run reproducibility; the `data-engineer` owns data provenance and quality
gates.
