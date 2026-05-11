# iteration_03 マスター改善案

作成日: 2026-05-02  
対象:

- `iteration_03/policy_recommendation.md`
- `iteration_03/critical_review.md`

## 1. 総合判断

iteration_03 は、前回のHigh指摘を本文レベルでは概ね解消した。特に、民有地補助の区財政便益を未算定としたこと、雨水公費を潜在的帰着先に弱めたこと、P-7/T-6のm3/hr能力値を正式設計数として使わないこと、学校5校を設計レビュー対象候補に留めたことは妥当である。

iteration_04 では、本文で作った管理表を実際のデータ台帳として分離し、政策判断のゲートをより実務的にする。

マスターノード側で追加・修正済みの成果物:

- `outputs/tables/suginami_policy_benefit_register_2026-05-02.csv`
- `outputs/tables/suginami_school_design_review_gate_matrix_2026-05-02.csv`
- `outputs/tables/suginami_policy_data_gate_register_2026-05-02.csv`
- `outputs/tables/suginami_private_tree_subsidy_thresholds_2026-05-02.csv` の列名・notesを修正し、補助単価ではなく社会的雨水便益proxyとして扱うよう変更
- `outputs/tables/suginami_mature_tree_conservation_screening_2026-05-02.csv` の `bcr` 系列名を `stormwater_proxy_to_current_subsidy_ratio` に修正
- `outputs/reports/suginami_policy_cba_angles_2026-05-02.md` から「補助上限」系の主要表現を弱めた

## 2. iteration_04 で優先する修正

### 2.1 生成テーブルの改訂を本文に反映

iteration_04 は、次の最新版テーブルを参照する。

- `suginami_private_tree_subsidy_thresholds_2026-05-02.csv`
  - `max_upfront_subsidy_yen_per_tree_for_bc_1` は廃止済み。
  - `public_spending_reference_not_subsidy_cap_yen_per_tree` として、補助単価ではないことを明示済み。
- `suginami_mature_tree_conservation_screening_2026-05-02.csv`
  - `bcr_vs_current_subsidy_stormwater_only` は廃止済み。
  - `stormwater_proxy_to_current_subsidy_ratio` として、社会的B/Cではないことを明示済み。

本文でも、旧列名や「補助上限」「B/C 2.84」は使わない。

### 2.2 便益レジスターを本文要約にする

iteration_03 の便益レジスターは本文に長く入っていた。iteration_04 では、詳細は `outputs/tables/suginami_policy_benefit_register_2026-05-02.csv` を参照し、本文では以下だけを示す。

- `B/Cに入れてよいもの`: 現時点ではなし。すべてproxyまたは未計上。
- `非貨幣KPIとして進めるもの`: 雨水設計容量、日陰面積、生存率、成熟樹台帳。
- `参考proxy`: 雨水流出削減proxy、冷房電力proxy、民有地高木の雨水便益proxy。
- `検証指標`: 地価・資産価値。社会的便益には足し込まない。
- `財源`: 補助金・交付金。社会的便益にはしない。

### 2.3 学校ゲート表を台帳参照にする

iteration_04 では、学校別の詳細は `outputs/tables/suginami_school_design_review_gate_matrix_2026-05-02.csv` を参照し、本文では以下の判定だけにする。

- 現時点の学校5校は全て `not_started`。
- `Go to pilot` ではなく `Go to design review`。
- 実装候補化には、外構・不透水面、既存樹木、増分費用、雨水正式設計、学校運営、維持管理、KPIの7ゲートを全て満たす必要がある。

### 2.4 データゲート表を政策判断に直結させる

`outputs/tables/suginami_policy_data_gate_register_2026-05-02.csv` を使い、提言書内に次の表を入れる。

| 判断 | 現時点の扱い | ブロックしている入力 |
|---|---|---|
| 全区B/C確定 | Hold | 雨水円/m3、便益レジスター、増分費用、価格年 |
| S1実装校決定 | Hold | 学校5校の7ゲート |
| S2雨水貨幣便益 | Hold | 円/m3、限界支出削減、正式設計式 |
| S3補助単価改定 | Hold | 成熟樹母集団、所有者費用、追加性 |
| S4補助額決定 | Hold | 実費、参加率、生存率、区財政便益、所有者負担 |
| 調査・設計レビュー開始 | Go | 既存データで可能 |

### 2.5 判定語を分解する

`データゲート付きGo` は曖昧なので、iteration_04 では次に統一する。

- `Go to data collection`
- `Go to design review`
- `Hold for budget`
- `Hold for monetized CBA`
- `Hold for implementation`

S1/S2/S3は実装Goではない。調査・設計レビューGoである。

### 2.6 価格年ルールを明示する

価格年・実質/名目・税抜/税込はまだ未統一である。iteration_04 では、金額表の冒頭に以下を明記する。

- 現時点の金額は出典値またはproxyであり、価格年統一前。
- 政策判断に使う最終CBAでは `2026年度実質価格` などへ統一する。
- 価格年未統一のため、異なる表の金額を厳密に横比較しない。

## 3. iteration_04 で避ける表現

- `補助上限`
- `B/C 2.84`
- `雨水便益だけで説明できる`
- `区財政便益`
- `実装候補`
- `全区B/C`

代替表現:

- `社会的雨水便益proxyの参考PV`
- `雨水便益proxy/現行一般補助額比`
- `補助単価ではない参考値`
- `区財政便益は未算定`
- `設計レビュー対象候補`
- `Hold for monetized CBA`

## 4. iteration_04 の期待アウトプット

iteration_04 の提言書は、政策決定者向けに次の形へ寄せる。

1. 先に「何を今決めるか」を示す。
2. 次に「何は決めないか」を示す。
3. その理由として、データゲート、便益レジスター、学校ゲート、民有地三面表を要約する。
4. 最後に、2026年度の具体タスクを `データ取得`, `設計レビュー`, `制度設計`, `CBA更新` に分ける。

これにより、提言書が「数値で政策を強く推す文書」ではなく、「データに基づき、今進める範囲と保留する範囲を決める文書」になる。
