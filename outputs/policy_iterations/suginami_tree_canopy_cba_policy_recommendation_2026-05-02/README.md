# 杉並区 樹冠・樹木被覆政策 CBA提言イテレーション

作成日: 2026-05-03  
目的: 樹冠被覆率を高める政策を、費用便益分析とデータ・仮定に基づいて条件付きで肯定する政策提言へ改善する。

## 採用推奨版

採用推奨版は `iteration_06/policy_recommendation.md`。

推奨する採用範囲は、政策方向の承認、データ取得、設計レビュー、制度条件設計、CBA更新である。年度予算、工事発注、補助単価、対象地確定、全区B/C・NPV公表には使わない。

## イテレーション一覧

| イテレーション | 提言書 | 批判レビュー | マスター改善案 | 位置づけ |
|---|---|---|---|---|
| iteration_01 | `iteration_01/policy_recommendation.md` | `iteration_01/critical_review.md` | `iteration_01/master_improvement_plan.md` | 初期政策パッケージ整理 |
| iteration_02 | `iteration_02/policy_recommendation.md` | `iteration_02/critical_review.md` | `iteration_02/master_improvement_plan.md` | 30年・4%主ケース化 |
| iteration_03 | `iteration_03/policy_recommendation.md` | `iteration_03/critical_review.md` | `iteration_03/master_improvement_plan.md` | 雨水・民有地・便益レジスター整理 |
| iteration_04 | `iteration_04/policy_recommendation.md` | `iteration_04/critical_review.md` | `iteration_04/master_improvement_plan.md` | Go/Holdと実装前ゲート整理 |
| iteration_05 | `iteration_05/policy_recommendation.md` | `iteration_05/critical_review.md` | `iteration_05/master_improvement_plan.md` | 政策肯定の便益・コスト構成へ転換 |
| iteration_06 | `iteration_06/policy_recommendation.md` | `iteration_06/critical_review.md` | `iteration_06/master_improvement_plan.md` | 条件付き採用可の最終改善版 |

## 主な参照データ

- `outputs/reports/suginami_policy_cba_angles_2026-05-02.md`
- `outputs/tables/suginami_private_tree_stormwater_proxy_values_2026-05-02.csv`
- `outputs/tables/suginami_policy_package_decision_stage_2026-05-02.csv`
- `outputs/tables/suginami_policy_benefit_register_2026-05-02.csv`
- `outputs/tables/suginami_policy_data_gate_register_2026-05-02.csv`
- `outputs/tables/suginami_school_design_review_gate_matrix_2026-05-02.csv`

## 主要設定

- 主ケース: 30年・割引率4%
- 参考ケース: 50年・割引率4%
- 金額: 2026年時点の未補正 proxy。最終CBAでは2026年度実質価格等へ統一する。
- 雨水便益: 便益規模 proxy。事業費上限、予算要求額、設計単価、事業採択基準ではない。
- 民有地高木: 社会的雨水便益 proxy。補助単価でも杉並区会計上の便益でもない。
