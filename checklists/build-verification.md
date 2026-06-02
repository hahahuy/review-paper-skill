# Build Verification Checklist

A research paper is "built clean" only when:
1. The compiler runs three full passes without errors.
2. No undefined references or citations remain.
3. No duplicate labels exist.
4. The page count is within venue limit.
5. Output PDF opens cleanly.

Use this checklist after every CRITICAL/HIGH fix and as the last gate before submission.

## Compiler Choice

| Engine | When to Use |
|--------|-------------|
| `lualatex` | Default. Required for `fontspec`, `unicode-math`, `microtype` with non-CM fonts. |
| `pdflatex` | If venue template forbids non-Type1 fonts or requires legacy class files. |
| `xelatex` | Rare; only if the venue requires it or non-Latin scripts are needed. |
| `latexmk` | Wrapper that auto-runs the right number of passes. Acceptable substitute for the manual 3-pass below. |

## Three-Pass Manual Build

```bash
cd /path/to/paper
rm -f *.aux *.bbl *.blg *.log *.out *.toc *.lof *.lot
lualatex -interaction=nonstopmode paper.tex
bibtex paper        # only if using BibTeX (skip if using \begin{thebibliography} inline)
lualatex -interaction=nonstopmode paper.tex
lualatex -interaction=nonstopmode paper.tex
```

The third pass exists to resolve forward references (table-of-contents, page numbers in `\ref{}`).

## Warnings That Block Submission

| Pattern | Severity | Action |
|---------|----------|--------|
| `! Undefined control sequence` | CRITICAL | A macro is missing - fix before any other work |
| `LaTeX Error: ...` | CRITICAL | Build is broken |
| `Citation '...' on page N undefined` | CRITICAL | Bib key is wrong or missing - run bibtex-validate |
| `Reference '...' on page N undefined` | CRITICAL | Label was removed or never defined |
| `Label '...' multiply defined` | CRITICAL | Two `\label{}` for the same name |
| `Overfull \hbox (... too wide)` > 10pt | HIGH | Text spills beyond margin; fix line-break |
| `Underfull \vbox` | LOW | Page break too loose; usually safe to ignore |
| `Font shape '...' undefined` | LOW | Font fallback used; ignore unless venue requires exact font |

## Grep Recipes

```bash
# All errors
grep -E '^! ' paper.log | head

# Undefined references and citations
grep -E "(Citation|Reference) .* undefined" paper.log | head

# Duplicate labels
grep "multiply defined" paper.log | head

# Overfull hbox warnings, sorted by overflow
grep "Overfull \\\\hbox" paper.log | head

# Page count
pdfinfo paper.pdf | grep -E "^Pages|^File size"
```

## Final Gate

The paper is ready to submit only when **all** of the following are true:

- [ ] Three-pass build exits with code 0
- [ ] `grep -E "^! " paper.log` returns nothing
- [ ] `grep -E "(Citation|Reference).*undefined" paper.log` returns nothing
- [ ] `grep "multiply defined" paper.log` returns nothing
- [ ] Page count from `pdfinfo` is within venue limit
- [ ] PDF opens in at least two viewers (system default + browser) without warnings

## Automating This

Use `scripts/latex-build-check.sh <paper-dir>` which performs the rm/3-pass/grep/page-count steps and exits non-zero if any blocking warning is found.
