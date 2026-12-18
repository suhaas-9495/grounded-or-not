import re

STOP = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "by", "after", "before", "within", "from", "is", "are", "be", "with", "their", "they", "it", "this", "that", "all", "only", "can", "will"}


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z]+|\d+(?:\.\d+)?", text.lower()) if t not in STOP]


def evidence_sentences(reference: str) -> list[str]:
    from .claim_extractor import split_sentences
    return split_sentences(reference)


def relevance(claim: str, evidence: str) -> float:
    ct, et = set(tokens(claim)), set(tokens(evidence))
    if not ct:
        return 0.0
    # Overlap is a candidate finder only; it is never treated as semantic entailment.
    return len(ct & et) / len(ct)


def best_evidence(claim: str, reference: str, limit: int = 2) -> list[tuple[str, float]]:
    ranked = [(s, relevance(claim, s)) for s in evidence_sentences(reference)]
    return sorted((item for item in ranked if item[1] > 0), key=lambda x: x[1], reverse=True)[:limit]
