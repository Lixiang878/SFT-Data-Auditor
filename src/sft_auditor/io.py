"""JSONL I/O for SFT data."""

from __future__ import annotations

import json

from .models import Sample

__all__ = ["dump_report", "load_jsonl", "save_jsonl"]


def load_jsonl(path: str) -> list[Sample]:
    """Load samples from a JSONL file. Tolerates several common shapes:
    {query, response, thought?} or {instruction, input/output}."""
    samples = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            q = obj.get("query") or obj.get("instruction") or obj.get("prompt") or ""
            r = obj.get("response") or obj.get("output") or ""
            t = obj.get("thought") or obj.get("chain_of_thought") or ""
            samples.append(Sample(id=i, query=q, response=r, thought=t, meta=obj))
    return samples


def save_jsonl(samples: list[Sample], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for s in samples:
            json.dump({"query": s.query, "response": s.response, "thought": s.thought},
                      f, ensure_ascii=False)
            f.write("\n")


def dump_report(report, path: str) -> None:
    import dataclasses
    data = {
        "summary": report.summary(),
        "findings": [dataclasses.asdict(f) for f in report.findings],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
