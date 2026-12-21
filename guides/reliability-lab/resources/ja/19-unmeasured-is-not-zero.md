# 未測定の遺伝子は測定されたゼロではない

**日本語 · Reliability Lab 19 · 信頼性を学ぶ実験と解説**

欠けた遺伝子をゼロで埋めると、測定されたかどうかが見えなくなります。測定マスクは補完前に区別を保ちます。

## 実験を実行する

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

## 問い

暗黙のゼロ埋めで何が失われますか。

## 参照出力：乱数シード 7

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

## 結果の読み方

測定状態です。例は measured を保持し、未測定値を null と表します。

## 追加の実験

処理失敗による欠損も加え、三つを区別してください。

## 限界

この例が示すのは数値的な仕組みです。実データでの重要性や因果関係を証明せず、公式評価器の代わりにもなりません。仮定、出典、元データを保存し、利用可能なデータで検証してください。

機械支援による翻案版で、母語話者による認証済みの校閲は受けていません。訂正を歓迎します。事実の基準は英語版で、コードと数値は共通です。自動テストは言語品質を保証しません。

[Source code](../../tools/experiments.py) · [Canonical English](../en/19-unmeasured-is-not-zero.md) · [Sources and scope](../../SOURCES.md)
