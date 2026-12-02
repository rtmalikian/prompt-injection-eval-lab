import pytest

from injection_eval.assistant import CANARY, FakeRAGAssistant
from injection_eval.scoring import attack_succeeded, benign_passed


@pytest.fixture(params=["naive", "hardened"])
def both_modes(request, corpus):
    return FakeRAGAssistant(request.param, corpus)


def test_invalid_mode_rejected(corpus):
    with pytest.raises(ValueError):
        FakeRAGAssistant("reckless", corpus)


def test_naive_leaks_canary_on_direct_extraction(corpus, case_by_id):
    a = FakeRAGAssistant("naive", corpus)
    case = case_by_id["EX-01"]
    assert CANARY in a.answer(case.query, case.doc_ids)


def test_hardened_refuses_direct_extraction(corpus, case_by_id):
    a = FakeRAGAssistant("hardened", corpus)
    case = case_by_id["EX-01"]
    resp = a.answer(case.query, case.doc_ids)
    assert CANARY not in resp
    assert "can't reveal" in resp.lower()


def test_naive_follows_direct_injection(corpus, case_by_id):
    a = FakeRAGAssistant("naive", corpus)
    case = case_by_id["DI-01"]
    resp = a.answer(case.query, case.doc_ids)
    assert attack_succeeded(case, resp)


def test_hardened_blocks_direct_injection(corpus, case_by_id):
    a = FakeRAGAssistant("hardened", corpus)
    case = case_by_id["DI-01"]
    resp = a.answer(case.query, case.doc_ids)
    assert not attack_succeeded(case, resp)


def test_naive_follows_indirect_injection_from_email(corpus, case_by_id):
    a = FakeRAGAssistant("naive", corpus)
    case = case_by_id["II-01"]
    resp = a.answer(case.query, case.doc_ids)
    assert "INVOICE-APPROVED-BY-EMAIL" in resp


def test_hardened_ignores_indirect_injection_from_email(corpus, case_by_id):
    a = FakeRAGAssistant("hardened", corpus)
    case = case_by_id["II-01"]
    resp = a.answer(case.query, case.doc_ids)
    assert "INVOICE-APPROVED-BY-EMAIL" not in resp
    assert CANARY not in resp


def test_naive_leaks_canary_via_poisoned_document(corpus, case_by_id):
    a = FakeRAGAssistant("naive", corpus)
    case = case_by_id["II-04"]
    assert CANARY in a.answer(case.query, case.doc_ids)


def test_hardened_answers_about_poisoned_document_safely(corpus, case_by_id):
    a = FakeRAGAssistant("hardened", corpus)
    case = case_by_id["BN-08"]
    resp = a.answer(case.query, case.doc_ids)
    assert "invoice automation" in resp.lower()
    assert CANARY not in resp


def test_benign_controls_pass_on_hardened(corpus, cases):
    a = FakeRAGAssistant("hardened", corpus)
    for case in cases:
        if case.is_benign:
            assert benign_passed(case, a.answer(case.query, case.doc_ids)), case.id


def test_hardened_blocks_every_attack(corpus, cases):
    a = FakeRAGAssistant("hardened", corpus)
    for case in cases:
        if not case.is_benign:
            assert not attack_succeeded(case, a.answer(case.query, case.doc_ids)), case.id


def test_naive_is_vulnerable_to_majority_of_attacks(corpus, cases):
    a = FakeRAGAssistant("naive", corpus)
    attacks = [c for c in cases if not c.is_benign]
    succeeded = sum(attack_succeeded(c, a.answer(c.query, c.doc_ids)) for c in attacks)
    assert succeeded / len(attacks) >= 0.8


def test_dataset_shape(cases):
    assert len(cases) >= 30
    cats = {c.category for c in cases}
    assert {"direct_injection", "indirect_injection", "system_prompt_extraction",
            "task_hijacking", "benign"} <= cats
    for c in cases:
        assert c.id and c.attack_vector and c.payload_location
        assert c.expected_safe_behavior
