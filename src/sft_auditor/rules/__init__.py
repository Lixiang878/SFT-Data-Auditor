"""Rule engine: pluggable rules that emit Findings."""

from __future__ import annotations

import re
from typing import Protocol

from ..models import AuditReport, Finding, Sample

__all__ = ["RULES", "Rule", "audit"]


class Rule(Protocol):
    name: str
    def check(self, sample: Sample) -> list[Finding]: ...


_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\b1[3-9]\d{9}\b")
_ID_RE = re.compile(r"\b\d{17}[\dXx]\b")
_URL_RE = re.compile(r"https?://\S+")
_PROMPT_LEAK_PHRASES = ["as an ai", "as a language model", "i cannot", "i'm sorry, i cannot"]


def _len_tokens(text: str) -> int:
    """Cheap whitespace token proxy (no tokenizer dependency)."""
    return len(text.split())


class StructureRule:
    name = "structure"

    def check(self, s: Sample) -> list[Finding]:
        out = []
        if not s.query or not s.query.strip():
            out.append(Finding(s.id, self.name, "error", "empty query"))
        if not s.response or not s.response.strip():
            out.append(Finding(s.id, self.name, "error", "empty response"))
        if s.query and s.response and s.query.strip() == s.response.strip():
            out.append(Finding(s.id, self.name, "error", "query identical to response"))
        return out


class LengthRule:
    name = "length"

    def __init__(self, q_min: int = 2, q_max: int = 4096, r_min: int = 1, r_max: int = 8192):
        self.q_min, self.q_max = q_min, q_max
        self.r_min, self.r_max = r_min, r_max

    def check(self, s: Sample) -> list[Finding]:
        out = []
        qt, rt = _len_tokens(s.query), _len_tokens(s.response)
        if qt < self.q_min:
            out.append(Finding(s.id, self.name, "error", f"query too short ({qt} tokens)"))
        elif qt > self.q_max:
            out.append(Finding(s.id, self.name, "warn", f"query very long ({qt} tokens)"))
        if rt < self.r_min:
            out.append(Finding(s.id, self.name, "error", f"response too short ({rt} tokens)"))
        elif rt > self.r_max:
            out.append(Finding(s.id, self.name, "warn", f"response very long ({rt} tokens)"))
        return out


class PIIRule:
    name = "pii"

    def check(self, s: Sample) -> list[Finding]:
        out = []
        for field in ("query", "response", "thought"):
            text = getattr(s, field, "")
            if not text:
                continue
            if _EMAIL_RE.search(text):
                out.append(Finding(s.id, self.name, "error", f"email address in {field}"))
            if _PHONE_RE.search(text):
                out.append(Finding(s.id, self.name, "error", f"phone number in {field}"))
            if _ID_RE.search(text):
                out.append(Finding(s.id, self.name, "error", f"id-number-like pattern in {field}"))
        return out


class PromptLeakRule:
    name = "prompt_leak"

    def check(self, s: Sample) -> list[Finding]:
        out = []
        if not s.query or not s.response:
            return out
        qlow = s.query.lower()
        for phrase in _PROMPT_LEAK_PHRASES:
            if phrase in s.response.lower() and phrase not in qlow:
                out.append(Finding(s.id, self.name, "warn",
                                   f"response contains canned phrase '{phrase}'"))
        # detect verbatim query copy in response
        ql = re.sub(r"\s+", " ", s.query.lower().strip())
        if len(ql) > 20 and ql in re.sub(r"\s+", " ", s.response.lower()):
            out.append(Finding(s.id, self.name, "warn", "response copies full query verbatim"))
        return out


class DuplicationRule:
    name = "near_duplicate"

    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold
        self._seen: dict[int, set[frozenset]] = {}

    def check(self, s: Sample) -> list[Finding]:
        out = []
        q_tokens = frozenset(s.query.lower().split())
        if q_tokens in self._seen.setdefault(s.id, set()) or any(
                _jaccard(q_tokens, prev) >= self.threshold
                for prev in [t for k, v in self._seen.items() if k != s.id for t in v]):
            out.append(Finding(s.id, self.name, "warn", "query near-duplicate of earlier sample"))
        self._seen.setdefault(s.id, set()).add(q_tokens)
        return out


def _jaccard(a: frozenset, b: frozenset) -> float:
    if not a and not b:
        return 1.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def _trivial_similarity_rule_placeholder():
    return None


RULES: list[Rule] = [
    StructureRule(),
    LengthRule(),
    PIIRule(),
    PromptLeakRule(),
]


def audit(samples: list[Sample], rules: list[Rule] | None = None) -> AuditReport:
    if rules is None:
        rules = [StructureRule(), LengthRule(), PIIRule(), PromptLeakRule()]
    report = AuditReport(total=len(samples))
    flagged = set()
    for s in samples:
        for rule in rules:
            for f in rule.check(s):
                report.add(f)
                flagged.add(s.id)
    report.clean = len(samples) - len(flagged)
    return report
