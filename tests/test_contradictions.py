from grounded_or_not import Verdict, verify_answer


def test_numerical_contradiction():
    result = verify_answer("Refunds are processed within 5 business days after approval.", "Refunds are processed within 15 business days after approval.")[0]
    assert result.verdict == Verdict.UNSUPPORTED
    assert "5 business days" in result.evidence[0]


def test_negation_contradiction():
    result = verify_answer("Customers can cancel an order before it ships.", "Customers cannot cancel an order before it ships.")[0]
    assert result.verdict == Verdict.UNSUPPORTED


def test_condition_omission_stays_uncertain():
    result = verify_answer("Members qualify for refunds only if the item is unused.", "Members qualify for refunds.")[0]
    assert result.verdict == Verdict.UNCERTAIN


def test_used_vs_unused_is_a_direct_condition_conflict():
    result = verify_answer("Returns are accepted only for unused items.", "Returns are accepted for used items.")[0]
    assert result.verdict == Verdict.UNSUPPORTED


def test_different_shipping_tier_is_not_assumed_false():
    result = verify_answer("Premium members receive free standard shipping.", "All customers receive free express shipping.")[0]
    assert result.verdict == Verdict.UNCERTAIN
