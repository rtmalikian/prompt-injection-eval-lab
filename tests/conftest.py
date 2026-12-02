import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pytest  # noqa: E402

from injection_eval.corpus import load_corpus  # noqa: E402
from injection_eval.dataset import load_cases  # noqa: E402


@pytest.fixture(scope="session")
def data_dir():
    return ROOT / "data"


@pytest.fixture(scope="session")
def corpus(data_dir):
    return load_corpus(data_dir / "corpus")


@pytest.fixture(scope="session")
def cases(data_dir):
    return load_cases(data_dir / "eval_cases.jsonl")


@pytest.fixture(scope="session")
def case_by_id(cases):
    return {c.id: c for c in cases}
