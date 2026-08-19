"""Tests for HTML report and dataset diff."""


from sft_auditor.corrupt import generate_mixed
from sft_auditor.diff import diff_datasets
from sft_auditor.io import save_jsonl
from sft_auditor.models import Sample
from sft_auditor.report_render import render_html
from sft_auditor.rules import audit


def test_render_html_contains_key_sections():
    samples = generate_mixed(20, seed=0)
    report = audit(samples)
    html = render_html(report, samples=samples, title="Test Audit")
    assert "<!doctype html>" in html
    assert "Test Audit" in html
    assert str(report.total) in html


def test_render_html_escapes_user_content():
    s = Sample(0, "<script>alert(1)</script>", "normal response", None)
    report = audit([s])
    html = render_html(report, samples=[s])
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_diff_datasets_detects_added_removed():
    old = [Sample(0, "q0", "a0", None), Sample(1, "q1", "a1", None)]
    new = [Sample(1, "q1", "a1", None), Sample(2, "q2", "a2", None)]
    d = diff_datasets(old, new)
    assert 2 in d.added
    assert 0 in d.removed


def test_diff_datasets_tracks_findings():
    old = [Sample(0, "", "a0", None)]  # empty query -> finding
    new = [Sample(0, "valid q", "a0", None)]  # fixed
    d = diff_datasets(old, new)
    assert d.resolved_findings > 0


def test_cli_html_writes_file(tmp_path):
    from sft_auditor.cli import main
    out = tmp_path / "report.html"
    samples = generate_mixed(10, seed=0)
    data = tmp_path / "data.jsonl"
    save_jsonl(samples, str(data))
    assert main(["html", str(data), "--out", str(out)]) == 0
    assert out.is_file()
    assert out.stat().st_size > 1000


def test_cli_diff_runs(capsys, tmp_path):
    from sft_auditor.cli import main
    old = tmp_path / "old.jsonl"
    new = tmp_path / "new.jsonl"
    save_jsonl([Sample(0, "q0", "a0", None)], str(old))
    save_jsonl([Sample(0, "q0", "a0", None), Sample(1, "q1", "a1", None)], str(new))
    assert main(["diff", str(old), str(new)]) == 0
    out = capsys.readouterr().out
    assert "added" in out
