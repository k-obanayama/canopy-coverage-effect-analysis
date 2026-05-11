# iteration_04 マスター改善案

作成日: 2026-05-02  
対象:

- `iteration_04/policy_recommendation.md`
- `iteration_04/critical_review.md`

## 1. 総合判断

iteration_04 は、政策決定者に向けて「今決めること」と「今決めないこと」を明確にした点で大きく改善した。最終 iteration_05 では、本文の論理を増やすよりも、本文・CSV・レポートの用語を完全に揃え、誤読されやすい支援額・実装承認・CBA確定の表現を除去する。

マスターノード側で、iteration_04 レビュー後に以下を修正済みである。

- 民有地高木の表を `outputs/tables/suginami_private_tree_stormwater_proxy_values_2026-05-02.csv` に変更し、支援額ではなく `pv_stormwater_proxy_not_fiscal_not_budget_yen_per_tree` として扱うよう修正。
- 成熟樹表から支援額に見える列を削除し、`stormwater_proxy_to_current_subsidy_ratio` を使用。
- 政策パッケージ表を `outputs/tables/suginami_policy_package_decision_stage_2026-05-02.csv` に変更し、`numeric_readiness` を廃止。
- `decision_stage` を `ready_for_design_review_only`, `ready_for_data_collection_only`, `hold_for_budget_and_monetized_cba`, `hold_for_monetized_cba` など本文のGo/Holdに合わせた表現へ変更。
- data gate の `S1 Go to pilot` を `S1 design review completion; implementation hold` に変更。
- school gate / data gate / benefit register の owner・期限を `仮置き・要確認` 付きの部局・2026年度第2四半期へ置換し、TBDだけで残さないようにした。

## 2. iteration_05 の最重要修正

### 2.1 最終提言書の冒頭に「承認してよいこと/いけないこと」を置く

iteration_05 の冒頭は以下の構成にする。

| 判断 | iteration_05 の結論 |
|---|---|
| 承認してよい | データ取得、設計レビュー、台帳整備、制度条件設計、CBA更新手順 |
| 承認してはいけない | 工事発注、補助単価決定、全区B/C公表、S5合算NPV、学校5校の施工対象化 |

### 2.2 Go/Hold の行政行為境界を固定する

本文に以下の表を入れる。

| ラベル | 許可される行為 | 許可されない行為 |
|---|---|---|
| Go to data collection | 資料取得、台帳整備、現地確認、ヒアリング設計 | 予算要求、支援額決定、工事発注 |
| Go to design review | 設計条件整理、外構・雨水・日陰・維持管理レビュー、関係部局協議 | 工事発注、対象地確定、事業採択 |
| Hold for budget | 増分費用・維持費・事務費の整理 | 年度予算計上、補助単価決定 |
| Hold for monetized CBA | 便益レジスター更新、単価取得、価格年統一 | 全区B/C/NPVの公表、便益合算 |
| Hold for implementation | ゲート未達のため実装しない | 施工、制度開始、対象者募集 |

### 2.3 CSV参照を最新版へ更新する

iteration_05 では、旧ファイル名を使わない。

使う:

- `outputs/tables/suginami_private_tree_stormwater_proxy_values_2026-05-02.csv`
- `outputs/tables/suginami_policy_package_decision_stage_2026-05-02.csv`
- `outputs/tables/suginami_policy_benefit_register_2026-05-02.csv`
- `outputs/tables/suginami_school_design_review_gate_matrix_2026-05-02.csv`
- `outputs/tables/suginami_policy_data_gate_register_2026-05-02.csv`

使わない:

- `suginami_private_tree_subsidy_thresholds_2026-05-02.csv`
- `suginami_policy_package_numeric_readiness_2026-05-02.csv`

### 2.4 雨水proxyの適用範囲を固定する

iteration_05 では、雨水proxyを以下に限定する。

- 面積ベースの初期スクリーニング。
- 土地被覆転換に近いケースの閾値確認。
- 手段間の確定比較には使わない。

成熟樹、民有地高木、学校外構、浸透施設に個別適用する場合は、`not transferable without hydrologic model` と明記する。

### 2.5 価格年の暫定ルール

金額は現時点で価格年未統一だが、最終提言書では次の暫定ルールを明記する。

- 表示は `2026年時点の未補正proxy` とする。
- 予算要求、補助単価、B/C確定には使えない。
- 最終CBAでは `2026年度実質価格` に統一する。
- 100円単位・円単位の精度感を避け、百万円または千円単位に丸める。

## 3. iteration_05 の期待アウトプット

iteration_05 は、5回の反復の最終版として、次を満たす。

1. 各政策パッケージの判断段階がGo/Holdで誤読なく分かる。
2. 費用便益分析は、確定値ではなく `30年・4%主ケースのproxy` と `50年・4%参考ケース` に分かれている。
3. 便益を足し込む条件と、足し込んではいけない項目が明確。
4. 雨水、民有地、成熟樹、学校改修のデータゲートが明確。
5. 最終版単体を読んでも、工事・補助単価・全区CBAを承認してよい文書ではないことが分かる。

## 4. 最終レビューで見るべき観点

iteration_05 の批判レビューでは、新しい論点を広げず、以下だけを確認する。

- 旧ファイル名・旧列名が残っていないか。
- Go/Holdが実装承認に読めないか。
- 雨水proxyが個別施策の確定便益に読めないか。
- 民有地高木の参考PVが支援額に読めないか。
- 価格年未統一の制約が主要金額表に入っているか。
- 5回分のフォルダに、提言書・批判レビュー・改善案が揃っているか。
