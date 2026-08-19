"""Diff two SFT datasets: report what changed between versions."""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import Sample
from .rules import audit

__all__ = ["diff_datasets"]


@dataclass
class DatasetDiff:
    added: list[int] = field(default_factory=list)
    removed: list[int] = field(default_factory=list)
    new_findings: int = 0
    resolved_findings: int = 0
    summary: str = ""


def diff_datasets(old_samples: list[Sample], new_samples: list[Sample]) -> DatasetDiff:
    """Compare two dataset versions and report audit deltas."""
    old_report = audit(old_samples)
    new_report = audit(new_samples)

    old_ids = {s.id for s in old_samples}
    new_ids = {s.id for s in new_samples}

    diff = DatasetDiff(
        added=sorted(new_ids - old_ids),
        removed=sorted(old_ids - new_ids),
        new_findings=max(0, len(new_report.findings) - len(old_report.findings)),
        resolved_findings=max(0, len(old_report.findings) - len(new_report.findings)),
    )
    diff.summary = (
        f"+{len(diff.added)} added, -{len(diff.removed)} removed, "
        f"{diff.new_findings} new issues, {diff.resolved_findings} resolved"
    )
    return diff
