# Severity Rubric

Use these criteria to assign severity per finding. When in doubt, escalate one level.

## CRITICAL

**Definition:** the paper as currently written is wrong, broken, or makes a claim that is provably false. Submission with this finding unresolved would cause desk-reject or post-publication retraction.

**Examples:**
- A claim contradicts the measured data in a benchmark artifact.
- The paper compiles but emits an "Undefined cite" or "Undefined reference" warning.
- An equation is wrong (sign error, mismatched dimensions).
- A number reported in the abstract does not appear anywhere in the body.
- The paper claims a result for "live API" but all measurements are dry-run.
- A "we did NOT claim X" earlier in the spec was violated by later text.
- A duplicate `\label{}` is silently breaking cross-references.
- A figure or table referenced in text does not exist.

**Action:** must be fixed before any other work proceeds.

## HIGH

**Definition:** factually correct but inconsistent, weakly supported, or likely to draw a hostile reviewer. Submission would not desk-reject but would invite a major-revision request.

**Examples:**
- The same metric is reported as different numbers in two sections (e.g. 47 in §5 and 51 in §7).
- A framework comparison ("AutoGen 66% overhead") was never measured by us, just cited.
- A novelty claim ("first to do X") is not bounded by the actual experimental scope.
- The Limitations section omits a known caveat (dry-run tokenizer drift, RQ not yet answered).
- A result is reported without confidence or sample size where one is needed.
- A cited paper's venue or year is wrong.
- The contributions in the introduction do not match the contributions in the conclusion.
- A benchmark CSV has duplicate or corrupt rows that the paper text does not acknowledge.

**Action:** must be fixed before submission. Fix before MEDIUM/LOW.

## MEDIUM

**Definition:** stylistic or framing issue that hurts the paper but does not change a result. A reviewer would note it as a minor revision.

**Examples:**
- A claim could be sharpened ("we propose" → "we adapt distributed-systems primitives to").
- A subsection is in the wrong section (e.g. a method belongs in §4 not §3).
- A figure caption does not stand alone.
- A long paragraph would benefit from a bullet list.
- The abstract is over the venue's word limit.
- A bib entry is verbose where a shorter form would do.
- A comment in the LaTeX source contradicts the rendered text.

**Action:** fix in the same pass after CRITICAL and HIGH are clean.

## LOW

**Definition:** style nit, optional polish, or future work suggestion. Has no bearing on correctness or acceptance.

**Examples:**
- Inconsistent capitalization of a term (e.g. "Schema Reference" vs "schema reference").
- Hyphenation choices ("multi-turn" vs "multiturn").
- A stray space or extra blank line.
- A `\textbf{...}` could be `\emph{...}`.
- A bib entry is missing a DOI.
- A LaTeX warning that does not affect output (font shape fallback).

**Action:** address only if time permits. Do not block submission on these.

## Edge Cases

- A finding that touches two severities: pick the higher one.
- A finding that is correct but the user disagrees: defer to the user; record the disagreement in the report.
- A "missing measurement" (e.g. RQ2 never answered): that is HIGH if the paper claims to answer it, CRITICAL if the abstract claims to answer it, MEDIUM if it is correctly listed under Future Work.
- A finding that requires running new experiments: flag it as HIGH and report it; do not run experiments inside the audit.
