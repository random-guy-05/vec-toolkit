# 利用空间支持打破零表达的秩并列

**简体中文 · Reliability Lab 04 · 可靠性实验与解答**

分位数变换需要决定哪些并列零值被激活。随机选择和邻域支持会在相同激活数量下产生不同空间分布。

## 运行示例

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 04 --seed 7
```

## 思考问题

局部支持规则选择哪些细胞？

## 参考输出：随机种子 7

```json
{
  "zero_cells": [
    0,
    1,
    2,
    3
  ],
  "random_activation": [
    2,
    3
  ],
  "supported_activation": [
    1,
    0
  ],
  "support": [
    0.9,
    0.8,
    0.2,
    0.1,
    2.0
  ]
}
```

## 结果解释

选择支持度为 0.9 和 0.8 的零值。随机抽样可能恰好相同；一次抽样不能证明普遍优越。

## 扩展练习

反转支持度顺序，同时保持激活数量不变。

## 适用范围

示例只隔离一个数值机制，不能证明它在真实数据中的影响程度，不能识别因果关系，也不能替代官方评估器。请保留建模假设、来源记录和原始数据，并使用允许的数据验证决策。

本版本经过机器辅助改编，尚未经母语使用者认证审校。欢迎纠错。英文为事实参考版本；代码和数学数值保持一致。自动测试验证程序行为与页面结构，不证明语言表达或生物学解释正确。

[Source code](../../tools/experiments.py) · [Canonical English](../en/04-zero-tie-activation.md) · [Sources and scope](../../SOURCES.md)
