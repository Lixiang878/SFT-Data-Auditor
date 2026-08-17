"""Core data types for SFT data auditing."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

__all__ = ["AuditReport", "Finding", "Sample"]


@dataclass
class Sample:
    id: int
    query: str
    response: str = ""
    thought: str = ""
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Finding:
    sample_id: int
    rule: str
    severity: str  # "error" | "warn" | "info"
    message: str


@dataclass
class AuditReport:
    total: int = 0
    clean: int = 0
    findings: list[Finding] = field(default_factory=list)

    def add(self, f: Finding) -> None:
        self.findings.append(f)

    def summary(self) -> dict:
        by_rule: dict[str, int] = {}
        by_sev: dict[str, int] = {}
        for f in self.findings:
            by_rule[f.rule] = by_rule.get(f.rule, 0) + 1
            by_sev[f.severity] = by_sev.get(f.severity, 0) + 1
        return {
            "total_samples": self.total,
            "clean_samples": self.clean,
            "flagged_samples": self.total - self.clean,
            "total_findings": len(self.findings),
            "by_rule": dict(sorted(by_rule.items(), key=lambda kv: -kv[1])),
            "by_severity": by_sev,
            "top_finding": max(by_rule, key=by_rule.get) if by_rule else None,
        }
