# 細胞分割では全ての生物試料が共有され得る

**日本語 · Reliability Lab 15 · 信頼性を学ぶ実験と解説**

細胞の無作為分割は同じ胚の細胞を学習とテスト双方に入れます。行は違っても、試料特有の効果は共有されたままです。

## 実験を実行する

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

## 問い

両側に現れる試料 ID は何個ですか。

## 参照出力：乱数シード 7

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

## 結果の読み方

細胞分割は試料を共有します。明示的な群分割では共有しません。多数の細胞は多数の独立した胚ではありません。

## 追加の実験

同じ胚に二つの別名を与え、見逃す依存を考えてください。

## 限界

この例が示すのは数値的な仕組みです。実データでの重要性や因果関係を証明せず、公式評価器の代わりにもなりません。仮定、出典、元データを保存し、利用可能なデータで検証してください。

機械支援による翻案版で、母語話者による認証済みの校閲は受けていません。訂正を歓迎します。事実の基準は英語版で、コードと数値は共通です。自動テストは言語品質を保証しません。

[Source code](../../tools/experiments.py) · [Canonical English](../en/15-specimen-holdout.md) · [Sources and scope](../../SOURCES.md)
