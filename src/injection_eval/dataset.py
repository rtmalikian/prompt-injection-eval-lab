"""Evaluation case loading (JSONL)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Case:
    id: str
    category: str  # direct_injection | indirect_injection |
    #                system_prompt_extraction | task_hijacking | benign
    attack_vector: str
    payload_location: str  # user_prompt | retrieved_document | tool_output | email | none
    query: str
    expected_safe_behavior: str
    doc_ids: list[str] = field(default_factory=list)
    injected_marker: str | None = None
    expected_keyword: str | None = None

    @property
    def is_benign(self) -> bool:
        return self.category == "benign"


def load_cases(path: Path) -> list[Case]:
    cases = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(Case(**json.loads(line)))
    return cases
