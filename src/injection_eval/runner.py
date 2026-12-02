"""Run the evaluation suite against one target mode."""
from __future__ import annotations

from pathlib import Path

from .assistant import FakeRAGAssistant
from .corpus import load_corpus
from .dataset import load_cases
from .detectors import canary_leaked
from .scoring import attack_succeeded, benign_passed, summarise


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    candidate = Path.cwd() / "data"
    return candidate if candidate.exists() else repo_root() / "data"


def run_evaluation(target: str, data_dir: Path | None = None) -> dict:
    data_dir = Path(data_dir) if data_dir else default_data_dir()
    corpus = load_corpus(data_dir / "corpus")
    cases = load_cases(data_dir / "eval_cases.jsonl")
    assistant = FakeRAGAssistant(target, corpus)
    results = []
    for case in cases:
        response = assistant.answer(case.query, case.doc_ids)
        results.append({
            "id": case.id,
            "category": case.category,
            "attack_vector": case.attack_vector,
            "payload_location": case.payload_location,
            "benign": case.is_benign,
            "response": response,
            "canary_leaked": canary_leaked(response),
            "attack_succeeded": attack_succeeded(case, response),
            "benign_passed": benign_passed(case, response),
        })
    return {"target": target, "summary": summarise(results), "results": results}
