"""Agent-performance metrics core.

Pure, deterministic logic for measuring and diagnosing agent performance from
the board metrics log. The CLI wrapper is `cli/agent_metrics.py`; the local MCP
server and tests import from here. This mirrors the board pattern: logic in
`src/`, a thin entry point in `cli/`.

One JSON record per completed task, appended by the orchestrator after each
task closes. The report feeds the continuous-improvement loop: per-agent speed,
error, correctness, and completion aggregates plus a machine-readable diagnosis
the orchestrator turns into prompt/skill/tooling improvements.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

METRICS_PATH = Path(".kilo/board/metrics.jsonl")
OUTCOMES = ("done", "blocked", "wont_fix")


@dataclass
class AgentRecord:
    task: str
    agent: str
    started: datetime
    finished: datetime
    outcome: str
    first_pass_green: bool
    fix_iterations: int
    review_blocking: int
    tests_rerun: int
    dispatch_brief_tokens: int
    tools_requested: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if not self.task.strip():
            raise ValueError("task must be a non-empty string")
        if not self.agent.strip():
            raise ValueError("agent must be a non-empty string")
        if self.outcome not in OUTCOMES:
            raise ValueError(f"outcome must be one of {OUTCOMES}, got {self.outcome!r}")
        if self.finished < self.started:
            raise ValueError("finished must be >= started")
        for name in ("fix_iterations", "review_blocking", "tests_rerun", "dispatch_brief_tokens"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be >= 0")

    def to_dict(self) -> dict:
        return {
            "task": self.task,
            "agent": self.agent,
            "started": self.started.isoformat(),
            "finished": self.finished.isoformat(),
            "outcome": self.outcome,
            "first_pass_green": self.first_pass_green,
            "fix_iterations": self.fix_iterations,
            "review_blocking": self.review_blocking,
            "tests_rerun": self.tests_rerun,
            "dispatch_brief_tokens": self.dispatch_brief_tokens,
            "tools_requested": self.tools_requested,
        }

    @classmethod
    def from_dict(cls, raw: dict) -> AgentRecord:
        rec = cls(
            task=str(raw.get("task", "")),
            agent=str(raw.get("agent", "")),
            started=datetime.fromisoformat(raw["started"]),
            finished=datetime.fromisoformat(raw["finished"]),
            outcome=str(raw.get("outcome", "")),
            first_pass_green=bool(raw.get("first_pass_green", False)),
            fix_iterations=int(raw.get("fix_iterations", 0)),
            review_blocking=int(raw.get("review_blocking", 0)),
            tests_rerun=int(raw.get("tests_rerun", 0)),
            dispatch_brief_tokens=int(raw.get("dispatch_brief_tokens", 0)),
            tools_requested=[str(t) for t in raw.get("tools_requested", [])],
        )
        rec.validate()
        return rec


def load_records(path: Path) -> list[AgentRecord]:
    if not path.exists():
        return []
    records: list[AgentRecord] = []
    for lineno, line in enumerate(path.read_text().splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(AgentRecord.from_dict(json.loads(line)))
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError(f"{path}:{lineno}: invalid record: {exc}") from exc
    return records


def append_record(path: Path, record: AgentRecord) -> None:
    record.validate()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record.to_dict()) + "\n")


def aggregate(records: list[AgentRecord]) -> dict[str, dict]:
    by_agent: dict[str, list[AgentRecord]] = {}
    for rec in records:
        by_agent.setdefault(rec.agent, []).append(rec)

    result: dict[str, dict] = {}
    for agent, recs in sorted(by_agent.items()):
        durations = [(r.finished - r.started).total_seconds() for r in recs]
        tools: Counter[str] = Counter()
        for r in recs:
            tools.update(r.tools_requested)
        result[agent] = {
            "tasks": len(recs),
            "done": sum(r.outcome == "done" for r in recs),
            "blocked": sum(r.outcome == "blocked" for r in recs),
            "completion": sum(r.outcome == "done" for r in recs) / len(recs),
            "median_seconds": statistics.median(durations),
            "error_rate": sum(r.fix_iterations >= 1 for r in recs) / len(recs),
            "first_pass_green": sum(r.first_pass_green for r in recs) / len(recs),
            "review_blocking_rate": sum(r.review_blocking >= 1 for r in recs) / len(recs),
            "tests_rerun_avg": statistics.mean(r.tests_rerun for r in recs),
            "brief_tokens_median": statistics.median(r.dispatch_brief_tokens for r in recs),
            "tools_requested": dict(tools),
        }
    return result


def diagnose(agg: dict[str, dict]) -> list[tuple[str, str, str]]:
    issues: list[tuple[str, str, str]] = []
    for agent, m in sorted(agg.items()):
        if m["tests_rerun_avg"] > 0.5:
            issues.append(
                (
                    agent,
                    f"tests re-run on average {m['tests_rerun_avg']:.1f}x per task",
                    "enforce tree_hash citation: verify against the last green TEST entry "
                    "before dispatching the tester",
                )
            )
        if m["first_pass_green"] < 0.8:
            issues.append(
                (
                    agent,
                    f"first-pass green rate {m['first_pass_green']:.0%}",
                    "strengthen the self-verification step in the agent prompt (run targeted "
                    "tests + full suite before reporting)",
                )
            )
        if m["error_rate"] > 0.3:
            issues.append(
                (
                    agent,
                    f"error rate {m['error_rate']:.0%} of tasks need fixes",
                    "tighten task scope and acceptance criteria in dispatch briefs",
                )
            )
        blocked_rate = m["blocked"] / m["tasks"]
        if blocked_rate > 0.2:
            issues.append(
                (
                    agent,
                    f"{blocked_rate:.0%} of tasks end blocked",
                    "clarify acceptance criteria, scope, and available files in the brief",
                )
            )
        for tool, count in sorted(m["tools_requested"].items()):
            if count >= 2:
                issues.append(
                    (
                        agent,
                        f"requested tool {tool!r} {count}x",
                        "evaluate adding the tool (new MCP tool or permission change) "
                        "for this agent",
                    )
                )
    return issues


def render_report(agg: dict[str, dict], issues: list[tuple[str, str, str]]) -> str:
    if not agg:
        return "Agent performance report — no records yet."
    total = sum(m["tasks"] for m in agg.values())
    lines = [f"Agent performance report — {total} task records, {len(agg)} agents", ""]
    header = (
        f"{'agent':<14}{'tasks':>6}{'done':>6}{'compl%':>8}{'median':>10}"
        f"{'err%':>8}{'1st-pass%':>10}{'reviewblk%':>12}{'rerun':>8}{'brief':>8}"
    )
    lines.append(header)
    lines.append("-" * len(header))
    for agent, m in sorted(agg.items()):
        lines.append(
            f"{agent:<14}{m['tasks']:>6}{m['done']:>6}{100 * m['completion']:>7.0f}%"
            f"{m['median_seconds']:>8.0f}s{100 * m['error_rate']:>7.0f}%"
            f"{100 * m['first_pass_green']:>9.0f}%{100 * m['review_blocking_rate']:>11.0f}%"
            f"{m['tests_rerun_avg']:>8.1f}{m['brief_tokens_median']:>8.0f}"
        )
    lines.append("")
    if issues:
        lines.append("Issues & suggested improvements:")
        for agent, issue, suggestion in issues:
            lines.append(f"- {agent}: {issue} -> {suggestion}")
    else:
        lines.append("Issues & suggested improvements: none detected.")
    return "\n".join(lines)
