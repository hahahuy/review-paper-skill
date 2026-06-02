#!/usr/bin/env python3
"""numerical-extract.py - extract every number from a paper's section files.

Usage:
  numerical-extract.py <sections-dir> [--format tsv|md]

Emits one row per number occurrence with: file, line, kind, value, surrounding context.
Useful for cross-section reconciliation: pipe to sort+uniq to find disagreements.

Kinds detected:
  PERCENT     12.3%, 95%, etc.
  TOKENS      "4,413 tokens", "127-token"
  N_EQ        "N=100", "N = 10"
  RATIO       "96 of 100", "96/100"
  COMPARISON  "X% reduction", "X% increase"
  TODO        TBD, TODO, XXX, FIXME

Default output: TSV. With --format md, emits a markdown table.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


PATTERNS = [
    ("PERCENT",    re.compile(r"(?<![A-Za-z0-9])(\d+(?:[.,]\d+)?)\s*\\?%")),
    ("TOKENS",     re.compile(r"(\d{1,3}(?:[,\.]\d{3})*|\d+)[\s~]*-?\s*tokens?", re.IGNORECASE)),
    ("N_EQ",       re.compile(r"\$?N\s*=\s*\\?\{?\s*(\d+)\s*\\?\}?\$?")),
    ("RATIO",      re.compile(r"(\d+)\s*(?:of|/)\s*(\d+)")),
    ("TODO",       re.compile(r"\b(TBD|TODO|FIXME|XXX|TK)\b")),
]

TEX_EXT = {".tex", ".md"}


def extract(path: Path) -> list[tuple[str, int, str, str, str]]:
    rows = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        line = raw.strip()
        if line.startswith("%"):
            continue
        for kind, pat in PATTERNS:
            for m in pat.finditer(line):
                value = m.group(0).strip()
                start = max(0, m.start() - 30)
                end = min(len(line), m.end() + 30)
                context = line[start:end].replace("\t", " ")
                rows.append((str(path.name), lineno, kind, value, context))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sections_dir", type=Path)
    ap.add_argument("--format", choices=("tsv", "md"), default="tsv")
    args = ap.parse_args()

    root = args.sections_dir.resolve()
    if not root.is_dir():
        print(f"error: sections-dir '{root}' not a directory", file=sys.stderr)
        return 1

    files = sorted([p for p in root.rglob("*") if p.suffix in TEX_EXT and p.is_file()])

    all_rows: list[tuple[str, int, str, str, str]] = []
    for f in files:
        all_rows.extend(extract(f))

    if args.format == "tsv":
        print("file\tline\tkind\tvalue\tcontext")
        for r in all_rows:
            print("\t".join(str(x) for x in r))
    else:
        print("| file | line | kind | value | context |")
        print("|------|------|------|-------|---------|")
        for f, ln, kind, val, ctx in all_rows:
            ctx_md = ctx.replace("|", "\\|")
            val_md = val.replace("|", "\\|")
            print(f"| {f} | {ln} | {kind} | `{val_md}` | {ctx_md} |")

    by_value: dict[tuple[str, str], list[str]] = {}
    for f, ln, kind, val, _ in all_rows:
        if kind in ("PERCENT", "TOKENS", "N_EQ"):
            key = (kind, val)
            by_value.setdefault(key, []).append(f"{f}:{ln}")

    suspicious_metrics: dict[str, set[str]] = {}
    for (kind, val), locs in by_value.items():
        if kind in ("TOKENS", "PERCENT") and len(locs) >= 1:
            normalized_val = val.replace(",", "").replace(" ", "").lower()
            suspicious_metrics.setdefault(kind, set()).add(normalized_val)

    print("\n# Summary", file=sys.stderr)
    print(f"files scanned: {len(files)}", file=sys.stderr)
    print(f"numbers found: {len(all_rows)}", file=sys.stderr)
    for kind in ("PERCENT", "TOKENS", "N_EQ", "RATIO", "TODO"):
        n = sum(1 for r in all_rows if r[2] == kind)
        print(f"  {kind}: {n}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
