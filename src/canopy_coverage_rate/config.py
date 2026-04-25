"""Configuration helpers for case-study analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - exercised only without dependency install
    raise ImportError(
        "PyYAML is required to load case-study configuration. "
        'Install project dependencies with `python -m pip install -e ".[dev]"`.'
    ) from exc


REQUIRED_CASE_STUDY_KEYS = {
    "case_study_id",
    "target_area",
    "spatial_unit",
    "period",
    "primary_outcomes",
    "cost_benefit_categories",
    "data_candidates",
    "evidence_policy",
}


class ConfigError(ValueError):
    """Raised when a case-study configuration is missing required structure."""


def project_root(start: Path | None = None) -> Path:
    """Return the nearest parent directory containing pyproject.toml."""

    current = (start or Path.cwd()).resolve()
    search_paths = (current, *current.parents)
    for candidate in search_paths:
        if (candidate / "pyproject.toml").exists():
            return candidate
    return Path(__file__).resolve().parents[2]


def _resolve_config_path(path: str | Path) -> Path:
    config_path = Path(path)
    if config_path.is_absolute():
        return config_path
    return project_root() / config_path


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file and return a dictionary."""

    resolved_path = _resolve_config_path(path)
    with resolved_path.open("r", encoding="utf-8") as file:
        loaded = yaml.safe_load(file)
    if not isinstance(loaded, dict):
        raise ConfigError(f"Expected a YAML mapping in {resolved_path}")
    return loaded


def validate_case_study_config(config: dict[str, Any]) -> dict[str, Any]:
    """Validate the minimum structure required by the scaffold."""

    missing = sorted(REQUIRED_CASE_STUDY_KEYS - set(config))
    if missing:
        raise ConfigError(f"Missing required case-study config keys: {', '.join(missing)}")

    categories = config["cost_benefit_categories"]
    if not isinstance(categories, dict):
        raise ConfigError("cost_benefit_categories must be a mapping")
    for key in ("benefits", "costs"):
        if key not in categories:
            raise ConfigError(f"cost_benefit_categories must include {key}")
        if not isinstance(categories[key], list):
            raise ConfigError(f"cost_benefit_categories.{key} must be a list")

    evidence_levels = config["evidence_policy"].get("levels", {})
    expected_levels = {"A", "B", "C", "D", "E"}
    missing_levels = sorted(expected_levels - set(evidence_levels))
    if missing_levels:
        raise ConfigError(f"evidence_policy.levels is missing: {', '.join(missing_levels)}")

    return config


def load_case_study_config(
    path: str | Path = "config/case_study.suginami.yaml",
) -> dict[str, Any]:
    """Load and validate a case-study configuration."""

    return validate_case_study_config(load_yaml(path))

