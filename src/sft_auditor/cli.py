"""CLI: python -m sft_auditor / sft-auditor <subcommand>."""

from __future__ import annotations

import argparse
import sys


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="sft-auditor",
                                     description="Audit LLM SFT training data")
    sub = parser.add_subparsers(dest="cmd", required=True)

    demo = sub.add_parser("demo", help="run the offline demo on synthetic data")
    demo.add_argument("--n", type=int, default=50)

    audit_p = sub.add_parser("audit", help="audit a JSONL file")
    audit_p.add_argument("input")
    audit_p.add_argument("--out", default="audit_report.json")

    args = parser.parse_args(argv)

    if args.cmd == "demo":
        from .corrupt import generate_mixed
        from .rules import audit
        samples = generate_mixed(args.n, seed=0)
        report = audit(samples)
        _print_report(report)
        return 0

    if args.cmd == "audit":
        from .io import dump_report, load_jsonl
        from .rules import audit
        samples = load_jsonl(args.input)
        report = audit(samples)
        dump_report(report, args.out)
        _print_report(report)
        print(f"saved -> {args.out}")
        return 0

    parser.error("unknown command")
    return 2


def _print_report(report) -> None:
    s = report.summary()
    print(f"samples: {s['total_samples']}  clean: {s['clean_samples']}  "
          f"flagged: {s['flagged_samples']}  findings: {s['total_findings']}")
    if s["by_rule"]:
        print("by rule:")
        for rule, cnt in s["by_rule"].items():
            print(f"  {rule:<18} {cnt}")
    if s["top_finding"]:
        print(f"top issue: {s['top_finding']}")


if __name__ == "__main__":
    sys.exit(main())
