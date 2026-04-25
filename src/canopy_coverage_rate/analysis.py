"""Small analysis helpers used by notebooks."""

from __future__ import annotations

from typing import Any


def category_ids(config: dict[str, Any], group: str) -> list[str]:
    """Return benefit or cost category ids from the case-study configuration."""

    categories = config["cost_benefit_categories"][group]
    return [category["id"] for category in categories]


def benefit_category_ids(config: dict[str, Any]) -> list[str]:
    """Return configured benefit category ids."""

    return category_ids(config, "benefits")


def cost_category_ids(config: dict[str, Any]) -> list[str]:
    """Return configured cost category ids."""

    return category_ids(config, "costs")


def outcome_ids(config: dict[str, Any]) -> list[str]:
    """Return configured primary outcome ids."""

    return [outcome["id"] for outcome in config["primary_outcomes"]]

