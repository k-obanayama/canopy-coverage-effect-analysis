# 樹幹被覆率の費用便益分析

このリポジトリは、樹幹被覆率が都市にもたらす費用と便益を、学術的エビデンスに基づいて分析するための作業基盤です。初期ケーススタディは東京都杉並区です。

主な読者は、分析者、研究補助者、行政・都市計画分野のレビュー担当者、AIエージェントに作業を依頼する人です。現段階では分析結果そのものではなく、文献調査、データ収集、分析設計、評価、可視化を再現可能に進めるための構造を整えています。

## 方針

- 初期対象: 東京都杉並区
- 分析基盤: Python + Jupyter
- 文献調査: 準システマティックレビュー
- エビデンス分類: AからEの5段階
- 大容量データ: 原則としてGit管理しない
- 重要な仮定: `research/assumptions/` に記録する

## ディレクトリ構成

```text
.
├── README.md
├── AGENTS.md
├── config/
│   └── case_study.suginami.yaml
├── instructions/
├── research/
│   ├── literature/
│   ├── concepts/
│   └── assumptions/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── external/
├── notebooks/
├── src/
│   └── canopy_coverage_rate/
├── outputs/
│   ├── figures/
│   ├── tables/
│   └── reports/
└── tests/
```

## 環境構築

Python 3.11以上を想定しています。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

`uv` を使う場合:

```bash
uv sync --extra dev
uv run pytest
uv run jupyter lab
```

Notebookを使う場合:

```bash
jupyter lab
```

テストを実行する場合:

```bash
python -m pytest
```

## 標準ワークフロー

1. `config/case_study.suginami.yaml` で対象地域、期間、空間単位、便益・費用カテゴリを確認する。
2. `instructions/literature-review.md` に従って検索式、採否、根拠を記録する。
3. `research/literature/search-log.csv` に検索履歴を残す。
4. `research/literature/evidence-table.csv` に採用文献の要約とエビデンス評価を記録する。
5. `instructions/data-collection.md` に従ってデータ候補を確認し、元データを `data/raw/` または `data/external/` に置く。
6. Notebookを番号順に実行して、設計、分析、可視化へ進む。
7. 出力物は `outputs/figures/`, `outputs/tables/`, `outputs/reports/` に保存する。

Notebookの初期実行順:

```text
00_project_setup.ipynb
10_literature_synthesis.ipynb
20_data_inventory.ipynb
30_cost_benefit_design.ipynb
40_analysis.ipynb
50_visualization.ipynb
```

## エビデンス分類

`research/literature/evidence-table.csv` の `evidence_level` には以下のいずれかを使います。

| レベル | 意味 |
| --- | --- |
| A | メタ分析・系統レビュー |
| B | 因果推論または準実験 |
| C | 査読付き観察研究 |
| D | 行政・実務レポート |
| E | 仮定または未検証情報 |

`relevance` は、杉並区の費用便益分析への関連度を0から5で記録します。

## データ管理

- `data/raw/`: 取得した元データ。原則として変更しない。
- `data/interim/`: 変換途中のデータ。
- `data/processed/`: 分析に使う整形済みデータ。
- `data/external/`: 外部から取得した参照データ。

大容量ファイル、ライセンス上再配布できないデータ、行政サイトから再取得可能なデータはGit管理しません。取得元、取得日、ライセンス、加工手順をNotebookまたはデータ台帳に記録してください。

## AIエージェントへの依頼方法

AIエージェントに作業を依頼するときは、まず `AGENTS.md` を読ませ、次に作業内容に対応する `instructions/` 配下の指示ファイルを読ませます。

例:

```text
AGENTS.md と instructions/literature-review.md に従って、
樹幹被覆率と暑熱緩和に関する文献候補を整理してください。
検索式、採否理由、エビデンスレベル、杉並区分析への関連度を記録してください。
```

役割別の指示ファイル:

- `instructions/literature-review.md`: 文献調査
- `instructions/analysis-design.md`: 分析設計
- `instructions/data-collection.md`: 情報収集
- `instructions/analysis-execution.md`: 分析実行
- `instructions/evaluation.md`: 評価検討
- `instructions/visualization.md`: 可視化

## 再現性チェック

最低限、以下を満たす状態を保ちます。

- 採用文献にURLまたはDOIがある。
- データに取得元、取得日、ライセンス、加工手順がある。
- 仮定と推定値を区別している。
- Notebookを番号順に実行できる。
- 出力表や図が、どのデータと仮定に基づくか追跡できる。
