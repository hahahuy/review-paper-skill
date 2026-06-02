# Audit Report Template

Use this exact structure for the consolidated audit report. One file per audit run, saved to `outputs/review-{paper-slug}-{date}.md`.

```markdown
# Paper Review: {Paper Title}

**Audited:** {YYYY-MM-DD HH:MM}
**Paper path:** {/abs/path/to/paper}
**Section files:** {N} ({comma-separated list})
**Target venue:** {J.UCS / NeurIPS / arXiv / ...}
**Build status:** {clean N pages | failing with M warnings}
**Bibliography:** {N entries, M unused, K undefined}

---

## Executive Summary

- Total findings: **{N}** ({C} CRITICAL, {H} HIGH, {M} MEDIUM, {L} LOW)
- Submission readiness: **{ship | minor fixes | major rework}**
- Blocking items: {one-line list of CRITICAL findings or "none"}

---

## CRITICAL

### C1. {short title}
- **Lens:** {narrative | numerical | citation | code-paper | claim-evidence | limitations | mechanical}
- **Location:** {file:line or section reference}
- **What is wrong:** {one paragraph}
- **Evidence:** {quoted text + source-of-truth}
- **Suggested fix:** {one sentence; if non-trivial, attach a patch}
- **Verification after fix:** {command or manual check}

### C2. ...

---

## HIGH

### H1. {short title}
{same fields as CRITICAL}

---

## MEDIUM

### M1. {short title}
{abbreviated: lens, location, what, fix}

---

## LOW

### L1. {one line per finding is acceptable}

---

## Per-Lens Subagent Reports

Links to the detailed subagent reports:
- Narrative consistency: `outputs/review-{slug}-{date}/narrative.md`
- Numerical audit: `outputs/review-{slug}-{date}/numerical.md`
- Citation audit: `outputs/review-{slug}-{date}/citation.md`
- Code-paper consistency: `outputs/review-{slug}-{date}/code-paper.md`
- Claim-evidence audit: `outputs/review-{slug}-{date}/claim-evidence.md`
- Limitations honesty: `outputs/review-{slug}-{date}/limitations.md`

## Mechanical Script Outputs

- LaTeX build log: `outputs/review-{slug}-{date}/build.log`
- Bibtex validation: `outputs/review-{slug}-{date}/bib.txt`
- Number extraction: `outputs/review-{slug}-{date}/numbers.tsv`

## Pre-Submission Checklist Status

{table copied from pre-submission.md with PASS/FAIL/N/A per row}

---

## Recommended Fix Order

1. {C1 short title}
2. {C2 short title}
3. {H1 short title}
...

## Notes for Author

{Free-form: trade-offs, deferred items, items the author should re-check after experiments rerun, etc.}
```

## Notes on Style

- Quote evidence verbatim. Paraphrasing loses the bug.
- Pin every finding to a file:line or `\section{...}` ref. "Somewhere in §6" is not actionable.
- A suggested fix should be one sentence; longer fixes go in an attached patch file.
- Do not collapse multiple distinct issues into one finding. One issue, one finding.
- If a finding is uncertain, mark it `[UNCERTAIN]` in the title and explain what would resolve the doubt.
