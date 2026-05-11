# 杉並区 樹冠・樹木被覆政策 提言書 iteration_04 批判的レビュー

作成日: 2026-05-02  
レビュー対象: `iteration_04/policy_recommendation.md` および関連する最新の benefit register / school gate / data gate CSV、`outputs/reports`、`outputs/tables`  
立場: 全面否定ではなく、最終 iteration_05 で政策決定者向け文書として誤読を抑えるための重要修正に絞る。

## 総評

iteration_04 は、iteration_03 で指摘した主要論点の多くを改善している。特に、30年・4%を基本ケースに置いたこと、雨水の設計容量・年間流出削減量・貨幣化単価・財政帰着を分離したこと、公式緑被率目標と樹冠率シナリオを分けたこと、民有地補助を社会的便益・区財政・所有者負担の三面で整理したことは前進である。

一方で、最終版に残すと危険な点は本文そのものよりも、関連テーブル・レポートに残る「補助上限」「公費投入参考値」「numeric readiness」の表現である。本文では「実装承認ではない」と抑えていても、CSVやレポートが独立して読まれると、Go/Hold の整理が実装承認や予算承認に見える余地が残っている。

## iteration_03 主要指摘の解消状況

| iteration_03 の主要指摘 | iteration_04 での状況 | 残るリスク |
|---|---:|---|
| 民有地補助の社会的便益・区財政・所有者負担の分離 | 概ね解消 | CSV列名とレポート文言に「公費投入参考」「初期費用上限」が残る |
| 雨水公費を杉並区の直接便益として扱わない | 概ね解消 | レポートの「雨水便益だけで正当化できる初期費用上限」が強すぎる |
| P-7/T-6 の単位不整合リスク | 概ね解消 | 最終版では m3、m3/hr、年間m3、円/m3 を本文表に固定した方がよい |
| 便益レジスターの実務化 | 部分解消 | owner/due date が placeholder のまま |
| 学校ゲート表の実務化 | 部分解消 | 全校 `not_started` で、優先順位・責任者・期限が未確定 |
| Go/Hold の分離 | 大きく改善 | 関連CSVの `Go to pilot`、`partial_high`、`medium_high` が誤読リスク |

## 重大指摘

### I4-01 High: 関連テーブル・レポートに「支援額」「予算承認」と誤読される表現が残っている

本文は、民有地高木の 121,600円/本や 159,700円/本を「社会的雨水便益 proxy であり、補助単価でも区財政便益でもない」と明記しており、iteration_03 から改善している。

しかし、関連成果物にはまだ独立利用時の誤読リスクが残る。`outputs/tables/suginami_private_tree_subsidy_thresholds_2026-05-02.csv` には `public_spending_reference_not_subsidy_cap_yen_per_tree` があり、列名に `not_subsidy_cap` を含めても「公費投入参考値」と読める。`outputs/tables/suginami_mature_tree_conservation_screening_2026-05-02.csv` には `max_annual_support_yen_tree_year_for_bc_1` が残り、これは補助上限そのものに見える。さらに `outputs/reports/suginami_policy_cba_angles_2026-05-02.md` には「雨水便益だけで正当化できる初期費用上限」という表現が残っている。

**必要な修正案:** iteration_05 では、公開・引用され得る全成果物から `support`, `subsidy cap`, `max annual support`, `public spending reference`, `初期費用上限`, `正当化できる` のような支援額決定に見える語を除く。列名は `pv_stormwater_proxy_not_fiscal_not_budget_yen` など、用途制限が主語になる形へ変更する。成熟樹テーブルの `max_annual_support_yen_tree_year_for_bc_1` は削除するか、非公開の内部検算列に限定する。

### I4-02 High: Go/Hold は本文では改善したが、numeric readiness が実装承認に近い印象を残している

本文の「Go to data collection」「Go to design review」「Hold for budget」「Hold for monetized CBA」「Hold for implementation」は政策決定者にかなり使いやすい構造になった。特に「今決めないこと」を先に明記した点は有効である。

ただし、`outputs/tables/suginami_policy_package_numeric_readiness_2026-05-02.csv` では S1/S2 が `partial_high`、S5 が `medium_high` とされている。本文では S5 を「区全体CBAの構造化」として Hold for monetized CBA / Hold for implementation に置いているため、`medium_high` は「数値面の準備が進んでおり、実施判断に近い」と誤読される。S5 の「S1-S4の合算」という説明も、benefit register が「現時点でB/Cに足せる便益は0」とする整理と緊張している。

**必要な修正案:** iteration_05 では readiness の名称を政策判断段階と一致させる。例として、S1/S2 は `ready_for_design_review_only`、S3/S4/S5 は `ready_for_data_collection_only` または `hold_for_monetized_cba` とする。S5 については「合算」ではなく「重複排除ルールとデータゲートを設計する枠組み」と表現する。

### I4-03 Medium: 「今決めること/決めないこと」は有用だが、許可される行政行為の境界がまだ曖昧

iteration_04 の最も有用な改善は、政策決定者に対して「今決めること」と「今決めないこと」を分けた点である。ただし、`Go to design review` が、設計委託・概算要求・現地施工準備まで含むのか、内部検討と現地調査だけなのかが読み手によって揺れる可能性がある。

**必要な修正案:** iteration_05 では、Go/Hold ごとに「許可される行為」と「許可されない行為」を1表で固定する。例えば、`Go to design review` は「現地調査、設計条件整理、学校・道路・下水部局との協議」までとし、「工事発注、補助単価設定、予算要求、事業採択」は Hold と明記する。

### I4-04 Medium: data gate CSV と本文の用語が一部ずれている

本文は実装承認ではないことを強く抑えているが、`outputs/tables/suginami_policy_data_gate_register_2026-05-02.csv` の `school_site_data` 行では `blocks_decision` に `S1 Go to pilot` とある。本文では「5校は施工候補ではなく、全ゲート not_started」としており、`pilot` という語は施工段階の承認に見える。

**必要な修正案:** `S1 Go to pilot` は `S1 Hold for implementation / pilot decision` または `S1 design review completion` に変更する。本文・data gate・school gate の全てで、`pilot` を使う場合は「施工パイロット」なのか「設計レビューの試行」なのかを定義する。

### I4-05 Medium: benefit register と school gate は形式化されたが、責任者・期限が placeholder のままで実務投入には足りない

benefit register は `can_add_with`, `excluded_when`, `source_id`, `gate_status`, `current_decision_use` を持ち、二重計上リスクを管理する構造として改善している。school gate も 5校 x 7ゲートで、必要書類と go/no-go 条件を整理できている。

ただし、両CSVとも `owner_placeholder`、`due_date_placeholder`、`TBD` が残る。最終提言書としては、これでは「誰が、いつまでに、何を満たせば Hold が外れるか」が政策実装の管理表として不足する。

**必要な修正案:** iteration_05 では、少なくとも部局レベルの owner と 2026年度内の期限を仮置きで入れる。未確認なら `仮置き・要部局確認` と明記し、TBDのままにしない。school gate は5校すべて同一 not_started でよいが、優先順位を付けない理由も書く。

### I4-06 Medium: 雨水 proxy の扱いは改善したが、面積比例 proxy と個別施策評価の境界を最終版でさらに固定すべき

本文は、国交省グリーンインフラ官民連携PFの 2.3百万円/ha/年を「土地被覆変換 proxy」とし、成熟樹・民有地高木・浸透施設へ直接移植しないと説明している。この点は iteration_03 の High 指摘を概ね解消している。

残る問題は、関連テーブルで成熟樹や民有地高木に proxy PV が数値として残るため、読者が「樹木1本ごとの便益」として再利用しやすいことである。

**必要な修正案:** iteration_05 では、雨水 proxy を使える範囲を「緑地面積ベースのスクリーニング」に限定し、個別樹木・学校・民有地施策への適用は `not transferable without hydrologic model` と表記する。樹木単位に換算した数値を残す場合は、表題に「換算感度分析、事業評価不可」と入れる。

### I4-07 Low: 価格年ルールが未設定のまま、PVの精度感だけが残っている

data gate で `price_year_rule` は `not_set` とされている一方、本文には 39.3百万円/ha、48.8百万円/ha、121,600円/本、159,700円/本などの細かいPVが残る。本文内に価格年未統一の注意はあるが、最終版では細かい数字が独り歩きしやすい。

**必要な修正案:** iteration_05 では、暫定価格年を `2026年価格、未補正` などとして明示するか、価格年未設定の数値を丸めて `約` 表記に統一する。CBA表の注記に「価格年未統一のため予算要求・単価設定に使用不可」を入れる。

## iteration_05 に残すべき最重要修正

1. 全CSV・レポートから、補助上限・公費投入参考値・初期費用上限に見える語を削除または用途制限付き名称へ置換する。  
2. `numeric_readiness` を本文の Go/Hold 区分に合わせ、S5 の `medium_high` と「合算」表現を解消する。  
3. Go/Hold の各ラベルについて、許可される行政行為と許可されない行政行為を1表で明記する。  
4. data gate の `S1 Go to pilot` を本文と整合する Hold / design review 用語へ修正する。  
5. benefit register と school gate の owner / due date placeholder を、仮置きでも部局・期限入りにする。  
6. 雨水 proxy の適用範囲を、面積ベースのスクリーニングに限定する注記を関連表にも入れる。  
7. 価格年ルールを設定するか、PV数値を丸めて価格年未統一の制約を本文表に直接入れる。

## 残る不確実性

- 杉並区または東京都の限界的な雨水処理・浸水対応の円/m3 単価は未取得。
- 学校ごとの施工可能面積、地下埋設物、既存樹木、避難動線、維持管理責任は未確認。
- 街路樹・公園樹・保護樹木の位置付き個体データが未取得。
- 民有地高木の所有者負担、参加率、生存率、維持費は未検証。
- 価格年、物価補正、名目・実質の統一ルールが未設定。

## 次工程への入力

iteration_05 では、本文の論理をさらに増やすよりも、本文・CSV・レポートの用語と判断段階を完全に揃えることを優先すべきである。最終版の品質は、CBA数値の追加よりも、「この文書から何を承認してよいか、何を承認してはいけないか」が誤読なく伝わるかで決まる。
