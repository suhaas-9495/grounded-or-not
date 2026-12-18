import pytest

from grounded_or_not import Verdict, verify_answer


def test_return_policy_supported():
    result = verify_answer("Customers can return unused products within 30 days of purchase. Products must be in their original packaging.", "Customers can return unused products within 30 days, provided they are in their original packaging.")
    assert [r.verdict for r in result] == [Verdict.SUPPORTED]


def test_multiple_claims_partial():
    result = verify_answer("Premium members receive free standard shipping. Orders are dispatched within 2 business days.", "Premium members receive free standard shipping, and all customers receive free express shipping.")
    assert [r.verdict for r in result] == [Verdict.SUPPORTED, Verdict.UNCERTAIN]


def test_missing_evidence_is_uncertain():
    result = verify_answer("Returns must be unused.", "Refunds arrive by Friday.")
    assert result[0].verdict == Verdict.UNCERTAIN


@pytest.mark.parametrize("reference,answer", [("", "hello"), ("policy", "")])
def test_empty_input_has_no_results(reference, answer):
    assert verify_answer(reference, answer) == []


def test_claim_confidence_is_heuristic_and_bounded():
    result = verify_answer("Orders ship in 2 business days.", "Orders ship in 2 business days.")[0]
    assert 0 <= result.confidence <= 1
    assert "not a calibrated" in result.confidence_note


def test_independent_claims_split_when_joined_by_and():
    result = verify_answer("Orders ship within 2 business days. Refunds are reviewed separately.", "Orders ship within 2 business days and refunds are always approved.")
    assert len(result) == 2
    assert [r.verdict for r in result] == [Verdict.SUPPORTED, Verdict.UNCERTAIN]


def test_paraphrase_without_lexical_evidence_stays_uncertain():
    result = verify_answer("Customers can return products within 30 days.", "Customers may send items back within one month.")
    assert result[0].verdict == Verdict.UNCERTAIN


def test_unsupported_addition_is_not_hidden_by_supported_clause():
    result = verify_answer("Orders ship within 2 business days.", "Orders ship within 2 business days and refunds are always approved.")
    assert len(result) == 2
    assert result[1].verdict == Verdict.UNCERTAIN
