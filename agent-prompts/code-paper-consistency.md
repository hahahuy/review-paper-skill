# Subagent Prompt: Code-Paper Consistency

Use this prompt when dispatching a `worker` subagent to verify the paper's quantitative claims against the underlying benchmark artifacts (CSV/JSON) and code.

## Task Template

```
Goal: Verify that every numerical claim in the paper that comes from a measurement is consistent with the underlying benchmark artifact (CSV, JSON, log file). When the paper and the artifact disagree, the artifact wins.

Context:
- Paper sections directory: {PAPER_SECTIONS_DIR}
- Benchmark code directory: {CODE_DIR} (optional, e.g. /repo/benchmarks/)
- Benchmark artifacts directory: {ARTIFACTS_DIR} (e.g. /repo/benchmarks/runs/)
- Manifest of artifact-to-claim mapping: {MANIFEST} (optional; if absent, derive from filenames + section headings)

What to check:
1. For every section that references a measurement (e.g. "we measured 4,413 tokens", "96/100 = 96.0%", "127 tokens per delta"), find the originating artifact and verify the number agrees.
2. If a claim is derived (e.g. a percentage from two raw counts), recompute it from the artifact.
3. Check that the artifact filename or path mentioned in the paper exists at {ARTIFACTS_DIR}.
4. Check that the code function or class mentioned in an implementation subsection exists at {CODE_DIR}, with the same signature described in prose.
5. Flag any claim whose artifact you cannot locate; this is itself a finding.
6. Check that aggregate counts in tables match the row counts in the corresponding CSV.
7. Check that any "supplementary CSV" referenced in the paper exists and is readable.

Do NOT modify any files. Read-only review.

Output format (markdown):

## Code-Paper Consistency

### Verified claims
- [ section : claim : artifact path : status PASS ] (one line per verified claim)

### Disagreements
For each: section file:line, paper says X, artifact at {path} says Y, recompute commands or evidence, suggested resolution.

### Untraceable claims
For each: section file:line, claim, why no artifact could be located.

### Code-prose mismatches
For each: section, prose description of the API, actual code signature at {file:line}, suggested fix.

### Missing artifacts
- [ artifact path mentioned in paper : exists or not ]

End with: total findings, severity distribution.
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}`
- `{CODE_DIR}` - optional path to source code
- `{ARTIFACTS_DIR}` - path to CSV/JSON benchmark outputs
- `{MANIFEST}` - optional, a TSV mapping section claim → artifact file

## Severity Mapping

- Paper number contradicts artifact → **CRITICAL**
- Untraceable claim → **HIGH** (can't verify; may be made up)
- Code-prose mismatch (wrong function name or signature) → **HIGH**
- Missing referenced artifact file → **HIGH**
- Aggregate count off by one → **CRITICAL** (math error)

## Note on Trust

When in doubt, the artifact wins. The paper text was edited; the JSON was emitted by code. If they disagree, fix the paper, not the JSON. Exception: if the artifact itself looks corrupted (duplicate rows, malformed JSON), flag that as a separate CRITICAL finding so the user can re-run the benchmark.
