from .claim_extractor import extract_claims
from .contradiction_detector import contradiction
from .evidence_matcher import best_evidence, tokens
from .models import ClaimResult, Verdict


def verify_claim(claim: str, reference: str) -> ClaimResult:
    candidates = best_evidence(claim, reference)
    if not candidates:
        return ClaimResult(claim, Verdict.UNCERTAIN, [], "No relevant evidence was found in the reference.", 0.2)
    for evidence, score in candidates:
        reason = contradiction(claim, evidence)
        if reason:
            return ClaimResult(claim, Verdict.UNSUPPORTED, [evidence], reason, min(0.9, 0.65 + score * 0.2))
    evidence, score = candidates[0]
    combined_evidence = " ".join(item[0] for item in candidates)
    claim_terms = set(tokens(claim))
    coverage = len(claim_terms & set(tokens(combined_evidence))) / len(claim_terms) if claim_terms else 0.0
    # Conservative lexical coverage: broad claims, missing constraints, and weak overlap stay uncertain.
    if coverage >= 0.7 and not _missing_conditions(claim, combined_evidence):
        return ClaimResult(claim, Verdict.SUPPORTED, [e for e, _ in candidates], "The reference contains closely matching details for this claim.", min(0.85, 0.55 + coverage * 0.25))
    return ClaimResult(claim, Verdict.UNCERTAIN, [e for e, _ in candidates], "Some related wording appears, but the reference does not establish the full claim clearly.", min(0.6, 0.25 + score * 0.3))


def _missing_conditions(claim: str, evidence: str) -> bool:
    # A policy condition present in evidence but absent in answer may change the assertion's scope.
    markers = {"unused", "original packaging", "after approval", "premium members", "business days", "standard shipping"}
    ev, cl = evidence.lower(), claim.lower()
    return any(marker in ev and marker not in cl for marker in markers)


def verify_answer(reference: str, answer: str) -> list[ClaimResult]:
    if not reference.strip() or not answer.strip():
        return []
    return [verify_claim(claim, reference) for claim in extract_claims(answer)]
