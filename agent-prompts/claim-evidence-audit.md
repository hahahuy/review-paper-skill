# Subagent Prompt: Claim-Evidence Audit

Use this prompt when dispatching a `worker` subagent to verify that every non-trivial claim in the paper has evidence somewhere — a citation, a measurement, a figure, a table, or an explicit "we leave to future work" caveat.

## Task Template

```
Goal: Audit every non-trivial claim for evidence. A claim is non-trivial if it asserts a fact, a comparison, a novelty, a result, a property, or a recommendation. Casual transitions and motivational framing are out of scope.

Context:
- Paper sections directory: {PAPER_SECTIONS_DIR}

What constitutes evidence (acceptable):
- A bibliography citation \cite{key}
- A measurement reported in this paper's Evaluation section
- A figure or table in this paper
- An equation derivation in this paper
- An explicit statement that the claim is unverified ("we hypothesize", "we leave to future work")

What constitutes a claim that needs evidence:
- "X is faster/cheaper/more accurate than Y" (comparison)
- "We are the first to ..." (novelty)
- "X% of practitioners do Y" (statistic)
- "X scales linearly" (property)
- "X always preserves Y" (universal)
- "Existing approaches do X" (claim about prior work)

What to check:
1. Every claim of comparison, statistic, novelty, scaling property, or property-preservation is backed by one of the four evidence types above.
2. No claim is supported only by a self-citation that is itself unverified.
3. Every citation actually supports the surrounding claim (not just adjacent topic).
4. Every "we will show that..." promise in the introduction is delivered by a section reference or a clearly identifiable result.
5. Every "Section/Figure/Table N" reference resolves to a real numbered object in the paper.

Do NOT modify any files. Read-only review.

Output format (markdown):

## Claim-Evidence Audit

### Unsupported claims
For each: file:line, the claim verbatim, what evidence is missing, severity, suggested fix (cite X, add measurement, soften wording, move to future work).

### Weak citations (citation does not actually support claim)
For each: file:line, claim, cited paper, why the citation is a stretch.

### Promises made then not kept
For each: introduction file:line promise, where (if anywhere) it was attempted, why it falls short.

### Dead references
- file:line | "Section N", "Figure N", "Table N" | does not exist

End with: total findings, severity distribution.
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}`

## Severity Mapping

- Unsupported novelty claim ("first to do X") with no scope-bounding → **HIGH**
- Comparison claim with no measurement and no citation → **HIGH**
- Promise made in §1 not delivered anywhere → **CRITICAL** if abstract repeats it, else **HIGH**
- Citation that does not actually support the claim → **HIGH**
- Dead reference to a non-existent figure/table → **CRITICAL**
- Weak supporting evidence (citation tangential) → **MEDIUM**
