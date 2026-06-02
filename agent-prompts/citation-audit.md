# Subagent Prompt: Citation Audit

Use this prompt when dispatching a `worker` subagent to audit the bibliography and citations.

## Task Template

```
Goal: Audit every citation and bibliography entry in a research paper for correctness, completeness, and discoverability.

Context:
- Paper sections directory: {PAPER_SECTIONS_DIR}
- Bibliography file: {BIB_FILE} (e.g. references.bib or sections/bibliography.tex)
- Pre-validated bibtex output (from bibtex-validate.py): {BIB_VALIDATION_TSV} (optional)

What to check:
1. Every \cite{key} in section files resolves to an entry in the bibliography. List unresolved keys.
2. Every bibliography entry is cited at least once. List orphan entries.
3. Cite-key spelling mistakes that may parse as undefined (e.g. \cite{lmlingua} when bib has llmlingua, \cite{megap} when bib has metagpt).
4. Each bibliography entry has the correct: author list, year, venue, paper title, and (when applicable) DOI or arXiv ID. Web-search if needed to verify.
5. Self-citations are appropriate and (if blind review) not phrased as "our prior work" in a way that breaks anonymity.
6. Inline citation style matches venue requirements (numeric vs author-year, parenthesized vs bracketed).
7. Duplicate entries (same paper cited under two keys).
8. Entries with missing required fields for their type (e.g. @inproceedings missing booktitle).

Do NOT modify any files. Read-only review.

Output format (markdown):

## Citation Audit

### Undefined cite-keys
For each: file:line, \cite{key}, candidate matches in bib (top 3 by edit distance), suggested fix.

### Orphan bib entries
- key | first author | year | venue (one row each)

### Cite-key typos
For each: actual cite-key in source, intended bib key, evidence.

### Bibliography metadata errors
For each: bib key, field, current value, correct value (with web source if used).

### Style mismatches
For each: file:line, current style, expected venue style.

### Duplicate bib entries
- key_a, key_b, what they share

### Missing required fields
- key, type (@inproceedings/@article/etc), missing field

End with: total findings, severity distribution.
```

## Variables to Substitute

- `{PAPER_SECTIONS_DIR}`
- `{BIB_FILE}` - typically `references.bib` or `sections/bibliography.tex`
- `{BIB_VALIDATION_TSV}` - optional, output of `scripts/bibtex-validate.py`

## Severity Mapping

- Undefined cite-key → **CRITICAL** (build will warn or break)
- Cite-key typo → **CRITICAL**
- Wrong venue/year on a key cited paper → **HIGH**
- Orphan entry → **MEDIUM**
- Style mismatch → **MEDIUM** unless venue rejects on it (then HIGH)
- Missing optional field → **LOW**
