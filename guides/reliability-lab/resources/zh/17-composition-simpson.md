# 各类型均值都上升时，总体均值仍可下降

**简体中文 · Reliability Lab 17 · 可靠性实验与解答**

总体均值同时取决于类型内表达和组成。低表达类型比例大幅增加，可能盖过每个类型内部的上升。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

## 思考问题

两类表达都增加，总体为何下降？

## 参考输出：随机种子 7

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

## 结果解释

混合组成转向低表达细胞，组成效应超过类型内增长。

## 扩展练习

固定类型比例，再计算总体变化方向。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/17-composition-simpson.md) · [Sources and scope](../../SOURCES.md)
