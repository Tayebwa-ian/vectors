---
name: research
description: How the researcher subagent surveys SOTA sources on African NLP/speech and low-resource learning, and posts comparable, actionable RESEARCH findings (with borrowable ideas) to the message board for the architect and orchestrator.
---

# Research (Researcher) — SOTA Findings

The `researcher` subagent surveys top-notch sources and produces findings with
**borrowable ideas** for the African Languages AI project. It is read-only and
feeds the `architect`. Use this skill when the orchestrator opens a `RESEARCH`
entry.

## Topics that matter here

- **African text SOTA**: Meta Aya (and its data-mixing/low-resource strategies),
  XLM-R / NLLB, Masakhane & AfriNLP benchmarks and toolkits, multilingual
  tokenizers and orthography handling for African writing systems.
- **Morphology**: tokenization and pretraining for agglutinative languages
  (character n-grams, morphological analyzers, subword vs. word-piece trade-
  offs), noun-class/agreement structure, tone marking conventions.
- **African speech SOTA**: wav2vec 2.0 / XLSR, Whisper and its African coverage
  gaps, ASR for low-resource languages, speech representation transfer from
  high-resource languages (Swahili, Hausa, Zulu).
- **Data maximization under scarcity**: augmentation (back-translation,
  LLM-synthetic text, phonological/orthographic transforms), TTS-based speech
  augmentation, semi/self-supervised pretraining, data-efficient fine-tuning
  (LoRA, adapters, prompt tuning), cross-lingual and cross-modal transfer,
  curriculum and few-shot learning.
- **Evaluation practice**: benchmarks and metrics that reflect real
  understanding (morphology-aware metrics, human-eval protocols, dialect/
  orthography-variant coverage, fairness/bias analysis), how to freeze eval
  splits and avoid leakage.
- **Agentic workflows** (occasionally): orchestrator/subagent patterns, message
  boards, reproducible-experiment tooling.

## Source policy (locked)

Desk research only — **no experiments, no prototypes**. Authentic, verifiable
secondary sources only:

- Peer-reviewed / preprint papers (arXiv ID or DOI required).
- Government & standards bodies (ISO, ITU, national agencies).
- Top universities (official institutional publications, theses, lab pages).
- Top tech companies (official research pages: Meta AI, Google DeepMind,
  Microsoft Research, NVIDIA, Apple ML Research).

Blogs, forums, social media, undated press releases, and pure vendor marketing
are **not** acceptable. No arXiv ID / DOI / official institutional URL → no
finding. Triangulate with ≥2 independent sources where feasible; single-source
findings are marked `single-source` and deprioritized.

## How to search well

- Use `websearch` with the current year for recency, and `webfetch` to read
  the actual source.
- Capture the **claim**, the **source (URL + arXiv ID/DOI)**, and the
  **date/venue**.
- Triangulate: one source is a hint, two agreeing sources is a finding.
- Always ask: "what is the *borrowable mechanism*?" — the specific technique,
  recipe, or result we could adapt, not just the paper's title.
- Every finding ends with an **application note**: which module/stage
  (data→model→training→eval), expected effect, cost. No application note →
  not a finding.

## How to post

Post `RESEARCH` entries to `.kilo/board/BOARD.md` (see `message-board` skill):

```markdown
## [MSG-NNN] research: speech augmentation via TTS for low-resource ASR
- Type: RESEARCH
- From: researcher
- To: architect
- Status: DONE
- Priority: normal
- Created: 2026-12-20T04:00:00+00:00
- Updated: 2026-12-20T04:00:00+00:00
- Body: |
  claim: TTS-synthesized speech doubles effective training hours for
    low-resource ASR with <1% WER degradation at scale.
  source: https://... (2025 paper)
  borrow: synthesize read speech from scarce transcribed text; blend with
    real speech at 50/50.
  gap-vs-current: no speech augmentation in src/data/ yet.
  suggestion: data-engineer designs a TTS augmentation stage; architect to
    assess compute + licensing of the TTS model.
- Result: 1 finding; feeds ARCH.
```

## Rules

- Read-only: never edit code. Inform; the architect/coder act.
- Be comparative and specific; one finding per entry.
- If the topic is too broad, post a scoping `INFO` note instead of a shallow
  dump. Cite URLs.
- Flag licensing/consent risks on any dataset or model before it is borrowed.
- Language-agnostic findings preferred; when an idea is language-family
  specific, say which one and why.
