"""Generate screening tables for the Suginami canopy CBA framework.

The outputs are deliberately framed as screening estimates. Monetary cost
proxies use Suginami administrative figures where available, while benefits are
kept mostly non-monetary because local exposure-response and valuation data have
not yet been selected.
"""

from __future__ import annotations

import math
import re
import unicodedata
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
TABLES = ROOT / "outputs" / "tables"

RETRIEVED_DATE = "2026-04-26"

WARD_AREA_HA = 3406.0
BASELINE_TREE_COVER_RATE = 18.22
BASELINE_TREE_COVER_HA = 620.58
BASELINE_GREEN_COVER_RATE = 21.99
BASELINE_GREEN_COVER_HA = 749.06

SOCIAL_DISCOUNT_RATE = 0.02
FISCAL_DISCOUNT_RATE = 0.025
START_YEAR = 2026
END_YEAR = 2056

PARK_TREES = 23_000
PARK_TREE_MANAGEMENT_YEN = 406_047_000
GREEN_FEE_BUDGET_YEN = 3_554_127_000
PARK_MAINTENANCE_BUDGET_YEN = 1_978_979_000
PUBLIC_FACILITY_TREE_MANAGEMENT_YEN = 171_477_000
TREE_DIAGNOSIS_BUDGET_YEN = 57_251_000

COOLING_C_PER_TREE_COVER_PP = 0.013
SUMMER_MORTALITY_REDUCTION_PER_0_1C = 0.005

TREE_COVER_SCENARIOS = [
    {
        "scenario_id": "rapid_framework_upper",
        "basis": "Current framework upper-bound based on overseas 30% canopy examples",
        "coverage_definition": "tree_covered_area",
        "milestones": [(START_YEAR, BASELINE_TREE_COVER_RATE), (2030, 25.0), (END_YEAR, 30.0)],
        "notes": (
            "2030年25%は年1.70ポイント増で、杉並区の中心想定ではなく急進的な上限ケース。"
        ),
    },
    {
        "scenario_id": "moderate_japan_slow",
        "basis": "Japan-slower sensitivity path; 30% target extends beyond the 2056 analysis window",
        "coverage_definition": "tree_covered_area",
        "milestones": [
            (START_YEAR, BASELINE_TREE_COVER_RATE),
            (2030, 22.0),
            (2040, 25.0),
            (END_YEAR, 29.0),
            (2060, 30.0),
        ],
        "notes": (
            "日本の都市更新速度と民有地制約を考慮した中位感度。"
            "2056年時点では29%、30%到達は2060年以降。"
        ),
    },
    {
        "scenario_id": "slow_domestic_conservative",
        "basis": "Domestic conservative path pending local GIS and planting-feasibility analysis",
        "coverage_definition": "tree_covered_area",
        "milestones": [(START_YEAR, BASELINE_TREE_COVER_RATE), (2030, 20.0), (2040, 23.0), (END_YEAR, 25.0)],
        "notes": (
            "杉並区の初期中心ケース候補。樹木被覆25%到達を2056年まで遅らせる。"
        ),
    },
]

GREEN_COVER_SCENARIOS = [
    {
        "scenario_id": "official_green_24_70_2030",
        "basis": "杉並区総合計画・実行計画（令和6年度-令和12年度）",
        "coverage_definition": "green_coverage",
        "milestones": [(START_YEAR, BASELINE_GREEN_COVER_RATE), (2030, 24.70)],
        "notes": (
            "緑被率は樹木・草地・農地・屋上緑化を含むため、樹冠便益へ直接転用しない。"
        ),
    },
]


def fullwidth_to_int(text: str) -> int:
    """Extract an integer from full-width or ASCII digits in a label."""

    normalized = unicodedata.normalize("NFKC", text)
    match = re.search(r"(\d+)", normalized)
    if not match:
        raise ValueError(f"No age found in {text!r}")
    return int(match.group(1))


def read_population_summary() -> pd.DataFrame:
    """Return ward-level population metrics from downloaded Suginami CSV files."""

    town = pd.read_csv(RAW / "suginami_population_town_2026-04-01.csv", encoding="cp932")
    age = pd.read_csv(RAW / "suginami_population_age_2026-04-01.csv", encoding="cp932")

    total_row = age.loc[age["町丁目"] == "総数"].iloc[0]
    elderly_columns = [
        column
        for column in age.columns
        if ("歳" in column and "人" in column and fullwidth_to_int(column) >= 65)
    ]
    elderly_population = int(total_row[elderly_columns].sum())
    total_population = int(total_row["人口"])
    total_households = int(total_row["世帯数"])

    rows = [
        {
            "metric_id": "population_total",
            "value": total_population,
            "unit": "persons",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "evidence_level": "D",
            "notes": "住民基本台帳ベース。町丁別世帯数及び人口CSVの合計人数と整合確認済み。",
        },
        {
            "metric_id": "households_total",
            "value": total_households,
            "unit": "households",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "evidence_level": "D",
            "notes": "住民基本台帳ベース。",
        },
        {
            "metric_id": "population_65plus",
            "value": elderly_population,
            "unit": "persons",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "evidence_level": "D",
            "notes": "65歳以上の男女各歳列を合算。",
        },
        {
            "metric_id": "population_65plus_share",
            "value": elderly_population / total_population,
            "unit": "share",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "evidence_level": "D",
            "notes": "population_65plus / population_total。",
        },
        {
            "metric_id": "town_records",
            "value": len(town),
            "unit": "rows",
            "source": "杉並区 町丁別世帯数及び人口（令和8年4月1日）",
            "evidence_level": "D",
            "notes": "町丁等レコード数。旧フレームワーク記載の45丁目とは一致しないため要確認。",
        },
    ]
    return pd.DataFrame(rows)


def scenario_requirements(population: int) -> pd.DataFrame:
    """Return area and exposure metrics for policy scenarios."""

    rows = []
    for scenario in [*TREE_COVER_SCENARIOS, *GREEN_COVER_SCENARIOS]:
        baseline_year, baseline_rate = scenario["milestones"][0]
        previous_year, previous_rate = baseline_year, baseline_rate
        baseline_area_ha = WARD_AREA_HA * baseline_rate / 100
        for target_year, target_rate in scenario["milestones"][1:]:
            target_area_ha = WARD_AREA_HA * target_rate / 100
            additional_area_ha = target_area_ha - baseline_area_ha
            additional_rate_pp = target_rate - baseline_rate
            years_from_baseline = target_year - baseline_year
            years_from_previous = target_year - previous_year
            cooling_c = (
                additional_rate_pp * COOLING_C_PER_TREE_COVER_PP
                if scenario["coverage_definition"] == "tree_covered_area"
                else math.nan
            )
            rows.append(
                {
                    "scenario_id": scenario["scenario_id"],
                    "target_year": target_year,
                    "baseline_rate_percent": baseline_rate,
                    "previous_milestone_rate_percent": previous_rate,
                    "target_rate_percent": target_rate,
                    "coverage_definition": scenario["coverage_definition"],
                    "basis": scenario["basis"],
                    "ward_area_ha": WARD_AREA_HA,
                    "baseline_area_ha_calc": baseline_area_ha,
                    "target_area_ha": target_area_ha,
                    "additional_area_ha": additional_area_ha,
                    "additional_area_m2": additional_area_ha * 10_000,
                    "additional_rate_pp": additional_rate_pp,
                    "annual_rate_pp_from_baseline": additional_rate_pp / years_from_baseline,
                    "annual_rate_pp_from_previous": (target_rate - previous_rate) / years_from_previous,
                    "annual_area_ha_from_baseline": additional_area_ha / years_from_baseline,
                    "annual_area_ha_from_previous": (
                        (target_area_ha - WARD_AREA_HA * previous_rate / 100) / years_from_previous
                    ),
                    "additional_m2_per_resident": additional_area_ha * 10_000 / population,
                    "cooling_c_assumption": cooling_c,
                    "summer_mortality_relative_reduction_assumption": (
                        cooling_c / 0.1 * SUMMER_MORTALITY_REDUCTION_PER_0_1C
                        if not math.isnan(cooling_c)
                        else math.nan
                    ),
                    "evidence_level": "D/E",
                    "notes": scenario["notes"],
                }
            )
            previous_year, previous_rate = target_year, target_rate
    return pd.DataFrame(rows)


def canopy_rate_for_year(milestones: list[tuple[int, float]], year: int) -> float:
    """Return a piecewise-linear tree-cover trajectory value."""

    if year <= milestones[0][0]:
        return milestones[0][1]
    for (start_year, start_rate), (end_year, end_rate) in zip(milestones, milestones[1:]):
        if start_year <= year <= end_year:
            progress = (year - start_year) / (end_year - start_year)
            return start_rate + progress * (end_rate - start_rate)
    return milestones[-1][1]


def cba_screening_costs() -> pd.DataFrame:
    """Return discounted cost screening under explicit sensitivity assumptions."""

    maintenance_yen_per_tree = PARK_TREE_MANAGEMENT_YEN / PARK_TREES
    planting_area_unit_costs = {
        "corporate_subsidy_proxy_6000_yen_m2": 6_000,
        "individual_subsidy_proxy_14000_yen_m2": 14_000,
    }
    mature_canopy_per_tree_values = [25, 50, 100]

    rows = []
    for scenario in TREE_COVER_SCENARIOS:
        milestones = scenario["milestones"]
        yearly_rates = pd.Series(
            {year: canopy_rate_for_year(milestones, year) for year in range(START_YEAR, END_YEAR + 1)}
        )
        yearly_additional_m2 = (yearly_rates - BASELINE_TREE_COVER_RATE) / 100 * WARD_AREA_HA * 10_000
        yearly_incremental_m2 = yearly_additional_m2.diff().fillna(yearly_additional_m2.iloc[0])
        yearly_incremental_m2 = yearly_incremental_m2.clip(lower=0)

        for mature_canopy_per_tree in mature_canopy_per_tree_values:
            annual_tree_equivalents = yearly_additional_m2 / mature_canopy_per_tree
            annual_maintenance = annual_tree_equivalents * maintenance_yen_per_tree
            pv_maintenance_social = sum(
                value / ((1 + SOCIAL_DISCOUNT_RATE) ** (year - START_YEAR))
                for year, value in annual_maintenance.items()
            )
            pv_maintenance_fiscal = sum(
                value / ((1 + FISCAL_DISCOUNT_RATE) ** (year - START_YEAR))
                for year, value in annual_maintenance.items()
            )
            for cost_label, unit_cost in planting_area_unit_costs.items():
                annual_initial_cost = yearly_incremental_m2 * unit_cost
                pv_initial_social = sum(
                    value / ((1 + SOCIAL_DISCOUNT_RATE) ** (year - START_YEAR))
                    for year, value in annual_initial_cost.items()
                )
                pv_initial_fiscal = sum(
                    value / ((1 + FISCAL_DISCOUNT_RATE) ** (year - START_YEAR))
                    for year, value in annual_initial_cost.items()
                )
                rows.append(
                    {
                        "scenario_id": scenario["scenario_id"],
                        "mature_canopy_m2_per_tree_assumption": mature_canopy_per_tree,
                        "initial_cost_proxy": cost_label,
                        "initial_cost_yen_per_m2": unit_cost,
                        "maintenance_yen_per_tree_year_proxy": maintenance_yen_per_tree,
                        "tree_cover_rate_2030": yearly_rates.loc[2030],
                        "tree_cover_rate_2056": yearly_rates.loc[END_YEAR],
                        "new_tree_equivalents_2030": yearly_additional_m2.loc[2030] / mature_canopy_per_tree,
                        "new_tree_equivalents_2056": yearly_additional_m2.loc[END_YEAR] / mature_canopy_per_tree,
                        "annual_maintenance_yen_2030": annual_maintenance.loc[2030],
                        "annual_maintenance_yen_2056": annual_maintenance.loc[END_YEAR],
                        "pv_initial_cost_yen_social_2pct": pv_initial_social,
                        "pv_maintenance_cost_yen_social_2pct": pv_maintenance_social,
                        "pv_total_cost_yen_social_2pct": pv_initial_social + pv_maintenance_social,
                        "pv_initial_cost_yen_fiscal_2_5pct": pv_initial_fiscal,
                        "pv_maintenance_cost_yen_fiscal_2_5pct": pv_maintenance_fiscal,
                        "pv_total_cost_yen_fiscal_2_5pct": pv_initial_fiscal + pv_maintenance_fiscal,
                        "evidence_level": "D/E",
                        "notes": (
                            "維持費は令和8年度公園樹木等管理予算406,047千円/公園樹木約23,000本。"
                            "初期費は接道部緑化助成単価を成熟樹冠面積に当てた仮の上限寄り proxy。"
                            "用地取得、土壌基盤、民有地合意形成、更新撤去費は未計上。"
                        ),
                    }
                )
    return pd.DataFrame(rows)


def parameter_table(population_summary: pd.DataFrame) -> pd.DataFrame:
    """Return parameters and source distinctions."""

    maintenance_yen_per_tree = PARK_TREE_MANAGEMENT_YEN / PARK_TREES
    rows = [
        {
            "parameter_id": "ward_area_ha",
            "value": WARD_AREA_HA,
            "unit": "ha",
            "source": "杉並区 令和4年度みどりの実態調査",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/6172.html",
            "evidence_level": "D",
            "use": "area denominator",
            "notes": "区全体3,406ha。",
        },
        {
            "parameter_id": "baseline_tree_cover_rate",
            "value": BASELINE_TREE_COVER_RATE,
            "unit": "percent",
            "source": "杉並区 令和4年度みどりの実態調査",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/6172.html",
            "evidence_level": "D",
            "use": "tree covered area baseline",
            "notes": "行政資料上の樹木被覆地構成比。樹冠被覆率との定義差は要確認。",
        },
        {
            "parameter_id": "baseline_tree_cover_area",
            "value": BASELINE_TREE_COVER_HA,
            "unit": "ha",
            "source": "杉並区 令和4年度みどりの実態調査",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/6172.html",
            "evidence_level": "D",
            "use": "tree covered area baseline",
            "notes": "樹木被覆地。",
        },
        {
            "parameter_id": "baseline_green_cover_rate",
            "value": BASELINE_GREEN_COVER_RATE,
            "unit": "percent",
            "source": "杉並区 令和4年度みどりの実態調査",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/6172.html",
            "evidence_level": "D",
            "use": "policy target comparison",
            "notes": "樹木、草地、農地、屋上緑化を含む緑被率。",
        },
        {
            "parameter_id": "population_total_2026_04_01",
            "value": population_summary.loc[population_summary["metric_id"] == "population_total", "value"].item(),
            "unit": "persons",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "source_url": "https://www.city.suginami.tokyo.jp/s018/24650.html",
            "evidence_level": "D",
            "use": "exposure denominator",
            "notes": "CC BY 4.0; raw CSV saved under data/raw.",
        },
        {
            "parameter_id": "population_65plus_2026_04_01",
            "value": population_summary.loc[population_summary["metric_id"] == "population_65plus", "value"].item(),
            "unit": "persons",
            "source": "杉並区 町丁、年齢（各歳）別人口（令和8年4月1日）",
            "source_url": "https://www.city.suginami.tokyo.jp/s018/24650.html",
            "evidence_level": "D",
            "use": "heat vulnerability screen",
            "notes": "65歳以上各歳列の合算。",
        },
        {
            "parameter_id": "park_tree_management_budget",
            "value": PARK_TREE_MANAGEMENT_YEN,
            "unit": "yen/year",
            "source": "杉並区 令和8年度予算書",
            "source_url": "https://www.city.suginami.tokyo.jp/documents/22830/r8yosansho.pdf",
            "evidence_level": "D",
            "use": "maintenance cost proxy",
            "notes": "公園の維持管理内の公園樹木等管理。",
        },
        {
            "parameter_id": "park_trees_count",
            "value": PARK_TREES,
            "unit": "trees",
            "source": "杉並区 令和8年度区政経営計画書 主要事業の概要",
            "source_url": "https://www.city.suginami.tokyo.jp/documents/22830/08syuyoujigyounogaiyou.pdf",
            "evidence_level": "D",
            "use": "maintenance cost denominator",
            "notes": "区が管理する公園の樹木約23,000本。",
        },
        {
            "parameter_id": "park_tree_management_yen_per_tree_year",
            "value": maintenance_yen_per_tree,
            "unit": "yen/tree/year",
            "source": "computed from Suginami FY2026 budget and park tree count",
            "source_url": "https://www.city.suginami.tokyo.jp/documents/22830/r8yosansho.pdf",
            "evidence_level": "D/E",
            "use": "maintenance cost proxy",
            "notes": "公園樹木等管理406,047千円/公園樹木約23,000本。街路樹・民有樹へは直接転用不可。",
        },
        {
            "parameter_id": "cooling_c_per_tree_cover_pp",
            "value": COOLING_C_PER_TREE_COVER_PP,
            "unit": "degree_C / percentage_point",
            "source": "CBA_financial_analysis_framework.md",
            "source_url": "research/assumptions/CBA_financial_analysis_framework.md",
            "evidence_level": "E",
            "use": "heat mitigation screen",
            "notes": "フレームワーク仮定。杉並区の気象・都市形態で未検証。",
        },
    ]
    return pd.DataFrame(rows)


def data_inventory() -> pd.DataFrame:
    """Return source inventory for the screening analysis."""

    rows = [
        {
            "dataset_id": "suginami_green_survey_2022",
            "status": "referenced",
            "source_type": "administrative report",
            "source_name": "令和4年度杉並区みどりの実態調査報告書",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/6172.html",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "2022年度調査; 2023年3月報告",
            "geography": "杉並区",
            "format": "HTML/PDF",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "baseline green coverage and tree-covered area",
            "notes": "区全体3,406ha、緑被率21.99%、樹木被覆地620.58ha・18.22%。",
        },
        {
            "dataset_id": "suginami_population_town_2026_04_01",
            "status": "downloaded_raw",
            "source_type": "open data",
            "source_name": "町丁別世帯数及び人口（令和8年4月1日）CSV",
            "source_url": "https://www.city.suginami.tokyo.jp/s018/24649.html",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "2026-04-01",
            "geography": "杉並区町丁",
            "format": "CSV(cp932)",
            "license": "CC BY 4.0",
            "use_in_this_analysis": "population cross-check",
            "notes": "raw file: data/raw/suginami_population_town_2026-04-01.csv",
        },
        {
            "dataset_id": "suginami_population_age_2026_04_01",
            "status": "downloaded_raw",
            "source_type": "open data",
            "source_name": "町丁、年齢（各歳）別人口（令和8年4月1日）CSV",
            "source_url": "https://www.city.suginami.tokyo.jp/s018/24650.html",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "2026-04-01",
            "geography": "杉並区町丁・各歳",
            "format": "CSV(cp932)",
            "license": "CC BY 4.0",
            "use_in_this_analysis": "population and 65+ exposure denominator",
            "notes": "raw file: data/raw/suginami_population_age_2026-04-01.csv",
        },
        {
            "dataset_id": "suginami_budget_2026",
            "status": "referenced",
            "source_type": "administrative budget",
            "source_name": "令和8年度杉並区予算書",
            "source_url": "https://www.city.suginami.tokyo.jp/documents/22830/r8yosansho.pdf",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "FY2026",
            "geography": "杉並区",
            "format": "PDF",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "green budget and public tree maintenance proxy",
            "notes": "緑化費3,554,127千円、公園樹木等管理406,047千円、公共施設の樹木管理171,477千円。",
        },
        {
            "dataset_id": "suginami_major_projects_2026",
            "status": "referenced",
            "source_type": "administrative plan",
            "source_name": "令和8年度区政経営計画書 主要事業の概要",
            "source_url": "https://www.city.suginami.tokyo.jp/documents/22830/08syuyoujigyounogaiyou.pdf",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "FY2026",
            "geography": "杉並区",
            "format": "PDF",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "public park tree count and tree diagnosis context",
            "notes": "区管理公園樹木約23,000本、大径木約3,200本、樹木診断拡充。",
        },
        {
            "dataset_id": "suginami_green_subsidy_2026",
            "status": "referenced",
            "source_type": "administrative subsidy",
            "source_name": "接道部緑化助成",
            "source_url": "https://www.city.suginami.tokyo.jp/s100/1659.html",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "page updated 2026-02-02",
            "geography": "杉並区",
            "format": "HTML",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "initial greening cost proxy",
            "notes": "植え込み助成基準単価は個人14,000円/m2、法人6,000円/m2。成熟樹冠面積単価ではない。",
        },
        {
            "dataset_id": "tokyo_fixed_asset_tax_rules",
            "status": "referenced",
            "source_type": "tax rule",
            "source_name": "東京都主税局 固定資産税・都市計画税",
            "source_url": "https://www.tax.metro.tokyo.lg.jp/shitsumon/real_estate/o",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "current page",
            "geography": "東京都23区",
            "format": "HTML",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "fiscal revenue treatment",
            "notes": "23区内の固定資産税は特例で都が課税。税率1.4%。",
        },
        {
            "dataset_id": "tokyo_special_ward_fiscal_adjustment",
            "status": "referenced",
            "source_type": "fiscal rule",
            "source_name": "東京都総務局 特別区財政調整交付金について",
            "source_url": "https://www.soumu.metro.tokyo.lg.jp/05gyousei/04kusichousonindex/04tokubetsukuzaiseichouseikouhukin",
            "retrieved_date": RETRIEVED_DATE,
            "reference_period": "current page",
            "geography": "東京都特別区",
            "format": "HTML",
            "license": "official website; reuse terms not confirmed on page",
            "use_in_this_analysis": "fiscal revenue caveat",
            "notes": "固定資産税等の一定割合を特別区財政調整交付金として配分。杉並区への限界配分は未推定。",
        },
    ]
    return pd.DataFrame(rows)


def fiscal_screening(costs: pd.DataFrame) -> pd.DataFrame:
    """Summarize direct fiscal implication ranges for Suginami City."""

    min_cost = costs["pv_total_cost_yen_fiscal_2_5pct"].min()
    max_cost = costs["pv_total_cost_yen_fiscal_2_5pct"].max()
    return pd.DataFrame(
        [
            {
                "case_id": "direct_suginami_ward_revenue",
                "property_tax_revenue_treatment": "excluded_direct_revenue",
                "direct_incremental_property_tax_pv_yen": 0,
                "pv_cost_range_low_yen_fiscal_2_5pct": min_cost,
                "pv_cost_range_high_yen_fiscal_2_5pct": max_cost,
                "net_direct_fiscal_impact_range_low_yen": -max_cost,
                "net_direct_fiscal_impact_range_high_yen": -min_cost,
                "evidence_level": "D/E",
                "notes": (
                    "23区内の固定資産税は都税であり、杉並区の直接歳入としては計上しない。"
                    "都区財政調整交付金を通じた限界的な帰着は制度式と東京都・各区の基準財政需要/収入が必要で未推定。"
                ),
            }
        ]
    )


def main() -> None:
    INTERIM.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)

    population = read_population_summary()
    population_total = int(population.loc[population["metric_id"] == "population_total", "value"].item())
    requirements = scenario_requirements(population_total)
    costs = cba_screening_costs()
    parameters = parameter_table(population)
    inventory = data_inventory()
    fiscal = fiscal_screening(costs)

    population.to_csv(TABLES / "suginami_population_summary_2026-04-26.csv", index=False)
    requirements.to_csv(TABLES / "suginami_canopy_scenario_requirements_2026-04-26.csv", index=False)
    costs.to_csv(TABLES / "suginami_cba_screening_costs_2026-04-26.csv", index=False)
    fiscal.to_csv(TABLES / "suginami_fiscal_screening_2026-04-26.csv", index=False)
    parameters.to_csv(INTERIM / "suginami_cba_parameters_2026-04-26.csv", index=False)
    inventory.to_csv(INTERIM / "suginami_cba_data_inventory_2026-04-26.csv", index=False)

    print("Wrote screening outputs:")
    for path in [
        TABLES / "suginami_population_summary_2026-04-26.csv",
        TABLES / "suginami_canopy_scenario_requirements_2026-04-26.csv",
        TABLES / "suginami_cba_screening_costs_2026-04-26.csv",
        TABLES / "suginami_fiscal_screening_2026-04-26.csv",
        INTERIM / "suginami_cba_parameters_2026-04-26.csv",
        INTERIM / "suginami_cba_data_inventory_2026-04-26.csv",
    ]:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
