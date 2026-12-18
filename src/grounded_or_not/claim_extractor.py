import re


def split_sentences(text: str) -> list[str]:
    """Split prose and common coordinated assertions into sentence-like units."""
    # Split coordinated clauses when the next clause starts with a likely subject.
    # Keep ordinary noun coordination (for example, "bread and butter") intact.
    conjunction = r"(?:,\s*and\s+|\s+and\s+(?=(?:all|customers|orders|members|refunds|products|returns|shipping|the|we|you|they)\b))"
    parts = re.split(r"(?<=[.!?])\s+|\n+|\s*;\s*|" + conjunction, text, flags=re.IGNORECASE)
    return [part.strip(" \t\r\n•-*;,." ) for part in parts if part.strip(" \t\r\n•-*;,." )]


def extract_claims(answer: str) -> list[str]:
    return split_sentences(answer)
