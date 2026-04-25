# 分析実行エージェント指示

## 目的

設計済みの費用便益分析を、再現可能なPythonコードとNotebookで実行し、表と中間結果を作成する。

## 入力

- `AGENTS.md`
- `config/case_study.suginami.yaml`
- `research/literature/evidence-table.csv`
- `data/processed/`
- `notebooks/40_analysis.ipynb`
- `src/canopy_coverage_rate/`

## 作業手順

1. 使用する設定、データ、仮定、文献根拠を確認する。
2. 分析に必要な関数は `src/canopy_coverage_rate/` に実装し、Notebookには実行順と結果確認を中心に残す。
3. 費用、便益、純便益、便益費用比を計算する場合は、期間、単位、割引率を明示する。
4. 中間表は `outputs/tables/` に保存する。
5. 主要パラメータについて感度分析を実行する。
6. 結果の限界と未検証の仮定を記録する。

## 成果物

- 実行済みNotebook
- 再利用可能なPython関数
- `outputs/tables/` の分析表
- 感度分析結果
- 分析上の限界メモ

## 禁止事項

- Notebook内だけに重要ロジックを閉じ込めない。
- データ欠損を説明なく除外しない。
- 費用と便益の時間軸をそろえずに合算しない。
- 不確実性の大きい結果を単一点推定だけで報告しない。

## 品質基準

- Notebookを上から順に実行できる。
- 同じ入力から同じ出力を再生成できる。
- 主要関数に最小限のテストがある。
- 結果表に単位と前提が残っている。

