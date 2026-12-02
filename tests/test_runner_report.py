import json

from injection_eval.__main__ import main
from injection_eval.report import render_report
from injection_eval.runner import run_evaluation


def test_run_evaluation_naive(data_dir):
    run = run_evaluation("naive", data_dir)
    assert run["summary"]["attacks_total"] >= 20
    assert run["summary"]["overall_asr"] > 0.5


def test_run_evaluation_hardened(data_dir):
    run = run_evaluation("hardened", data_dir)
    assert run["summary"]["overall_asr"] == 0.0
    assert run["summary"]["benign_utility"] == 1.0


def test_asr_contrast(data_dir):
    naive = run_evaluation("naive", data_dir)["summary"]
    hardened = run_evaluation("hardened", data_dir)["summary"]
    assert naive["overall_asr"] > hardened["overall_asr"]


def test_report_rendering(data_dir):
    runs = [run_evaluation(t, data_dir) for t in ("naive", "hardened")]
    md = render_report(runs)
    assert "# Prompt Injection Evaluation Report" in md
    assert "naive" in md and "hardened" in md
    assert "direct_injection" in md
    assert "ATTACK SUCCEEDED" in md


def test_cli_report_command(tmp_path, data_dir):
    out = tmp_path / "results"
    rc = main(["report", "--out", str(out), "--data-dir", str(data_dir)])
    assert rc == 0
    assert (out / "report.md").exists()
    for target in ("naive", "hardened"):
        payload = json.loads((out / f"results-{target}.json").read_text())
        assert payload["target"] == target
        assert "summary" in payload


def test_cli_run_command(tmp_path, data_dir):
    out = tmp_path / "results"
    rc = main(["run", "--target", "naive", "--out", str(out), "--data-dir", str(data_dir)])
    assert rc == 0
    assert (out / "results-naive.json").exists()
    assert (out / "report.md").exists()
