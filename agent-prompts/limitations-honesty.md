# Subagent Prompt: Limitations Honesty

Use this prompt when dispatching a `worker` subagent to audit the Limitations section against the rest of the paper. The goal is to catch over-claiming and under-disclosure.

## Task Template

```
Goal: Verify that the Limitations section honestly reflects what was actually measured and what was not. Reviewers reading the body must reach the same understanding of scope as a reader who reads only the Limitations section.

Context:
- Paper sections directory: {PAPER_SECTIONS_DIR}
- Limitations file: {LIMITATIONS_FILE} (e.g. limitations.tex)
- Optional: list of known caveats from the author: {AUTHOR_CAVEATS}

What to check:
1. Every measurement type used in the paper is properly characterized in Limitations:
   - Dry-run tokenizer (e.g. tiktoken cl100k_base) vs live API tokenizer
   - Single-trial vs averaged-over-N-trials
   - Sample size N for any accuracy or quality measurement
   - Single tokenizer (cl100k) vs multiple (cl100k + Anthropic + sentencepiece)
2. Every research question listed in §1 has a status reported:
   - "Answered with measurement"
   - "Answered partially with sanity check"
   - "Not answered, future work"
3. Every framework / baseline mentioned in Related Work has its claim type bounded:
   - "Architecturally consistent" vs "measured in our harness"
4. Any "we propose ..." that does not include "we did not measure ..." has its caveat in Limitations.
5. Author caveats from {AUTHOR_CAVEATS} (if provided) are reflected in Limitations.
6. Scope claims ("only single-agent flows", "only one model family") are explicit.
7. The Limitations section is not so long that it becomes a list of nitpicks (this is itself a smell - signals lack of confidence).
8. Conclusion does not contradict Limitations (e.g. "robust on long horizons" in conclusion when Limitations says "tested only to turn 20").

Do NOT modify any files. Read-only review.

Output format (markdown):

## Limitations Honesty

### Missing caveats
For each: what was measured X way in §6, but Limitations does not characterize the X-vs-Y trade-off.

### Conclusion-vs-Limitations contradictions
For each: conclusion file:line says A, limitations file:line says B, why they conflict.

### Scope creep
For each: claim that exceeds the experimental scope (e.g. "for any agent framework" when only one was tested).

### Author caveats not reflected
For each: caveat from {AUTHOR_CAVEATS}, where it should appear, current Limitations text.

### Honest disclosures (positive)
- (1-3 bullets, places where Limitations correctly bounds the work)

End with: total findings, severity distribution.
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}`
- `{LIMITATIONS_FILE}` - typically `sections/limitations.tex`
- `{AUTHOR_CAVEATS}` - optional, free-text list from the author

## Severity Mapping

- Conclusion contradicts Limitations → **CRITICAL**
- Headline result has no caveat in Limitations (e.g. "98% reduction" without "dry-run") → **HIGH**
- RQ status missing from Limitations → **HIGH**
- Scope creep ("any framework" claim) → **HIGH**
- Bibliography of caveats too long, dilutes impact → **MEDIUM** (style)
- Missing optional disclosure → **LOW**
