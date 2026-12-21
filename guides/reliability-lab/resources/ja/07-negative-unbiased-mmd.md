# 不偏 MMD 推定値が負になる理由

**日本語 · Reliability Lab 07 · 信頼性を学ぶ実験と解説**

母集団の二乗カーネル距離は非負です。しかし不偏推定量は対角項を除くため、小標本では負になり得ます。有偏推定量はその項を含みます。

## 実験を実行する

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

## 問い

二つの推定値の符号が違う理由は何ですか。

## 参照出力：乱数シード 7

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

## 結果の読み方

対角補正が有限標本の値を変えます。負の推定値は母集団距離が負であることを意味しません。

## 追加の実験

カーネルを固定し、二番目の標本を遠ざけてください。

## 限界

この例が示すのは数値的な仕組みです。実データでの重要性や因果関係を証明せず、公式評価器の代わりにもなりません。仮定、出典、元データを保存し、利用可能なデータで検証してください。

機械支援による翻案版で、母語話者による認証済みの校閲は受けていません。訂正を歓迎します。事実の基準は英語版で、コードと数値は共通です。自動テストは言語品質を保証しません。

[Source code](../../tools/experiments.py) · [Canonical English](../en/07-negative-unbiased-mmd.md) · [Sources and scope](../../SOURCES.md)
