"""Helpers for literature evidence tables."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping


EVIDENCE_LEVELS = {
    "A": "メタ分析・系統レビュー",
    "B": "因果推論または準実験",
    "C": "査読付き観察研究",
    "D": "行政・実務レポート",
    "E": "仮定または未検証情報",
}

REQUIRED_EVIDENCE_COLUMNS = [
    "id",
    "title",
    "authors",
    "year",
    "geography",
    "outcome",
    "method",
    "evidence_level",
    "relevance",
    "effect_direction",
    "effect_size_summary",
    "limitations",
    "url_or_doi",
    "notes",
]


class EvidenceTableError(ValueError):
    """Raised when evidence table rows do not match the expected interface."""


def validate_evidence_columns(columns: Iterable[str]) -> None:
    """Validate that the evidence table contains the required columns."""

    found = list(columns)
    missing = [column for column in REQUIRED_EVIDENCE_COLUMNS if column not in found]
    if missing:
        raise EvidenceTableError(f"Missing required evidence columns: {', '.join(missing)}")


def validate_evidence_row(row: Mapping[str, str], row_number: int | None = None) -> None:
    """Validate controlled values in one evidence-table row."""

    prefix = f"row {row_number}: " if row_number is not None else ""
    evidence_level = row.get("evidence_level", "").strip()
    if evidence_level and evidence_level not in EVIDENCE_LEVELS:
        allowed = ", ".join(EVIDENCE_LEVELS)
        raise EvidenceTableError(f"{prefix}invalid evidence_level {evidence_level!r}; use {allowed}")

    relevance = row.get("relevance", "").strip()
    if relevance:
        try:
            relevance_value = float(relevance)
        except ValueError as exc:
            raise EvidenceTableError(f"{prefix}relevance must be numeric") from exc
        if not 0 <= relevance_value <= 5:
            raise EvidenceTableError(f"{prefix}relevance must be between 0 and 5")


def load_evidence_table(
    path: str | Path = "research/literature/evidence-table.csv",
) -> list[dict[str, str]]:
    """Load and validate the evidence table as a list of dictionaries."""

    evidence_path = Path(path)
    with evidence_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        validate_evidence_columns(reader.fieldnames or [])
        rows = list(reader)

    for index, row in enumerate(rows, start=2):
        validate_evidence_row(row, row_number=index)
    return rows

