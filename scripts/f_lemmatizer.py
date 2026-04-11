"""CLI entry point for the Kyrgyz f-words lemmatizer."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.kyr_lemma_rules import AnalysisResult, analyze_word


def _read_words(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_tsv(path: Path, rows: list[AnalysisResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["surface", "lemma", "breakdown", "confidence", "rule_path"])
        for row in rows:
            writer.writerow([row.surface, row.lemma, row.breakdown, row.confidence, row.rule_path])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("-input", required=True)
    parser.add_argument("-lemmas-out", required=True)
    parser.add_argument("-ambiguous-out", required=True)
    parser.add_argument("-unresolved-out", required=True)
    args = parser.parse_args()

    words = _read_words(Path(args.input))
    lemma_rows: list[AnalysisResult] = []
    ambiguous_rows: list[AnalysisResult] = []
    unresolved_rows: list[AnalysisResult] = []

    for word in words:
        result = analyze_word(word)
        if result.confidence == "low":
            unresolved_rows.append(result)
        else:
            lemma_rows.append(result)

    _write_tsv(Path(args.lemmas_out), lemma_rows)
    _write_tsv(Path(args.ambiguous_out), ambiguous_rows)
    _write_tsv(Path(args.unresolved_out), unresolved_rows)


if __name__ == "__main__":
    main()
