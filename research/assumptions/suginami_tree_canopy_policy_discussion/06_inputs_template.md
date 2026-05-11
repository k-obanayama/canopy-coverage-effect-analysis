# 06 入力データ・仮定値テンプレート

## 1. 基本設定

| 項目 | 値 | 根拠 | 更新方法 |
|---|---:|---|---|
| 分析開始年度 | TBD |  |  |
| 分析期間 | 50年 | 国交省GI CBAマニュアル | 感度分析 |
| 基本割引率 | 4% | 国交省GI CBAマニュアル | 1%,2%,3%,4%で感度分析 |
| 対象地域 | 杉並区全域、重点地区別 |  |  |
| 評価単位 | ha、施設、地区、流域 |  |  |

## 2. 樹冠・緑データ

| 項目 | 値 | 単位 | 根拠 |
|---|---:|---|---|
| 区面積 | TBD | ha |  |
| 緑被率 | 21.99 | % | 杉並区みどりの実態調査 |
| 樹木被覆地率 | 18.22 | % | 杉並区みどりの実態調査 |
| 樹木被覆地面積 | 620.58 | ha | 杉並区みどりの実態調査 |
| 樹林面積 | 128.34 | ha | 杉並区みどりの実態調査 |
| 大径木本数 | 666 | 本 | 杉並区みどりの実態調査 |
| 接道部緑化率 | 22.68 | % | 杉並区みどりの実態調査 |
| 接道部緑化余力延長 | 500,657 | m | 杉並区みどりの実態調査 |
| 樹冠被覆率 | TBD | % | 要推定 |

## 3. 施策規模

| シナリオ | 対象面積 | 初期費用 | 年間維持費 | 備考 |
|---|---:|---:|---:|---|
| S1 公共施設・公園改修 | TBD | TBD | TBD |  |
| S2 流域重点GI | TBD | TBD | TBD |  |
| S3 成熟樹保全 | TBD | TBD | TBD |  |
| S4 民有地高木補助 | TBD | TBD | TBD |  |
| S5 総合型 | TBD | TBD | TBD |  |

## 4. 雨水流出抑制モデル

| 変数 | 値 | 単位 | 備考 |
|---|---:|---|---|
| runoff_coeff_before | TBD | - | 不透水面なら0.8等 |
| runoff_coeff_after | TBD | - | 芝・樹木の多い公園なら0.15等 |
| area_ha | TBD | ha | 施策面積 |
| rainfall_hours_10mm | TBD | h/year | 気象庁データ |
| rainfall_hours_20mm | TBD | h/year | 気象庁データ |
| rainfall_hours_30mm | TBD | h/year | 気象庁データ |
| rainfall_hours_40mm | TBD | h/year | 気象庁データ |
| rainfall_hours_50mm | TBD | h/year | 気象庁データ |
| stormwater_unit_cost | TBD | 円/m3 | 下水・雨水処理費 |
| annual_runoff_reduction | TBD | m3/year | 計算結果 |
| annual_stormwater_benefit | TBD | 円/year | 計算結果 |

## 5. 暑熱・公共施設モデル

| 変数 | 値 | 単位 | 備考 |
|---|---:|---|---|
| target_facilities | TBD | 施設数 | 学校・保育園等 |
| annual_cooling_energy | TBD | kWh/year | 施設別電力 |
| cooling_reduction_rate | TBD | % | 仮定。感度分析 |
| electricity_unit_price | TBD | 円/kWh | 契約単価 |
| shade_area_added | TBD | m2 | 日陰面積 |
| extreme_heat_days | TBD | days/year | 気象データ |
| users_per_day | TBD | 人/day | 施設利用者 |
| heat_benefit_unit | TBD | 円/人日 | 仮定または便益移転 |

## 6. 成熟樹保全モデル

| 変数 | 値 | 単位 | 備考 |
|---|---:|---|---|
| protected_tree_count | TBD | 本 | 保護樹木等 |
| mature_tree_loss_rate_baseline | TBD | %/year | 過去実績 |
| loss_rate_after_policy | TBD | %/year | 仮定 |
| average_canopy_per_tree | TBD | m2/tree | 樹種別 |
| maintenance_subsidy_per_tree | TBD | 円/tree/year | 制度案 |
| pruning_cost | TBD | 円/tree | 実績 |
| emergency_removal_cost | TBD | 円/tree | 実績 |
| avoided_loss_benefit | TBD | 円/year | 計算結果 |

## 7. 民有地補助モデル

| 変数 | 値 | 単位 | 備考 |
|---|---:|---|---|
| eligible_parcels | TBD | 件 | 重点地区内 |
| participation_rate | TBD | % | 感度分析 |
| subsidy_per_tree_initial | TBD | 円/tree | 初期補助 |
| subsidy_per_tree_maintenance | TBD | 円/tree/year | 維持補助 |
| admin_cost_per_application | TBD | 円/application | 行政コスト |
| survival_rate_3yr | TBD | % | 仮定 |
| survival_rate_5yr | TBD | % | 仮定 |
| average_canopy_at_10yr | TBD | m2/tree | 樹種別 |
| maintenance_obligation_years | 10 | 年 | 制度案 |

## 8. 感度分析範囲

| 変数 | Low | Base | High |
|---|---:|---:|---:|
| discount_rate | 1% | 4% | 4% |
| analysis_years | 30 | 50 | 50 |
| stormwater_unit_cost | TBD | TBD | TBD |
| initial_cost_per_ha | TBD | TBD | TBD |
| maintenance_cost_per_ha | TBD | TBD | TBD |
| participation_rate | 5% | 15% | 30% |
| tree_survival_rate_5yr | 60% | 80% | 95% |
| mature_tree_loss_reduction | 10% | 30% | 50% |
| cooling_reduction_rate | 1% | 3% | 10% |

## 9. 要確認事項

- 樹冠被覆率の現況値が存在するか
- 樹木被覆地を樹冠被覆率の代理にできるか
- 保護樹木の位置情報を使えるか
- 公共施設の電力データが入手できるか
- 雨水処理費の杉並区または東京都実績値が得られるか
- 過去浸水被害・対応費データがあるか
- 接道部緑化助成の実績件数があるか
- 保護樹木指定解除の理由が記録されているか
- 街路樹台帳・公園樹木台帳があるか
