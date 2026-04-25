"""Dataset inventory utilities."""

from __future__ import annotations

from typing import Any


def dataset_candidates(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Return dataset candidates from a loaded case-study configuration."""

    candidates = config.get("data_candidates", [])
    if not isinstance(candidates, list):
        raise ValueError("data_candidates must be a list")
    return candidates


def required_metadata_by_dataset(config: dict[str, Any]) -> dict[str, list[str]]:
    """Return required metadata fields keyed by dataset id."""

    metadata: dict[str, list[str]] = {}
    for candidate in dataset_candidates(config):
        dataset_id = candidate.get("id")
        if not dataset_id:
            raise ValueError("Each data candidate must include an id")
        metadata[dataset_id] = list(candidate.get("required_metadata", []))
    return metadata

