---
description: Implement a model or run a reproducible training/fine-tuning experiment via the ml-engineer subagent. Pass a description (e.g. /experiment "LoRA fine-tune Aya base on the Swahili NER snapshot").
agent: orchestrator
---
Run the model/experiment work described by: $ARGUMENTS

Use the `ml-experiment` skill. Delegate to the **ml-engineer** subagent via
the Task tool. Scope: the model/training task in $ARGUMENTS. The ml-engineer
reads the relevant design note on `.kilo/board/BOARD.md` (open a `TASK-NNN`
first if none exists), implements in `src/models/` / `src/training/`, adds the
YAML config to `configs/`, ships CPU-only unit tests, and self-verifies.
For a real training run: enforce the reproducibility contract (config + seeds
+ manifest + per-step metrics + checkpoints), source credentials from `.env`
(never printed), and respect the GPU budget stated in the plan's cost ledger
— stop early and report if exceeded.

After the ml-engineer reports, run the standard pipeline: **tester** to
verify green (only if needed per the green-gate policy), **debugger** only if
red, **code-review** for the `REVIEW`, then **git-manager** to commit (push
only if asked). Report files added/changed, config path, run id, and headline
metric, referencing board IDs. If an `ARCH` recommendation from the architect
applies, prefer delegating that design rather than improvising.
