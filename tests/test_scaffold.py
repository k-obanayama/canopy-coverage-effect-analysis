from pathlib import Path

import pytest

from canopy_coverage_rate.analysis import benefit_category_ids, cost_category_ids
from canopy_coverage_rate.config import ConfigError, load_case_study_config, validate_case_study_config
from canopy_coverage_rate.evidence import (
    EVIDENCE_LEVELS,
    EvidenceTableError,
    REQUIRED_EVIDENCE_COLUMNS,
    load_evidence_table,
    validate_evidence_row,
)


ROOT = Path(__file__).resolve().parents[1]


def test_case_study_config_loads() -> None:
    config = load_case_study_config(ROOT / "config" / "case_study.suginami.yaml")

    assert config["case_study_id"] == "suginami"
    assert config["target_area"]["name_ja"] == "杉並区"
    assert "heat_mitigation" in benefit_category_ids(config)
    assert "maintenance" in cost_category_ids(config)
    assert set(config["evidence_policy"]["levels"]) == set(EVIDENCE_LEVELS)


def test_case_study_config_requires_core_keys() -> None:
    with pytest.raises(ConfigError, match="Missing required case-study config keys"):
        validate_case_study_config({"case_study_id": "invalid"})


def test_evidence_table_headers_are_valid() -> None:
    rows = load_evidence_table(ROOT / "research" / "literature" / "evidence-table.csv")

    assert all(set(REQUIRED_EVIDENCE_COLUMNS).issubset(row) for row in rows)
    assert REQUIRED_EVIDENCE_COLUMNS[0] == "id"
    assert REQUIRED_EVIDENCE_COLUMNS[-1] == "notes"


def test_invalid_evidence_level_is_rejected() -> None:
    row = {column: "" for column in REQUIRED_EVIDENCE_COLUMNS}
    row["evidence_level"] = "Z"

    with pytest.raises(EvidenceTableError, match="invalid evidence_level"):
        validate_evidence_row(row)


def test_invalid_relevance_is_rejected() -> None:
    row = {column: "" for column in REQUIRED_EVIDENCE_COLUMNS}
    row["evidence_level"] = "A"
    row["relevance"] = "6"

    with pytest.raises(EvidenceTableError, match="between 0 and 5"):
        validate_evidence_row(row)
