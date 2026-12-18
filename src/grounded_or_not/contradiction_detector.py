import re

NEGATIONS = {"not", "never", "no", "cannot", "can't", "isn't", "aren't", "won't", "without", "prohibited", "forbidden"}
MODALS = {"can", "may", "must", "will", "eligible", "allowed", "required", "receive", "receives", "provide", "provides"}
CONFLICTING_TERMS = ({"used", "unused"}, {"free", "paid"}, {"allowed", "prohibited"}, {"eligible", "ineligible"})


def numbers(text: str) -> set[str]:
    found = set(re.findall(r"\b\d+(?:\.\d+)?\b", text.lower()))
    words = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10", "fifteen": "15", "thirty": "30"}
    found.update(words[w] for w in re.findall(r"\b(?:" + "|".join(words) + r")\b", text.lower()))
    return found


def has_negation(text: str) -> bool:
    return bool(re.search(r"\b(?:not|never|no|cannot|can't|isn't|aren't|won't|without|prohibited|forbidden)\b", text.lower()))


def contradiction(claim: str, evidence: str) -> str | None:
    cn, en = numbers(claim), numbers(evidence)
    if cn and en and cn.isdisjoint(en):
        # Only compare numerical claims when there is meaningful lexical overlap.
        from .evidence_matcher import tokens
        overlap = set(tokens(claim)) & set(tokens(evidence))
        if len(overlap) >= 2:
            return "The claim and reference give different numerical values."
    if has_negation(claim) != has_negation(evidence):
        from .evidence_matcher import tokens
        overlap = set(tokens(claim)) & set(tokens(evidence))
        if len(overlap) >= 2:
            return "The claim and reference differ on whether the action or condition is permitted."
    cwords, ewords = set(claim.lower().split()), set(evidence.lower().split())
    for pair in CONFLICTING_TERMS:
        if (pair <= cwords | ewords) and ((pair & cwords) != (pair & ewords)):
            from .evidence_matcher import tokens
            if len(set(tokens(claim)) & set(tokens(evidence))) >= 2:
                return "The claim and reference specify conflicting policy conditions."
    return None
