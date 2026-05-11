"""Generate policy-package CBA screening tables for Suginami tree canopy work.

This script turns the policy discussion notes into quantitative screening
artifacts. It intentionally emphasizes benefit-scale proxies and sensitivity
tables because several local inputs are still missing. The resulting numbers
are not implementation cost estimates, budget ceilings, or subsidy rates.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "suginami_policy_scenarios.yaml"
TABLES = ROOT / "outputs" / "tables"
REPORTS = ROOT / "outputs" / "reports"
INTERIM = ROOT / "data" / "interim"
RAW = ROOT / "data" / "raw"

OUTPUT_DATE = "2026-05-02"
STORMWATER_INITIAL_COST_PROXIES_YEN_M2 = {
    "roadside_greening_corporate_proxy_6000_yen_m2": 6_000,
    "roadside_greening_individual_proxy_14000_yen_m2": 14_000,
}


def annuity_factor(rate: float, years: int) -> float:
    """Return present value factor for a constant annual value."""

    if rate == 0:
        return float(years)
    return (1 - (1 + rate) ** -years) / rate


def load_policy_config() -> dict[str, Any]:
    """Load the policy scenario configuration."""

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        loaded = yaml.safe_load(file)
    if not isinstance(loaded, dict):
        raise ValueError(f"Expected YAML mapping in {CONFIG_PATH}")
    return loaded


def discount_rates(config: dict[str, Any]) -> list[float]:
    """Return configured discount rates."""

    return [float(value) for value in config["evaluation"]["discount_rates"]]


def analysis_years(config: dict[str, Any]) -> list[int]:
    """Return configured analysis horizons."""

    return [int(value) for value in config["evaluation"]["analysis_years"]]


def stormwater_annual_benefit_per_ha(config: dict[str, Any]) -> float:
    """Return annual stormwater benefit per hectare from the MLIT example."""

    params = config["screening_parameters"]["stormwater_manual_example"]
    return float(params["annual_benefit_yen"]) / float(params["example_area_ha"])


def park_tree_maintenance_yen_per_tree(config: dict[str, Any]) -> float:
    """Return a Suginami public-tree maintenance proxy."""

    params = config["screening_parameters"]["public_tree_cost_proxy"]
    return float(params["park_tree_management_budget_yen_year"]) / float(params["park_tree_count"])


def stormwater_break_even(config: dict[str, Any]) -> pd.DataFrame:
    """Return stormwater-only B/C and benefit-scale proxies per hectare."""

    annual_benefit_ha = stormwater_annual_benefit_per_ha(config)
    maintenance_per_tree = park_tree_maintenance_yen_per_tree(config)
    maintenance_cases = [
        {
            "maintenance_case": "no_maintenance_cost_included",
            "mature_canopy_m2_per_tree": pd.NA,
            "annual_maintenance_yen_ha": 0.0,
            "notes": "便益側だけの上限確認。維持費は別途必要。",
        },
        {
            "maintenance_case": "park_tree_proxy_100m2_per_tree",
            "mature_canopy_m2_per_tree": 100,
            "annual_maintenance_yen_ha": maintenance_per_tree * (10_000 / 100),
            "notes": "公園樹木管理費を100m2/本の成熟樹冠密度に換算したproxy。",
        },
        {
            "maintenance_case": "park_tree_proxy_50m2_per_tree",
            "mature_canopy_m2_per_tree": 50,
            "annual_maintenance_yen_ha": maintenance_per_tree * (10_000 / 50),
            "notes": "公園樹木管理費を50m2/本の成熟樹冠密度に換算したproxy。",
        },
        {
            "maintenance_case": "park_tree_proxy_25m2_per_tree",
            "mature_canopy_m2_per_tree": 25,
            "annual_maintenance_yen_ha": maintenance_per_tree * (10_000 / 25),
            "notes": "若木または小樹冠密度に近い高維持費側proxy。",
        },
    ]

    rows = []
    for years in analysis_years(config):
        for rate in discount_rates(config):
            factor = annuity_factor(rate, years)
            pv_benefit = annual_benefit_ha * factor
            for case in maintenance_cases:
                pv_maintenance = float(case["annual_maintenance_yen_ha"]) * factor
                max_initial_cost = pv_benefit - pv_maintenance
                row = {
                    "angle_id": "stormwater_gi_retrofit",
                    "analysis_years": years,
                    "discount_rate": rate,
                    "annual_stormwater_benefit_yen_ha": annual_benefit_ha,
                    "pv_stormwater_benefit_yen_ha": pv_benefit,
                    "maintenance_case": case["maintenance_case"],
                    "mature_canopy_m2_per_tree": case["mature_canopy_m2_per_tree"],
                    "annual_maintenance_yen_ha": case["annual_maintenance_yen_ha"],
                    "pv_maintenance_yen_ha": pv_maintenance,
                    "max_initial_cost_yen_ha_for_bc_1": max_initial_cost,
                    "max_initial_cost_yen_m2_for_bc_1": max_initial_cost / 10_000,
                    "evidence_level": "D/E",
                    "notes": case["notes"],
                }
                for label, yen_m2 in STORMWATER_INITIAL_COST_PROXIES_YEN_M2.items():
                    initial_cost = yen_m2 * 10_000
                    denominator = initial_cost + pv_maintenance
                    row[f"bcr_if_{label}"] = pv_benefit / denominator if denominator else pd.NA
                    row[f"npv_if_{label}_yen_ha"] = pv_benefit - denominator
                rows.append(row)
    return pd.DataFrame(rows)


def mature_tree_conservation(config: dict[str, Any]) -> pd.DataFrame:
    """Return stormwater-only proxy values for conserving mature trees."""

    annual_benefit_m2 = stormwater_annual_benefit_per_ha(config) / 10_000
    green = config["screening_parameters"]["suginami_green_survey"]
    subsidy = config["screening_parameters"]["suginami_protected_tree_subsidy"]
    current_count = int(green["large_tree_count_current"])
    previous_count = int(green["large_tree_count_previous"])
    interval_years = int(green["green_survey_interval_years"])
    net_decrease = previous_count - current_count
    apparent_annual_loss_count = net_decrease / interval_years
    annual_subsidy = float(subsidy["protected_tree_subsidy_general_yen_tree_year"])

    rows = []
    for canopy_m2 in [50, 100, 200]:
        annual_benefit_tree = canopy_m2 * annual_benefit_m2
        for years in analysis_years(config):
            for rate in discount_rates(config):
                factor = annuity_factor(rate, years)
                pv_benefit_tree = annual_benefit_tree * factor
                pv_subsidy_tree = annual_subsidy * factor
                rows.append(
                    {
                        "angle_id": "mature_tree_conservation",
                        "analysis_years": years,
                        "discount_rate": rate,
                        "large_tree_count_current": current_count,
                        "large_tree_count_previous": previous_count,
                        "net_decrease_count_over_interval": net_decrease,
                        "apparent_annual_loss_count": apparent_annual_loss_count,
                        "canopy_m2_per_mature_tree_assumption": canopy_m2,
                        "annual_stormwater_value_yen_per_tree": annual_benefit_tree,
                        "pv_stormwater_value_yen_per_tree": pv_benefit_tree,
                        "current_general_subsidy_yen_tree_year": annual_subsidy,
                        "pv_current_general_subsidy_yen_per_tree": pv_subsidy_tree,
                        "stormwater_proxy_to_current_subsidy_ratio": (
                            pv_benefit_tree / pv_subsidy_tree if pv_subsidy_tree else pd.NA
                        ),
                        "ward_annual_stormwater_value_yen_current_large_trees": (
                            annual_benefit_tree * current_count
                        ),
                        "annual_stormwater_value_yen_of_apparent_loss": (
                            annual_benefit_tree * apparent_annual_loss_count
                        ),
                        "evidence_level": "D/E",
                        "notes": (
                            "大径木本数の減少は杉並区みどりの実態調査の5年差。"
                            "便益は国交省GIマニュアル雨水例を樹冠面積に比例配分した粗いproxy。"
                            "所有者の剪定・清掃等の私的費用は未計上。"
                        ),
                    }
                )
    return pd.DataFrame(rows)


def canopy_growth_factor(year: int, years_to_full_canopy: int) -> float:
    """Return a simple linear canopy growth factor."""

    if year <= 0:
        return 0.0
    return min(1.0, year / years_to_full_canopy)


def private_tree_stormwater_proxy_values(config: dict[str, Any]) -> pd.DataFrame:
    """Return stormwater proxy values for private high-tree support design."""

    annual_benefit_m2 = stormwater_annual_benefit_per_ha(config) / 10_000
    rows = []
    years_to_full_canopy = 10
    for future_canopy_m2 in [25, 50, 100]:
        for survival_rate in [0.60, 0.80, 0.95]:
            for years in analysis_years(config):
                for rate in discount_rates(config):
                    pv_expected_benefit = 0.0
                    for year in range(1, years + 1):
                        canopy_factor = canopy_growth_factor(year, years_to_full_canopy)
                        annual_benefit = (
                            future_canopy_m2
                            * canopy_factor
                            * survival_rate
                            * annual_benefit_m2
                        )
                        pv_expected_benefit += annual_benefit / ((1 + rate) ** year)
                    rows.append(
                        {
                            "angle_id": "private_high_tree_stormwater_proxy",
                            "analysis_years": years,
                            "discount_rate": rate,
                            "future_canopy_m2_per_tree_assumption": future_canopy_m2,
                            "survival_rate_assumption": survival_rate,
                            "years_to_full_canopy_assumption": years_to_full_canopy,
                            "pv_expected_stormwater_benefit_yen_per_tree": pv_expected_benefit,
                            "pv_stormwater_proxy_not_fiscal_not_budget_yen_per_tree": (
                                pv_expected_benefit
                            ),
                            "stormwater_proxy_yen_per_m2_future_canopy_not_unit_price": (
                                pv_expected_benefit / future_canopy_m2
                            ),
                            "evidence_level": "D/E",
                            "notes": (
                                "社会的雨水便益proxyであり、区財政便益でも補助単価でもない。"
                                "実植栽費、維持費、所有者費用、行政事務費、暑熱、景観、健康便益は未計上。"
                            ),
                        }
                    )
    return pd.DataFrame(rows)


def public_facility_heat_thresholds(config: dict[str, Any]) -> pd.DataFrame:
    """Return electricity-saving thresholds for public-facility heat measures."""

    params = config["screening_parameters"]["public_facility_heat_threshold"]
    energy = config["screening_parameters"].get("suginami_public_facility_energy_2024", {})
    total_facility_electricity = float(energy.get("total_facility_electricity_kwh_year", 0.0))
    rows = []
    for annual_program_cost in params["annual_program_costs_yen"]:
        for electricity_price in params["electricity_unit_prices_yen_kwh"]:
            required_kwh_saving = annual_program_cost / electricity_price
            for cooling_reduction_rate in params["cooling_reduction_rates"]:
                required_baseline = required_kwh_saving / cooling_reduction_rate
                rows.append(
                    {
                        "angle_id": "public_facility_heat_electricity_threshold",
                        "annual_program_cost_yen": annual_program_cost,
                        "electricity_unit_price_yen_kwh": electricity_price,
                        "required_annual_kwh_saving_for_payback": required_kwh_saving,
                        "cooling_reduction_rate_assumption": cooling_reduction_rate,
                        "required_baseline_cooling_kwh_if_rate_applies": required_baseline,
                        "suginami_total_facility_electricity_kwh_2024": (
                            total_facility_electricity or pd.NA
                        ),
                        "required_baseline_as_share_of_total_facility_electricity": (
                            required_baseline / total_facility_electricity
                            if total_facility_electricity
                            else pd.NA
                        ),
                        "required_baseline_exceeds_total_facility_electricity": (
                            required_baseline > total_facility_electricity
                            if total_facility_electricity
                            else pd.NA
                        ),
                        "evidence_level": "D/E" if total_facility_electricity else "E",
                        "notes": (
                            "公共施設の冷房電力削減だけで年費用を相殺するための閾値。"
                            "実際には日陰、活動継続、熱中症リスク、施設利用者便益を別途評価する。"
                            "区立施設全体の電力使用量は冷房用途別ではないため上限照合に限る。"
                        ),
                    }
                )
    return pd.DataFrame(rows)


def rainwater_infiltration_unit_costs(config: dict[str, Any]) -> pd.DataFrame:
    """Return Suginami infiltration subsidy unit costs and design capacities."""

    params = config["screening_parameters"]["suginami_rainwater_infiltration_subsidy_units"]
    max_subsidy = float(params["maximum_subsidy_yen_per_application"])
    rows = []
    for unit in params["subsidy_unit_costs"]:
        capacity = float(unit["design_storage_infiltration_m3_per_unit_hr"])
        subsidy = float(unit["subsidy_yen_per_unit"])
        rows.append(
            {
                "unit_id": unit["unit_id"],
                "unit_type": unit["unit_type"],
                "unit_basis": unit["unit_basis"],
                "subsidy_yen_per_unit": subsidy,
                "design_storage_infiltration_m3_per_unit_hr": capacity,
                "subsidy_yen_per_m3_hr_design_capacity": subsidy / capacity,
                "units_or_m_at_400k_subsidy_limit": max_subsidy / subsidy,
                "design_capacity_m3_hr_at_400k_subsidy_limit": (
                    max_subsidy / subsidy * capacity
                ),
                "maximum_subsidy_yen_per_application": max_subsidy,
                "evidence_level": params["evidence_level"],
                "notes": (
                    "助成単価と標準構造の単位貯留・浸透量。"
                    "工事費全額や雨水処理費原単位ではない。"
                ),
            }
        )
    return pd.DataFrame(rows)


def rainwater_design_target_screening(config: dict[str, Any]) -> pd.DataFrame:
    """Return design target quantities and simple subsidy-size checks."""

    guideline = config["screening_parameters"]["suginami_rainwater_runoff_guideline"]
    units = rainwater_infiltration_unit_costs(config).set_index("unit_id")
    p7 = units.loc["P-7"]
    t6 = units.loc["T-6"]
    rows = []
    basins = [
        ("kanda", "神田川流域", float(guideline["kanda_target_m3_per_m2"])),
        ("meguro", "目黒川流域", float(guideline["meguro_target_m3_per_m2"])),
    ]
    for basin_id, basin_name, target_m3_m2 in basins:
        for area_m2 in [100, 150, 300, 500, 1000, 3000]:
            target_m3 = target_m3_m2 * area_m2
            p7_one_hour_units = math.ceil(
                target_m3 / p7["design_storage_infiltration_m3_per_unit_hr"]
            )
            t6_one_hour_m = math.ceil(
                target_m3 / t6["design_storage_infiltration_m3_per_unit_hr"]
            )
            rows.append(
                {
                    "angle_id": "rainwater_design_target_subsidy_check",
                    "basin_id": basin_id,
                    "basin_name_ja": basin_name,
                    "target_unit_m3_per_m2": target_m3_m2,
                    "building_or_site_area_m2_simplified": area_m2,
                    "target_countermeasure_volume_m3": target_m3,
                    "p7_capacity_m3_per_unit_hr": p7[
                        "design_storage_infiltration_m3_per_unit_hr"
                    ],
                    "t6_capacity_m3_per_m_hr": t6[
                        "design_storage_infiltration_m3_per_unit_hr"
                    ],
                    "p7_one_hour_capacity_units_needed_reference": p7_one_hour_units,
                    "t6_one_hour_capacity_m_needed_reference": t6_one_hour_m,
                    "one_hour_capacity_reference_is_official_design": False,
                    "evidence_level": "D/E",
                    "notes": (
                        "目標対策量m3と標準構造のm3/hr能力値は単位が異なる。"
                        "one_hour_capacity_*は1時間分の能力と仮定した参考値であり、"
                        "杉並区手引きの正式な施設数・延長計算ではない。"
                        "1,000m2以上では本来、土地種別面積別の浸透量を差し引く。"
                    ),
                }
            )
    return pd.DataFrame(rows)


def public_facility_energy_screening(config: dict[str, Any]) -> pd.DataFrame:
    """Return cooling-electricity sensitivity using actual facility electricity."""

    heat_params = config["screening_parameters"]["public_facility_heat_threshold"]
    energy = config["screening_parameters"]["suginami_public_facility_energy_2024"]
    total_kwh = float(energy["total_facility_electricity_kwh_year"])
    main_office_kwh = float(energy["main_office_electricity_kwh_year"])
    rows = []
    scopes = [
        ("all_ward_facilities", "区立施設全体", total_kwh),
        ("main_office", "本庁舎", main_office_kwh),
    ]
    for scope_id, scope_name, annual_kwh in scopes:
        for cooling_fraction in heat_params["cooling_fraction_of_total_electricity_assumptions"]:
            baseline_cooling_kwh = annual_kwh * float(cooling_fraction)
            for reduction_rate in heat_params["cooling_reduction_rates"]:
                saving_kwh = baseline_cooling_kwh * float(reduction_rate)
                for price in heat_params["electricity_unit_prices_yen_kwh"]:
                    annual_value = saving_kwh * float(price)
                    rows.append(
                        {
                            "angle_id": "public_facility_actual_energy_sensitivity",
                            "facility_scope_id": scope_id,
                            "facility_scope_name_ja": scope_name,
                            "annual_total_electricity_kwh_2024": annual_kwh,
                            "cooling_fraction_of_total_electricity_assumption": cooling_fraction,
                            "cooling_reduction_rate_assumption": reduction_rate,
                            "electricity_unit_price_yen_kwh": price,
                            "estimated_baseline_cooling_kwh_year": baseline_cooling_kwh,
                            "estimated_saving_kwh_year": saving_kwh,
                            "estimated_annual_electricity_value_yen": annual_value,
                            "share_of_50m_yen_annual_program_cost": annual_value / 50_000_000,
                            "share_of_171477k_yen_annual_program_cost": annual_value / 171_477_000,
                            "evidence_level": "D/E",
                            "notes": (
                                "総電力使用量は行政データ。冷房比率、削減率、単価は感度分析。"
                                "冷房用途別メーターデータがないため、便益の上限確認として扱う。"
                            ),
                        }
                    )
    return pd.DataFrame(rows)


def tree_open_data_inventory(config: dict[str, Any]) -> pd.DataFrame:
    """Return acquisition status for Suginami tree open-data sources."""

    params = config["screening_parameters"]["suginami_tree_open_data_catalog"]
    rows = []
    for dataset in params["datasets"]:
        raw_path = dataset.get("raw_path", "")
        local_path = ROOT / raw_path if raw_path else None
        records = pd.NA
        nonempty_lat_lon_records = pd.NA
        if local_path and local_path.exists():
            data = pd.read_csv(local_path, encoding="utf-8-sig")
            records = len(data)
            if {"緯度", "経度"}.issubset(data.columns):
                nonempty_lat_lon_records = int(
                    (data["緯度"].notna() & data["経度"].notna()).sum()
                )
        rows.append(
            {
                "dataset_id": dataset["dataset_id"],
                "title": dataset["title"],
                "acquisition_status": dataset["acquisition_status"],
                "catalog_url": dataset["catalog_url"],
                "resource_url": dataset["resource_url"],
                "raw_path": raw_path,
                "license": dataset["license"],
                "maintainer": dataset["maintainer"],
                "catalog_last_updated_utc": dataset["catalog_last_updated_utc"],
                "update_frequency": dataset["update_frequency"],
                "local_records": records,
                "local_records_with_lat_lon": nonempty_lat_lon_records,
                "retrieved_date": params["retrieved_date"],
                "evidence_level": params["evidence_level"],
                "notes": params["notes"],
            }
        )
    return pd.DataFrame(rows)


def protected_tree_species_summary(config: dict[str, Any]) -> pd.DataFrame:
    """Return a species-level summary for the acquired protected-tree CSV."""

    catalog = config["screening_parameters"]["suginami_tree_open_data_catalog"]
    protected = next(
        dataset for dataset in catalog["datasets"] if dataset["title"] == "保護指定樹木"
    )
    path = ROOT / protected["raw_path"]
    data = pd.read_csv(path, encoding="utf-8-sig")
    required_columns = {"樹種名称", "指定状態", "緯度", "経度"}
    missing = required_columns.difference(data.columns)
    if missing:
        raise ValueError(f"{path} is missing required columns: {sorted(missing)}")

    grouped = (
        data.assign(
            has_lat_lon=data["緯度"].notna() & data["経度"].notna(),
            designation_status=data["指定状態"].fillna("blank"),
        )
        .groupby(["樹種名称", "designation_status"], dropna=False)
        .agg(
            record_count=("樹種名称", "size"),
            records_with_lat_lon=("has_lat_lon", "sum"),
        )
        .reset_index()
        .sort_values(["record_count", "樹種名称"], ascending=[False, True])
    )
    grouped["source_url"] = protected["resource_url"]
    grouped["license"] = protected["license"]
    grouped["evidence_level"] = "D"
    grouped["notes"] = (
        "取得CSVは位置情報・指定番号が空欄で、保護指定樹木の地点台帳ではなく"
        "樹種リスト相当として扱う。"
    )
    return grouped


def school_facility_project_candidates(config: dict[str, Any]) -> pd.DataFrame:
    """Return school facility projects that can host canopy/GI add-on review."""

    params = config["screening_parameters"]["suginami_school_facility_pipeline_2024_2026"]
    rows = []
    for school in params["active_rebuild_or_outdoor_environment_projects"]:
        rows.append(
            {
                "school_name_ja": school,
                "plan_period": params["plan_period"],
                "screening_role": "canopy_and_rainwater_add_on_candidate",
                "source_url": params["source_url"],
                "evidence_level": params["evidence_level"],
                "notes": params["notes"],
            }
        )
    return pd.DataFrame(rows)


def remaining_uncertainty_inventory(config: dict[str, Any]) -> pd.DataFrame:
    """Return status of previously unresolved local inputs."""

    rows = [
        {
            "uncertainty_id": "stormwater_treatment_unit_cost",
            "uncertainty": "杉並区または東京都の雨水処理費・下水道負荷回避費原単位",
            "status_after_search": "not_found_local_unit_cost",
            "acquired_input": "杉並区の目標対策量、浸透施設助成単価、国交省GIマニュアル例は利用可能",
            "analysis_use": "国交省436円/m3を暫定proxyとして維持し、杉並区の設計目標量で規模感を照合",
            "next_action": "東京都下水道局または杉並区に雨水処理・浸水対策費のm3原単位を確認",
            "evidence_level": "D/E",
        },
        {
            "uncertainty_id": "rainwater_design_requirement",
            "uncertainty": "対象敷地ごとの雨水流出抑制必要量",
            "status_after_search": "acquired_design_rule",
            "acquired_input": "神田川流域0.06m3/m2、目黒川流域0.05m3/m2、100m2以上で計画書対象",
            "analysis_use": "改築・補助候補の雨水対策量スクリーニングに追加",
            "next_action": "候補施設ごとの建築面積、敷地面積、土地種別面積を取得",
            "evidence_level": "D",
        },
        {
            "uncertainty_id": "infiltration_facility_cost",
            "uncertainty": "浸透ます・浸透トレンチのローカル単価",
            "status_after_search": "acquired_subsidy_unit_costs",
            "acquired_input": "助成単価と単位貯留・浸透量を取得",
            "analysis_use": "民有地補助と小規模浸透施設の費用側proxyとして追加。ただし実工事費ではない",
            "next_action": "施工実績単価または見積単価を別途取得",
            "evidence_level": "D/E",
        },
        {
            "uncertainty_id": "public_facility_energy",
            "uncertainty": "公共施設の電力使用量と冷房電力ベース",
            "status_after_search": "acquired_total_electricity_not_cooling_end_use",
            "acquired_input": "2024年度の区立施設全体42,280,305kWh、本庁舎2,623,319kWh",
            "analysis_use": "冷房電力削減便益の上限照合と感度分析に追加",
            "next_action": "施設別・用途別・季節別電力、契約単価を取得",
            "evidence_level": "D/E",
        },
        {
            "uncertainty_id": "school_rebuild_pipeline",
            "uncertainty": "樹冠・雨水対策を組み込める学校改築・外構整備候補",
            "status_after_search": "acquired_partial_pipeline",
            "acquired_input": "令和6年度から8年度の学校施設整備計画と一部改築・屋外教育環境事業",
            "analysis_use": "公共施設・学校改修型の候補リストに追加",
            "next_action": "各校の外構図、既存樹木、設計段階、追加費用を取得",
            "evidence_level": "D",
        },
        {
            "uncertainty_id": "street_and_park_tree_inventory",
            "uncertainty": "街路樹・公園樹木の個票データ",
            "status_after_search": "catalog_metadata_available_download_failed",
            "acquired_input": "東京都カタログ上の街路樹・公園樹木CSVメタデータを確認",
            "analysis_use": "所在・樹冠推定には未投入。取得可能性だけを記録",
            "next_action": "Wagmap画面からの手動取得、または区・東京都への取得方法確認",
            "evidence_level": "D",
        },
        {
            "uncertainty_id": "protected_tree_inventory",
            "uncertainty": "保護指定樹木の位置・本数・指定状態",
            "status_after_search": "downloaded_but_limited",
            "acquired_input": "保護指定樹木CSVを取得。ただし位置・指定番号が空欄で樹種リスト相当",
            "analysis_use": "樹種の把握のみ。成熟樹保全の本数・位置分析には未投入",
            "next_action": "保護樹木台帳または地図データの地点情報を確認",
            "evidence_level": "D",
        },
    ]
    return pd.DataFrame(rows)


def policy_package_readiness(config: dict[str, Any]) -> pd.DataFrame:
    """Return a qualitative-to-quantitative bridge for policy packages."""

    readiness = {
        "S0": ("baseline", "既存予算、樹冠喪失、大径木減少の追跡", "D"),
        "S1": ("ready_for_design_review_only", "雨水設計容量、公共施設電力proxy、日陰KPI", "D/E"),
        "S2": ("ready_for_design_review_only", "雨水設計容量、重点地区候補、非貨幣KPI", "D/E"),
        "S3": ("ready_for_data_collection_only", "成熟樹母集団、現行補助比較、所有者費用調査", "D/E"),
        "S4": ("hold_for_budget_and_monetized_cba", "将来樹冠m2あたり社会的雨水便益proxy、生存率感度", "D/E"),
        "S5": ("hold_for_monetized_cba", "便益レジスター、重複排除ルール、データゲート設計", "D/E"),
        "S6": ("stress_case_only", "用地費・機会費用のストレステスト", "E"),
        "S7": ("constraint_screening_only", "道路幅員・地下埋設物制約を満たす箇所の確認", "E"),
    }
    rows = []
    for package in config["policy_packages"]:
        decision_stage, first_output, evidence_level = readiness[package["id"]]
        rows.append(
            {
                "scenario_id": package["id"],
                "scenario_name_ja": package["name_ja"],
                "role": package["role"],
                "decision_stage": decision_stage,
                "first_screening_outputs": first_output,
                "first_numeric_angle": package["first_numeric_angle"],
                "evidence_level": evidence_level,
                "notes": package["description"],
            }
        )
    return pd.DataFrame(rows)


def cba_input_parameter_table(config: dict[str, Any]) -> pd.DataFrame:
    """Return parameters used by this screening run."""

    rows = []
    for group_id, params in config["screening_parameters"].items():
        source = params.get("source", "screening assumption")
        source_url = params.get("source_url", "")
        evidence_level = params.get("evidence_level", "E")
        for key, value in params.items():
            if key in {"source", "source_url", "evidence_level", "notes"}:
                continue
            rows.append(
                {
                    "parameter_group": group_id,
                    "parameter_id": key,
                    "value": value,
                    "source": source,
                    "source_url": source_url,
                    "evidence_level": evidence_level,
                    "notes": params.get("notes", ""),
                }
            )
    return pd.DataFrame(rows)


def yen_million(value: float) -> str:
    """Format yen as JPY million."""

    return f"{value / 1_000_000:,.1f}百万円"


def yen(value: float) -> str:
    """Format yen as an integer amount."""

    return f"{value:,.0f}円"


def write_report(
    stormwater: pd.DataFrame,
    mature_trees: pd.DataFrame,
    private_trees: pd.DataFrame,
    heat: pd.DataFrame,
    rainwater_targets: pd.DataFrame,
    infiltration_units: pd.DataFrame,
    energy_screening: pd.DataFrame,
    tree_inventory: pd.DataFrame,
    uncertainty_inventory: pd.DataFrame,
) -> None:
    """Write a concise Markdown summary for this screening run."""

    primary_years = 30
    reference_years = 50
    primary_rate = 0.04
    primary_stormwater = stormwater[
        (stormwater["analysis_years"] == primary_years)
        & (stormwater["discount_rate"] == primary_rate)
        & (stormwater["maintenance_case"] == "no_maintenance_cost_included")
    ].iloc[0]
    primary_stormwater_with_maintenance = stormwater[
        (stormwater["analysis_years"] == primary_years)
        & (stormwater["discount_rate"] == primary_rate)
        & (stormwater["maintenance_case"] == "park_tree_proxy_100m2_per_tree")
    ].iloc[0]
    reference_stormwater = stormwater[
        (stormwater["analysis_years"] == reference_years)
        & (stormwater["discount_rate"] == primary_rate)
        & (stormwater["maintenance_case"] == "no_maintenance_cost_included")
    ].iloc[0]
    primary_mature = mature_trees[
        (mature_trees["analysis_years"] == primary_years)
        & (mature_trees["discount_rate"] == primary_rate)
        & (mature_trees["canopy_m2_per_mature_tree_assumption"] == 100)
    ].iloc[0]
    primary_private = private_trees[
        (private_trees["analysis_years"] == primary_years)
        & (private_trees["discount_rate"] == primary_rate)
        & (private_trees["future_canopy_m2_per_tree_assumption"] == 50)
        & (private_trees["survival_rate_assumption"] == 0.80)
    ].iloc[0]
    primary_heat = heat[
        (heat["annual_program_cost_yen"] == 50_000_000)
        & (heat["electricity_unit_price_yen_kwh"] == 30)
        & (heat["cooling_reduction_rate_assumption"] == 0.03)
    ].iloc[0]
    primary_rainwater_target = rainwater_targets[
        (rainwater_targets["basin_id"] == "kanda")
        & (rainwater_targets["building_or_site_area_m2_simplified"] == 150)
    ].iloc[0]
    primary_p7 = infiltration_units[infiltration_units["unit_id"] == "P-7"].iloc[0]
    primary_t6 = infiltration_units[infiltration_units["unit_id"] == "T-6"].iloc[0]
    primary_energy = energy_screening[
        (energy_screening["facility_scope_id"] == "all_ward_facilities")
        & (energy_screening["cooling_fraction_of_total_electricity_assumption"] == 0.20)
        & (energy_screening["cooling_reduction_rate_assumption"] == 0.03)
        & (energy_screening["electricity_unit_price_yen_kwh"] == 30)
    ].iloc[0]
    protected_inventory = tree_inventory[
        tree_inventory["dataset_id"] == "t131156d2024000003"
    ].iloc[0]
    unresolved_count = int(
        uncertainty_inventory["status_after_search"].str.contains("not_found|failed").sum()
    )

    text = f"""# 杉並区 樹冠政策CBA角度別スクリーニング

作成日: {OUTPUT_DATE}  
入力: `research/assumptions/suginami_tree_canopy_policy_discussion/`  
ステータス: 初期スクリーニング。追加調査で取得できた行政データを反映し、未取得データは感度分析扱い。

## 位置づけ

この出力は、既存の被覆率シナリオに、政策パッケージ別の評価角度を追加するためのものです。
確定的なB/Cではなく、便益規模proxy、参考PV、不足データ、必要な電力削減量を示します。

## 主な結果

- 雨水流出抑制だけを見ると、国交省GIマニュアル例の便益は
  {yen_million(primary_stormwater['annual_stormwater_benefit_yen_ha'])}/ha・年、
  基本ケース30年・4%のPVで {yen_million(primary_stormwater['pv_stormwater_benefit_yen_ha'])}/ha。
  参考ケース50年・4%では {yen_million(reference_stormwater['pv_stormwater_benefit_yen_ha'])}/ha。
- 杉並区の雨水流出抑制設計では、神田川流域0.06m3/m2、目黒川流域0.05m3/m2が目標対策量の基礎。
  例として神田川流域・150m2では {primary_rainwater_target['target_countermeasure_volume_m3']:.1f}m3。
  これは設計容量であり、年間流出削減量や貨幣便益ではない。
  標準構造のm3/hr能力値から施設数・延長を出すには、降雨継続時間や正式設計式の確認が必要。
- 維持費を含めない場合に、雨水便益proxyと同規模になる費用規模proxyは
  {yen_million(primary_stormwater['max_initial_cost_yen_ha_for_bc_1'])}/ha。
  公園樹木管理費proxyを100m2/本で入れると、費用規模proxyは
  {yen_million(primary_stormwater_with_maintenance['max_initial_cost_yen_ha_for_bc_1'])}/haまで下がる。
  これは事業費上限、予算要求額、設計単価、事業採択基準ではなく、面積ベースproxyによる感度確認である。
- 助成単価を単位貯留・浸透量で割ると、P-7浸透ますは
  {yen(primary_p7['subsidy_yen_per_m3_hr_design_capacity'])}/(m3/hr)、T-6浸透トレンチは
  {yen(primary_t6['subsidy_yen_per_m3_hr_design_capacity'])}/(m3/hr)。
  これは助成単価ベースであり、実工事費ではない。
- 成熟樹1本を100m2の樹冠として扱うと、雨水便益proxyは
  {yen(primary_mature['annual_stormwater_value_yen_per_tree'])}/本・年。
  現行の一般保護樹木補助8,000円/本・年との単純比較では、
  雨水便益proxy/現行一般補助額比が
  {primary_mature['stormwater_proxy_to_current_subsidy_ratio']:.2f}。
  これは社会的B/Cではなく、所有者の剪定・清掃等の私的費用も含まない。
- 民有地高木支援は、50m2の将来樹冠、生存率80%、10年で樹冠成熟という仮定では、
  雨水便益proxyのPVが
  {yen_million(primary_private['pv_stormwater_proxy_not_fiscal_not_budget_yen_per_tree'])}/本。
  これは区財政便益でも補助単価でもなく、支援制度の条件設計では参考値にとどめる。
- 公共施設暑熱対策を冷房電力削減だけで50百万円/年分説明するには、
  電力単価30円/kWhなら {primary_heat['required_annual_kwh_saving_for_payback']:,.0f} kWh/年の削減が必要。
  3%削減効果で説明するには、対象施設群に
  {primary_heat['required_baseline_cooling_kwh_if_rate_applies']:,.0f} kWh/年の冷房電力ベースが必要。
- 杉並区の令和6年度実績では、区立施設全体の電力使用量は
  {primary_energy['annual_total_electricity_kwh_2024']:,.0f} kWh/年。
  冷房が総電力の20%、樹冠・外構対策でその3%を削減、単価30円/kWhと仮定すると、
  電力便益は {yen_million(primary_energy['estimated_annual_electricity_value_yen'])}/年にとどまり、
  50百万円/年の事業費の {primary_energy['share_of_50m_yen_annual_program_cost']:.1%}。
- 東京都オープンデータカタログでは街路樹・公園樹木CSVの存在を確認。
  ただし直接取得は失敗したため、位置・樹冠分析には未投入。
  保護指定樹木CSVは取得できたが、{protected_inventory['local_records']:.0f}行はいずれも位置情報がなく、
  現時点では樹種リスト相当として扱う。

## 解釈

雨水便益単独では、土地取得型や高コストな全面改修を正当化しにくい可能性があります。
一方で、既存改修に組み込む、既存成熟樹を守る、雨庭・浸透施設と一体化する、重点地区に絞る設計では、
小さな追加費用に対して説明可能な便益を積み上げやすくなります。
今回取得した杉並区の雨水設計目標と浸透施設助成単価により、小規模敷地・学校改築候補ごとの
「必要対策量」と「制度上の助成単価を単位能力で割った参考比率」は出せるようになりました。
この参考比率は実工事費、設計単価、B/C単価ではありません。
ただし、雨水処理費原単位そのものは見つかっていないため、最終B/Cでは引き続き行政確認が必要です。

公共施設の暑熱・電力便益は、区立施設全体の総電力を入れたことで過大評価を抑えられました。
冷房電力削減だけで大きな年費用を説明するのは難しく、熱中症リスク低減、活動継続、雨水、景観・健康便益との合算評価が必要です。

## 次に必要な入力

- 杉並区または東京都の雨水処理費原単位。今回の調査では未取得。
- 公共施設・学校・公園ごとの改修予定、外構面積、不透水面面積。
- 保護樹木・大径木・樹林の位置、樹冠面積、指定解除理由。
- 公共施設別の冷房電力使用量と電力単価。
- 民有地補助の対象候補数、参加率、生存率、維持確認コスト。

未解消または直接取得失敗として残った主要項目: {unresolved_count}件。
"""
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / f"suginami_policy_cba_angles_{OUTPUT_DATE}.md").write_text(
        text,
        encoding="utf-8",
    )


def main() -> None:
    """Generate all policy CBA angle outputs."""

    config = load_policy_config()
    TABLES.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    stormwater = stormwater_break_even(config)
    mature_trees = mature_tree_conservation(config)
    private_trees = private_tree_stormwater_proxy_values(config)
    heat = public_facility_heat_thresholds(config)
    infiltration_units = rainwater_infiltration_unit_costs(config)
    rainwater_targets = rainwater_design_target_screening(config)
    energy_screening = public_facility_energy_screening(config)
    tree_inventory = tree_open_data_inventory(config)
    protected_species = protected_tree_species_summary(config)
    school_candidates = school_facility_project_candidates(config)
    uncertainty_inventory = remaining_uncertainty_inventory(config)
    readiness = policy_package_readiness(config)
    params = cba_input_parameter_table(config)

    stormwater.to_csv(TABLES / f"suginami_stormwater_breakeven_{OUTPUT_DATE}.csv", index=False)
    mature_trees.to_csv(
        TABLES / f"suginami_mature_tree_conservation_screening_{OUTPUT_DATE}.csv",
        index=False,
    )
    private_trees.to_csv(
        TABLES / f"suginami_private_tree_stormwater_proxy_values_{OUTPUT_DATE}.csv",
        index=False,
    )
    heat.to_csv(TABLES / f"suginami_public_facility_heat_thresholds_{OUTPUT_DATE}.csv", index=False)
    infiltration_units.to_csv(
        TABLES / f"suginami_rainwater_infiltration_unit_costs_{OUTPUT_DATE}.csv",
        index=False,
    )
    rainwater_targets.to_csv(
        TABLES / f"suginami_rainwater_design_target_screening_{OUTPUT_DATE}.csv",
        index=False,
    )
    energy_screening.to_csv(
        TABLES / f"suginami_public_facility_energy_screening_{OUTPUT_DATE}.csv",
        index=False,
    )
    tree_inventory.to_csv(
        TABLES / f"suginami_tree_open_data_inventory_{OUTPUT_DATE}.csv",
        index=False,
    )
    protected_species.to_csv(
        TABLES / f"suginami_protected_tree_species_summary_{OUTPUT_DATE}.csv",
        index=False,
    )
    school_candidates.to_csv(
        TABLES / f"suginami_school_facility_project_candidates_{OUTPUT_DATE}.csv",
        index=False,
    )
    readiness.to_csv(
        TABLES / f"suginami_policy_package_decision_stage_{OUTPUT_DATE}.csv",
        index=False,
    )
    params.to_csv(INTERIM / f"suginami_policy_cba_input_parameters_{OUTPUT_DATE}.csv", index=False)
    uncertainty_inventory.to_csv(
        INTERIM / f"suginami_remaining_uncertainty_inventory_{OUTPUT_DATE}.csv",
        index=False,
    )
    write_report(
        stormwater,
        mature_trees,
        private_trees,
        heat,
        rainwater_targets,
        infiltration_units,
        energy_screening,
        tree_inventory,
        uncertainty_inventory,
    )

    print("Wrote policy CBA angle outputs:")
    for path in [
        TABLES / f"suginami_stormwater_breakeven_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_mature_tree_conservation_screening_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_private_tree_stormwater_proxy_values_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_public_facility_heat_thresholds_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_rainwater_infiltration_unit_costs_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_rainwater_design_target_screening_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_public_facility_energy_screening_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_tree_open_data_inventory_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_protected_tree_species_summary_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_school_facility_project_candidates_{OUTPUT_DATE}.csv",
        TABLES / f"suginami_policy_package_decision_stage_{OUTPUT_DATE}.csv",
        INTERIM / f"suginami_policy_cba_input_parameters_{OUTPUT_DATE}.csv",
        INTERIM / f"suginami_remaining_uncertainty_inventory_{OUTPUT_DATE}.csv",
        REPORTS / f"suginami_policy_cba_angles_{OUTPUT_DATE}.md",
    ]:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
