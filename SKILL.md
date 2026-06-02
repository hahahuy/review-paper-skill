---
name: review-paper
description: Use when auditing a research paper draft (LaTeX or markdown) before submission, reconciling claims across long-form technical document sections, verifying paper numbers against benchmark artifacts (CSV/JSON), or running a multi-lens severity-ranked review with parallel subagents. Targets common pre-submission failures: stale numbers, citation typos, undefined refs, dry-run vs live discrepancies, orphan claims, unmeasured framework comparisons.
disable-model-invocation: true
---

# Review Paper

Multi-pass, severity-ranked pre-submission audit pipeline for research papers. Orchestrates parallel subagent reviews and mechanical scripts, rolls findings into a single triage report, then walks the author through a fix loop ending in a clean build.

## When to Use

- Paper draft is written, submission is near
- Numbers may have drifted between sections during edits
- Citations were added incrementally and may have typos or duplicates
- Benchmark artifacts (CSV/JSON) exist and must match paper text
- Venue has specific pre-submission requirements (blind review, page limit, supplementary)

**Don't use for:** drafting (use `paper-writing`), simulating reviewer voice (use `peer-review`), or verifying repo reproducibility independent of a paper draft (use `paper-code-audit`).

## Inputs

- Paper directory (containing `paper.tex` or equivalent + `sections/*.tex` + `references.bib`)
- Optional: benchmark artifacts directory (JSON/CSV measurement outputs)
- Optional: target venue (J.UCS, NeurIPS, arXiv, etc.) for the pre-submission checklist
- Optional: list of recent edits or claims at risk

## Workflow

### 1. Identify Scope
Confirm paper path, locate every section file, find `references.bib`, locate benchmark artifacts if any. Build a section-by-section index.

### 2. General Passes (orchestrator)
Read every section once. Note the section list, declared contributions, abstract claims, and any explicit "we do NOT claim" statements.

### 3. Parallel Subagent Reviews
Dispatch six `worker` subagents in parallel, one per lens, using the prompts in `agent-prompts/`:

| Lens | Prompt File | What It Catches |
|------|-------------|-----------------|
| Narrative consistency | `narrative-consistency.md` | Intro vs conclusion drift, abstract over-claim |
| Numerical reconciliation | `numerical-audit.md` | Same number disagrees across sections |
| Citation audit | `citation-audit.md` | Cite-key typos, undefined refs, duplicates |
| Code-paper consistency | `code-paper-consistency.md` | Paper text vs benchmark JSON/CSV |
| Claim-evidence support | `claim-evidence-audit.md` | Orphan claims, missing tables/figures |
| Limitations honesty | `limitations-honesty.md` | Dry-run vs live, RQ status, scope creep |

Each subagent returns a structured finding list with severity per item.

### 4. Mechanical Scripts
Run in parallel with the subagents:
- `scripts/latex-build-check.sh <paper-dir>` - clean 3-pass build, undefined refs, page count
- `scripts/bibtex-validate.py <paper-dir>` - cite-key typos, unused entries, duplicate labels
- `scripts/numerical-extract.py <sections-dir>` - extract every number for human reconciliation

### 5. Severity Triage
Roll all findings into one report per `report-template.md` and the criteria in `severity-rubric.md`:
- **CRITICAL** - claim contradicts measured data, build broken, undefined cite
- **HIGH** - numerical inconsistency across sections, unsupported framework claim
- **MEDIUM** - citation venue wrong, narrative drift, weak limitations
- **LOW** - style nits, optional polish

### 6. Fix Loop
Present items in CRITICAL → HIGH → MEDIUM → LOW order. For each, propose a fix and apply it on user approval. After every CRITICAL or HIGH fix, re-run the relevant mechanical script.

### 7. Pre-Submission Gate
Walk through `checklists/pre-submission.md` for the target venue. Final clean build. Emit a ready-to-submit artifact list (PDF + page count + supplementary).

## Output

A single audit report at `outputs/review-{paper-slug}-{date}.md` plus the per-lens subagent reports.

## Prerequisites

- LaTeX toolchain (`lualatex` or `pdflatex`)
- `bibtex` or `biber`
- `pdfinfo` (poppler-utils) for page count
- Python 3 (stdlib only)
- `worker` custom droid available

## Common Mistakes

- **Skipping mechanical scripts** because subagents "should catch it" - subagents miss undefined cite-keys regularly; the script is deterministic.
- **Fixing LOW before CRITICAL** - the build can stay broken while you polish style. Always triage by severity.
- **Trusting paper text over benchmark artifacts** - when they disagree, the artifact wins; update the paper, not the JSON.
- **Running all six subagents on the same content twice** - each lens is independent; one pass per lens is enough.
