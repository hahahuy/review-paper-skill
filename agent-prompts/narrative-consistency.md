# Subagent Prompt: Narrative Consistency Review

Use this prompt when dispatching a `worker` subagent to audit narrative consistency.

## Task Template

```
Goal: Narrative-coherence review of a research paper. Verify that the abstract, introduction, body sections, and conclusion tell a consistent story without contradictions or orphan claims.

Context: read every section file under {PAPER_SECTIONS_DIR} in order. Standard order if not specified: abstract_body.tex, introduction.tex, related_work.tex, background.tex, {method-sections}, evaluation.tex, limitations.tex, conclusion.tex.

What to check:
1. Are the contributions listed in the introduction the same as those summarized in the conclusion (same wording, same count, same scope)?
2. Does the abstract claim anything the body does not deliver?
3. Does each section reference the right neighboring sections (e.g. "see Section 5" actually points at the intended section)?
4. Are there orphan claims (introduction promises something later sections never deliver)?
5. Does the limitations section honestly reflect what was actually measured (live vs dry-run, RQ status, scope)?
6. Are framework / baseline claims properly bounded?
7. Does language around "first ...", "novel ...", or other novelty claims match the actual experimental scope?
8. Does the abstract sentence count or word count match the venue limit (if {VENUE_LIMIT} is provided)?

Do NOT modify any files. Read-only review.

Output format (markdown):

## Narrative Consistency Review

### Strong points
- (1-3 bullets, what works well)

### Inconsistencies found
For each: location_a vs location_b, what each says, why they conflict, suggested resolution. Use file:line where possible.

### Orphan claims
- [section, claim, what is missing, severity]

### Suggested rewrites (high-leverage only)
- (1-3 sentences each, optional)

End with a one-line verdict: SHIP / MINOR_FIXES / MAJOR_REWORK.
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}` - absolute path to the section files directory
- `{VENUE_LIMIT}` - optional, e.g. "abstract <= 250 words"

## Severity Mapping

When the orchestrator merges this report into the master audit:
- "Inconsistencies found" entries that contradict measurements → CRITICAL
- "Inconsistencies found" entries that contradict between sections only → HIGH
- "Orphan claims" → HIGH
- "Suggested rewrites" → MEDIUM
