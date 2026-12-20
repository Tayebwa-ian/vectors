"""Measure and report agent performance from the shared board metrics log.

Thin CLI over the pure core in `src/agent_metrics.py`. Appends one record per
completed task and prints per-agent aggregates + a machine-readable diagnosis
that feeds the continuous-improvement loop (`.kilo/skill/agent-performance/`).

Usage:
    python -m cli.agent_metrics append --task TASK-001 --agent tester \
        --started 2026-12-20T04:00:00+00:00 --finished 2026-12-20T04:06:00+00:00 \
        --outcome done --first-pass-green
    python -m cli.agent_metrics report [--agent tester]
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from src.agent_metrics import (
    METRICS_PATH,
    OUTCOMES,
    AgentRecord,
    aggregate,
    append_record,
    diagnose,
    load_records,
    render_report,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cli.agent_metrics", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_append = sub.add_parser("append", help="append one task record")
    p_append.add_argument("--task", required=True)
    p_append.add_argument("--agent", required=True)
    p_append.add_argument("--started", required=True, help="ISO-8601 datetime")
    p_append.add_argument("--finished", required=True, help="ISO-8601 datetime")
    p_append.add_argument("--outcome", required=True, choices=OUTCOMES)
    p_append.add_argument("--first-pass-green", action="store_true")
    p_append.add_argument("--fix-iterations", type=int, default=0)
    p_append.add_argument("--review-blocking", type=int, default=0)
    p_append.add_argument("--tests-rerun", type=int, default=0)
    p_append.add_argument("--dispatch-brief-tokens", type=int, default=0)
    p_append.add_argument("--tools-requested", default="", help="comma-separated list")
    p_append.add_argument("--file", default=str(METRICS_PATH))

    p_report = sub.add_parser("report", help="print per-agent aggregates")
    p_report.add_argument("--agent", default=None, help="filter to one agent")
    p_report.add_argument("--file", default=str(METRICS_PATH))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    path = Path(args.file)

    if args.command == "append":
        record = AgentRecord(
            task=args.task,
            agent=args.agent,
            started=datetime.fromisoformat(args.started),
            finished=datetime.fromisoformat(args.finished),
            outcome=args.outcome,
            first_pass_green=args.first_pass_green,
            fix_iterations=args.fix_iterations,
            review_blocking=args.review_blocking,
            tests_rerun=args.tests_rerun,
            dispatch_brief_tokens=args.dispatch_brief_tokens,
            tools_requested=[t.strip() for t in args.tools_requested.split(",") if t.strip()],
        )
        append_record(path, record)
        print(f"appended record for {args.agent} ({args.task}) to {path}")
        return 0

    records = load_records(path)
    if args.agent is not None:
        records = [r for r in records if r.agent == args.agent]
    agg = aggregate(records)
    print(render_report(agg, diagnose(agg)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
