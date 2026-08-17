import json

from sft_auditor.corrupt import generate_mixed
from sft_auditor.io import dump_report, load_jsonl, save_jsonl
from sft_auditor.models import AuditReport, Finding, Sample
from sft_auditor.rules import PIIRule, PromptLeakRule, StructureRule, audit


def test_structure_rule_detects_empty():
    s = Sample(0, "", "answer", None)
    out = StructureRule().check(s)
    assert any(f.message == "empty query" for f in out)


def test_structure_rule_clean_passes():
    s = Sample(0, "q?", "a", None)
    assert StructureRule().check(s) == []


def test_pii_rule_detects_email():
    s = Sample(0, "q", "contact bob@example.com", None)
    out = PIIRule().check(s)
    assert any("email" in f.message for f in out)


def test_prompt_leak_detects_canned():
    s = Sample(0, "What is 2+2?", "As an AI language model, the answer is 4.", None)
    out = PromptLeakRule().check(s)
    assert len(out) >= 1


def test_audit_mixed_dataset_finds_issues():
    samples = generate_mixed(50, seed=0)
    report = audit(samples)
    assert report.total == 50
    assert report.clean < 50  # some must be flagged
    assert len(report.findings) > 0
    s = report.summary()
    assert s["flagged_samples"] > 0
    assert s["top_finding"] is not None


def test_audit_all_clean():
    samples = [Sample(i, f"question {i}", f"answer {i}", "thought") for i in range(10)]
    report = audit(samples)
    assert report.clean == 10
    assert len(report.findings) == 0


def test_cli_demo_runs(capsys):
    from sft_auditor.cli import main
    assert main(["demo", "--n", "20"]) == 0
    out = capsys.readouterr().out
    assert "samples:" in out and "by rule:" in out


def test_jsonl_roundtrip(tmp_path):
    samples = [Sample(0, "q1", "a1", "t1"), Sample(1, "q2", "a2", "")]
    p = tmp_path / "data.jsonl"
    save_jsonl(samples, str(p))
    loaded = load_jsonl(str(p))
    assert len(loaded) == 2
    assert loaded[0].query == "q1" and loaded[1].response == "a2"


def test_dump_report_json(tmp_path):
    report = AuditReport(total=2, clean=1)
    report.add(Finding(0, "structure", "error", "empty"))
    p = tmp_path / "report.json"
    dump_report(report, str(p))
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["summary"]["total_samples"] == 2
    assert len(data["findings"]) == 1
