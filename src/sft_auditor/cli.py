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

    html_p = sub.add_parser("html", help="audit and write a self-contained HTML report")
    html_p.add_argument("input")
    html_p.add_argument("--out", default="audit_report.html")

    diff_p = sub.add_parser("diff", help="diff two JSONL datasets")
    diff_p.add_argument("old")
    diff_p.add_argument("new")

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

    if args.cmd == "html":
        from .io import load_jsonl
        from .report_render import render_html
        from .rules import audit
        samples = load_jsonl(args.input)
        report = audit(samples)
        html_str = render_html(report, samples=samples, title=f"Audit: {args.input}")
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(html_str)
        _print_report(report)
        print(f"html -> {args.out}")
        return 0

    if args.cmd == "diff":
        from .diff import diff_datasets
        from .io import load_jsonl
        old = load_jsonl(args.old)
        new = load_jsonl(args.new)
        d = diff_datasets(old, new)
        print(d.summary)
        if d.added:
            print(f"  new sample ids: {d.added[:10]}{'...' if len(d.added) > 10 else ''}")
        if d.removed:
            print(f"  removed ids:   {d.removed[:10]}{'...' if len(d.removed) > 10 else ''}")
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
