#!/usr/bin/env python3
"""Recompute the overall image score from the bundled CSV and check the formula.

overall = (perception + chinese_ocr) / 2, as implemented by
upstream/evaluation/report_scores.py.  This script reads only the CSV, uses the
standard library, and imports nothing from upstream/.
"""
import csv
import sys
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "upstream" / "results" / "image_report.csv"
TOLERANCE = 1e-4  # overall is published rounded to four decimals


def load(path):
    with path.open(encoding="utf-8") as handle:
        return [
            {
                "method": row["method"],
                "perception": float(row["perception"]),
                "ocr": float(row["ocr"]),
                "overall": float(row["overall"]),
            }
            for row in csv.DictReader(handle)
        ]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else CSV_PATH
    rows = load(path)
    if not rows:
        print(path, "no rows")
        return 1

    print("%-26s%11s%9s%9s%12s" % ("method", "perception", "ocr", "overall", "recomputed"))
    mismatched = []
    for row in rows:
        recomputed = (row["perception"] + row["ocr"]) / 2
        flag = "" if abs(recomputed - row["overall"]) <= TOLERANCE else "  <-- mismatch"
        print(
            "%-26s%11.4f%9.4f%9.4f%12.4f%s"
            % (row["method"], row["perception"], row["ocr"], row["overall"], recomputed, flag)
        )
        if flag:
            mismatched.append(row["method"])

    best = max(rows, key=lambda r: r["overall"])
    print("\nrows=%d  best=%s  overall=%.4f" % (len(rows), best["method"], best["overall"]))
    if mismatched:
        print("formula mismatch: " + ", ".join(mismatched))
        return 1
    print("formula check: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
