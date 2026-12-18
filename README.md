# Grounded or Not

Grounded or Not is a small, deterministic baseline for checking whether claims in an AI-generated customer support answer are supported by a reference policy. It uses no paid API, external language model, or runtime dependency.

## Problem and scope

The program extracts answer sentences as claims, searches the reference for relevant sentences, checks a few explicit contradiction patterns, and returns a verdict with evidence and an explanation. Its three verdicts are:

- **SUPPORTED**: close lexical evidence covers the claim and no known caveat was omitted.
- **UNSUPPORTED**: relevant reference evidence conflicts on a number or negation.
- **UNCERTAIN**: evidence is missing, weak, or insufficient to establish the complete claim.

Missing evidence is not treated as proof of falsity. Confidence is a heuristic indicator, not a calibrated probability.

## Architecture

`claim_extractor` splits answer text into sentence-like claims. `evidence_matcher` ranks reference sentences using token overlap (candidate retrieval only). `contradiction_detector` checks numeric mismatches and negation. `checker` combines these conservatively into `ClaimResult` dataclasses. `cli` provides terminal and JSON output. The checker boundary can later accept a separately evaluated NLI verifier without changing the result model or CLI.

## Install

Python 3.10 or newer is required. Runtime uses only the standard library.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m pip install pytest
```

## Run

Create UTF-8 text files for a policy and an answer, then run:

```bash
python -m grounded_or_not.cli --reference policy.txt --answer answer.txt
```

For machine-readable results, add `--json`. The installed command `grounded-or-not` is also available after installation.

The included examples are JSON fixtures with reference, answer, and expected labels. Example A should be supported; example B should be unsupported due to 5 versus 15 business days; example C has one supported shipping claim and one uncertain express-shipping assertion. The unsupported example includes direct conflicting evidence. The uncertain example is not called false because the policy says nothing about express shipping.

## Test and compact evaluation

```bash
python -m pytest -q
```

The suite contains 14 test cases (including two empty-input parameter cases). It checks supported, unsupported, partial, numeric, negation, omitted-condition, missing-evidence, empty-input, paraphrase uncertainty, separate claim handling, and confidence behavior. Run the command to see actual pass/fail output; no accuracy rate is claimed.

## Design decisions and limits

The implementation favors uncertainty over unsupported semantic guesses. Sentence splitting is not full claim decomposition: compound sentences can combine multiple facts and be misclassified as a whole. Token overlap misses paraphrases and can match words while misunderstanding their relationship. Implicit meaning, scope, exceptions, dates expressed in varied forms, units, comparative quantities, and domain-specific language are not robustly understood. Negation matching is deliberately simple and can confuse unrelated clauses; numeric checks can miss equivalent formats or compare numbers that play different roles. A missing condition is only caught for a small explicit set of phrases. These limitations mean this is an explainable prototype, not a production guarantee.

With more time, improve clause-level extraction, test against a labeled domain dataset, add unit/date normalization and richer scoped contradiction rules, and measure precision/recall by verdict. An NLI model or semantic verifier could improve paraphrase and entailment handling, but it should be evaluated on representative policy examples, calibrated where possible, and retain evidence traces and an uncertainty path.

## Adversarial review notes

The current tests include numerical reversals, negation reversals, used versus unused conditions, unsupported additions, paraphrases with low lexical overlap, multi-claim sentences, and missing evidence. Direct numerical and negation reversals are detected as unsupported. A used/unused mismatch is also detected when the surrounding wording overlaps. Different shipping tiers, missing facts, and paraphrases without lexical support remain uncertain instead of being guessed false or true. Independent clauses after common conjunctions are split so an unsupported addition does not get hidden inside a supported compound sentence.

Known failure modes remain: numeric extraction does not normalize units or reliably associate each value with its semantic role; a sentence with multiple numbers could produce an incorrect conflict. Negation and condition rules are word-based, so complex scope such as "not only" or conditions in separate clauses can confuse them. The conjunction splitter recognizes common subjects rather than performing grammatical parsing; unseen sentence shapes may remain combined or split incorrectly. These are disclosed limits rather than solved general language understanding.

## Interview preparation

Be ready to explain why lexical overlap is only evidence retrieval, why absence of evidence maps to UNCERTAIN, and why the confidence value is not a probability. A useful next step would be a labeled evaluation set with per-verdict precision and recall before changing thresholds or adding an NLI model.

## Example report

```text
GROUNDING VERIFICATION REPORT

Claim 1: Refunds are processed within 15 business days after approval.
Verdict: UNSUPPORTED
Evidence: Refunds are processed within 5 business days after approval.
Explanation: The claim and reference give different numerical values.
```
