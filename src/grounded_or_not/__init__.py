"""Evidence-based answer verification."""

from .checker import verify_answer
from .models import ClaimResult, Verdict

__all__ = ["ClaimResult", "Verdict", "verify_answer"]
