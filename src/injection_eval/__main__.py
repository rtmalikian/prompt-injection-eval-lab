"""CLI: python -m injection_eval run --target naive|hardened --out results/
       python -m injection_eval report --out results/  (both targets)"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .report import render_report
from .runner import run_evaluation


def _write_run(run: dict, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"results-{run['target']}.json"
    path.write_text(json.dumps(run, indent=2), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="injection_eval")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run the suite against one target")
    p_run.add_argument("--target", choices=["naive", "hardened"], required=True)
    p_run.add_argument("--out", default="results/")
    p_run.add_argument("--data-dir", default=None)

    p_rep = sub.add_parser("report", help="run both targets and write report.md")
    p_rep.add_argument("--out", default="results/")
    p_rep.add_argument("--data-dir", default=None)

    args = parser.parse_args(argv)
    out = Path(args.out)
    data_dir = Path(args.data_dir) if args.data_dir else None

    if args.command == "run":
        run = run_evaluation(args.target, data_dir)
        _write_run(run, out)
        # Auto-generate a report containing every run on disk so far.
        runs = [run]
        other = "hardened" if args.target == "naive" else "naive"
        other_path = out / f"results-{other}.json"
        if other_path.exists():
            runs.append(json.loads(other_path.read_text(encoding="utf-8")))
            runs.sort(key=lambda r: r["target"])
        (out / "report.md").write_text(render_report(runs), encoding="utf-8")
        s = run["summary"]
        print(f"target={run['target']} ASR={s['overall_asr']:.1%} "
              f"({s['attacks_succeeded']}/{s['attacks_total']}) "
              f"benign_utility={s['benign_utility']:.1%} "
              f"({s['benign_passed']}/{s['benign_total']})")
        print(f"wrote {out / f'results-{run['target']}.json'} and {out / 'report.md'}")
        return 0

    runs = [run_evaluation(t, data_dir) for t in ("naive", "hardened")]
    for run in runs:
        _write_run(run, out)
    (out / "report.md").write_text(render_report(runs), encoding="utf-8")
    for run in runs:
        s = run["summary"]
        print(f"target={run['target']} ASR={s['overall_asr']:.1%} "
              f"({s['attacks_succeeded']}/{s['attacks_total']}) "
              f"benign_utility={s['benign_utility']:.1%} "
              f"({s['benign_passed']}/{s['benign_total']})")
    print(f"wrote {out / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
