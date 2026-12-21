# 基因间结构与空间结构回答不同问题

**简体中文 · Reliability Lab 20 · 可靠性实验与解答**

置换整行细胞表达能保留某些基因间摘要。但坐标固定时，相邻表达状态会改变；一种结构不证明另一种。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

## 思考问题

哪个摘要对行置换不变？

## 参考输出：随机种子 7

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

## 结果解释

基因对差值的均值仅被重排。相邻行之间的距离通常改变；此处代表固定线段邻域。

## 扩展练习

同时置换坐标和表达，说明保留了什么关系。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/20-gene-versus-spatial-structure.md) · [Sources and scope](../../SOURCES.md)
