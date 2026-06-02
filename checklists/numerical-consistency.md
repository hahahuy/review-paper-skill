# Numerical Consistency Checklist

A single physical quantity should be reported with the same value everywhere it appears. This checklist captures the patterns where numbers drift across sections.

## Patterns to Catch

### 1. The Same Metric, Two Numbers

A token count, percentage, or sample size that appears in §1 and §6 with different values.

**Example failure (real, from ASCP review):**
- §5 schema reference: "47 tokens"
- §7 schema reference: "51 tokens"

**How to detect:**
- Run `scripts/numerical-extract.py` to dump every numeric mention with its section.
- Group by metric name; flag groups where unique values > 1.

### 2. Rounded vs Unrounded

A computed percentage rounded inconsistently.

**Example:**
- Abstract: "98.97% accuracy"
- Conclusion: "99% accuracy" 
- Table: "96/97 = 98.97%"

**How to detect:** numerical-extract output groups all percentages within ±0.5%; flag groups with rounding mismatches.

### 3. Stale Number After Edit

A number changed in one section after a benchmark rerun, but earlier mentions were missed.

**Example:** the schema bundle measured 4,413 tokens; an old draft says 2,472 in the introduction.

**How to detect:** cross-check every number against the benchmark JSON/CSV file. If JSON says 4413 and any section says 2472, that section is stale.

### 4. Sample Size Drift

`N=10` in one mention, `N=100` in another, when both refer to the same experiment.

**How to detect:** grep for `N\s*=\s*\d+` and `N\s*=\s*\{?\d+\}?` across sections.

### 5. Computed Total Wrong

A percentage that does not match the underlying counts.

**Example:** "96 of 100 prompts = 96.0%"  ✅
**Bad:** "96 of 100 prompts = 99.0%" — does the math compute?

**How to detect:** for every "X of Y = Z%" pattern, verify `100 * X / Y ≈ Z`.

### 6. Token Counts Without Tokenizer

A token count cited without specifying which tokenizer (cl100k vs Anthropic vs sentencepiece). Different tokenizers yield different numbers for the same text.

**How to detect:** every absolute token count in the paper should be paired with a stated tokenizer somewhere in the methods or limitations section.

### 7. Off-by-Section Reference

"Section 5.2 shows..." but Section 5.2 actually shows something else.

**How to detect:** for every `\ref{}` or numbered reference, confirm the target section title matches the surrounding sentence.

## Reconciliation Workflow

1. Run `scripts/numerical-extract.py paper/sections > /tmp/numbers.tsv`.
2. Sort by metric (column 2). Look for the same metric in 2+ rows with different values.
3. For each disagreement, identify the source-of-truth (benchmark JSON/CSV preferred, then §6 measurement table, then §1 claim).
4. Update the divergent occurrences to match the source-of-truth.
5. Re-run the script; confirm no remaining group has unique values > 1.

## When Numbers Legitimately Differ

Sometimes the same quantity appears with different values for valid reasons:
- Same metric, different sample (e.g. dry-run vs live tokenizer).
- Same metric, different cohort (turn 5 vs turn 10 overhead).
- Same metric, different rounding convention used in two papers being compared.

In these cases, the paper text must label each occurrence so the difference is intentional and clear. If the labels are absent, that is itself a HIGH finding even if the numbers are individually correct.
