from dataclasses import asdict, dataclass
from enum import Enum


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    UNSUPPORTED = "UNSUPPORTED"
    UNCERTAIN = "UNCERTAIN"


@dataclass(frozen=True)
class ClaimResult:
    claim: str
    verdict: Verdict
    evidence: list[str]
    explanation: str
    confidence: float
    confidence_note: str = "Heuristic indicator, not a calibrated probability."

    def to_dict(self) -> dict:
        result = asdict(self)
        result["verdict"] = self.verdict.value
        return result
