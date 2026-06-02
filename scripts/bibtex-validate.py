#!/usr/bin/env python3
"""bibtex-validate.py - audit bibliography against \\cite{} usage.

Usage:
  bibtex-validate.py <paper-dir> [bib-file]

Detects:
  - cite-keys used in source but missing from bib (UNDEFINED)
  - bib entries never cited (ORPHAN)
  - cite-keys whose closest bib match differs by 1-3 chars (LIKELY-TYPO)
  - duplicate \\label{} definitions across section files (DUPLICATE-LABEL)

If <bib-file> is omitted, the script searches for any *.bib file under
<paper-dir>, then any sections/bibliography.tex.

Output: TSV-formatted to stdout, one row per finding.
Exit code: 0 if no UNDEFINED or LIKELY-TYPO or DUPLICATE-LABEL findings, else 2.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path


CITE_RE = re.compile(r"\\cite[a-zA-Z]*\{([^}]+)\}")
LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
BIB_KEY_RE = re.compile(r"^@\w+\s*\{\s*([^,\s]+)", re.MULTILINE)
JUCS_KEY_RE = re.compile(r"\\bibitem\{([^}]+)\}")


def find_files(root: Path, ext: str) -> list[Path]:
    return sorted([p for p in root.rglob(f"*{ext}") if not any(seg.startswith(".") for seg in p.parts)])


def find_bib(paper_dir: Path) -> Path | None:
    bibs = find_files(paper_dir, ".bib")
    if bibs:
        return bibs[0]
    bib_tex = paper_dir / "sections" / "bibliography.tex"
    if bib_tex.exists():
        return bib_tex
    return None


def parse_bib_keys(bib_path: Path) -> set[str]:
    text = bib_path.read_text(encoding="utf-8", errors="replace")
    keys = set(BIB_KEY_RE.findall(text))
    keys.update(JUCS_KEY_RE.findall(text))
    return keys


def collect_cites(paper_dir: Path) -> dict[str, list[tuple[Path, int]]]:
    cites: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for tex in find_files(paper_dir, ".tex"):
        for lineno, line in enumerate(tex.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            for m in CITE_RE.finditer(line):
                for key in [k.strip() for k in m.group(1).split(",")]:
                    cites[key].append((tex, lineno))
    return cites


def collect_labels(paper_dir: Path) -> dict[str, list[tuple[Path, int]]]:
    labels: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for tex in find_files(paper_dir, ".tex"):
        for lineno, line in enumerate(tex.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            for m in LABEL_RE.finditer(line):
                labels[m.group(1)].append((tex, lineno))
    return labels


def edit_distance(a: str, b: str) -> int:
    if abs(len(a) - len(b)) > 3:
        return 99
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            curr.append(min(curr[-1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paper_dir", type=Path)
    ap.add_argument("bib_file", type=Path, nargs="?")
    ap.add_argument("--no-typos", action="store_true", help="skip likely-typo detection (slow on large bibs)")
    args = ap.parse_args()

    paper_dir = args.paper_dir.resolve()
    if not paper_dir.is_dir():
        print(f"error: paper-dir '{paper_dir}' not a directory", file=sys.stderr)
        return 1

    bib_file = args.bib_file or find_bib(paper_dir)
    if bib_file is None or not bib_file.exists():
        print("error: no bib file found", file=sys.stderr)
        return 1

    bib_keys = parse_bib_keys(bib_file)
    cites = collect_cites(paper_dir)
    labels = collect_labels(paper_dir)

    fail = False
    print("severity\tkind\tkey\tlocations")

    used_keys = set(cites.keys())
    undefined = used_keys - bib_keys
    for key in sorted(undefined):
        locs = ";".join(f"{p.relative_to(paper_dir)}:{ln}" for p, ln in cites[key][:5])
        print(f"CRITICAL\tUNDEFINED\t{key}\t{locs}")
        fail = True

    if not args.no_typos:
        for missing in sorted(undefined):
            best = None
            best_d = 99
            for k in bib_keys:
                d = edit_distance(missing, k)
                if d < best_d:
                    best_d = d
                    best = k
            if best and 1 <= best_d <= 3:
                print(f"CRITICAL\tLIKELY-TYPO\t{missing}\tdid-you-mean={best} (edit-distance={best_d})")

    orphans = bib_keys - used_keys
    for key in sorted(orphans):
        print(f"MEDIUM\tORPHAN\t{key}\tunused in source")

    for label, locs in sorted(labels.items()):
        if len(locs) > 1:
            loc_str = ";".join(f"{p.relative_to(paper_dir)}:{ln}" for p, ln in locs)
            print(f"CRITICAL\tDUPLICATE-LABEL\t{label}\t{loc_str}")
            fail = True

    return 2 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
