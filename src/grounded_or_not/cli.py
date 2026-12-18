import argparse
from pathlib import Path

from .checker import verify_answer
from .models import Verdict


def main() -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference document.")
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--answer", required=True, type=Path)
    parser.add_argument("--json", action="store_true", help="Print structured JSON results")
    args = parser.parse_args()
    try:
        reference, answer = args.reference.read_text(encoding="utf-8"), args.answer.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(str(exc))
    results = verify_answer(reference, answer)
    if args.json:
        import json
        print(json.dumps([result.to_dict() for result in results], indent=2))
        return 0
    print("GROUNDING VERIFICATION REPORT\n")
    for i, result in enumerate(results, 1):
        print(f"Claim {i}: {result.claim}\nVerdict: {result.verdict.value}")
        print("Evidence: " + (" ".join(result.evidence) if result.evidence else "None found"))
        print(f"Explanation: {result.explanation}\nConfidence: {result.confidence:.2f} ({result.confidence_note})\n")
    counts = {v: sum(r.verdict == v for r in results) for v in Verdict}
    print(f"Overall summary: Supported {counts[Verdict.SUPPORTED]}, Unsupported {counts[Verdict.UNSUPPORTED]}, Uncertain {counts[Verdict.UNCERTAIN]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
