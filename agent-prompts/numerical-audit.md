# Subagent Prompt: Numerical Audit

Use this prompt when dispatching a `worker` subagent to audit numerical consistency across sections.

## Task Template

```
Goal: Audit every numerical claim in a research paper for cross-section consistency. The same physical quantity must be reported with the same value everywhere it appears.

Context:
- Paper sections directory: {PAPER_SECTIONS_DIR}
- Pre-extracted number table (TSV from numerical-extract.py): {NUMBERS_TSV} (optional but preferred)
- Benchmark artifacts directory (CSV/JSON ground truth): {BENCHMARK_DIR} (optional)

What to check:
1. For every percentage, token count, sample size N, or other measurement appearing in multiple sections, verify all occurrences agree.
2. For every "X of Y = Z%" pattern, verify the math: 100 * X / Y must round to Z.
3. For every absolute token count, verify the tokenizer is named at least once in the paper.
4. For every cross-reference like "Section 5.2 shows...", verify the target section title matches the surrounding sentence.
5. If {BENCHMARK_DIR} is supplied, cross-check headline numbers in the paper against the JSON/CSV ground truth.
6. Flag any "TBD", "TODO", "XXX", or "TODO(name)" markers that escaped into the prose.

Do NOT modify any files. Read-only review.

Output format (markdown):

## Numerical Audit

### Disagreements between sections
For each: metric name, file:line A says X, file:line B says Y, source-of-truth (if known), suggested resolution.

### Math errors
For each: file:line, the "X of Y = Z%" claim, the actual percentage, suggested correction.

### Stale numbers (vs benchmark artifacts)
For each: file:line, paper says X, artifact at {path} says Y, suggested correction.

### Cross-reference mismatches
For each: file:line, "Section N.M" claim, actual title of N.M, suggested resolution.

### Unflagged numbers
For each: file:line, the number, why it has no source.

End with: total findings, severity distribution (CRIT/HIGH/MED/LOW counts).
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}`
- `{NUMBERS_TSV}` - output of `scripts/numerical-extract.py`
- `{BENCHMARK_DIR}` - optional, e.g. `/path/to/benchmarks/runs/`

## Severity Mapping

- Paper number contradicts benchmark artifact → **CRITICAL**
- Math error in computed percentage → **CRITICAL**
- Same metric two values across sections → **HIGH**
- Tokenizer not named anywhere → **HIGH**
- Cross-reference to wrong section → **HIGH**
- TBD/TODO marker in prose → **CRITICAL** if before submission, else **HIGH**
