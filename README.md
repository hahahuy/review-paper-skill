# review-paper

A reusable [Factory](https://factory.ai) skill that runs a multi-pass, severity-ranked pre-submission audit of a research paper draft.

It orchestrates parallel subagent reviews (narrative, numerical, citation, code-paper, claim-evidence, limitations-honesty) and mechanical scripts (LaTeX build check, bibtex validation, number extraction) into one consolidated CRITICAL/HIGH/MEDIUM/LOW audit report, then walks the author through a fix loop ending in a clean build.

## What this catches

Distilled from real pre-submission failures on a multi-section LaTeX paper:

- Stale numbers across sections (e.g. "47 tokens" in §5, "51 tokens" in §7)
- Cite-key typos (`\cite{lmlingua}` when the bib has `llmlingua`)
- Duplicate `\label{}` definitions silently breaking cross-references
- Undefined `\cite{}` and `\ref{}` after edits
- Dry-run measurements presented as live API results
- Unmeasured framework claims that crept back in after removal
- Math errors in computed percentages
- Conclusion that contradicts Limitations
- Orphan promises in the introduction never delivered later
- Build warnings that block submission (`Citation undefined`, `multiply defined`, etc.)

## Install

This is a **Factory skill**. To use it, drop the `review-paper/` directory into your Factory skills directory:

```bash
# personal skill (private to your machine)
git clone https://github.com/hahahuy/review-paper-skill.git ~/.factory/skills/review-paper

# project skill (shared with teammates via git)
git clone https://github.com/hahahuy/review-paper-skill.git .factory/skills/review-paper
```

Once installed, run `/skills` inside Factory to confirm it shows up.

## Use

Invoke from a Factory session:

```
review-paper /path/to/paper-dir
```

Optional arguments the skill will infer from prompts:

- benchmark artifacts directory (CSV/JSON ground truth)
- target venue (J.UCS, NeurIPS, arXiv, …) for the pre-submission checklist
- author caveats list

## Structure

```
review-paper/
  SKILL.md                       # main workflow
  severity-rubric.md             # CRITICAL/HIGH/MEDIUM/LOW criteria
  report-template.md             # output format for the audit report
  checklists/
    pre-submission.md            # blind/open, page limit, supplementary
    numerical-consistency.md     # cross-section reconciliation patterns
    build-verification.md        # 3-pass LaTeX, page count, undefined refs
  agent-prompts/
    narrative-consistency.md     # intro-vs-conclusion alignment
    numerical-audit.md           # cross-section number reconciliation
    citation-audit.md            # cite-key typos, undefined refs, duplicates
    code-paper-consistency.md    # paper text vs benchmark JSON/CSV
    claim-evidence-audit.md      # orphan claims, missing tables/figures
    limitations-honesty.md       # dry-run vs live, RQ status
  scripts/
    latex-build-check.sh         # clean 3-pass build, undefined refs, page count
    bibtex-validate.py           # cite-key typos, orphans, duplicate labels
    numerical-extract.py         # pull every number from sections for triage
```

## Workflow (high level)

```
1. Identify scope          (paper dir, sections, bib, artifacts, venue)
2. General passes          (orchestrator reads every section once)
3. Parallel subagents      (six lenses in parallel)
4. Mechanical scripts      (build check, bib validate, number extract)
5. Severity triage         (single CRIT/HIGH/MED/LOW report)
6. Fix loop                (apply fixes in priority order)
7. Pre-submission gate     (final clean build + checklist)
```

## Standalone scripts

The three scripts in `scripts/` are runnable on their own without Factory:

```bash
# Validate bibliography against \cite{} usage
./scripts/bibtex-validate.py /path/to/paper

# Clean 3-pass LaTeX build with warning summary
./scripts/latex-build-check.sh /path/to/paper lualatex

# Extract every number from a sections directory for cross-checking
./scripts/numerical-extract.py /path/to/paper/sections
```

`bibtex-validate.py` exits non-zero on undefined cites, likely typos, or duplicate labels.
`latex-build-check.sh` exits non-zero on compiler error, undefined refs, duplicate labels, or page-limit overrun (set `PAGE_LIMIT=N`).
`numerical-extract.py` emits a TSV of every percent / token count / `N=` mention with file, line, and surrounding context.

## Prerequisites

- LaTeX toolchain (`lualatex` or `pdflatex`)
- `bibtex` (or `biber`) for citation validation (only needed for the build script)
- `pdfinfo` (poppler-utils) for page count
- Python 3 (stdlib only)
- Factory CLI with the `worker` custom droid (only when invoked as a skill)

## Differentiation from other workflow skills

| Skill | Role |
|-------|------|
| `paper-writing` | Produces a draft from research findings |
| `peer-review` | Simulates reviewer voice (external perspective) |
| `paper-code-audit` | Maps paper claims to repo for reproducibility |
| **`review-paper`** | Author-side pre-submission audit across narrative, numbers, citations, build, and limitations honesty |

## License

MIT. See [LICENSE](LICENSE).

## Contributing

Issues and PRs welcome. The skill is intentionally paper-agnostic; if you find a class of pre-submission failure not yet covered, open an issue with a reproducible example.
