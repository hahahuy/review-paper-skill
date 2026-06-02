# Pre-Submission Checklist

Run this checklist after the audit fix-loop is complete and before producing the final PDF. Mark each row PASS / FAIL / N/A.

## Venue Configuration

| Item | Value | Status |
|------|-------|--------|
| Target venue | | |
| Submission portal URL | | |
| Submission deadline | | |
| Page limit (incl. references / appendix) | | |
| Word/character limit on abstract | | |
| Anonymous (blind) or open review | | |
| Simultaneous arXiv preprint allowed | | |
| LaTeX template / class file required | | |
| Citation style required | | |
| Acknowledgements section permitted | | |
| Supplementary material accepted | | |

## Anonymity (if blind review)

- [ ] Author names removed from title block
- [ ] Affiliations removed
- [ ] Acknowledgements section omitted (or anonymized)
- [ ] Self-citations not phrased as "our prior work"
- [ ] PDF metadata (`pdfinfo paper.pdf`) does not leak author identity
- [ ] Repository URL anonymized or redirected
- [ ] No identifying paths in figure/code captions

## Build Health

- [ ] Clean 3-pass build (no `! ` errors)
- [ ] No "undefined cite" warnings
- [ ] No "undefined reference" warnings
- [ ] No "duplicate label" warnings
- [ ] No "Citation ... undefined" warnings in `.log`
- [ ] No `Overfull \hbox` greater than 10 pt
- [ ] Final page count within venue limit
- [ ] Final PDF generated with the venue-required engine (`lualatex` / `pdflatex` / `xelatex`)

## Content Sanity

- [ ] Abstract numbers all appear in the body
- [ ] Every contribution claimed in §1 is delivered in a later section
- [ ] Conclusion summary matches introduction promises
- [ ] All figures and tables referenced in text exist
- [ ] All `\cite{}` keys resolve in `references.bib`
- [ ] No orphan bib entries (bib has no entry not cited)
- [ ] Limitations section honestly reports dry-run vs live, RQ status, scope

## Numerical Lock

- [ ] Each headline number is the same in abstract, body, and conclusion
- [ ] Percentages match underlying counts (no "98.93%" vs "98.97%" drift)
- [ ] Sample sizes (`N = ...`) consistent across mentions
- [ ] Tables in body match the source CSV/JSON measurement files
- [ ] No "TBD" or "TODO" markers remaining

## Supplementary Material

- [ ] Supplementary archive enumerated with paths
- [ ] CSV/JSON benchmark artifacts include README explaining columns
- [ ] Reproduction instructions point at fixed commits/tags
- [ ] License files included for any third-party assets

## Submission Artifact List

Produce this list at the end:

```
paper.pdf                   ({page count} pages, lualatex)
paper.tex + sections/*.tex
references.bib
figures/                    ({N} files)
supplementary/
  benchmarks/runs/*.csv
  benchmarks/runs/*.json
  README.md                 (column dictionary, reproduction commands)
```

## Final Author Confirm

- [ ] Read the entire PDF top-to-bottom one last time
- [ ] Spot-check every cross-reference clicks to the right target
- [ ] Confirm the PDF opens cleanly in a fresh viewer (no broken fonts)
- [ ] Confirm the bibliography prints from page 1 without errors
- [ ] Confirm the venue's exact submission filenames/format are produced
